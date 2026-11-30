// Ujian kelulusan level (task 11 stage E): soal, kunci, hasil + lencana, cadangan, daftar unit yang perlu diulang.
import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import oldBackup from './__fixtures__/backup-v1.json'
import oldProgress from './__fixtures__/progress-v1.json'
import { BASICS_PARTS } from './basics'
import type { BasicsBankFile } from './basics-bank'
import { makeBackup, parseBackup } from './backup'
import { overlapShare } from './exam'
import {
  basicsItemKey,
  basicsRemaining,
  basicsReviewParts,
  drawBasicsLevel,
  drawHsk1Level,
  hsk1Remaining,
  hsk1ReviewUnits,
  isLevelOpen,
  LEVEL_EXAM_LENGTH,
  levelFromSegment,
  LEVEL_SEGMENT,
  levelState,
  reviewGroups,
} from './level'
import { nextStep } from './path'
import {
  emptyProgress,
  isLevelPassed,
  MINI_LESSON_INDEX,
  normalizeProgress,
  recordBasicsResult,
  recordExamOutcome,
  recordLevelResult,
  recordSkipResult,
  recordUnitResult,
  SKIP_PASS,
  type Progress,
} from './progress'
import type { QuestionBankFile } from './question-bank'
import { DEFAULT_SETTINGS } from './settings'

const now = new Date('2026-11-30T10:00:00Z')
const units = Array.from({ length: 21 }, (_, i) => ({ id: `u${String(i + 1).padStart(2, '0')}`, order: i + 1 }))
const unitIds = units.map((u) => u.id)
const hsk1Bank = (JSON.parse(readFileSync('data/hsk1/question-bank.json', 'utf8')) as QuestionBankFile).questions
const basicsBank = (JSON.parse(readFileSync('data/basics/question-bank.json', 'utf8')) as BasicsBankFile).questions

const allUnitsPassed = () => units.reduce((p, u) => recordExamOutcome(p, u.id, 0.9, [], now), emptyProgress())
const allBasicsDone = (p: Progress = emptyProgress()) => BASICS_PARTS.reduce((acc, part) => recordBasicsResult(acc, part, 0.8, now), p)

describe('soal ujian level HSK 1', () => {
  it.each([1, 2, 3, 42, 1234567])('40 soal unik, semua unit tercakup, rata per unit & jenis (benih %i)', (seed) => {
    const qs = drawHsk1Level(hsk1Bank, unitIds, [], { seed, audio: true })
    expect(qs).toHaveLength(LEVEL_EXAM_LENGTH)
    expect(new Set(qs.map((q) => q.id)).size).toBe(LEVEL_EXAM_LENGTH)
    const perUnit = new Map<string, number>()
    for (const q of qs) perUnit.set(q.unit, (perUnit.get(q.unit) ?? 0) + 1)
    expect(perUnit.size).toBe(21)
    expect(Math.max(...perUnit.values())).toBeLessThanOrEqual(2)
    const perKind = new Map<string, number>()
    for (const q of qs) perKind.set(q.kind, (perKind.get(q.kind) ?? 0) + 1)
    expect(perKind.size).toBeGreaterThanOrEqual(6)
    expect(Math.max(...perKind.values()) - Math.min(...perKind.values())).toBeLessThanOrEqual(2)
    // Satu kata sekali.
    expect(new Set(qs.map((q) => q.wordId)).size).toBe(LEVEL_EXAM_LENGTH)
    for (const q of qs) expect(q.choices[q.answer]).toBeDefined()
  })
  it('dua ujian berurutan (benih berbeda) berbagi <= 30 % soal; soal terakhir dihindari', () => {
    for (const [a, b] of [
      [11, 12],
      [100, 7],
      [5, 6],
    ]) {
      const first = drawHsk1Level(hsk1Bank, unitIds, [], { seed: a, audio: true })
      const second = drawHsk1Level(hsk1Bank, unitIds, first.map((q) => q.id), { seed: b, audio: true })
      expect(overlapShare(first, second)).toBeLessThanOrEqual(0.3)
      expect(overlapShare(first, second)).toBe(0)
      // Tanpa daftar soal terakhir pun benih berbeda jarang sama.
      expect(overlapShare(first, drawHsk1Level(hsk1Bank, unitIds, [], { seed: b, audio: true }))).toBeLessThanOrEqual(0.3)
    }
  })
  it('tanpa suara: tidak ada soal dengar; deterministik dari benih', () => {
    const qs = drawHsk1Level(hsk1Bank, unitIds, [], { seed: 9, audio: false })
    expect(qs.some((q) => q.kind === 'audio-hanzi')).toBe(false)
    expect(qs).toHaveLength(LEVEL_EXAM_LENGTH)
    expect(drawHsk1Level(hsk1Bank, unitIds, [], { seed: 9, audio: false })).toEqual(qs)
  })
})

