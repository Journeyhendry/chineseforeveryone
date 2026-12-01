// Bank soal Tahap 0 (task 11 stage C): semua soal tetap per bagian, dibuat deterministik dari data/basics/basics.json
// dengan pembuat pilihan yang sama seperti latihan Tahap 0 (basics-quiz.ts). Dipakai ujian level Tahap 0 (stage E).
// Id stabil dari isi (audioId / id coretan / kode huruf), pengecoh diacak dengan benih dari id soal.
import type { AudioItem, BasicsData, BasicsPart } from './basics.ts'
import { FIRST_POOL, meaningChoice, pinyinChoice, radicalChoice, sandhiChoices, strokeChoice, toneChoices, withAnswer, type BQuestion } from './basics-quiz.ts'
import { stripTones, syllableTone } from './pinyin.ts'
import { QUESTION_BANK_GENERATED_BY, QUESTION_ID_PATTERN, seedOf } from './question-bank.ts'
import { mulberry32, shuffle } from './quiz.ts'

export const MIN_BASICS_PER_PART = 15

export type BasicsBankQuestion = BQuestion & { id: string; part: BasicsPart }

export interface BasicsBankFile {
  version: 1
  generatedBy: string
  questions: BasicsBankQuestion[]
}

/** Kata isi sebuah arti (ID + EN), untuk mengecek arti yang bertumpang ("hello" / "hello (polite)", "speech" / "speech, words"). */
const STOP = new Set(['the', 'and', 'for', 'with', 'yang', 'dan', 'untuk', 'dengan'])
export function meaningWords(m: { id: string; en: string }): Set<string> {
  const out = new Set<string>()
  for (const t of `${m.id} ${m.en}`.toLowerCase().split(/[^\p{L}]+/u)) if (t.length >= 3 && !STOP.has(t)) out.add(t)
  return out
}
export const meaningsOverlap = (a: { id: string; en: string }, b: { id: string; en: string }) => {
  const wa = meaningWords(a)
  return [...meaningWords(b)].some((t) => wa.has(t))
}

/** Dari `pool` (urutan dipertahankan), ambil yang artinya tidak bertumpang dengan `answer` maupun yang sudah diambil. */
function distinct<T>(pool: readonly T[], answer: { id: string; en: string }, meaning: (x: T) => { id: string; en: string }): T[] {
  const kept: T[] = []
  for (const x of pool) if (!meaningsOverlap(meaning(x), answer) && kept.every((k) => !meaningsOverlap(meaning(k), meaning(x)))) kept.push(x)
  return kept
}

/** Kode huruf untuk id (id soal hanya boleh ASCII). */
const cp = (s: string) => [...s].map((c) => c.codePointAt(0)!.toString(16)).join('-')

/**
 * Item suara di soal tanpa tambahan task 0b (bunyi huruf `reading`, versi mengajar `teach`): soal dengar tetap
 * memutar file contoh yang sudah diuji (py-i-*, tn-*), dan bank soal tidak berubah karena field baru.
 */
function soundOnly<T extends object>(it: T): T {
  const o = { ...it } as T & { reading?: unknown; teach?: unknown }
  delete o.reading
  delete o.teach
  return o
}

