import { describe, expect, it } from 'vitest'
import { backupFileName, BACKUP_MAX_BYTES, makeBackup, parseBackup } from './backup'
import { recordAnswers } from './leitner'
import { emptyProgress, normalizeProgress, recordBasicsResult, recordGameResult, recordUnitResult, type Progress } from './progress'
import { DEFAULT_SETTINGS, type Settings } from './settings'

const now = new Date('2026-11-22T08:30:00Z')
const settings: Settings = { ...DEFAULT_SETTINGS, lang: 'en', dailyGoal: 30, theme: 'dark', showPinyin: false }

function sample(): Progress {
  let p = recordUnitResult(emptyProgress(), 'u01', 0.95, now)
  p = recordAnswers(p, [{ wordId: 'a', correct: true }, { wordId: 'b', correct: false }], '2026-11-21', 'practice')
  p = recordAnswers(p, [{ wordId: 'a', correct: true }], '2026-11-22', 'review')
  p = recordAnswers(p, [{ wordId: 'a', correct: true }], '2026-11-24', 'review')
  p = recordAnswers(p, [{ wordId: 'a', correct: true }], '2026-11-30', 'review')
  return normalizeProgress(p)
}

describe('makeBackup / backupFileName', () => {
  it('bentuk objek dan nama file', () => {
    const b = makeBackup(emptyProgress(), settings, now)
    expect(b).toMatchObject({ app: 'xue-mandarin', kind: 'backup', version: 2, exportedAt: now.toISOString() })
    expect(backupFileName(new Date(2026, 10, 3, 12))).toBe('xue-mandarin-cadangan-2026-11-03.json')
  })
})

describe('parseBackup', () => {
  it('bolak-balik make -> stringify -> parse sama persis', () => {
    const p = sample()
    const r = parseBackup(JSON.stringify(makeBackup(p, settings, now)))
    expect(r.ok).toBe(true)
    if (!r.ok) return
    expect(r.progress).toEqual(p)
    expect(r.settings).toEqual(settings)
    expect(r.summary).toEqual({ unitsDone: 1, wordsTracked: 2, wordsMastered: 1, bestStreak: 2, lessonsDone: 0, unitsGold: 0, levelsPassed: 0, exportedAt: now.toISOString() })
  })

  it('terlalu besar', () => {
    expect(parseBackup(' '.repeat(BACKUP_MAX_BYTES + 1))).toEqual({ ok: false, error: 'too-big' })
  })
  it('bukan JSON', () => {
    expect(parseBackup('{rusak')).toEqual({ ok: false, error: 'not-json' })
    expect(parseBackup('')).toEqual({ ok: false, error: 'not-json' })
  })
  it('bukan cadangan', () => {
    const bad = [
      'null',
      '[]',
      '42',
      '{}',
      JSON.stringify({ app: 'lain', kind: 'backup', version: 1, progress: {} }),
      JSON.stringify({ app: 'xue-mandarin', kind: 'settings', version: 1, progress: {} }),
      JSON.stringify({ app: 'xue-mandarin', kind: 'backup', progress: {} }),
      JSON.stringify({ app: 'xue-mandarin', kind: 'backup', version: 'satu', progress: {} }),
      JSON.stringify({ app: 'xue-mandarin', kind: 'backup', version: 1 }),
      JSON.stringify({ version: 1, units: {} }),
    ]
    for (const t of bad) expect(parseBackup(t), t).toEqual({ ok: false, error: 'not-backup' })
  })
  it('versi lebih baru', () => {
    const t = JSON.stringify({ ...makeBackup(emptyProgress(), settings, now), version: 3 })
    expect(parseBackup(t)).toEqual({ ok: false, error: 'newer-version' })
  })
  it('file sebagian rusak tetap dipulihkan per kolom', () => {
    const t = JSON.stringify({
      app: 'xue-mandarin',
      kind: 'backup',
      version: 1,
      exportedAt: 'kemarin',
      progress: {
        units: { u01: { bestScore: 0.8 }, u02: 'x' },
        words: { a: { box: 9.4, due: '2026-12-01', seen: -3, wrong: 'x' }, 'bad id!': { box: 1, due: '2026-12-01' }, c: { box: 2 } },
        streak: 'rusak',
      },
      settings: { lang: 'en', dailyGoal: 15, theme: 'neon' },
    })
    const r = parseBackup(t)
    expect(r.ok).toBe(true)
    if (!r.ok) return
    expect(r.progress.units).toEqual({ u01: { bestScore: 0.8, stars: 2 } })
    expect(r.progress.exams?.u01).toMatchObject({ bestScore: 0.8, migrated: true })
    expect(r.progress.words).toEqual({ a: { box: 5, due: '2026-12-01', seen: 0, wrong: 0 } })
    expect(r.progress.streak).toBeUndefined()
    expect(r.settings).toEqual({ ...DEFAULT_SETTINGS, lang: 'en' })
    expect(r.summary.exportedAt).toBeNull()
  })
  it('hanya settings yang berisi tetap diterima; kolom tak dikenal diabaikan', () => {
    const t = JSON.stringify({ app: 'xue-mandarin', kind: 'backup', version: 1, settings: { lang: 'en' }, extra: { x: 1 }, progress: { hack: true } })
    const r = parseBackup(t)
    expect(r.ok && r.progress).toEqual(emptyProgress())
    expect(r.ok && r.settings.lang).toBe('en')
    expect(r.ok && 'extra' in r.progress).toBe(false)
  })
})

describe('cadangan memuat progres Tahap 0', () => {
  it('basics ikut dicadangkan dan dipulihkan', () => {
    const p = recordBasicsResult(recordUnitResult(emptyProgress(), 'u01', 1, new Date('2026-11-22T00:00:00Z')), 'radikal', 0.9, new Date('2026-11-22T01:00:00Z'))
    const text = JSON.stringify(makeBackup(p, DEFAULT_SETTINGS, new Date('2026-11-22T02:00:00Z')))
    const parsed = parseBackup(text)
    expect(parsed.ok).toBe(true)
    if (parsed.ok) {
      expect(parsed.progress.basics).toEqual({ radikal: { bestScore: 0.9, stars: 3, completedAt: '2026-11-22T01:00:00.000Z' } })
      expect(parsed.progress).toEqual(p)
    }
  })
})

describe('cadangan membawa skor game (task 7)', () => {
  it('bolak-balik; entri game rusak dibuang', () => {
    const p = recordGameResult(recordGameResult(sample(), 'u01', 'jodohkan', 3), 'u02', 'susun', 1)
    const back = parseBackup(JSON.stringify(makeBackup(p, settings, now)))
    expect(back.ok && back.progress.games).toEqual({ u01: { jodohkan: { best: 3, plays: 1 } }, u02: { susun: { best: 1, plays: 1 } } })
    const raw = JSON.parse(JSON.stringify(makeBackup(p, settings, now)))
    raw.progress.games.u01.jodohkan.best = 'x'
    const broken = parseBackup(JSON.stringify(raw))
    expect(broken.ok && broken.progress.games).toEqual({ u02: { susun: { best: 1, plays: 1 } } })
    expect(broken.ok && broken.progress.units).toEqual(p.units)
  })
})
