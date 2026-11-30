// Bahan ujian & tes loncat: bank soal HSK 1 (file terpisah, dimuat saat ujian dibuka) + semua kata & tokoh unit.
import bankUrl from '../../../../data/hsk1/question-bank.json?url'
import { loadIndex, loadUnit, type LessonIndex, type LessonWord, type Speaker } from '../../../lib/lessons'
import type { BankQuestion, QuestionBankFile } from '../../../lib/question-bank'

export interface ExamData {
  index: LessonIndex
  bank: BankQuestion[]
  words: Map<string, LessonWord>
  /** Tokoh kalimat/dialog kata + dialog unit, semua unit (id tokoh sama di semua unit). */
  speakers: Record<string, Speaker>
}

let bankPromise: Promise<BankQuestion[]> | null = null

export function loadQuestionBank(): Promise<BankQuestion[]> {
  bankPromise ??= fetch(bankUrl)
    .then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`)
      return r.json() as Promise<QuestionBankFile>
    })
    .then((f) => f.questions)
  // Gagal -> boleh dicoba lagi.
  bankPromise.catch(() => (bankPromise = null))
  return bankPromise
}

export async function loadExamData(): Promise<ExamData> {
  const [bank, index] = await Promise.all([loadQuestionBank(), loadIndex()])
  const units = await Promise.all(index.units.map((u) => loadUnit(u.id)))
  const words = new Map(units.flatMap((u) => u.words.map((w) => [w.id, w] as const)))
  const speakers: Record<string, Speaker> = {}
  for (const u of units) {
    Object.assign(speakers, u.speakers)
    for (const [id, s] of Object.entries(u.dialog?.speakers ?? {})) speakers[id] ??= s
  }
  return { index, bank, words, speakers }
}