/** Semua soal Tahap 0. `hasAudio`: item punya file suara yang lolos cek (soal dengar hanya untuk itu). */
export function buildBasicsBank(d: BasicsData, hasAudio: (item: AudioItem) => boolean): BasicsBankFile {
  const out: BasicsBankQuestion[] = []
  const rngFor = (id: string) => mulberry32(seedOf(id))

  for (const it of [...d.pinyin.initials, ...d.pinyin.finals]) {
    const reveal = { hanzi: it.hanzi, pinyin: it.pinyin, meaning: it.meaning }
    if (hasAudio(it)) {
      const id = `b.lp.${it.audioId}`
      const r = rngFor(id)
      out.push({ id, part: 'pinyin', kind: 'listen-pinyin', audio: soundOnly(it), prompt: {}, ...withAnswer(pinyinChoice(it.pinyin), shuffle(it.distractors, r).map(pinyinChoice), r), reveal })
    }
    const id = `b.rp.${it.audioId}`
    const r = rngFor(id)
    out.push({ id, part: 'pinyin', kind: 'read-pinyin', prompt: { hanzi: it.hanzi }, ...withAnswer(pinyinChoice(it.pinyin), shuffle(it.distractors, r).map(pinyinChoice), r), reveal })
  }

  for (const it of d.tones.sets.flatMap((s) => s.items).filter((i) => syllableTone(i.pinyin) !== 5)) {
    const base = { part: 'nada' as const, choices: toneChoices(it.pinyin), answer: syllableTone(it.pinyin) - 1, reveal: { hanzi: it.hanzi, pinyin: it.pinyin, meaning: it.meaning } }
    if (hasAudio(it)) out.push({ id: `b.lt.${it.audioId}`, kind: 'listen-tone', audio: soundOnly(it), prompt: { meaning: it.meaning }, ...base })
    out.push({ id: `b.rt.${it.audioId}`, kind: 'read-tone', prompt: { hanzi: it.hanzi, pinyin: stripTones(it.pinyin), meaning: it.meaning }, ...base })
  }

  for (const ex of d.sandhi.rules.flatMap((r) => r.examples)) {
    out.push({
      id: `b.sd.${ex.audioId}`,
      part: 'perubahan-nada',
      kind: 'sandhi',
      audio: hasAudio(ex) ? ex : undefined,
      prompt: { hanzi: ex.hanzi, base: ex.base, meaning: ex.meaning },
      ...sandhiChoices(ex),
      reveal: { hanzi: ex.hanzi, pinyin: ex.spoken.join(' '), meaning: ex.meaning },
    })
  }

  const byId = new Map(d.strokes.basic.map((s) => [s.id, s]))
  for (const s of d.strokes.basic) {
    const id = `b.sn.${s.id}`
    const r = rngFor(id)
    out.push({ id, part: 'coretan', kind: 'stroke-name', prompt: { stroke: { char: s.example.char, index: s.example.stroke } }, ...withAnswer(strokeChoice(s), shuffle(d.strokes.basic, r).map(strokeChoice), r), reveal: { hanzi: s.hanzi, pinyin: s.pinyin, meaning: s.meaning } })
  }
  for (const rule of d.strokes.rules) {
    for (const e of rule.examples) {
      const id = `b.sf.${cp(e.char)}`
      const r = rngFor(id)
      const pool = FIRST_POOL.filter((x) => x !== e.first && !(e.avoid ?? []).includes(x)).map((x) => strokeChoice(byId.get(x)!))
      out.push({ id, part: 'coretan', kind: 'stroke-first', prompt: { hanzi: e.char }, ...withAnswer(strokeChoice(byId.get(e.first)!), shuffle(pool, r), r), reveal: { hanzi: rule.hanzi, pinyin: rule.pinyin, meaning: rule.text } })
    }
  }

  for (const rad of d.radicals.items) {
    for (const e of rad.examples) {
      const id = `b.ri.${e.audioId}`
      const r = rngFor(id)
      const exclude = new Set([rad.radical, ...(e.also ?? [])])
      // Soal hanya menampilkan hurufnya (arti huruf seperti "ucapan" untuk 话 bisa membocorkan radikal 讠 "ucapan, kata").
      const pool = distinct(shuffle(d.radicals.items.filter((x) => !exclude.has(x.radical)), r), rad.meaning, (x) => x.meaning).map(radicalChoice)
      out.push({ id, part: 'radikal', kind: 'radical-in', audio: hasAudio(e) ? e : undefined, prompt: { hanzi: e.hanzi }, ...withAnswer(radicalChoice(rad), pool, r), reveal: { hanzi: e.hanzi, pinyin: e.pinyin, meaning: e.meaning } })
    }
  }
  for (const rad of d.radicals.items) {
    const id = `b.rm.${cp(rad.radical)}`
    const r = rngFor(id)
    out.push({
      id,
      part: 'radikal',
      kind: 'radical-meaning',
      prompt: { radical: rad.radical },
      ...withAnswer(meaningChoice(rad.meaning), distinct(shuffle(d.radicals.items.filter((x) => x !== rad), r), rad.meaning, (x) => x.meaning).map((x) => meaningChoice(x.meaning)), r),
      reveal: { hanzi: rad.radical, pinyin: rad.pinyin, meaning: rad.meaning },
    })
  }

  for (const group of [d.phrases.numbers, d.phrases.greetings] as const) {
    for (const it of group as readonly (AudioItem & { meaning: { id: string; en: string } })[]) {
      // Pengecoh yang artinya bertumpang (你好 "hello" / 您好 "hello (polite)" / 老师好) tidak dipakai bersama.
      const others = (group as readonly (AudioItem & { meaning: { id: string; en: string } })[]).filter((x) => x !== it)
      const reveal = { hanzi: it.hanzi, pinyin: it.pinyin, meaning: it.meaning }
      const audio = hasAudio(it) ? it : undefined
      if (audio) {
        const id = `b.lm.${it.audioId}`
        const r = rngFor(id)
        out.push({ id, part: 'ungkapan', kind: 'listen-meaning', audio, prompt: {}, ...withAnswer(meaningChoice(it.meaning), distinct(shuffle(others, r), it.meaning, (x) => x.meaning).map((x) => meaningChoice(x.meaning)), r), reveal })
      }
      const id = `b.hm.${it.audioId}`
      const r = rngFor(id)
      out.push({ id, part: 'ungkapan', kind: 'hanzi-meaning', audio, prompt: { hanzi: it.hanzi, pinyin: it.pinyin }, ...withAnswer(meaningChoice(it.meaning), distinct(shuffle(others, r), it.meaning, (x) => x.meaning).map((x) => meaningChoice(x.meaning)), r), reveal })
    }
  }
  return { version: 1, generatedBy: QUESTION_BANK_GENERATED_BY, questions: out }
}

