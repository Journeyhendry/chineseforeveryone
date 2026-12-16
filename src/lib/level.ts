// Ujian kelulusan level (task 11 stage E): Tahap 0 dan HSK 1. Fungsi murni, dites di level.test.ts.
//
// - Terbuka: HSK 1 setelah SEMUA unit HSK 1 tuntas (isUnitCleared: ujian lulus, latihan lama, atau tes loncat);
//   Tahap 0 setelah semua bagian Tahap 0 selesai (isBasicsDone). Tidak ada pintu "loncat ke level" terpisah:
//   tes loncat yang sudah ada menuntaskan unit, jadi jalannya sama.
// - Soal: LEVEL_EXAM_LENGTH soal acak dari bank seluruh level, rata per unit/bagian dan per jenis (pickBalanced);
//   soal ujian level terakhir dihindari selama bank masih cukup; benih dari waktu (layar).
// - Lulus >= SKIP_PASS. Belum lulus: unit/bagian yang perlu diulang = asal soal yang salah.
import { BASICS_PARTS, type BasicsPart } from './basics.ts'
import type { BasicsBankQuestion } from './basics-bank.ts'
import { order, pickBalanced, shuffleChoices } from './exam.ts'
import { isUnitCleared } from './path.ts'
import { allBasicsMissionsDone, isBasicsDone, isLevelPassed, type LevelId, type Progress, type UnitRef } from './progress.ts'
import type { BankQuestion } from './question-bank.ts'
import { mulberry32 } from './quiz.ts'

export { LEVELS, isLevelId, isLevelPassed, recordLevelResult, type LevelId, type LevelResult } from './progress.ts'

export const LEVEL_EXAM_LENGTH = 40

/** Segmen alamat: #/belajar/ujian-level/<segmen>. */
export const LEVEL_SEGMENT: Record<LevelId, string> = { basics: 'tahap-0', hsk1: 'hsk1' }
export function levelFromSegment(s: string): LevelId | null {
  for (const [level, seg] of Object.entries(LEVEL_SEGMENT)) if (seg === s) return level as LevelId
  return null
}

// ---------- kunci ----------

/** Unit HSK 1 yang belum tuntas (urut). Kosong = ujian level HSK 1 terbuka. */
export function hsk1Remaining<T extends UnitRef>(p: Progress, units: readonly T[]): T[] {
  return [...units].sort((a, b) => a.order - b.order).filter((u) => !isUnitCleared(p, u))
}

/** Bagian Tahap 0 yang belum selesai (urut). Kosong = ujian level Tahap 0 terbuka (juga terbuka bila semua 8 misi selesai). */
export const basicsRemaining = (p: Progress): BasicsPart[] =>
  allBasicsMissionsDone(p) ? [] : BASICS_PARTS.filter((part) => !isBasicsDone(p, part))

export function isLevelOpen(p: Progress, level: LevelId, units: readonly UnitRef[]): boolean {
  return level === 'basics' ? basicsRemaining(p).length === 0 : units.length > 0 && hsk1Remaining(p, units).length === 0
}

export type LevelState = 'locked' | 'open' | 'passed'
export function levelState(p: Progress, level: LevelId, units: readonly UnitRef[]): LevelState {
  if (isLevelPassed(p, level)) return 'passed'
  return isLevelOpen(p, level, units) ? 'open' : 'locked'
}

// ---------- soal ----------

export interface LevelDrawOptions {
  seed: number
  /** Ada suara perangkat? (HSK 1: tidak -> soal dengar dilewati, sama dengan ujian unit). */
  audio: boolean
  count?: number
}

/** Ujian level HSK 1: soal dari semua unit, rata per unit & jenis, satu kata sebisanya sekali, soal terakhir dihindari. */
export function drawHsk1Level(bank: readonly BankQuestion[], unitIds: readonly string[], lastIds: readonly string[], opts: LevelDrawOptions): BankQuestion[] {
  const rng = mulberry32(opts.seed)
  const ids = new Set(unitIds)
  const pool = bank.filter((q) => ids.has(q.unit) && (opts.audio || q.kind !== 'audio-hanzi'))
  return order(pickBalanced(pool, opts.count ?? LEVEL_EXAM_LENGTH, rng, new Set(lastIds)), rng).map((q) => shuffleChoices(q, rng))
}

/** Butir isi soal Tahap 0 (soal dengar & baca dari butir yang sama berbagi kunci ini): `b.lp.py-i-b` -> `pinyin:py-i-b`. */
export const basicsItemKey = (q: Pick<BasicsBankQuestion, 'id' | 'part'>) => `${q.part}:${q.id.split('.').slice(2).join('.')}`

/**
 * Ujian level Tahap 0: soal dari semua bagian, rata per bagian & jenis, satu butir sebisanya sekali, soal terakhir
 * dihindari. Urutan pilihan tetap seperti di bank (sudah diacak saat bank dibuat; soal nada selalu 1-4).
 */
export function drawBasicsLevel(bank: readonly BasicsBankQuestion[], lastIds: readonly string[], opts: Omit<LevelDrawOptions, 'audio'> & { listen?: boolean }): BasicsBankQuestion[] {
  const rng = mulberry32(opts.seed)
  const listen = opts.listen ?? true
  const wrapped = bank.filter((q) => listen || !q.kind.startsWith('listen-')).map((q) => ({ id: q.id, unit: q.part, kind: q.kind as string, wordId: basicsItemKey(q), q }))
  return order(pickBalanced(wrapped, opts.count ?? LEVEL_EXAM_LENGTH, rng, new Set(lastIds)), rng).map((w) => w.q)
}

// ---------- belum lulus: yang perlu diulang ----------

export interface ReviewGroup<G extends string = string> {
  id: G
  /** Jumlah soal salah dari unit/bagian ini. */
  wrong: number
}

/** Unit/bagian asal soal yang salah, urut seperti `orderIds` (urutan belajar), dengan jumlah salahnya. */
export function reviewGroups<G extends string>(missedGroups: readonly G[], orderIds: readonly G[]): ReviewGroup<G>[] {
  const count = new Map<G, number>()
  for (const g of missedGroups) count.set(g, (count.get(g) ?? 0) + 1)
  return orderIds.filter((id) => count.has(id)).map((id) => ({ id, wrong: count.get(id)! }))
}

/** Unit HSK 1 yang perlu diulang dari soal yang salah. */
export const hsk1ReviewUnits = (missed: readonly Pick<BankQuestion, 'unit'>[], units: readonly UnitRef[]) =>
  reviewGroups(
    missed.map((q) => q.unit),
    [...units].sort((a, b) => a.order - b.order).map((u) => u.id),
  )

/** Bagian Tahap 0 yang perlu diulang dari soal yang salah. */
export const basicsReviewParts = (missed: readonly Pick<BasicsBankQuestion, 'part'>[]) =>
  reviewGroups(
    missed.map((q) => q.part),
    BASICS_PARTS,
  )
