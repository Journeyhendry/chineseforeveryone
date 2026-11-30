// Alur satu pelajaran kecil (task 11 stage B): perencana langkah latihan + antrean ulang + nilai.
// Fungsi murni, deterministik dari seed; layar ada di src/pages/learn/lesson/.
import { buildMatchRound, type MatchRound } from '../games/match.ts'
import { scramble, stripEnd, tokenize, usablePieces, type GameSentence, type Lexicon, type SentenceQuestion } from '../games/sentence.ts'
import type { Answer } from './leitner.ts'
import type { LessonWord } from './lesson-types.ts'
import { isConfusable } from './confusables.ts'
import { mulberry32, shuffle, type Question, type QuestionKind } from './quiz.ts'

/** Jenis langkah latihan. `meaning` = huruf -> arti (pengganti `listen` bila tidak ada suara). */
export const PRACTICE_KINDS = ['picture', 'listen', 'meaning', 'match', 'write', 'sentence', 'dialog'] as const
export type PracticeKind = (typeof PRACTICE_KINDS)[number]

export const PRACTICE_MIN = 8
export const PRACTICE_MAX = 10

export type FlowWord = Pick<LessonWord, 'id' | 'hanzi' | 'pinyin' | 'syllables' | 'en' | 'ind' | 'sentence' | 'dialog'>

export interface DialogReply {
  /** Kunci unik: `<wordId>:<baris>`. */
  key: string
  who: string
  hanzi: string
  pinyin: string
  id: string
  en: string
}

interface StepBase {
  /** Id stabil dalam satu pelajaran (`<jenis>:<wordId>`, `match`); langkah ulang berakhiran `:r`. */
  id: string
  retry: boolean
}

export type PracticeStep =
  | (StepBase & { kind: 'picture' | 'listen' | 'meaning'; wordId: string; question: Question })
  | (StepBase & { kind: 'match'; wordIds: string[]; round: MatchRound })
  | (StepBase & { kind: 'write'; wordId: string; char: string })
  | (StepBase & { kind: 'sentence'; wordId: string; question: SentenceQuestion })
  | (StepBase & { kind: 'dialog'; wordId: string; prompt: DialogReply; choices: DialogReply[]; answer: number })

export interface PlanInput {
  /** Kata pelajaran ini (3-4), urut. */
  words: FlowWord[]
  /** Kata unit ini (pengecoh pilihan huruf). */
  unitWords: FlowWord[]
  /** Semua kata HSK 1 (pengecoh mini dialog di luar unit). */
  allWords: FlowWord[]
  /** Kamus HSK 1 untuk memotong kalimat (susun kalimat). */
  lexicon: Lexicon
  seed: number
  /** Ada suara (file atau perangkat)? Tidak -> `listen` diganti `meaning`. */
  audio: boolean
  hasScene: (wordId: string) => boolean
  hasStrokes: (char: string) => boolean
}

// ---------- bahan per jenis ----------

/** Kalimat kata untuk susun kalimat, atau null bila tidak terpotong habis jadi 3-7 kata HSK 1. */
export function sentenceFor(word: FlowWord, lex: Lexicon): GameSentence | null {
  const s = word.sentence
  if (!s || s.outsideWords.length > 0) return null
  const { pieces, unknown } = tokenize(s.hanzi, lex)
  if (unknown > 0 || !usablePieces(pieces)) return null
  const tatoeba =
    s.source === 'tatoeba' && typeof s.sourceId === 'number' && s.author && s.license
      ? { tatoebaId: s.sourceId, author: s.author, license: s.license, trId: null, trEn: null }
      : null
  return { key: `w:${word.id}`, text: stripEnd(s.hanzi), cmn: s.hanzi, pieces, tr: { id: s.id || null, en: s.en || null }, machine: false, tatoeba }
}

const replyOf = (w: FlowWord, i: number): DialogReply | null => {
  const l = w.dialog?.lines[i]
  return l ? { key: `${w.id}:${i}`, who: l.who, hanzi: l.hanzi, pinyin: l.pinyin, id: l.id, en: l.en } : null
}
const textKey = (s: string) => stripEnd(s).replace(/\s/g, '')

