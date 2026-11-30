// Ujian unit & tes loncat dari bank soal (task 11 stage C). Fungsi murni, deterministik dari benih
// (layar memakai benih dari waktu, jadi tiap ujian berbeda).
//
// Ujian unit: EXAM_LENGTH soal; <= 20 % dari unit sebelumnya (pengulangan), sisanya dari unit itu. Soal yang muncul
// di ujian terakhir dihindari selama bank masih cukup; satu kata sebisanya hanya sekali; jenis soal diratakan.
// Tanpa suara: soal dengar (audio-hanzi) tidak dipakai.
import { mulberry32, shuffle } from './quiz.ts'
import type { BankQuestion } from './question-bank.ts'

export const EXAM_LENGTH = 15
/** Bagian maksimum soal pengulangan dari unit sebelumnya. */
export const EXAM_REVIEW_SHARE = 0.2

export interface DrawOptions {
  seed: number
  /** Ada suara? Tidak -> soal dengar dilewati. */
  audio: boolean
  count?: number
}

const usable = (q: BankQuestion, audio: boolean) => audio || q.kind !== 'audio-hanzi'

/**
 * Pilih `n` soal dari `pool` dengan aturan (urut kepentingan): bukan soal terakhir (`avoid`), kata belum dipakai,
 * unit sumber yang paling jarang (tes loncat / pengulangan), jenis yang paling jarang; seri diacak.
 */
/** Yang dibutuhkan pickBalanced dari sebuah soal (soal HSK 1, atau soal Tahap 0 yang dibungkus: unit = bagian). */
export interface Pickable {
  id: string
  unit: string
  kind: string
  wordId: string
}

export function pickBalanced<Q extends Pickable>(pool: readonly Q[], n: number, rng: () => number, avoid: ReadonlySet<string> = new Set(), usedWords: Set<string> = new Set()): Q[] {
  const rest = shuffle(pool, rng)
  const kinds = new Map<string, number>()
  const units = new Map<string, number>()
  const out: Q[] = []
  while (out.length < n && rest.length > 0) {
    const score = (q: Q) => (avoid.has(q.id) ? 10_000 : 0) + (usedWords.has(q.wordId) ? 1_000 : 0) + (units.get(q.unit) ?? 0) * 10 + (kinds.get(q.kind) ?? 0)
    let best = 0
    for (let i = 1; i < rest.length; i++) if (score(rest[i]) < score(rest[best])) best = i
    const q = rest.splice(best, 1)[0]
    out.push(q)
    usedWords.add(q.wordId)
    kinds.set(q.kind, (kinds.get(q.kind) ?? 0) + 1)
    units.set(q.unit, (units.get(q.unit) ?? 0) + 1)
  }
  return out
}

/** Acak urutan pilihan (kecuali nada, yang selalu 1-4 supaya tombol 1-4 = nada 1-4). */
export function shuffleChoices(q: BankQuestion, rng: () => number): BankQuestion {
  if (q.kind === 'tone') return q
  const order = shuffle(
    q.choices.map((_, i) => i),
    rng,
  )
  const out: BankQuestion = { ...q, choices: order.map((i) => q.choices[i]), answer: order.indexOf(q.answer) }
  if (q.dialog) out.dialog = { prompt: q.dialog.prompt, replies: order.map((i) => q.dialog!.replies[i]) }
  return out
}

/** Urutan akhir: diacak, lalu sebisanya tidak ada dua soal berjenis sama berurutan. */
export function order<Q extends { kind: string }>(qs: Q[], rng: () => number): Q[] {
  const rest = shuffle(qs, rng)
  const out: Q[] = []
  while (rest.length) {
    const prev = out[out.length - 1]
    const i = rest.findIndex((q) => q.kind !== prev?.kind)
    out.push(rest.splice(Math.max(0, i), 1)[0])
  }
  return out
}

export interface ExamInput {
  unitId: string
  /** Id unit sebelum unit ini (sumber soal pengulangan). */
  earlierUnitIds: readonly string[]
  bank: readonly BankQuestion[]
  /** Id soal ujian terakhir unit ini (progress.exams[unitId].lastQuestionIds). */
  lastIds: readonly string[]
}

/** Jumlah soal pengulangan untuk ujian sepanjang `count` (0 bila tidak ada unit sebelumnya). */
export const reviewCount = (count: number, hasEarlier: boolean) => (hasEarlier ? Math.floor(count * EXAM_REVIEW_SHARE) : 0)

export function drawExam(input: ExamInput, opts: DrawOptions): BankQuestion[] {
  const rng = mulberry32(opts.seed)
  const count = opts.count ?? EXAM_LENGTH
  const earlier = new Set(input.earlierUnitIds)
  const own = input.bank.filter((q) => q.unit === input.unitId && usable(q, opts.audio))
  const review = input.bank.filter((q) => earlier.has(q.unit) && usable(q, opts.audio))
  const avoid = new Set(input.lastIds)
  const used = new Set<string>()
  const nReview = Math.min(reviewCount(count, review.length > 0), review.length)
  const mine = pickBalanced(own, count - nReview, rng, avoid, used)
  const back = pickBalanced(review, nReview, rng, avoid, used)
  return order([...mine, ...back], rng).map((q) => shuffleChoices(q, rng))
}

/** Tes loncat: `count` soal dari unit-unit sebelum unit tujuan, rata per unit dan per jenis. */
export function drawSkip(bank: readonly BankQuestion[], unitIds: readonly string[], opts: DrawOptions): BankQuestion[] {
  const rng = mulberry32(opts.seed)
  const ids = new Set(unitIds)
  const pool = bank.filter((q) => ids.has(q.unit) && usable(q, opts.audio))
  return order(pickBalanced(pool, opts.count ?? EXAM_LENGTH, rng), rng).map((q) => shuffleChoices(q, rng))
}

/** Bagian soal yang sama di dua ujian (0..1, terhadap ujian yang lebih pendek). */
export function overlapShare(a: readonly { id: string }[], b: readonly { id: string }[]): number {
  const ids = new Set(a.map((q) => q.id))
  const n = Math.min(a.length, b.length)
  return n ? b.filter((q) => ids.has(q.id)).length / n : 0
}
