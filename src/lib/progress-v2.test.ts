// Progres v2 (task 11): pelajaran kecil, ujian unit, migrasi dari v1, dan cadangan lama.
import { describe, expect, it } from 'vitest'
import oldBackup from './__fixtures__/backup-v1.json'
import oldProgress from './__fixtures__/progress-v1.json'
import { makeBackup, parseBackup } from './backup'
import {
  emptyProgress,
  isExamPassed,
  isLessonDone,
  isUnitDone,
  isUnitGold,
  isUnitUnlocked,
  lessonStarsFor,
  MAX_LAST_QUESTIONS,
  migrateV1,
  MINI_LESSON_INDEX,
  normalizeProgress,
  recordExamResult,
  recordLessonResult,
  recordUnitResult,
} from './progress'
import { DEFAULT_SETTINGS } from './settings'

const now = new Date('2026-11-30T10:00:00Z')
const units = Array.from({ length: 21 }, (_, i) => ({ id: `u${String(i + 1).padStart(2, '0')}`, order: i + 1 }))

describe('lessonStarsFor', () => {
  it.each([
    [1, 3],
    [0.9, 3],
    [0.89, 2],
    [0.7, 2],
    [0.69, 1],
    [0, 1],
  ])('%f -> %i (selesai selalu >= 1)', (s, n) => expect(lessonStarsFor(s)).toBe(n))
})

