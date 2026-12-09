import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import raw from '../../data/basics/basics.json'
import file from '../../data/basics/syllables.json'
import { checkCheckerWeak, checkSyllables, spellSyllable, syllableAudioId, type SyllablesFile } from './syllables'
import type { BasicsData } from './basics'

const basics = raw as unknown as BasicsData
const initials = basics.pinyin.initials.map((i) => i.sound)
const finals = basics.pinyin.finals.map((f) => f.sound)
const data = file as unknown as SyllablesFile

describe('spellSyllable (aturan ejaan)', () => {
  it('tanpa awalan, y, w', () => {
    expect(spellSyllable('', 'a')).toBe('a')
    expect(spellSyllable('', 'i')).toBeNull()
    expect(spellSyllable('y', 'i')).toBe('yi')
    expect(spellSyllable('y', 'in')).toBe('yin')
    expect(spellSyllable('y', 'iu')).toBe('you')
    expect(spellSyllable('y', 'iao')).toBe('yao')
    expect(spellSyllable('y', 'iong')).toBe('yong')
    expect(spellSyllable('y', 'ü')).toBe('yu')
    expect(spellSyllable('y', 'üan')).toBe('yuan')
    expect(spellSyllable('w', 'u')).toBe('wu')
    expect(spellSyllable('w', 'ui')).toBe('wei')
    expect(spellSyllable('w', 'un')).toBe('wen')
    expect(spellSyllable('w', 'uo')).toBe('wo')
    expect(spellSyllable('w', 'ong')).toBe('weng')
  })
  it('ü: j q x ditulis u, n l tetap ü, selain itu tidak sah', () => {
    expect(spellSyllable('j', 'ü')).toBe('ju')
    expect(spellSyllable('x', 'üe')).toBe('xue')
    expect(spellSyllable('q', 'ün')).toBe('qun')
    expect(spellSyllable('j', 'u')).toBeNull()
    expect(spellSyllable('l', 'ü')).toBe('lü')
    expect(spellSyllable('n', 'üe')).toBe('nüe')
    expect(spellSyllable('n', 'ün')).toBeNull()
    expect(spellSyllable('g', 'ü')).toBeNull()
  })
  it('akhiran gabungan biasa', () => {
    expect(spellSyllable('l', 'iu')).toBe('liu')
    expect(spellSyllable('d', 'ui')).toBe('dui')
    expect(spellSyllable('s', 'un')).toBe('sun')
    expect(spellSyllable('zh', 'uang')).toBe('zhuang')
    expect(spellSyllable('x', 'iong')).toBe('xiong')
    expect(spellSyllable('d', 'ong')).toBe('dong')
    expect(spellSyllable('b', 'er')).toBeNull()
  })
  it('audioId: ü ditulis v', () => {
    expect(syllableAudioId('lüe')).toBe('py-s-lve')
    expect(syllableAudioId('ba')).toBe('py-s-ba')
  })
})

describe('data/basics/syllables.json', () => {
  it('35 bunyi akhir dan 23 bunyi awal di basics.json', () => {
    expect(finals).toHaveLength(35)
    expect(initials).toHaveLength(23)
  })
  it('lolos pemeriksaan tabel (tanpa cek audio)', () => {
    const ids = new Set(data.syllables.map((s) => s.audioId))
    expect(checkSyllables(data, initials, finals, ids, new Set())).toEqual([])
  })
  it('tiap awalan dan tiap akhiran terpakai; bacaan yang dibuang tidak ada di tabel', () => {
    const rows = data.syllables
    expect(new Set(rows.map((s) => s.initial))).toEqual(new Set(['', ...initials]))
    expect(new Set(rows.map((s) => s.final))).toEqual(new Set(finals))
    const have = new Set(rows.map((s) => s.syllable))
    for (const e of data.excluded) expect(have.has(e.reading), e.reading).toBe(false)
    for (const s of ['m', 'n', 'ng', 'hm', 'hng', 'ê']) expect(data.excluded.map((e) => e.reading)).toContain(s)
  })
  it('mendeteksi tabel rusak', () => {
    const bad: SyllablesFile = { ...data, syllables: [{ ...data.syllables[1], syllable: 'bo', initial: 'b', final: 'a' }, ...data.syllables.slice(60)] }
    const errors = checkSyllables(bad, initials, finals, new Set(), new Set())
    expect(errors.some((e) => e.includes('suku kata, harus'))).toBe(true)
    expect(errors.some((e) => e.includes('dieja'))).toBe(true)
    expect(errors.some((e) => e.includes('tidak ada di manifest'))).toBe(true)
  })
  it('contoh: ju = j+ü, you = y+iu, wen = w+un, yu = y+ü', () => {
    const by = new Map(data.syllables.map((s) => [s.syllable, s]))
    expect([by.get('ju')?.initial, by.get('ju')?.final]).toEqual(['j', 'ü'])
    expect([by.get('you')?.initial, by.get('you')?.final]).toEqual(['y', 'iu'])
    expect([by.get('wen')?.initial, by.get('wen')?.final]).toEqual(['w', 'un'])
    expect([by.get('yu')?.initial, by.get('yu')?.final]).toEqual(['y', 'ü'])
    expect([by.get('er')?.initial, by.get('er')?.final]).toEqual(['', 'er'])
    expect(readFileSync(new URL('../../data/basics/syllables.json', import.meta.url), 'utf8').endsWith('\n')).toBe(true)
  })
})

describe('checkCheckerWeak (aturan dua pengecek)', () => {
  const weak = { ok: false, verdict: 'checkerWeak', checkerWeak: true, checkers: { whisper: ['san'], paraformer: '三' } }
  it('sah: checkerWeak pada py-s dengan transkrip kedua pengecek', () => {
    expect(checkCheckerWeak({ 'py-s-ei': weak, 'py-f-ua': weak, 'py-s-ma': { ok: true } })).toEqual([])
  })
  it('galat: bukan py-s/py-f, tanpa transkrip, atau bersama ok', () => {
    expect(checkCheckerWeak({ 'tn4-ma3': weak }).some((e) => e.includes('hanya boleh'))).toBe(true)
    expect(checkCheckerWeak({ 'py-s-ei': { ...weak, checkers: undefined } }).some((e) => e.includes('transkrip'))).toBe(true)
    expect(checkCheckerWeak({ 'py-s-ei': { ...weak, checkers: { whisper: [] } } }).some((e) => e.includes('transkrip'))).toBe(true)
    expect(checkCheckerWeak({ 'py-s-ei': { ...weak, ok: true } }).some((e) => e.includes('ok: true'))).toBe(true)
    expect(checkCheckerWeak({ 'py-s-ei': { ok: false, checkerWeak: true } }).length).toBeGreaterThan(0)
  })
})