/** Teks Mandarin yang tampil/diputar untuk kata ini (kalimat + semua baris dialog). */
export const wordText = (w: FlowWord): string => [w.sentence?.hanzi ?? '', ...(w.dialog?.lines.map((l) => l.hanzi) ?? [])].join('\n')
const soundKey = (w: FlowWord) => w.pinyin.trim().toLowerCase().replace(/[\s'-]/g, '')

/**
 * Soal pilihan kata (tebak gambar / dengar / huruf -> arti) dengan tepat satu jawaban benar:
 * pengecoh tidak muncul di kalimat/dialog kata itu, tidak mudah tertukar (confusables) dengan
 * jawaban maupun sesama pengecoh, dan (soal dengar) tidak sebunyi. Unit dulu, lalu HSK 1.
 */
export function choiceQuestion(kind: QuestionKind, word: FlowWord, unitWords: readonly FlowWord[], allWords: readonly FlowWord[], rng: () => number): Question | null {
  const text = wordText(word)
  const ok = (w: FlowWord) => w.id !== word.id && !text.includes(w.hanzi) && !isConfusable(w, word) && (kind !== 'audio-hanzi' || soundKey(w) !== soundKey(word))
  const len = [...word.hanzi].length
  const near = (ws: FlowWord[]) => shuffle(ws, rng).sort((a, b) => Math.abs([...a.hanzi].length - len) - Math.abs([...b.hanzi].length - len))
  const inUnit = new Set(unitWords.map((w) => w.id))
  const picked: FlowWord[] = []
  for (const tier of [near(unitWords.filter(ok)), near(allWords.filter((w) => !inUnit.has(w.id) && ok(w)))]) {
    for (const w of tier) {
      if (picked.length === 3) break
      if (picked.some((p) => isConfusable(p, w) || text.includes(p.hanzi) || (kind === 'audio-hanzi' && soundKey(p) === soundKey(w)))) continue
      picked.push(w)
    }
  }
  if (picked.length < 3) return null
  const choices = shuffle([word, ...picked], rng)
  return { kind, wordId: word.id, choices: choices.map((w) => ({ type: 'word', wordId: w.id })), answer: choices.indexOf(word) }
}

/**
 * Mini dialog: baris 1 dialog kata + pilihan balasan (benar = baris 2; pengecoh = baris 2 dialog lain,
 * unit dulu lalu HSK 1, tanpa teks kembar). null bila kata tanpa dialog atau pengecoh < 2.
 */
export function dialogFor(word: FlowWord, unitWords: readonly FlowWord[], allWords: readonly FlowWord[], rng: () => number): { prompt: DialogReply; choices: DialogReply[]; answer: number } | null {
  const prompt = replyOf(word, 0)
  const right = replyOf(word, 1)
  if (!prompt || !right) return null
  const used = new Set([textKey(prompt.hanzi), textKey(right.hanzi)])
  // Balasan yang sebagian dari dialog ini (atau sebaliknya) bisa sama-sama pas: tidak dipakai.
  const own = (word.dialog?.lines ?? []).map((l) => textKey(l.hanzi))
  const overlaps = (t: string) => own.some((o) => o.includes(t) || t.includes(o))
  const inUnit = new Set(unitWords.map((w) => w.id))
  const others = (ws: readonly FlowWord[]) => shuffle(ws.filter((w) => w.id !== word.id), rng)
  const pool = [...others(unitWords), ...others(allWords.filter((w) => !inUnit.has(w.id)))]
  const wrong: DialogReply[] = []
  for (const w of pool) {
    if (wrong.length === 3) break
    const r = replyOf(w, 1)
    if (!r || used.has(textKey(r.hanzi)) || overlaps(textKey(r.hanzi))) continue
    used.add(textKey(r.hanzi))
    wrong.push(r)
  }
  if (wrong.length < 2) return null
  const choices = shuffle([right, ...wrong], rng)
  return { prompt, choices, answer: choices.indexOf(right) }
}

/** Jenis yang bisa dipakai untuk satu kata (tanpa `match`, yang mencakup semua kata sekaligus). */
export function kindsFor(word: FlowWord, input: Pick<PlanInput, 'audio' | 'hasScene' | 'hasStrokes' | 'lexicon' | 'unitWords' | 'allWords'>): PracticeKind[] {
  const out: PracticeKind[] = []
  if (input.hasScene(word.id)) out.push('picture')
  if (input.audio) out.push('listen')
  out.push('meaning')
  const chars = [...word.hanzi]
  if (chars.length === 1 && input.hasStrokes(chars[0])) out.push('write')
  if (sentenceFor(word, input.lexicon)) out.push('sentence')
  if (dialogFor(word, input.unitWords, input.allWords, mulberry32(1))) out.push('dialog')
  return out
}

// Jenis "isian" (soal pilihan biasa) sedikit dihindari supaya jenis yang lebih kaya kebagian dulu.
const FILLER: Partial<Record<PracticeKind, number>> = { meaning: 2, listen: 1 }

function makeStep(kind: PracticeKind, word: FlowWord, input: PlanInput, rng: () => number): PracticeStep | null {
  const base = { id: `${kind}:${word.id}`, retry: false, wordId: word.id }
  switch (kind) {
    case 'picture': {
      const question = choiceQuestion('meaning-hanzi', word, input.unitWords, input.allWords, rng)
      return question ? { ...base, kind, question } : null
    }
    case 'listen': {
      const question = choiceQuestion('audio-hanzi', word, input.unitWords, input.allWords, rng)
      return question ? { ...base, kind, question } : null
    }
    case 'meaning': {
      const question = choiceQuestion('hanzi-meaning', word, input.unitWords, input.allWords, rng)
      return question ? { ...base, kind, question } : null
    }
    case 'write':
      return { ...base, kind, char: word.hanzi }
    case 'sentence': {
      const s = sentenceFor(word, input.lexicon)
      return s ? { ...base, kind, question: { sentence: s, bank: scramble(s.pieces, rng) } } : null
    }
    case 'dialog': {
      const d = dialogFor(word, input.unitWords, input.allWords, rng)
      return d ? { ...base, kind, ...d } : null
    }
    case 'match':
      return null
  }
}

/** Kata yang dilatih langkah ini. */
export const stepWords = (s: PracticeStep): string[] => (s.kind === 'match' ? s.wordIds : [s.wordId])

/**
 * Urutan selang-seling: langkah berurutan tidak berjenis sama (dan sebisanya tidak berkata sama).
 * Serakah: dari yang boleh, ambil jenis dengan sisa terbanyak (supaya tidak buntu), seri diacak.
 */
export function interleave(steps: readonly PracticeStep[], rng: () => number, prevKind: PracticeKind | null = null): PracticeStep[] {
  const rest = shuffle(steps, rng)
  const out: PracticeStep[] = []
  let prev: PracticeStep | null = null
  while (rest.length) {
    const left = new Map<PracticeKind, number>()
    for (const s of rest) left.set(s.kind, (left.get(s.kind) ?? 0) + 1)
    const lastKind = prev?.kind ?? prevKind
    const lastWords = prev ? stepWords(prev) : []
    const score = (s: PracticeStep) =>
      (s.kind === lastKind ? 1000 : 0) + (stepWords(s).some((w) => lastWords.includes(w)) ? 100 : 0) - (left.get(s.kind) ?? 0)
    let best = 0
    for (let i = 1; i < rest.length; i++) if (score(rest[i]) < score(rest[best])) best = i
    prev = rest.splice(best, 1)[0]
    out.push(prev)
  }
  return out
}

/** Target langkah latihan: 2 per kata + pasang pasangan, dijepit 8-10. */
export const practiceTarget = (wordCount: number) => Math.min(PRACTICE_MAX, Math.max(PRACTICE_MIN, 2 * wordCount + 1))

/**
 * Rencana latihan satu pelajaran: tiap kata dilatih (putaran demi putaran, jenis berbeda per kata,
 * jenis yang paling jarang dipakai didahulukan), satu pasang pasangan untuk semua kata, total 8-10
 * bila data cukup, lalu diselang-seling. Jenis tanpa data (adegan, suara, coretan, kalimat, dialog)
 * dilewati diam-diam.
 */
export function planLesson(input: PlanInput): PracticeStep[] {
  const rng = mulberry32(input.seed)
  const words = input.words
  if (words.length === 0) return []
  const steps: PracticeStep[] = []
  const used = new Map<PracticeKind, number>()
  const bump = (k: PracticeKind) => used.set(k, (used.get(k) ?? 0) + 1)

  const round = buildMatchRound(words, { mode: 'hanzi-meaning', seed: Math.floor(rng() * 0x7fffffff), size: words.length })
  if (round.ids.length >= 2) {
    steps.push({ id: 'match', retry: false, kind: 'match', wordIds: round.ids, round })
    bump('match')
  }

  const target = practiceTarget(words.length)
  const avail = new Map(words.map((w) => [w.id, kindsFor(w, input)]))
  const done = new Map(words.map((w) => [w.id, new Set<PracticeKind>()]))
  for (let progress = true; steps.length < target && progress; ) {
    progress = false
    for (const w of shuffle(words, rng)) {
      if (steps.length >= target) break
      const free = avail.get(w.id)!.filter((k) => !done.get(w.id)!.has(k))
      if (free.length === 0) continue
      const ranked = shuffle(free, rng).sort((a, b) => (used.get(a) ?? 0) + (FILLER[a] ?? 0) - ((used.get(b) ?? 0) + (FILLER[b] ?? 0)))
      for (const k of ranked) {
        const step = makeStep(k, w, input, rng)
        done.get(w.id)!.add(k)
        if (!step) continue
        steps.push(step)
        bump(k)
        progress = true
        break
      }
    }
  }
  return interleave(steps, rng)
}

// ---------- ulang yang salah ----------

/** Acak ulang pilihan/potongan supaya soal ulang tidak dihafal posisinya. */
export function freshCopy(step: PracticeStep, rng: () => number): PracticeStep {
  const id = step.retry ? step.id : `${step.id}:r`
  switch (step.kind) {
    case 'picture':
    case 'listen':
    case 'meaning': {
      const q = step.question
      const order = shuffle(q.choices.map((_, i) => i), rng)
      return { ...step, id, retry: true, question: { ...q, choices: order.map((i) => q.choices[i]), answer: order.indexOf(q.answer) } }
    }
    case 'dialog': {
      const order = shuffle(step.choices.map((_, i) => i), rng)
      return { ...step, id, retry: true, choices: order.map((i) => step.choices[i]), answer: order.indexOf(step.answer) }
    }
    case 'match':
      return { ...step, id, retry: true, round: { ...step.round, left: shuffle(step.round.ids, rng), right: shuffle(step.round.ids, rng) } }
    case 'sentence':
      return { ...step, id, retry: true, question: { ...step.question, bank: scramble(step.question.sentence.pieces, rng) } }
    case 'write':
      return { ...step, id, retry: true }
  }
}

/** Hasil langkah: benar / salah, atau dilewati (mis. tulis huruf tanpa data / dilewati) = tidak dinilai. */
export type StepOutcome = 'right' | 'wrong' | 'skipped'

export interface FlowState {
  steps: PracticeStep[]
  /** Indeks langkah sekarang (== steps.length: selesai). */
  pos: number
  /** Hasil percobaan pertama per id langkah utama. */
  first: Record<string, StepOutcome>
  /** Antrean ulang sudah ditambahkan? */
  retryAdded: boolean
  seed: number
}

export const startFlow = (steps: PracticeStep[], seed: number): FlowState => ({ steps, pos: 0, first: {}, retryAdded: false, seed })

export const flowDone = (s: FlowState) => s.pos >= s.steps.length

/**
 * Catat hasil langkah sekarang lalu maju. Di akhir langkah utama, tiap langkah yang salah di percobaan
 * pertama ditanyakan sekali lagi (urutan baru, pilihan diacak ulang). Hasil soal ulang tidak mengubah nilai.
 */
export function advance(s: FlowState, outcome: StepOutcome): FlowState {
  const step = s.steps[s.pos]
  if (!step) return s
  const first = step.retry || step.id in s.first ? s.first : { ...s.first, [step.id]: outcome }
  let next: FlowState = { ...s, first, pos: s.pos + 1 }
  if (flowDone(next) && !next.retryAdded) {
    const missed = next.steps.filter((x) => !x.retry && first[x.id] === 'wrong')
    const rng = mulberry32(s.seed ^ 0x5bd1e995)
    const again = interleave(
      missed.map((x) => freshCopy(x, rng)),
      rng,
      step.kind,
    )
    next = { ...next, steps: [...next.steps, ...again], retryAdded: true }
  }
  return next
}

/** Jumlah langkah utama (tanpa ulang). */
export const mainCount = (s: FlowState) => s.steps.filter((x) => !x.retry).length

/** Nilai = benar di percobaan pertama / langkah latihan yang dinilai (yang dilewati tidak dihitung). */
export function flowScore(s: FlowState): { correct: number; total: number; score: number } {
  const res = Object.values(s.first).filter((o) => o !== 'skipped')
  const correct = res.filter((o) => o === 'right').length
  const total = res.length
  return { correct, total, score: total ? correct / total : 1 }
}

/** Jawaban untuk jadwal ulang (Leitner): percobaan pertama, tanpa pasang pasangan (mencakup semua kata). */
export function flowAnswers(s: FlowState): Answer[] {
  const out: Answer[] = []
  for (const step of s.steps) {
    if (step.retry || step.kind === 'match') continue
    const o = s.first[step.id]
    if (o === 'right' || o === 'wrong') out.push({ wordId: step.wordId, correct: o === 'right' })
  }
  return out
}

/** Kata yang salah di percobaan pertama (unik, urut langkah; pasang pasangan tidak menunjuk satu kata). */
export function flowWrongWords(s: FlowState): string[] {
  const out: string[] = []
  for (const step of s.steps) {
    if (step.retry || step.kind === 'match' || s.first[step.id] !== 'wrong') continue
    if (!out.includes(step.wordId)) out.push(step.wordId)
  }
  return out
}
