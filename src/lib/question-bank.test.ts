// Bank soal (task 11 stage C): file di-commit = hasil build ulang, aturan soal, dan ujian acak.
import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { BASICS_BANK, bankUrl, HSK1_BANK, loadBankInput, loadBasicsBankInput } from '../../scripts/question-bank-input'
import { buildBasicsBank, checkBasicsBank, meaningsOverlap } from './basics-bank'
import { drawExam, drawSkip, EXAM_LENGTH, overlapShare, reviewCount } from './exam'
import { isConfusable } from './confusables'
import { emptyProgress, isUnitDone, isUnitUnlocked, normalizeProgress, recordExamOutcome, recordUnitResult } from './progress'
import { BLANK, buildQuestionBank, checkQuestionBank, fillFor, formatQuestionBank, glossInText, MIN_QUESTIONS_PER_UNIT, pictureable, replyFitsAnyway, sandhiSyllables, seedOf, type BankQuestion, type QuestionBankFile } from './question-bank'
import { buildLexicon } from '../games/sentence'

const input = loadBankInput()
const text = readFileSync(bankUrl(HSK1_BANK), 'utf8')
const file = JSON.parse(text) as QuestionBankFile
const bank = file.questions
const words = new Map(input.units.flatMap((u) => u.words).map((w) => [w.id, w]))
const unitIds = input.units.map((u) => u.id)

describe('bank soal HSK 1', { timeout: 60_000 }, () => { // build bank penuh; mesin CI lebih lambat dari batas 5 detik
  it('file sama dengan hasil build ulang (id & pengecoh stabil)', () => {
    expect(formatQuestionBank(buildQuestionBank(input))).toBe(text)
  })

  it('lolos semua cek: >= 40 per unit, jawaban unik, tanpa pilihan kembar, tanpa kebocoran', () => {
    expect(checkQuestionBank(file, input)).toEqual([])
    for (const u of unitIds) expect(bank.filter((q) => q.unit === u).length).toBeGreaterThanOrEqual(MIN_QUESTIONS_PER_UNIT)
  })

  it('id tidak bergantung urutan: unit dibalik -> soal & id sama', () => {
    const reversed = buildQuestionBank({ ...input, units: [...input.units].reverse() })
    expect(reversed.questions).toEqual(bank)
  })

  it('pengecoh: tidak ada pasangan mudah tertukar (你/您, 二/两) di satu soal', () => {
    for (const q of bank.filter((x) => x.kind !== 'tone' && x.kind !== 'dialog')) {
      const ws = q.choices.map((id) => words.get(id)!)
      for (let a = 0; a < ws.length; a++) for (let b = a + 1; b < ws.length; b++) expect(isConfusable(ws[a], ws[b]), q.id).toBe(false)
    }
  })

  it('cek menangkap kebocoran dan jawaban ganda', () => {
    const fill = bank.find((q) => q.kind === 'fill')!
    const w = words.get(fill.wordId)!
    const leaked: BankQuestion = { ...fill, fill: { ...fill.fill!, hanzi: fill.fill!.hanzi.replace(BLANK, BLANK + w.hanzi) } }
    expect(checkQuestionBank({ ...file, questions: [leaked] }, input).join('\n')).toContain('visible in the sentence')
    const hm = bank.find((q) => q.kind === 'hanzi-meaning')!
    const twin: BankQuestion = { ...hm, choices: [hm.choices[0], hm.choices[0], hm.choices[2], hm.choices[3]] }
    expect(checkQuestionBank({ ...file, questions: [twin] }, input).join('\n')).toContain('duplicate choices')
    const ni = [...words.values()].find((x) => x.hanzi === '你')!
    const nin = [...words.values()].find((x) => x.hanzi === '您')!
    const synonym: BankQuestion = { ...hm, wordId: ni.id, choices: [ni.id, nin.id, hm.choices[2], hm.choices[3]], answer: 0 }
    expect(checkQuestionBank({ ...file, questions: [synonym] }, input).join('\n')).toContain('can both be right')
  })

  it('soal isian: satu kotak kosong, huruf jawaban tidak terlihat', () => {
    const lex = buildLexicon(words.values())
    const fills = bank.filter((q) => q.kind === 'fill')
    expect(fills.length).toBeGreaterThan(200)
    for (const q of fills) {
      expect(q.fill!.hanzi.split(BLANK)).toHaveLength(2)
      expect(q.fill!.hanzi.replace(BLANK, '')).not.toContain(words.get(q.wordId)!.hanzi)
      expect(fillFor(words.get(q.wordId)!, lex)).toEqual(q.fill)
    }
  })

  it('seedOf stabil', () => {
    expect(seedOf('hm.L1-0001')).toBe(seedOf('hm.L1-0001'))
    expect(seedOf('hm.L1-0001')).not.toBe(seedOf('hm.L1-0002'))
  })
})

