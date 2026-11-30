// Kata yang mudah tertukar (task 11 stage B): tidak boleh muncul bersama sebagai pilihan satu soal.
// Otomatis: arti singkat sama, atau ada arti (ID/EN, setelah dirapikan) yang sama persis.
// Manual: pasangan yang artinya beda di kamus tapi bisa sama-sama benar di soal (sopan/biasa, varian).
import { cleanEn, meaningShort, type QuizWord } from './quiz.ts'

/** Pasangan hanzi yang dianggap sama (urutan bebas). Tambah di sini bila ada soal ganda baru. */
export const CONFUSABLE_PAIRS: readonly (readonly [string, string])[] = [
  ['你', '您'],
  ['二', '两'],
  ['哪儿', '哪里'],
  ['这儿', '这里'],
  ['那儿', '那里'],
  ['星期天', '星期日'],
  ['爸爸', '父亲'],
  ['妈妈', '母亲'],
  // Task 11 stage C (pemeriksa bank soal): arti dekat yang sama-sama cocok dengan gambar/kalimat yang sama.
  ['到', '来'],
  ['到', '回'],
  ['看病', '医院'],
  ['哪', '怎么'],
  ['手机', '电话'],
  ['上学', '学校'],
  ['看病', '医生'],
  ['上班', '工作'],
  ['中国', '中文'],
]

const PAIRS = new Set(CONFUSABLE_PAIRS.flatMap(([a, b]) => [`${a}|${b}`, `${b}|${a}`]))

/** Arti dirapikan: tanpa keterangan dalam kurung, huruf kecil, tanpa "to " di depan. */
export function glosses(w: Pick<QuizWord, 'en' | 'ind'>): Set<string> {
  const items = [...w.ind, ...w.en.map(cleanEn)].flatMap((s) => s.split(/[;,]/))
  const out = new Set<string>()
  for (const raw of items) {
    const g = raw
      .replace(/\([^)]*\)/g, '')
      .replace(/^\s*to\s+/i, '')
      .replace(/\s+/g, ' ')
      .trim()
      .toLowerCase()
    if (g) out.add(g)
  }
  return out
}

const norm = (s: string) => s.trim().toLowerCase()

export function isConfusable(a: QuizWord, b: QuizWord): boolean {
  if (a.id === b.id) return false
  if (a.hanzi === b.hanzi || PAIRS.has(`${a.hanzi}|${b.hanzi}`)) return true
  if (norm(meaningShort(a, 'id')) === norm(meaningShort(b, 'id')) || norm(meaningShort(a, 'en')) === norm(meaningShort(b, 'en'))) return true
  const ga = glosses(a)
  for (const g of glosses(b)) if (ga.has(g)) return true
  return false
}