describe('soal ujian level Tahap 0', () => {
  it.each([1, 2, 77, 99999])('40 soal unik dari 6 bagian, rata per bagian (benih %i)', (seed) => {
    const qs = drawBasicsLevel(basicsBank, [], { seed })
    expect(qs).toHaveLength(LEVEL_EXAM_LENGTH)
    expect(new Set(qs.map((q) => q.id)).size).toBe(LEVEL_EXAM_LENGTH)
    const per = new Map<string, number>()
    for (const q of qs) per.set(q.part, (per.get(q.part) ?? 0) + 1)
    expect([...per.keys()].sort()).toEqual([...BASICS_PARTS].sort())
    expect(Math.max(...per.values()) - Math.min(...per.values())).toBeLessThanOrEqual(1)
    // Butir yang sama (dengar & baca) sebisanya hanya sekali.
    expect(new Set(qs.map(basicsItemKey)).size).toBe(LEVEL_EXAM_LENGTH)
  })
  it('dua ujian berurutan berbagi <= 30 % soal', () => {
    const first = drawBasicsLevel(basicsBank, [], { seed: 3 })
    const second = drawBasicsLevel(basicsBank, first.map((q) => q.id), { seed: 4 })
    expect(overlapShare(first, second)).toBeLessThanOrEqual(0.3)
    expect(overlapShare(first, second)).toBe(0)
  })
  it('listen: false -> tanpa soal dengar', () => {
    const qs = drawBasicsLevel(basicsBank, [], { seed: 3, listen: false })
    expect(qs.some((q) => q.kind.startsWith('listen-'))).toBe(false)
    expect(qs).toHaveLength(LEVEL_EXAM_LENGTH)
  })
  it('kunci butir', () => {
    expect(basicsItemKey({ id: 'b.lp.py-i-b', part: 'pinyin' })).toBe('pinyin:py-i-b')
    expect(basicsItemKey({ id: 'b.rp.py-i-b', part: 'pinyin' })).toBe('pinyin:py-i-b')
  })
})