describe('aturan pemeriksa bank soal (ronde 2)', () => {
  const byHanzi = (h: string) => [...words.values()].find((w) => w.hanzi === h)!
  const has = (id: string) => bank.some((q) => q.id === id)

  it('soal nada melewati suku kata yang berubah nada (3+3, 一, 不)', () => {
    expect([...sandhiSyllables(byHanzi('你好'))]).toEqual([0])
    expect([...sandhiSyllables(byHanzi('水果'))]).toEqual([0])
    expect([...sandhiSyllables(byHanzi('不客气'))]).toEqual([0])
    expect([...sandhiSyllables(byHanzi('妈妈'))]).toEqual([])
    for (const id of ['tn.L1-0517.0', 'tn.L1-0251.0', 'tn.L1-0530.0', 'tn.L1-0346.0', 'tn.L1-0512.0']) expect(has(id), id).toBe(false)
    for (const q of bank.filter((x) => x.kind === 'tone')) expect(sandhiSyllables(words.get(q.wordId)!).has(q.syllable!), q.id).toBe(false)
  })

  it('arti pengecoh yang tertulis di terjemahan terdeteksi', () => {
    expect(glossInText(byHanzi('电话'), { id: 'Berhenti main ponsel!', en: 'Stop playing on your phone!' })).toBe(true)
    expect(glossInText(byHanzi('真'), { id: 'Aku merasa panas sekali.', en: 'I feel really hot.' })).toBe(true)
    // Sengaja ketat: satu kata arti yang sama ("laki", "brother") sudah cukup untuk menolak pengecoh.
    expect(glossInText(byHanzi('弟弟'), { id: 'Kakak laki-laki di mana?', en: "Where's big brother?" })).toBe(true)
    expect(glossInText(byHanzi('猫'), { id: 'Kakak laki-laki di mana?', en: "Where's big brother?" })).toBe(false)
  })

  it('soal gambar hanya untuk kata yang bisa digambar', () => {
    expect(pictureable(byHanzi('的'), input.visualType(byHanzi('的').id))).toBe(false)
    expect(pictureable(byHanzi('件'), input.visualType(byHanzi('件').id))).toBe(false)
    expect(pictureable(byHanzi('三'), input.visualType(byHanzi('三').id))).toBe(false)
    for (const id of ['pic.L1-0067', 'pic.L1-0510', 'pic.L1-0128', 'pic.L1-0340', 'pic.L1-0193']) expect(has(id), id).toBe(false)
    // Pasangan arti dekat tidak pernah jadi pengecoh satu sama lain (上学/学校, 到/来, 电话/手机 …).
    const choices = (id: string) => bank.find((q) => q.id === id)?.choices.map((c) => words.get(c)!.hanzi) ?? []
    expect(choices('pic.L1-0323')).not.toContain('学校')
    expect(choices('pic.L1-0064')).not.toContain('来')
    expect(choices('pic.L1-0078')).not.toContain('手机')
  })

  it('pengecoh dialog bukan balasan yang juga pas', () => {
    expect(replyFitsAnyway('给你。', '好！')).toBe(true)
    expect(replyFitsAnyway('你几点吃饭？', '六点。')).toBe(true)
    expect(replyFitsAnyway('你要哪本？', '这本！')).toBe(true)
    expect(replyFitsAnyway('对不起！', '没关系！')).toBe(true)
    expect(replyFitsAnyway('你是哪国人？', '我在书店。')).toBe(false)
    for (const id of ['dlg.n-u01.1', 'dlg.n-u10.4', 'dlg.n-u03.1', 'dlg.n-u07.4', 'dlg.n-u17.3']) expect(has(id), id).toBe(false)
  })

  it('Tahap 0: arti bertumpang terdeteksi', () => {
    expect(meaningsOverlap({ id: 'halo', en: 'hello' }, { id: 'halo (sopan)', en: 'hello (polite)' })).toBe(true)
    expect(meaningsOverlap({ id: 'ucapan', en: 'speech' }, { id: 'ucapan, kata', en: 'speech, words' })).toBe(true)
    expect(meaningsOverlap({ id: 'satu', en: 'one' }, { id: 'dua', en: 'two' })).toBe(false)
  })
})