describe('migrasi v1 -> v2 (fixture)', () => {
  const p = normalizeProgress(oldProgress)

  it('versi 2, semua kolom lama utuh', () => {
    expect(p.version).toBe(2)
    expect(p.units).toEqual(oldProgress.units)
    expect(p.skipUnlockedThrough).toBe(7)
    expect(p.words).toEqual(oldProgress.words)
    expect(p.today).toEqual(oldProgress.today)
    expect(p.streak).toEqual(oldProgress.streak)
    expect(p.basics).toEqual(oldProgress.basics)
    expect(p.games).toEqual(oldProgress.games)
  })

  it('pelajaran unit selesai dianggap selesai dengan bintang dari nilai lama', () => {
    for (const unitId of ['u01', 'u02', 'u03', 'u04']) {
      const u = oldProgress.units[unitId as 'u01']
      const ids = MINI_LESSON_INDEX[unitId]
      expect(ids.length).toBeGreaterThanOrEqual(3)
      for (const id of ids) {
        expect(isLessonDone(p, id), id).toBe(true)
        expect(p.lessons?.[id]).toEqual({ bestScore: u.bestScore, stars: lessonStarsFor(u.bestScore), ...('completedAt' in u ? { completedAt: u.completedAt } : {}) })
      }
    }
    expect(p.lessons?.['u01-l1']?.stars).toBe(3)
    expect(p.lessons?.['u02-l1']?.stars).toBe(2)
    expect(p.lessons?.['u03-l1']?.stars).toBe(1)
  })

  it('ujian unit selesai: lulus, emas hanya untuk nilai 1, tanpa riwayat soal', () => {
    expect(p.exams?.u01).toEqual({ bestScore: 1, lastScore: 1, lastQuestionIds: [], attempts: 0, passedAt: '2026-11-20T09:15:00.000Z', gold: true, migrated: true })
    expect(p.exams?.u03).toEqual({
      bestScore: oldProgress.units.u03.bestScore,
      lastScore: oldProgress.units.u03.bestScore,
      lastQuestionIds: [],
      attempts: 0,
      passedAt: '2026-11-22T11:30:00.000Z',
      migrated: true,
    })
    // Tanpa completedAt: tetap lulus lewat `migrated`.
    expect(p.exams?.u04).toEqual({ bestScore: 0.75, lastScore: 0.75, lastQuestionIds: [], attempts: 0, migrated: true })
    for (const id of ['u01', 'u02', 'u03', 'u04']) expect(isExamPassed(p, id), id).toBe(true)
    expect(isUnitGold(p, 'u01')).toBe(true)
    expect(isUnitGold(p, 'u02')).toBe(false)
  })

  it('unit yang belum selesai tidak mendapat apa pun', () => {
    expect(p.exams?.u05).toBeUndefined()
    expect(isExamPassed(p, 'u05')).toBe(false)
    for (const id of MINI_LESSON_INDEX.u05) expect(isLessonDone(p, id)).toBe(false)
    expect(Object.keys(p.lessons ?? {}).every((id) => /^u0[1-4]-l\d$/.test(id))).toBe(true)
    expect(Object.keys(p.exams ?? {}).sort()).toEqual(['u01', 'u02', 'u03', 'u04'])
  })

  it('aturan buka unit lama tetap sama', () => {
    const before = normalizeProgress({ ...oldProgress, version: 2 })
    expect(units.map((u) => isUnitUnlocked(u, units, p))).toEqual(units.map((u) => isUnitUnlocked(u, units, before)))
    expect(isUnitDone(p, 'u04')).toBe(true)
  })

  it('idempoten dan stabil lewat JSON', () => {
    expect(normalizeProgress(p)).toEqual(p)
    expect(normalizeProgress(JSON.stringify(p))).toEqual(p)
    expect(normalizeProgress(JSON.stringify(oldProgress))).toEqual(p)
  })

  it('tanpa kolom version juga dianggap v1', () => {
    const { version: _v, ...noVersion } = oldProgress
    expect(normalizeProgress(noVersion)).toEqual(p)
  })

  it('knownUnitIds menyaring unit, pelajaran dan ujian', () => {
    const q = normalizeProgress(oldProgress, ['u01', 'u05'])
    expect(Object.keys(q.units).sort()).toEqual(['u01', 'u05'])
    expect(Object.keys(q.exams ?? {})).toEqual(['u01'])
    expect(Object.keys(q.lessons ?? {}).every((id) => id.startsWith('u01-'))).toBe(true)
  })

  it('migrateV1 memakai indeks pelajaran yang diberikan; unit tanpa pelajaran tetap mendapat ujian', () => {
    const base = { version: 2 as const, units: { u01: { bestScore: 0.9, stars: 3 as const }, u99: { bestScore: 0.8, stars: 2 as const } } }
    const q = migrateV1(base, { u01: ['u01-l1', 'u01-l2'] })
    expect(Object.keys(q.lessons ?? {})).toEqual(['u01-l1', 'u01-l2'])
    expect(Object.keys(q.exams ?? {}).sort()).toEqual(['u01', 'u99'])
    expect(normalizeProgress({ ...base, version: 1 }, undefined, { u01: ['u01-l1'] }).lessons).toEqual({ 'u01-l1': { bestScore: 0.9, stars: 3 } })
  })

  it('progres v1 kosong -> v2 kosong', () => {
    expect(normalizeProgress({ version: 1, units: {} })).toEqual(emptyProgress())
  })
})

describe('recordLessonResult', () => {
  it('nilai terbaik, completedAt pertama, bintang aturan task 11', () => {
    let p = recordLessonResult(emptyProgress(), 'u01-l1', 0.5, now)
    expect(p.lessons?.['u01-l1']).toEqual({ bestScore: 0.5, stars: 1, completedAt: now.toISOString() })
    expect(recordLessonResult(p, 'u01-l1', 0.4, new Date('2026-12-01T00:00:00Z'))).toBe(p)
    p = recordLessonResult(p, 'u01-l1', 0.75, new Date('2026-12-01T00:00:00Z'))
    expect(p.lessons?.['u01-l1']).toEqual({ bestScore: 0.75, stars: 2, completedAt: now.toISOString() })
    p = recordLessonResult(p, 'u01-l1', Number.NaN, now)
    expect(p.lessons?.['u01-l1']?.stars).toBe(2)
    expect(isLessonDone(p, 'u01-l1')).toBe(true)
    expect(isLessonDone(p, 'u01-l2')).toBe(false)
    expect(p.units).toEqual({})
    expect(normalizeProgress(JSON.stringify(p))).toEqual(p)
  })
})

