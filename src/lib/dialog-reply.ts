// Bahan soal kata yang dipakai pelajaran kecil (lesson-flow.ts) dan bank soal (question-bank.ts): teks kalimat/dialog
// kata dan mini dialog. Fungsi murni tanpa ketergantungan pada progres/layar (aman dipakai skrip).
import { stripEnd } from '../games/sentence.ts'
import type { LessonWord } from './lesson-types.ts'
import { shuffle } from './quiz.ts'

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

const replyOf = (w: FlowWord, i: number): DialogReply | null => {
  const l = w.dialog?.lines[i]
  return l ? { key: `${w.id}:${i}`, who: l.who, hanzi: l.hanzi, pinyin: l.pinyin, id: l.id, en: l.en } : null
}
const textKey = (s: string) => stripEnd(s).replace(/\s/g, '')

/** Teks Mandarin yang tampil/diputar untuk kata ini (kalimat + semua baris dialog). */
export const wordText = (w: FlowWord): string => [w.sentence?.hanzi ?? '', ...(w.dialog?.lines.map((l) => l.hanzi) ?? [])].join('\n')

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