describe('bank soal Tahap 0', { timeout: 60_000 }, () => {
  const basics = loadBasicsBankInput()
  const btext = readFileSync(bankUrl(BASICS_BANK), 'utf8')
  it('file sama dengan hasil build ulang dan lolos cek', () => {
    const built = buildBasicsBank(basics.data, basics.hasAudio)
    expect(formatQuestionBank(built)).toBe(btext)
    expect(checkBasicsBank(built, basics.hasAudio)).toEqual([])
  })
  it('semua bagian punya soal', () => {
    const parts = new Set(buildBasicsBank(basics.data, basics.hasAudio).questions.map((q) => q.part))
    expect([...parts].sort()).toEqual(['coretan', 'nada', 'perubahan-nada', 'pinyin', 'radikal', 'ungkapan'])
  })
})

describe('ujian unit acak', () => {
  const earlierOf = (u: string) => unitIds.slice(0, unitIds.indexOf(u))

  it('15 soal, unik, <= 20 % dari unit sebelumnya, tanpa kata kembar bila bank cukup', () => {
    for (const unitId of unitIds) {
      for (const seed of [1, 2, 3]) {
        const qs = drawExam({ unitId, earlierUnitIds: earlierOf(unitId), bank, lastIds: [] }, { seed, audio: true })
        expect(qs).toHaveLength(EXAM_LENGTH)
        expect(new Set(qs.map((q) => q.id)).size).toBe(EXAM_LENGTH)
        const back = qs.filter((q) => q.unit !== unitId)
        expect(back.length).toBe(reviewCount(EXAM_LENGTH, unitId !== 'u01'))
        expect(back.length / EXAM_LENGTH).toBeLessThanOrEqual(0.2)
        for (const q of back) expect(earlierOf(unitId)).toContain(q.unit)
        expect(new Set(qs.map((q) => q.wordId)).size).toBe(EXAM_LENGTH)
      }
    }
  })

  it('dua ujian berurutan (benih beda, ujian kedua menghindari soal ujian pertama) berbagi <= 30 % soal', () => {
    for (const unitId of unitIds) {
      const first = drawExam({ unitId, earlierUnitIds: earlierOf(unitId), bank, lastIds: [] }, { seed: 11, audio: true })
      const second = drawExam({ unitId, earlierUnitIds: earlierOf(unitId), bank, lastIds: first.map((q) => q.id) }, { seed: 12, audio: true })
      expect(overlapShare(first, second), unitId).toBeLessThanOrEqual(0.3)
      // Bank tiap unit >= 40: ujian kedua bahkan 100 % baru.
      expect(overlapShare(first, second), unitId).toBe(0)
    }
  })

  it('jenis soal rata: tidak ada jenis yang lebih dari 4 dari 15', () => {
    for (const unitId of unitIds) {
      const qs = drawExam({ unitId, earlierUnitIds: earlierOf(unitId), bank, lastIds: [] }, { seed: 5, audio: true })
      const counts = new Map<string, number>()
      for (const q of qs) counts.set(q.kind, (counts.get(q.kind) ?? 0) + 1)
      expect(Math.max(...counts.values()), unitId).toBeLessThanOrEqual(4)
      expect(counts.size, unitId).toBeGreaterThanOrEqual(5)
    }
  })

  it('tanpa suara: tidak ada soal dengar', () => {
    const qs = drawExam({ unitId: 'u03', earlierUnitIds: ['u01', 'u02'], bank, lastIds: [] }, { seed: 9, audio: false })
    expect(qs.some((q) => q.kind === 'audio-hanzi')).toBe(false)
    expect(qs).toHaveLength(EXAM_LENGTH)
  })

  it('pilihan diacak tapi jawaban tetap benar; nada tetap 1-4', () => {
    const qs = drawExam({ unitId: 'u05', earlierUnitIds: earlierOf('u05'), bank, lastIds: [] }, { seed: 3, audio: true })
    const byId = new Map(bank.map((q) => [q.id, q]))
    for (const q of qs) {
      const orig = byId.get(q.id)!
      expect(q.choices[q.answer]).toBe(orig.choices[orig.answer])
      expect([...q.choices].sort()).toEqual([...orig.choices].sort())
      if (q.kind === 'tone') expect(q.choices).toEqual(['1', '2', '3', '4'])
      if (q.dialog) expect(q.dialog.replies.map((r) => r.key)).toEqual(q.choices)
    }
  })

  it('deterministik dari benih; benih lain -> ujian lain', () => {
    const a = drawExam({ unitId: 'u02', earlierUnitIds: ['u01'], bank, lastIds: [] }, { seed: 1, audio: true })
    expect(drawExam({ unitId: 'u02', earlierUnitIds: ['u01'], bank, lastIds: [] }, { seed: 1, audio: true })).toEqual(a)
    expect(drawExam({ unitId: 'u02', earlierUnitIds: ['u01'], bank, lastIds: [] }, { seed: 2, audio: true })).not.toEqual(a)
  })

  it('tes loncat: soal dari unit sebelum tujuan, tersebar ke banyak unit', () => {
    const qs = drawSkip(bank, unitIds.slice(0, 6), { seed: 4, audio: true })
    expect(qs).toHaveLength(EXAM_LENGTH)
    expect(new Set(qs.map((q) => q.unit)).size).toBe(6)
    for (const q of qs) expect(unitIds.slice(0, 6)).toContain(q.unit)
  })
})