const choiceText = (c: BQuestion['choices'][number]): string =>
  c.type === 'pinyin' || c.type === 'tone' ? c.text : c.type === 'stroke' ? c.hanzi : c.type === 'radical' ? c.radical : c.meaning.en

/**
 * Cek bank Tahap 0: id unik & aman, tiap bagian >= MIN_BASICS_PER_PART soal (kecuali data bagian itu lebih sedikit),
 * 4 pilihan berkunci unik, jawaban di dalam pilihan, soal dengar hanya dengan suara, dan teks jawaban tidak tampil di soal
 * (kecuali perubahan nada, yang memang menampilkan pinyin dasar).
 */
export function checkBasicsBank(file: BasicsBankFile, hasAudio: (item: AudioItem) => boolean, minPerPart: Partial<Record<BasicsPart, number>> = {}): string[] {
  const errors: string[] = []
  const seen = new Set<string>()
  const per = new Map<BasicsPart, number>()
  for (const q of file.questions) {
    const where = `basics question ${q.id}`
    if (!QUESTION_ID_PATTERN.test(q.id)) errors.push(`${where}: unsafe id`)
    if (seen.has(q.id)) errors.push(`${where}: duplicate id`)
    seen.add(q.id)
    per.set(q.part, (per.get(q.part) ?? 0) + 1)
    if (q.choices.length !== 4 || new Set(q.choices.map((c) => c.key)).size !== 4) errors.push(`${where}: needs 4 different choices`)
    if (new Set(q.choices.map(choiceText)).size !== q.choices.length) errors.push(`${where}: duplicate choice text`)
    if (!Number.isInteger(q.answer) || q.answer < 0 || q.answer >= q.choices.length) errors.push(`${where}: answer out of range`)
    if (q.kind.startsWith('listen-') && (!q.audio || !hasAudio(q.audio))) errors.push(`${where}: listening question without audio file`)
    const meanings = q.choices.flatMap((c) => (c.type === 'meaning' || c.type === 'radical' ? [c.meaning] : []))
    for (let a = 0; a < meanings.length; a++) for (let b = a + 1; b < meanings.length; b++) if (meaningsOverlap(meanings[a], meanings[b])) errors.push(`${where}: choices "${meanings[a].en}" / "${meanings[b].en}" overlap in meaning`)
    const ans = q.choices[q.answer]
    if (q.prompt.meaning && ans && (ans.type === 'radical' || ans.type === 'meaning') && meaningsOverlap(q.prompt.meaning, ans.meaning)) errors.push(`${where}: prompt meaning gives away the answer`)
    if (q.kind !== 'sandhi') {
      const shown = [q.prompt.hanzi, q.prompt.pinyin, q.prompt.radical].filter(Boolean).join(' ')
      const answer = choiceText(q.choices[q.answer] ?? q.choices[0])
      if (shown && shown.includes(answer)) errors.push(`${where}: answer "${answer}" is visible in the prompt`)
    }
  }
  for (const [part, min] of Object.entries({ pinyin: MIN_BASICS_PER_PART, nada: MIN_BASICS_PER_PART, 'perubahan-nada': MIN_BASICS_PER_PART, coretan: MIN_BASICS_PER_PART, radikal: MIN_BASICS_PER_PART, ungkapan: MIN_BASICS_PER_PART, ...minPerPart })) {
    const n = per.get(part as BasicsPart) ?? 0
    if (n < min) errors.push(`basics part ${part}: ${n} questions, need >= ${min}`)
  }
  return errors
}
