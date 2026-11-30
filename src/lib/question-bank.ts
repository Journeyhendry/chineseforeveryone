// Bank soal HSK 1 (task 11 stage C): soal tetap per unit, dibuat deterministik dari file pelajaran
// (public/data/hsk1/units/*.json) + daftar suara + daftar adegan. Fungsi murni; dipakai
// scripts/build-question-bank.ts, scripts/check-data.ts dan tes. Ujian mengambil soal acak dari sini (lib/exam.ts).
//
// Id soal stabil: dibentuk dari jenis + id kata (atau id dialog + baris), tidak dari urutan larik, jadi tidak berubah
// saat skrip dijalankan ulang. Pengecoh juga deterministik: acak dengan benih dari id soal.
import { isConfusable } from './confusables.ts'
import { dialogFor, wordText } from './dialog-reply.ts'
import type { LessonDialog, LessonWord } from './lesson-types.ts'
import { syllableTone } from './pinyin.ts'
import { meaningShort, mulberry32, shuffle, toneSyllables } from './quiz.ts'
import { buildLexicon, stripEnd, tokenize, type Lexicon } from '../games/sentence.ts'

export const QUESTION_BANK_GENERATED_BY = 'scripts/build-question-bank.ts'
export const MIN_QUESTIONS_PER_UNIT = 40

export const BANK_KINDS = ['hanzi-meaning', 'meaning-hanzi', 'audio-hanzi', 'tone', 'picture', 'fill', 'dialog'] as const
export type BankKind = (typeof BANK_KINDS)[number]
/** Awalan id per jenis (id pendek supaya muat di progres: maks 64 huruf). */
export const KIND_PREFIX: Record<BankKind, string> = {
  'hanzi-meaning': 'hm',
  'meaning-hanzi': 'mh',
  'audio-hanzi': 'au',
  tone: 'tn',
  picture: 'pic',
  fill: 'fill',
  dialog: 'dlg',
}
/** Jenis yang butuh suara (hanya untuk kata yang punya file suara). */
export const AUDIO_KINDS: readonly BankKind[] = ['audio-hanzi', 'tone']
/** Tanda kosong di soal isian. */
export const BLANK = '＿＿'

export interface BankReply {
  /** Kunci unik: `<wordId>:<baris>` (dialog kata) atau `<dialogId>:<baris>` (dialog unit). */
  key: string
  who: string
  hanzi: string
  pinyin: string
  id: string
  en: string
}

export interface BankQuestion {
  id: string
  unit: string
  kind: BankKind
  /** Kata yang diuji (soal dialog: kata unit di balasan/baris pemicu), untuk "Belajar lagi" & ulangan harian. */
  wordId: string
  /** Soal nada: indeks suku kata. */
  syllable?: number
  /** Pilihan: id kata, "1".."4" (nada, selalu urut), atau kunci balasan (dialog). */
  choices: string[]
  answer: number
  /** Soal isian: kalimat dengan BLANK menggantikan kata + pinyin (juga dikosongkan) + terjemahan. */
  fill?: { hanzi: string; pinyin: string; id: string; en: string }
  /** Soal dialog: baris pemicu + balasan (urut sama dengan `choices`). */
  dialog?: { prompt: BankReply; replies: BankReply[] }
}

export interface QuestionBankFile {
  version: 1
  generatedBy: string
  questions: BankQuestion[]
}

export interface BankUnit {
  id: string
  order: number
  words: LessonWord[]
  dialog: LessonDialog | null
}

export interface BankInput {
  units: BankUnit[]
  /** Ada file suara (P3) untuk teks ini? */
  hasAudio: (hanzi: string) => boolean
  /** Kata ini punya gambar adegan? */
  hasScene: (wordId: string) => boolean
}

// ---------- bantu ----------

/** Benih dari teks (FNV-1a 32 bit): pengecoh tiap soal tidak bergantung pada urutan soal lain. */
export function seedOf(text: string): number {
  let h = 0x811c9dc5
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i)
    h = Math.imul(h, 0x01000193)
  }
  return h >>> 0
}