describe('kunci unit pindah ke ujian', () => {
  const units = unitIds.map((id, i) => ({ id, order: i + 1 }))
  const now = new Date('2026-11-30T12:00:00Z')

  it('unit yang selesai lewat latihan lama (v1 maupun setelah pindah ke v2) tetap terhitung lulus', () => {
    // v1: dimigrasi; v2: latihan lama tercatat di units tanpa data ujian.
    const v1 = normalizeProgress({ version: 1, units: { u01: { bestScore: 0.6, stars: 1 } } })
    const v2 = recordUnitResult(emptyProgress(), 'u01', 0.6, now)
    for (const p of [v1, v2]) {
      expect(isUnitDone(p, 'u01')).toBe(true)
      expect(isUnitUnlocked(units[1], units, p)).toBe(true)
    }
  })

  it('ujian: < 80 % tidak membuka; >= 80 % membuka dan memberi bintang unit; 100 % emas', () => {
    const fail = recordExamOutcome(emptyProgress(), 'u01', 0.73, ['a'], now)
    expect(isUnitDone(fail, 'u01')).toBe(false)
    expect(fail.units.u01).toBeUndefined()
    expect(isUnitUnlocked(units[1], units, fail)).toBe(false)
    const pass = recordExamOutcome(fail, 'u01', 0.8, ['b'], now)
    expect(isUnitUnlocked(units[1], units, pass)).toBe(true)
    expect(pass.units.u01.stars).toBeGreaterThanOrEqual(1)
    expect(pass.exams?.u01.lastQuestionIds).toEqual(['b'])
    expect(pass.exams?.u01.gold).toBeUndefined()
    expect(recordExamOutcome(pass, 'u01', 1, ['c'], now).exams?.u01.gold).toBe(true)
  })
})