describe('kunci ujian level', () => {
  it('progres kosong: keduanya terkunci, sisa = semua unit / semua bagian', () => {
    const p = emptyProgress()
    expect(isLevelOpen(p, 'hsk1', units)).toBe(false)
    expect(isLevelOpen(p, 'basics', units)).toBe(false)
    expect(hsk1Remaining(p, units).map((u) => u.id)).toEqual(unitIds)
    expect(basicsRemaining(p)).toEqual([...BASICS_PARTS])
    expect(levelState(p, 'hsk1', units)).toBe('locked')
  })
  it('HSK 1 terbuka setelah semua unit tuntas; satu unit belum -> masih terkunci dan disebut', () => {
    const p = allUnitsPassed()
    expect(isLevelOpen(p, 'hsk1', units)).toBe(true)
    expect(levelState(p, 'hsk1', units)).toBe('open')
    const missing = units.slice(0, 20).reduce((acc, u) => recordExamOutcome(acc, u.id, 0.9, [], now), emptyProgress())
    expect(isLevelOpen(missing, 'hsk1', units)).toBe(false)
    expect(hsk1Remaining(missing, units).map((u) => u.id)).toEqual(['u21'])
  })
  it('unit tuntas lewat tes loncat & latihan lama juga dihitung (isUnitCleared)', () => {
    // Tes loncat ke unit 21 menuntaskan unit 1–20; unit 21 lewat latihan lama.
    let p = recordSkipResult(emptyProgress(), 21, 0.9)
    expect(hsk1Remaining(p, units).map((u) => u.id)).toEqual(['u21'])
    p = recordUnitResult(p, 'u21', 0.7, now)
    expect(isLevelOpen(p, 'hsk1', units)).toBe(true)
  })
  it('ujian unit belum lulus (< 80 %) tidak menuntaskan unit', () => {
    const p = recordExamOutcome(allUnitsPassed(), 'u05', 0.5, [], now)
    expect(isLevelOpen(p, 'hsk1', units)).toBe(true) // u05 sudah lulus sebelumnya, nilai terbaik dijaga
    const q = units.filter((u) => u.id !== 'u05').reduce((acc, u) => recordExamOutcome(acc, u.id, 0.9, [], now), emptyProgress())
    expect(hsk1Remaining(recordExamOutcome(q, 'u05', 0.6, [], now), units).map((u) => u.id)).toEqual(['u05'])
  })
  it('progres v1 lama (unit selesai) dihitung tuntas', () => {
    const p = normalizeProgress(oldProgress)
    const remaining = hsk1Remaining(p, units)
    expect(remaining.length).toBeLessThan(units.length)
  })
  it('Tahap 0 terbuka setelah semua bagian selesai', () => {
    const five = BASICS_PARTS.slice(0, 5).reduce((acc, part) => recordBasicsResult(acc, part, 0.8, now), emptyProgress())
    expect(basicsRemaining(five)).toEqual(['ungkapan'])
    expect(isLevelOpen(five, 'basics', units)).toBe(false)
    expect(isLevelOpen(allBasicsDone(), 'basics', units)).toBe(true)
    // Nilai di bawah 1 bintang belum dihitung selesai.
    expect(basicsRemaining(recordBasicsResult(five, 'ungkapan', 0.3, now))).toEqual(['ungkapan'])
  })
  it('sudah lulus -> passed; "Lanjut belajar" ke ujian level HSK 1 lalu selesai', () => {
    const p = allUnitsPassed()
    expect(nextStep(p, units, MINI_LESSON_INDEX)).toEqual({ kind: 'level', level: 'hsk1' })
    const q = recordLevelResult(p, 'hsk1', 0.9, [], now)
    expect(levelState(q, 'hsk1', units)).toBe('passed')
    expect(nextStep(q, units, MINI_LESSON_INDEX)).toEqual({ kind: 'done' })
  })
  it('segmen alamat', () => {
    expect(levelFromSegment(LEVEL_SEGMENT.hsk1)).toBe('hsk1')
    expect(levelFromSegment('tahap-0')).toBe('basics')
    expect(levelFromSegment('hsk2')).toBeNull()
  })
})