const chars = (s: string) => [...s].length
const soundKey = (w: Pick<LessonWord, 'pinyin'>) => w.pinyin.trim().toLowerCase().replace(/[\s'-]/g, '')
const tonePattern = (w: Pick<LessonWord, 'syllables'>) => w.syllables.map(syllableTone).join('')
const textKey = (s: string) => stripEnd(s).replace(/\s/g, '')

interface Ctx {
  all: LessonWord[]
  unitOf: Map<string, BankUnit>
  lex: Lexicon
}

/**
 * Tiga pengecoh kata yang masuk akal dan tidak membuat soal bermakna ganda:
 * bukan jawaban, tidak mudah tertukar (confusables) dengan jawaban maupun sesama pengecoh, tidak muncul di `banned`
 * (teks yang terlihat/terdengar di soal), dan untuk soal dengar tidak sebunyi. Urutan suka: unit sama / dekat,
 * jenis kata sama, panjang huruf sama, (soal dengar) pola nada sama; sedikit acak dari benih soal.
 */
export function pickWordDistractors(kind: BankKind, answer: LessonWord, banned: string, ctx: Ctx, rng: () => number): LessonWord[] | null {
  const home = ctx.unitOf.get(answer.id)!
  const pos = new Set(answer.pos)
  const listen = kind === 'audio-hanzi'
  const score = (w: LessonWord) => {
    const u = ctx.unitOf.get(w.id)!
    const unit = u.id === home.id ? 0 : 1.5 + Math.min(1, Math.abs(u.order - home.order) / 10)
    const samePos = w.pos.some((p) => pos.has(p)) ? 0 : 1.2
    const len = Math.abs(chars(w.hanzi) - chars(answer.hanzi))
    const tones = listen && tonePattern(w) !== tonePattern(answer) ? 0.5 : 0
    return unit + samePos + len + tones + rng() * 0.9
  }
  const clash = (a: LessonWord, b: LessonWord) => isConfusable(a, b) || (listen && soundKey(a) === soundKey(b))
  const ranked = ctx.all
    .filter((w) => w.id !== answer.id && !banned.includes(w.hanzi) && !clash(w, answer))
    .map((w) => ({ w, s: score(w) }))
    .sort((a, b) => a.s - b.s || (a.w.id < b.w.id ? -1 : 1))
  const picked: LessonWord[] = []
  for (const { w } of ranked) {
    if (picked.length === 3) break
    if (picked.some((p) => clash(p, w))) continue
    picked.push(w)
  }
  return picked.length === 3 ? picked : null
}

function wordChoice(id: string, unit: string, kind: BankKind, answer: LessonWord, banned: string, ctx: Ctx, extra: Partial<BankQuestion> = {}): BankQuestion | null {
  const rng = mulberry32(seedOf(id))
  const wrong = pickWordDistractors(kind, answer, banned, ctx, rng)
  if (!wrong) return null
  const choices = shuffle([answer, ...wrong], rng)
  return { id, unit, kind, wordId: answer.id, ...extra, choices: choices.map((w) => w.id), answer: choices.indexOf(answer) }
}

/**
 * Kalimat isian dari kalimat utama kata: dipotong dengan kamus HSK 1 (semua potongan harus dikenal), tepat satu
 * potongan sama dengan kata itu, dan huruf kata tidak muncul lagi di sisa kalimat. null bila tidak memenuhi.
 */
export function fillFor(word: LessonWord, lex: Lexicon): BankQuestion['fill'] | null {
  const s = word.sentence
  if (!s) return null
  const { pieces, unknown } = tokenize(s.hanzi, lex)
  if (unknown > 0 || pieces.length < 3) return null
  const bare = (t: string) => stripEnd(t)
  const at = pieces.map((p, i) => (bare(p.text) === word.hanzi ? i : -1)).filter((i) => i >= 0)
  if (at.length !== 1) return null
  const i = at[0]
  const tail = (t: string) => t.slice(bare(t).length)
  const end = s.hanzi.trim().slice(stripEnd(s.hanzi).length)
  const hanzi = pieces.map((p, j) => (j === i ? BLANK + tail(p.text) : p.text)).join('') + end
  const pinyin = pieces.map((p, j) => (j === i ? BLANK : p.pinyin)).join(' ')
  if (hanzi.replace(BLANK, '').includes(word.hanzi)) return null
  return { hanzi, pinyin, id: s.id, en: s.en }
}

const replyOfLine = (d: LessonDialog, i: number): BankReply => {
  const l = d.lines[i]
  return { key: `${d.id}:${i}`, who: l.speaker, hanzi: l.cmn, pinyin: l.tokens.filter((t) => t.pinyin).map((t) => t.pinyin).join(' '), id: l.id, en: l.en }
}

/**
 * Soal dialog unit: baris i -> pilih balasan baris i+1. Pengecoh = baris dialog unit lain (acak; unit dekat sering
 * setema sehingga balasannya bisa ikut cocok, jadi sengaja tidak didahulukan) yang
 * cukup panjang (>= 4 huruf, supaya bukan jawaban serba-cocok seperti "好！"), tidak bertumpang teks dengan dialog ini,
 * tanpa teks kembar. Kata yang diuji = kata unit pertama di balasan (atau di baris pemicu); tanpa kata unit -> null.
 */
function unitDialogQuestion(u: BankUnit, i: number, units: BankUnit[]): BankQuestion | null {
  const d = u.dialog!
  const id = `${KIND_PREFIX.dialog}.${d.id}.${i}`
  const rng = mulberry32(seedOf(id))
  const prompt = replyOfLine(d, i)
  const right = replyOfLine(d, i + 1)
  // Balasan yang mengulang baris pemicu (拜拜！ setelah 不客气。拜拜！) membocorkan jawaban: dilewati.
  if (textKey(prompt.hanzi).includes(textKey(right.hanzi))) return null
  const unitHanzi = new Map(u.words.map((w) => [w.hanzi, w.id]))
  const wordIn = (line: number) => d.lines[line].tokens.map((t) => unitHanzi.get(t.text)).find((x) => x !== undefined)
  const wordId = wordIn(i + 1) ?? wordIn(i)
  if (!wordId) return null
  const own = d.lines.map((l) => textKey(l.cmn))
  const overlaps = (t: string) => own.some((o) => o.includes(t) || t.includes(o))
  const others = units
    .filter((x) => x.id !== u.id && x.dialog)
    .flatMap((x) => x.dialog!.lines.map((_, j) => ({ x, j })))
    .filter(({ j }) => j > 0)
    .map(({ x, j }) => ({ r: replyOfLine(x.dialog!, j), s: rng() }))
    .sort((a, b) => a.s - b.s || (a.r.key < b.r.key ? -1 : 1))
  const used = new Set([textKey(prompt.hanzi), textKey(right.hanzi)])
  const wrong: BankReply[] = []
  for (const { r } of others) {
    if (wrong.length === 3) break
    const t = textKey(r.hanzi)
    if (chars(t.replace(/[\p{P}\p{S}]/gu, '')) < 4 || used.has(t) || overlaps(t)) continue
    used.add(t)
    wrong.push(r)
  }
  if (wrong.length < 3) return null
  const replies = shuffle([right, ...wrong], rng)
  return { id, unit: u.id, kind: 'dialog', wordId, choices: replies.map((r) => r.key), answer: replies.indexOf(right), dialog: { prompt, replies } }
}

// ---------- pembuat ----------

/** Semua soal satu unit, urut kata unit lalu jenis; dialog unit di akhir. */
export function buildUnitBank(u: BankUnit, input: BankInput, ctx: Ctx): BankQuestion[] {
  const out: BankQuestion[] = []
  const push = (q: BankQuestion | null) => q && out.push(q)
  for (const w of u.words) {
    const p = (k: BankKind) => `${KIND_PREFIX[k]}.${w.id}`
    push(wordChoice(p('hanzi-meaning'), u.id, 'hanzi-meaning', w, '', ctx))
    push(wordChoice(p('meaning-hanzi'), u.id, 'meaning-hanzi', w, '', ctx))
    const audio = input.hasAudio(w.hanzi)
    if (audio) push(wordChoice(p('audio-hanzi'), u.id, 'audio-hanzi', w, '', ctx))
    if (audio) {
      for (const s of toneSyllables(w)) {
        const answer = (syllableTone(w.syllables[s]) as number) - 1
        out.push({ id: `${p('tone')}.${s}`, unit: u.id, kind: 'tone', wordId: w.id, syllable: s, choices: ['1', '2', '3', '4'], answer })
      }
    }
    if (input.hasScene(w.id) && w.sentence) push(wordChoice(p('picture'), u.id, 'picture', w, wordText(w), ctx))
    const fill = fillFor(w, ctx.lex)
    if (fill) push(wordChoice(p('fill'), u.id, 'fill', w, w.sentence!.hanzi, ctx, { fill }))
    const d = dialogFor(w, u.words, ctx.all, mulberry32(seedOf(p('dialog'))))
    if (d && d.choices.length === 4) {
      const reply = (r: (typeof d.choices)[number]): BankReply => ({ key: r.key, who: r.who, hanzi: r.hanzi, pinyin: r.pinyin, id: r.id, en: r.en })
      const replies = d.choices.map(reply)
      out.push({ id: p('dialog'), unit: u.id, kind: 'dialog', wordId: w.id, choices: replies.map((r) => r.key), answer: d.answer, dialog: { prompt: reply(d.prompt), replies } })
    }
  }
  if (u.dialog) for (let i = 0; i + 1 < u.dialog.lines.length; i++) push(unitDialogQuestion(u, i, ctxUnits(ctx)))
  return out
}

const ctxUnits = (ctx: Ctx) => [...new Set(ctx.unitOf.values())].sort((a, b) => a.order - b.order)

export function makeCtx(units: BankUnit[]): Ctx {
  const all = units.flatMap((u) => u.words)
  const unitOf = new Map<string, BankUnit>()
  for (const u of units) for (const w of u.words) unitOf.set(w.id, u)
  return { all, unitOf, lex: buildLexicon(all) }
}

export function buildQuestionBank(input: BankInput): QuestionBankFile {
  const units = [...input.units].sort((a, b) => a.order - b.order)
  const ctx = makeCtx(units)
  return { version: 1, generatedBy: QUESTION_BANK_GENERATED_BY, questions: units.flatMap((u) => buildUnitBank(u, input, ctx)) }
}

/** JSON satu soal per baris (mudah dibaca & dibandingkan di git). */
export function formatQuestionBank(file: { version: number; generatedBy: string; questions: readonly object[] }): string {
  return ['{', `  "version": ${file.version},`, `  "generatedBy": ${JSON.stringify(file.generatedBy)},`, `  "questions": [\n${file.questions.map((q) => `    ${JSON.stringify(q)}`).join(',\n')}\n  ]`, '}', ''].join('\n')
}

// ---------- cek ----------

export const QUESTION_ID_PATTERN = /^[A-Za-z0-9._:-]{1,64}$/

/**
 * Cek bank: id unik & aman, >= MIN_QUESTIONS_PER_UNIT per unit, jawaban di dalam pilihan, 4 pilihan tanpa kembar,
 * tepat satu jawaban benar (pilihan kata tidak saling tertukar/sebunyi), soal suara hanya untuk teks bersuara, dan
 * tidak ada kebocoran jawaban (huruf jawaban/pengecoh di kalimat isian, balasan di baris pemicu).
 */
export function checkQuestionBank(file: QuestionBankFile, input: BankInput): string[] {
  const errors: string[] = []
  const words = new Map(input.units.flatMap((u) => u.words).map((w) => [w.id, w]))
  const seen = new Set<string>()
  const per = new Map<string, number>()
  for (const q of file.questions) {
    const where = `question ${q.id}`
    if (!QUESTION_ID_PATTERN.test(q.id)) errors.push(`${where}: unsafe id`)
    if (seen.has(q.id)) errors.push(`${where}: duplicate id`)
    seen.add(q.id)
    per.set(q.unit, (per.get(q.unit) ?? 0) + 1)
    if (!(BANK_KINDS as readonly string[]).includes(q.kind)) errors.push(`${where}: unknown kind ${q.kind}`)
    if (q.choices.length !== 4) errors.push(`${where}: ${q.choices.length} choices`)
    if (new Set(q.choices).size !== q.choices.length) errors.push(`${where}: duplicate choices`)
    if (!Number.isInteger(q.answer) || q.answer < 0 || q.answer >= q.choices.length) errors.push(`${where}: answer out of range`)
    const word = words.get(q.wordId)
    if (!word) {
      errors.push(`${where}: unknown word ${q.wordId}`)
      continue
    }
    if (AUDIO_KINDS.includes(q.kind) && !input.hasAudio(word.hanzi)) errors.push(`${where}: needs audio but ${word.hanzi} has no audio file`)
    if (q.kind === 'tone') {
      const s = q.syllable ?? -1
      if (q.choices.join() !== '1,2,3,4') errors.push(`${where}: tone choices must be 1-4`)
      if (String(syllableTone(word.syllables[s] ?? '')) !== q.choices[q.answer]) errors.push(`${where}: wrong tone answer`)
      continue
    }
    if (q.kind === 'dialog') {
      const d = q.dialog
      if (!d || d.replies.map((r) => r.key).join() !== q.choices.join()) {
        errors.push(`${where}: dialog replies do not match choices`)
        continue
      }
      const texts = d.replies.map((r) => textKey(r.hanzi))
      if (new Set(texts).size !== texts.length) errors.push(`${where}: duplicate reply text`)
      if (texts.some((t) => textKey(d.prompt.hanzi).includes(t))) errors.push(`${where}: a reply is part of the prompt`)
      continue
    }
    const ws = q.choices.map((id) => words.get(id))
    if (ws.some((w) => !w)) {
      errors.push(`${where}: unknown choice word`)
      continue
    }
    const list = ws as LessonWord[]
    if (q.choices[q.answer] !== q.wordId) errors.push(`${where}: answer is not the word`)
    for (let a = 0; a < list.length; a++) {
      for (let b = a + 1; b < list.length; b++) {
        if (isConfusable(list[a], list[b])) errors.push(`${where}: ${list[a].hanzi} / ${list[b].hanzi} can both be right`)
        if (q.kind === 'audio-hanzi' && soundKey(list[a]) === soundKey(list[b])) errors.push(`${where}: ${list[a].hanzi} / ${list[b].hanzi} sound the same`)
      }
    }
    if (q.kind === 'hanzi-meaning') {
      for (const lang of ['id', 'en'] as const) {
        const m = list.map((w) => meaningShort(w, lang).trim().toLowerCase())
        if (new Set(m).size !== m.length) errors.push(`${where}: duplicate ${lang} meaning`)
      }
    }
    if (q.kind === 'fill') {
      const f = q.fill
      if (!f || f.hanzi.split(BLANK).length !== 2 || f.pinyin.split(BLANK).length !== 2) errors.push(`${where}: fill needs exactly one blank`)
      else {
        const rest = f.hanzi.replace(BLANK, '')
        for (const w of list) if (rest.includes(w.hanzi)) errors.push(`${where}: ${w.hanzi} is visible in the sentence`)
        if (f.pinyin.toLowerCase().includes(word.pinyin.toLowerCase()) && chars(word.hanzi) > 1) errors.push(`${where}: answer pinyin visible in the sentence`)
      }
    }
    if (q.kind === 'picture') {
      const shown = wordText(word)
      for (const w of list) if (w.id !== word.id && shown.includes(w.hanzi)) errors.push(`${where}: distractor ${w.hanzi} is in the scene text`)
    }
  }
  for (const u of input.units) {
    const n = per.get(u.id) ?? 0
    if (n < MIN_QUESTIONS_PER_UNIT) errors.push(`unit ${u.id}: ${n} questions, need >= ${MIN_QUESTIONS_PER_UNIT}`)
  }
  return errors
}

/** Ringkasan per unit & per jenis (untuk log skrip & laporan). */
export function bankStats(file: QuestionBankFile): { perUnit: Record<string, number>; perKind: Record<string, number> } {
  const perUnit: Record<string, number> = {}
  const perKind: Record<string, number> = {}
  for (const q of file.questions) {
    perUnit[q.unit] = (perUnit[q.unit] ?? 0) + 1
    perKind[q.kind] = (perKind[q.kind] ?? 0) + 1
  }
  return { perUnit, perKind }
}