describe('recordExamResult', () => {
  it('gagal: percobaan +1, nilai & soal terakhir ditimpa, belum lulus', () => {
    const p = recordExamResult(emptyProgress(), 'u01', 0.6, ['q1', 'q2'], now)
    expect(p.exams?.u01).toEqual({ bestScore: 0.6, lastScore: 0.6, lastQuestionIds: ['q1', 'q2'], attempts: 1 })
    expect(isExamPassed(p, 'u01')).toBe(false)
  })

  it('lulus sekali memberi passedAt; nilai terbaik dijaga; emas tidak dicabut', () => {
    let p = recordExamResult(emptyProgress(), 'u01', 0.8, ['a'], now)
    expect(p.exams?.u01?.passedAt).toBe(now.toISOString())
    expect(isExamPassed(p, 'u01')).toBe(true)
    const later = new Date('2026-12-02T00:00:00Z')
    p = recordExamResult(p, 'u01', 1, ['b'], later)
    expect(p.exams?.u01).toEqual({ bestScore: 1, lastScore: 1, lastQuestionIds: ['b'], attempts: 2, passedAt: now.toISOString(), gold: true })
    p = recordExamResult(p, 'u01', 0.4, ['c', 'd'], later)
    expect(p.exams?.u01).toEqual({ bestScore: 1, lastScore: 0.4, lastQuestionIds: ['c', 'd'], attempts: 3, passedAt: now.toISOString(), gold: true })
    expect(isUnitGold(p, 'u01')).toBe(true)
    expect(isExamPassed(p, 'u01')).toBe(true)
    expect(normalizeProgress(JSON.stringify(p))).toEqual(p)
  })

  it('di atas hasil migrasi: tanda migrated dan passedAt lama tetap', () => {
    const p = normalizeProgress(oldProgress)
    const q = recordExamResult(p, 'u03', 0.5, ['x'], now)
    expect(q.exams?.u03).toMatchObject({ lastScore: 0.5, attempts: 1, migrated: true, passedAt: '2026-11-22T11:30:00.000Z' })
    expect(isExamPassed(q, 'u03')).toBe(true)
  })

  it('id soal disaring: bukan string / terlalu panjang / karakter aneh / duplikat dibuang, maks 60', () => {
    const ids = ['ok-1', 'ok-1', 'x'.repeat(65), 'a b', '<script>', 7, null, ...Array.from({ length: 80 }, (_, i) => `q${i}`)] as unknown as string[]
    const e = recordExamResult(emptyProgress(), 'u02', 2, ids, now).exams?.u02
    expect(e?.lastQuestionIds[0]).toBe('ok-1')
    expect(e?.lastQuestionIds).toHaveLength(MAX_LAST_QUESTIONS)
    expect(e?.lastQuestionIds.every((id) => /^[A-Za-z0-9._:-]{1,64}$/.test(id))).toBe(true)
    expect(e?.bestScore).toBe(1)
    expect(e?.gold).toBe(true)
  })
})

