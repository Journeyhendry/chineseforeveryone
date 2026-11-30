import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import unitsFile from '../../data/hsk1/units.json'
import visualsFile from '../../data/hsk1/visuals.json'
import wordsFile from '../../data/hsk1/words.json'
import {
  buildMiniLessons,
  checkMiniLessons,
  findPairs,
  formatMiniLessons,
  lessonIndexOf,
  lessonSizes,
  splitUnit,
  type MiniLessonsFile,
  type MiniLessonsInput,
  type MiniVisual,
} from './mini-lessons'

const fileUrl = new URL('../../data/hsk1/mini-lessons.json', import.meta.url)
const text = readFileSync(fileUrl, 'utf8')
const file = JSON.parse(text) as MiniLessonsFile
const input: MiniLessonsInput = { units: unitsFile.units, words: wordsFile, visuals: visualsFile.items as MiniVisual[] }

describe('lessonSizes', () => {
  it.each([
    [12, [4, 4, 4]],
    [13, [4, 3, 3, 3]],
    [14, [4, 4, 3, 3]],
    [15, [4, 4, 4, 3]],
    [16, [4, 4, 4, 4]],
    [17, [4, 4, 3, 3, 3]],
    [11, [4, 4, 3]],
    [20, [4, 4, 4, 4, 4]],
  ])('%i kata -> %j', (n, sizes) => expect(lessonSizes(n)).toEqual(sizes))
  it.each([5, 8, 21])('%i kata tidak bisa dipecah', (n) => expect(() => lessonSizes(n)).toThrow())
})

describe('findPairs / splitUnit', () => {
  const ids = (n: number) => Array.from({ length: n }, (_, i) => `w${i}`)
  it('kata beda satu huruf, kata ulang, posisi, dan pairWordId', () => {
    const words = ['爸爸', '妈妈', '这个', '那个', '上', '下', '大', '新', '小', '冷', '猫', '狗']
    const unit = ids(words.length)
    const hanzi = new Map(unit.map((id, i) => [id, words[i]]))
    const visuals = new Map<string, MiniVisual>([
      ['w4', { wordId: 'w4', type: 'position' }],
      ['w5', { wordId: 'w5', type: 'position' }],
      ['w6', { wordId: 'w6', type: 'pair', pairWordId: 'w8' }],
    ])
    expect(findPairs(unit, hanzi, visuals)).toEqual([
      [0, 1],
      [2, 3],
      [4, 5],
      [6, 8],
    ])
  })
  it('rantai jadi pasangan; pasangan huruf lawan didahulukan', () => {
    const words = ['小朋友', '男朋友', '女朋友', '男', '女']
    const unit = ids(words.length)
    const hanzi = new Map(unit.map((id, i) => [id, words[i]]))
    const visuals = new Map<string, MiniVisual>([['w3', { wordId: 'w3', type: 'pair', pairWordId: 'w4' }]])
    expect(findPairs(unit, hanzi, visuals)).toEqual([
      [1, 2],
      [3, 4],
    ])
  })
  it('memilih urutan ukuran yang tidak memisahkan pasangan', () => {
    const unit = ids(13)
    // 4+3+3+3 memisahkan (3,4); 3+4+3+3 tidak.
    const { groups, broken } = splitUnit(unit, [[3, 4]])
    expect(groups.map((g) => g.length)).toEqual([3, 4, 3, 3])
    expect(broken).toEqual([])
    expect(groups.flat()).toEqual(unit)
  })
  it('aturan ukuran menang; pasangan terpisah dilaporkan', () => {
    const unit = ids(12)
    const { groups, broken } = splitUnit(unit, [[3, 4]])
    expect(groups.map((g) => g.length)).toEqual([4, 4, 4])
    expect(broken).toEqual([[3, 4]])
  })
})

