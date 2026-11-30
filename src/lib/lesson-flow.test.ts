import { existsSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import lessons from '../../data/hsk1/mini-lessons.json'
import scenes from '../../public/art/scenes/index.json'
import { buildLexicon, isSentenceCorrect } from '../games/sentence'
import { ALL_WORDS, UNITS } from '../games/testdata'
import {
  advance,
  dialogFor,
  flowAnswers,
  flowDone,
  flowScore,
  flowWrongWords,
  freshCopy,
  interleave,
  kindsFor,
  mainCount,
  planLesson,
  PRACTICE_MAX,
  PRACTICE_MIN,
  sentenceFor,
  startFlow,
  stepWords,
  type PlanInput,
  type PracticeStep,
} from './lesson-flow'
import { lessonStarsFor } from './progress'
import { mulberry32 } from './quiz'

const lex = buildLexicon(ALL_WORDS)
const byId = new Map(ALL_WORDS.map((w) => [w.id, w]))
const sceneIds = new Set(Object.keys(scenes.scenes))

function inputFor(lessonId: string, over: Partial<PlanInput> = {}): PlanInput {
  const l = lessons.lessons.find((x) => x.id === lessonId)!
  const unit = UNITS.find((u) => u.unit.id === l.unitId)!
  return {
    words: l.words.map((id) => byId.get(id)!),
    unitWords: unit.words,
    allWords: ALL_WORDS,
    lexicon: lex,
    seed: 42,
    audio: true,
    hasScene: (id) => sceneIds.has(id),
    hasStrokes: (c) => existsSync(new URL(`../../public/hanzi/${c}.json`, import.meta.url)),
    ...over,
  }
}

const choiceWords = (s: PracticeStep) => (s.kind === 'picture' || s.kind === 'listen' || s.kind === 'meaning' ? s.question.choices.map((c) => (c.type === 'word' ? c.wordId : '')) : [])

describe('planLesson (semua pelajaran HSK 1)', () => {
  for (const l of lessons.lessons) {
    it(`${l.id}: 8-10 langkah, selang-seling, semua kata, pilihan sah`, () => {
      const steps = planLesson(inputFor(l.id))
      expect(steps.length).toBeGreaterThanOrEqual(PRACTICE_MIN)
      expect(steps.length).toBeLessThanOrEqual(PRACTICE_MAX)
      for (let i = 1; i < steps.length; i++) expect(steps[i].kind, `${i}`).not.toBe(steps[i - 1].kind)
      const covered = new Set(steps.filter((s) => s.kind !== 'match').flatMap(stepWords))
      for (const w of l.words) expect(covered.has(w), w).toBe(true)
      expect(new Set(steps.map((s) => s.id)).size).toBe(steps.length)
      expect(steps.filter((s) => s.kind === 'match')).toHaveLength(1)
      for (const s of steps) {
        const cw = choiceWords(s)
        if (cw.length) {
          expect(new Set(cw).size).toBe(cw.length)
          expect(cw.length).toBe(4)
          expect(cw[(s as { question: { answer: number } }).question.answer]).toBe(stepWords(s)[0])
        }
        if (s.kind === 'dialog') {
          const texts = s.choices.map((c) => c.hanzi)
          expect(new Set(texts).size).toBe(texts.length)
          expect(s.choices[s.answer].key).toBe(`${s.wordId}:1`)
          expect(texts).not.toContain(s.prompt.hanzi)
        }
        if (s.kind === 'sentence') expect(isSentenceCorrect(s.question.sentence, s.question.bank)).toBe(false)
        if (s.kind === 'write') expect([...s.char]).toHaveLength(1)
      }
    })
  }

  it('deterministik per seed, berbeda antar seed', () => {
    const a = planLesson(inputFor('u01-l1'))
    expect(planLesson(inputFor('u01-l1'))).toEqual(a)
    const others = [1, 2, 3, 4, 5].map((seed) => JSON.stringify(planLesson(inputFor('u01-l1', { seed }))))
    expect(others.some((o) => o !== JSON.stringify(a))).toBe(true)
  })

  it('jumlah langkah pelajaran contoh', () => {
    expect(planLesson(inputFor('u01-l1'))).toHaveLength(9)
    expect(planLesson(inputFor('u09-l2'))).toHaveLength(8)
    expect(planLesson(inputFor('u21-l3'))).toHaveLength(8)
  })
})

describe('data hilang dilewati', () => {
  it('tanpa suara: tidak ada `listen`', () => {
    const steps = planLesson(inputFor('u01-l1', { audio: false }))
    expect(steps.some((s) => s.kind === 'listen')).toBe(false)
    expect(steps.length).toBeGreaterThanOrEqual(PRACTICE_MIN)
  })
  it('tanpa adegan / coretan: tidak ada `picture` / `write`, tetap >= 8 bila data cukup', () => {
    const steps = planLesson(inputFor('u01-l1', { hasScene: () => false, hasStrokes: () => false }))
    expect(steps.some((s) => s.kind === 'picture' || s.kind === 'write')).toBe(false)
    expect(steps.length).toBeGreaterThanOrEqual(PRACTICE_MIN)
  })
  it('data sangat sedikit: lebih pendek tapi tetap sah, tanpa langkah kembar', () => {
    const steps = planLesson(inputFor('u01-l1', { audio: false, hasScene: () => false, hasStrokes: () => false, allWords: [], unitWords: inputFor('u01-l1').words }))
    // tiap kata: meaning (+ dialog bila ada pengecoh); + pasang pasangan
    expect(steps.length).toBeGreaterThanOrEqual(5)
    expect(new Set(steps.map((s) => s.id)).size).toBe(steps.length)
  })
  it('kalimat dengan kata di luar HSK 1 / tak terpotong -> tidak ada susun kalimat', () => {
    const w = byId.get('L1-0517')! // 你好: kalimat memuat 请进 (di luar HSK 1)
    expect(sentenceFor(w, lex)).toBeNull()
    expect(sentenceFor({ ...w, sentence: { ...w.sentence!, outsideWords: [], hanzi: '你好鼹鼹鼹。' } }, lex)).toBeNull()
    expect(sentenceFor({ ...w, sentence: null }, lex)).toBeNull()
  })
  it('kata tanpa dialog -> tidak ada mini dialog; dialog: pengecoh unit dulu', () => {
    const noDialog = ALL_WORDS.find((w) => !w.dialog)!
    expect(dialogFor(noDialog, ALL_WORDS, ALL_WORDS, mulberry32(1))).toBeNull()
    const w = byId.get('L1-0517')!
    const d = dialogFor(w, [w], [w], mulberry32(1))
    expect(d).toBeNull()
    const full = dialogFor(w, ALL_WORDS, ALL_WORDS, mulberry32(1))!
    expect(full.choices).toHaveLength(4)
  })
  it('kindsFor menghormati data', () => {
    const w = byId.get('L1-0271')! // 你
    const base = inputFor('u01-l1')
    expect(kindsFor(w, base)).toContain('write')
    expect(kindsFor(w, { ...base, hasStrokes: () => false })).not.toContain('write')
    expect(kindsFor(byId.get('L1-0517')!, base)).not.toContain('write')
  })
})

describe('interleave', () => {
  it('tidak ada dua jenis sama berurutan bila mungkin', () => {
    const steps = planLesson(inputFor('u02-l1'))
    for (let seed = 0; seed < 30; seed++) {
      const out = interleave(steps, mulberry32(seed))
      expect(out).toHaveLength(steps.length)
      for (let i = 1; i < out.length; i++) expect(out[i].kind).not.toBe(out[i - 1].kind)
    }
  })
})

describe('alur: ulang yang salah + nilai', () => {
  const steps = planLesson(inputFor('u01-l1'))

  it('semua benar: tanpa ulang, nilai 100 %', () => {
    let s = startFlow(steps, 1)
    while (!flowDone(s)) s = advance(s, 'right')
    expect(s.steps).toHaveLength(steps.length)
    expect(flowScore(s)).toEqual({ correct: steps.length, total: steps.length, score: 1 })
    expect(lessonStarsFor(flowScore(s).score)).toBe(3)
  })

  it('yang salah ditanyakan sekali lagi di akhir, urutan baru, nilai dari percobaan pertama', () => {
    let s = startFlow(steps, 1)
    // salah di 3 langkah berjenis beda (supaya urutan ulang bisa selang-seling)
    const kinds = [...new Set(steps.map((x) => x.kind))].slice(0, 3)
    const wrongIdx = new Set(kinds.map((k) => steps.findIndex((x) => x.kind === k)))
    for (let i = 0; i < steps.length; i++) s = advance(s, wrongIdx.has(i) ? 'wrong' : 'right')
    expect(flowDone(s)).toBe(false)
    const again = s.steps.slice(steps.length)
    expect(again).toHaveLength(3)
    expect(again.every((x) => x.retry && x.id.endsWith(':r'))).toBe(true)
    expect(new Set(again.map((x) => x.id.replace(/:r$/, '')))).toEqual(new Set([...wrongIdx].map((i) => steps[i].id)))
    for (let i = 1; i < again.length; i++) expect(again[i].kind).not.toBe(again[i - 1].kind)
    // salah lagi di soal ulang: tidak ditanya ketiga kali, nilai tetap
    while (!flowDone(s)) s = advance(s, 'wrong')
    expect(s.steps).toHaveLength(steps.length + 3)
    expect(mainCount(s)).toBe(steps.length)
    const sc = flowScore(s)
    expect(sc).toEqual({ correct: steps.length - 3, total: steps.length, score: (steps.length - 3) / steps.length })
  })

  it('soal ulang: pilihan diacak ulang, jawaban tetap benar', () => {
    const rng = mulberry32(9)
    for (const st of steps) {
      const c = freshCopy(st, rng)
      expect(c.retry).toBe(true)
      if ((c.kind === 'picture' || c.kind === 'listen' || c.kind === 'meaning') && st.kind === c.kind) {
        expect(c.question.choices[c.question.answer]).toEqual(st.question.choices[st.question.answer])
      }
      if (c.kind === 'dialog' && st.kind === 'dialog') expect(c.choices[c.answer]).toEqual(st.choices[st.answer])
    }
  })

  it('dilewati tidak dinilai dan tidak diulang', () => {
    let s = startFlow(steps, 1)
    s = advance(s, 'skipped')
    while (!flowDone(s)) s = advance(s, 'right')
    expect(s.steps).toHaveLength(steps.length)
    expect(flowScore(s)).toEqual({ correct: steps.length - 1, total: steps.length - 1, score: 1 })
  })

  it('bintang: >= 90 % = 3, >= 70 % = 2, selesai = 1', () => {
    const run = (wrong: number) => {
      let s = startFlow(steps, 3)
      for (let i = 0; i < steps.length; i++) s = advance(s, i < wrong ? 'wrong' : 'right')
      while (!flowDone(s)) s = advance(s, 'right')
      return lessonStarsFor(flowScore(s).score)
    }
    expect(steps).toHaveLength(9)
    expect(run(0)).toBe(3) // 9/9
    expect(run(1)).toBe(2) // 8/9 = 0.89
    expect(run(2)).toBe(2) // 7/9 = 0.78
    expect(run(3)).toBe(1) // 6/9 = 0.67
    expect(run(9)).toBe(1)
  })

  it('jawaban Leitner: percobaan pertama, tanpa pasang pasangan; kata salah unik', () => {
    let s = startFlow(steps, 1)
    for (let i = 0; i < steps.length; i++) s = advance(s, 'wrong')
    while (!flowDone(s)) s = advance(s, 'right')
    const answers = flowAnswers(s)
    expect(answers).toHaveLength(steps.filter((x) => x.kind !== 'match').length)
    expect(answers.every((a) => !a.correct)).toBe(true)
    expect(new Set(flowWrongWords(s))).toEqual(new Set(inputFor('u01-l1').words.map((w) => w.id)))
  })
})