describe('normalizeProgress v2: data rusak dipulihkan per kolom', () => {
  it('lessons & exams', () => {
    const p = normalizeProgress({
      version: 2,
      units: {},
      lessons: {
        'u01-l1': { bestScore: 0.95, stars: 1, completedAt: 'x' },
        'u01-l2': { bestScore: 'tinggi' },
        'u99-l3': { bestScore: 9 },
        'bad id': { bestScore: 1 },
        'u01-l0': { bestScore: 1 },
        'u01-l4': 'x',
        'u01-l5': { bestScore: 1, completedAt: 'y'.repeat(65) },
      },
      exams: {
        u01: { bestScore: 0.5, lastScore: 0.9, lastQuestionIds: 'q1', attempts: -3, passedAt: 'kemarin', gold: 'ya' },
        u02: { bestScore: 0.7, lastScore: 0.7, lastQuestionIds: ['q1'], attempts: 2.5, passedAt: 'kemarin' },
        u03: { bestScore: 1, lastScore: 0.2, lastQuestionIds: [], attempts: 4, migrated: 'yes' },
        u04: { bestScore: 0.6, lastScore: 0.6, lastQuestionIds: [], attempts: 0, passedAt: 'lama', migrated: true },
        'BAD ID': { bestScore: 1 },
        u05: null,
      },
    })
    expect(p.lessons).toEqual({
      'u01-l1': { bestScore: 0.95, stars: 3, completedAt: 'x' },
      'u01-l2': { bestScore: 0, stars: 1 },
      'u99-l3': { bestScore: 1, stars: 3 },
      'u01-l5': { bestScore: 1, stars: 3 },
    })
    expect(p.exams).toEqual({
      u01: { bestScore: 0.9, lastScore: 0.9, lastQuestionIds: [], attempts: 0, passedAt: 'kemarin' },
      u02: { bestScore: 0.7, lastScore: 0.7, lastQuestionIds: ['q1'], attempts: 0 },
      u03: { bestScore: 1, lastScore: 0.2, lastQuestionIds: [], attempts: 4, gold: true },
      u04: { bestScore: 0.6, lastScore: 0.6, lastQuestionIds: [], attempts: 0, passedAt: 'lama', migrated: true },
    })
    expect(normalizeProgress(p)).toEqual(p)
    expect(normalizeProgress({ version: 2, units: {}, lessons: [], exams: 'x' })).toEqual(emptyProgress())
    expect(Object.keys(normalizeProgress(p, ['u01']).lessons ?? {})).toEqual(['u01-l1', 'u01-l2', 'u01-l5'])
    expect(Object.keys(normalizeProgress(p, ['u01']).exams ?? {})).toEqual(['u01'])
  })

  it('v2 tidak dimigrasi ulang: unit selesai tanpa ujian tetap tanpa ujian', () => {
    const p = recordUnitResult(emptyProgress(), 'u01', 1, now)
    expect(normalizeProgress(JSON.stringify(p))).toEqual(p)
  })
})

describe('cadangan', () => {
  it('file cadangan v1 lama bisa diimpor dan dimigrasi', () => {
    const r = parseBackup(JSON.stringify(oldBackup))
    expect(r.ok).toBe(true)
    if (!r.ok) return
    expect(r.progress).toEqual(normalizeProgress(oldProgress))
    expect(r.settings).toEqual({ ...DEFAULT_SETTINGS, lang: 'en', showPinyin: false, voiceSpeed: 0.75, theme: 'dark', dailyGoal: 30 })
    const lessons = ['u01', 'u02', 'u03', 'u04'].reduce((n, u) => n + MINI_LESSON_INDEX[u].length, 0)
    expect(r.summary).toEqual({ unitsDone: 4, wordsTracked: 3, wordsMastered: 1, bestStreak: 6, lessonsDone: lessons, unitsGold: 1, levelsPassed: 0, exportedAt: '2026-11-28T12:00:00.000Z' })
  })

  it('v2 bolak-balik sama persis', () => {
    let p = normalizeProgress(oldProgress)
    p = recordLessonResult(p, 'u05-l1', 0.8, now)
    p = recordExamResult(p, 'u05', 1, ['u05-q1', 'u05-q2'], now)
    const b = makeBackup(p, DEFAULT_SETTINGS, now)
    expect(b.version).toBe(2)
    const r = parseBackup(JSON.stringify(b))
    expect(r.ok && r.progress).toEqual(p)
    expect(r.ok && r.summary.unitsGold).toBe(2)
  })
})