describe('hasil ujian level + lencana', () => {
  it('belum lulus: tanpa lencana; lulus: lencana + tanggal; gagal sesudahnya tidak mencabut', () => {
    let p = recordLevelResult(emptyProgress(), 'hsk1', 0.75, ['a', 'b'], now)
    expect(p.levels?.hsk1).toEqual({ bestScore: 0.75, lastScore: 0.75, lastQuestionIds: ['a', 'b'], attempts: 1 })
    expect(isLevelPassed(p, 'hsk1')).toBe(false)
    p = recordLevelResult(p, 'hsk1', SKIP_PASS, ['c'], now)
    expect(isLevelPassed(p, 'hsk1')).toBe(true)
    expect(p.levels?.hsk1?.passedAt).toBe(now.toISOString())
    const later = new Date('2026-12-05T10:00:00Z')
    p = recordLevelResult(p, 'hsk1', 0.4, ['d'], later)
    expect(p.levels?.hsk1).toEqual({ bestScore: 0.8, lastScore: 0.4, lastQuestionIds: ['d'], attempts: 3, passedAt: now.toISOString() })
    expect(isLevelPassed(p, 'basics')).toBe(false)
  })
  it('tersimpan setelah normalize (bolak-balik JSON), tanpa data pribadi', () => {
    const p = recordLevelResult(recordLevelResult(emptyProgress(), 'basics', 0.9, ['b.rp.x'], now), 'hsk1', 1, ['hm.L1-1'], now)
    const back = normalizeProgress(JSON.parse(JSON.stringify(p)))
    expect(back.levels).toEqual(p.levels)
    expect(Object.keys(back.levels!.hsk1!).sort()).toEqual(['attempts', 'bestScore', 'lastQuestionIds', 'lastScore', 'passedAt'])
  })
  it('normalize: progres lama tanpa levels tetap valid; levels rusak dibuang per kolom', () => {
    expect(normalizeProgress({ version: 2, units: {} }).levels).toBeUndefined()
    expect(normalizeProgress(oldProgress).levels).toBeUndefined()
    const bad = normalizeProgress({
      version: 2,
      units: {},
      levels: {
        hsk1: { bestScore: 5, lastScore: 'x', lastQuestionIds: ['ok', 'bad id!', 3], attempts: -2, passedAt: 'kemarin' },
        basics: { bestScore: 0.5, passedAt: '2026-11-30T10:00:00.000Z' },
        hsk2: { bestScore: 1 },
        name: 'Budi',
      },
    })
    expect(bad.levels).toEqual({
      hsk1: { bestScore: 1, lastScore: 0, lastQuestionIds: ['ok'], attempts: 0, passedAt: 'kemarin' },
      // Nilai di bawah SKIP_PASS tidak boleh membawa lencana.
      basics: { bestScore: 0.5, lastScore: 0, lastQuestionIds: [], attempts: 0 },
    })
    expect(normalizeProgress({ version: 2, units: {}, levels: [1, 2] }).levels).toBeUndefined()
  })
  it('cadangan: ekspor/impor membawa levels; cadangan lama (tanpa levels) tetap terbaca', () => {
    const p = normalizeProgress(recordLevelResult(allBasicsDone(allUnitsPassed()), 'hsk1', 0.9, ['x'], now))
    const r = parseBackup(JSON.stringify(makeBackup(p, DEFAULT_SETTINGS, now)))
    expect(r.ok).toBe(true)
    if (!r.ok) return
    expect(r.progress).toEqual(p)
    expect(r.progress.levels?.hsk1?.passedAt).toBe(now.toISOString())
    expect(r.summary.levelsPassed).toBe(1)
    const old = parseBackup(JSON.stringify(oldBackup))
    expect(old.ok).toBe(true)
    if (!old.ok) return
    expect(old.progress.levels).toBeUndefined()
    expect(old.summary.levelsPassed).toBe(0)
  })
})

describe('belum lulus: unit / bagian yang perlu diulang', () => {
  it('reviewGroups: urut belajar + jumlah salah', () => {
    expect(reviewGroups(['c', 'a', 'c', 'c'], ['a', 'b', 'c'])).toEqual([
      { id: 'a', wrong: 1 },
      { id: 'c', wrong: 3 },
    ])
    expect(reviewGroups([], ['a'])).toEqual([])
  })
  it('HSK 1: soal salah -> unitnya, urut unit', () => {
    const qs = drawHsk1Level(hsk1Bank, unitIds, [], { seed: 21, audio: true })
    const missed = qs.filter((q) => ['u07', 'u02', 'u15'].includes(q.unit))
    const groups = hsk1ReviewUnits(missed, units)
    expect(groups.map((g) => g.id)).toEqual(['u02', 'u07', 'u15'])
    expect(groups.reduce((n, g) => n + g.wrong, 0)).toBe(missed.length)
  })
  it('Tahap 0: soal salah -> bagiannya, urut bagian', () => {
    const qs = drawBasicsLevel(basicsBank, [], { seed: 8 })
    const missed = qs.filter((q) => q.part === 'radikal' || q.part === 'pinyin')
    expect(basicsReviewParts(missed).map((g) => g.id)).toEqual(['pinyin', 'radikal'])
  })
})