describe('data/hsk1/mini-lessons.json', () => {
  it('sama dengan hasil build ulang (deterministik)', () => {
    const a = formatMiniLessons(buildMiniLessons({ ...input, existing: file }).file)
    expect(a).toBe(text)
    expect(formatMiniLessons(buildMiniLessons(input).file)).toBe(a)
  })
  it('lolos cek: 300 kata tepat sekali, 3–5 pelajaran per unit, 3–4 kata', () => {
    const wordIds = wordsFile.map((w) => w.id)
    expect(wordIds).toHaveLength(300)
    expect(checkMiniLessons(file, input.units, wordIds)).toEqual([])
    expect(file.lessons.flatMap((l) => l.words).sort()).toEqual([...wordIds].sort())
  })
  it('urutan kata unit tetap', () => {
    const index = lessonIndexOf(file)
    for (const u of input.units) {
      const words = index[u.id].flatMap((id) => file.lessons.find((l) => l.id === id)!.words)
      expect(words, u.id).toEqual(u.words)
    }
  })
  it('pasangan keluarga & lawan kata satu pelajaran', () => {
    const lessonOf = new Map(file.lessons.flatMap((l) => l.words.map((w) => [w, l.id])))
    const byHanzi = new Map(wordsFile.map((w) => [w.hanzi, w.id]))
    for (const [a, b] of [
      ['爸爸', '妈妈'],
      ['哥哥', '姐姐'],
      ['上', '下'],
      ['前', '后'],
      ['男朋友', '女朋友'],
      ['大', '小'],
    ]) {
      expect(lessonOf.get(byHanzi.get(a)!), `${a}/${b}`).toBe(lessonOf.get(byHanzi.get(b)!))
    }
  })
})

describe('pelajaran manual', () => {
  it('unit dengan manual: true disalin apa adanya; unit lain dibuat ulang', () => {
    const base = buildMiniLessons(input).file
    const u01 = base.lessons.filter((l) => l.unitId === 'u01').map((l) => l.words).flat()
    const hand: MiniLessonsFile = {
      ...base,
      lessons: [
        { id: 'u01-l1', unitId: 'u01', order: 1, words: u01.slice(0, 3), manual: true },
        { id: 'u01-l2', unitId: 'u01', order: 2, words: u01.slice(3, 6) },
        { id: 'u01-l3', unitId: 'u01', order: 3, words: u01.slice(6, 10) },
        { id: 'u01-l4', unitId: 'u01', order: 4, words: u01.slice(10, 13) },
        { id: 'u01-l5', unitId: 'u01', order: 5, words: u01.slice(13) },
        // Unit lain tanpa manual: diganti hasil build.
        { id: 'u02-l1', unitId: 'u02', order: 1, words: ['x'] },
      ],
    }
    const out = buildMiniLessons({ ...input, existing: hand }).file
    expect(out.lessons.filter((l) => l.unitId === 'u01')).toEqual(hand.lessons.slice(0, 5))
    expect(out.lessons.filter((l) => l.unitId === 'u02')).toEqual(base.lessons.filter((l) => l.unitId === 'u02'))
    expect(out.notes).toContain('u01: diubah tangan (manual), tidak dibuat ulang')
    expect(checkMiniLessons(out, input.units, wordsFile.map((w) => w.id))).toEqual([])
    expect(JSON.parse(formatMiniLessons(out))).toEqual(out)
  })
  it('cek menangkap kesalahan', () => {
    const bad: MiniLessonsFile = {
      ...file,
      lessons: [{ ...file.lessons[0], words: [...file.lessons[0].words, file.lessons[5].words[0]] }, { ...file.lessons[1], id: 'u01-x' }, ...file.lessons.slice(2)],
    }
    const errors = checkMiniLessons(bad, input.units, wordsFile.map((w) => w.id))
    expect(errors.some((e) => e.includes('words (must be 3-4)'))).toBe(true)
    expect(errors.some((e) => e.includes('is not in unit u01'))).toBe(true)
    expect(errors.some((e) => e.includes('is also in'))).toBe(true)
    expect(errors.some((e) => e.includes('does not match <unitId>-l<n>'))).toBe(true)
  })
})
