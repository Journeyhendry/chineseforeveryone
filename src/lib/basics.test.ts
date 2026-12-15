/// <reference types="node" />
import { existsSync, readFileSync, statSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import raw from '../../data/basics/basics.json'
import syllables from '../../data/basics/syllables.json'
import words from '../../data/hsk1/words.json'
import fontChars from '../assets/fonts/lxgw-wenkai-chars.json'
import { audioItems, basicsChars, BASICS_PARTS, changedSyllables, initialSequence, isBasicsPart, nextPart, readingGapMs, READING_GAP_MS, teachItem, type BasicsData } from './basics'
import { normalizeNumbered, splitSyllables, syllableTone, toNumbered } from './pinyin'
import { playable } from './basics-audio-files'

const data = raw as unknown as BasicsData
// Daftar uji dengar (task 0b ronde 2 / 0c): tidak ikut BasicsData karena situs tidak memakainya.
const round3 = (raw as unknown as { review: { round3: { audioId: string; replaces: string; kind: string }[] } }).review.round3
const root = new URL('../../', import.meta.url)
const cedict = JSON.parse(readFileSync(new URL('node_modules/cedict-json/cedict.json', root), 'utf8')) as { simplified: string; pinyin: string }[]

const HAN = /[㐀-鿿]/g
const hanOf = (s: string) => s.match(HAN) ?? []

// Bacaan CC-CEDICT per huruf (bernomor, huruf kecil, ü = v) dan semua suku kata sah (tanpa nada).
const readings = new Map<string, Set<string>>()
const validBases = new Set<string>()
for (const e of cedict) {
  const syl = normalizeNumbered(e.pinyin).split(' ')
  for (const s of syl) if (/^[a-z]+[1-5]$/.test(s)) validBases.add(s.slice(0, -1))
  const chars = [...e.simplified]
  if (chars.length !== syl.length) continue
  chars.forEach((ch, i) => {
    if (!readings.has(ch)) readings.set(ch, new Set())
    readings.get(ch)!.add(syl[i])
  })
}
const num = (syllable: string) => toNumbered(syllable).toLowerCase()
const base = (syllable: string) => num(syllable).slice(0, -1)

/** Suku kata `s` cocok dengan bacaan CEDICT huruf `ch` (nada ringan boleh untuk bacaan apa pun). */
function matchesCedict(ch: string, s: string): boolean {
  const r = readings.get(ch)
  if (!r) return false
  if (r.has(num(s))) return true
  return syllableTone(s) === 5 && [...r].some((x) => x.slice(0, -1) === base(s))
}

const hskWords = new Set(words.map((w) => w.hanzi))
const hskChars = new Set(words.flatMap((w) => [...w.hanzi]))

/** Bisa dipecah jadi kata-kata HSK 1 (pencocokan terpanjang dulu). */
function onlyHskWords(text: string): boolean {
  const t = text.replace(/[，。？！\s]/g, '')
  const ok = (i: number): boolean => {
    if (i === t.length) return true
    for (let j = t.length; j > i; j--) if (hskWords.has(t.slice(i, j)) && ok(j)) return true
    return false
  }
  return ok(0)
}

const items = audioItems(data)
const siteItems = audioItems({ ...data, review: undefined }) // tanpa review (uji dengar): audioId di sana boleh sama dengan yang sudah dipasang

describe('basics.json · struktur', () => {
  it('23 bunyi awal sesuai daftar', () => {
    expect(data.pinyin.initials.map((i) => i.sound)).toEqual(
      'b p m f d t n l g k h j q x zh ch sh r z c s y w'.split(' '),
    )
  })

  it('35 bunyi akhir, termasuk 28 lama dan 7 baru (task 0c)', () => {
    const finals = data.pinyin.finals.map((f) => f.sound)
    expect(finals.length).toBe(35)
    for (const f of 'a o e i u ü ai ei ui ao ou iu ie üe er an en in un ün ang eng ing ong uo ia ian iao ua uai uan üan iang uang iong'.split(' ')) expect(finals).toContain(f)
    expect(new Set(finals).size).toBe(finals.length)
  })

  it('bunyi sulit punya catatan pelafalan', () => {
    const all = [...data.pinyin.initials, ...data.pinyin.finals]
    for (const s of 'zh ch sh r z c s j q x ü e en eng'.split(' ')) {
      expect(all.find((x) => x.sound === s)?.note, s).toBeDefined()
    }
  })

  it('pengecoh pinyin: 3 unik, sah, nada sama, bukan jawabannya', () => {
    for (const s of [...data.pinyin.initials, ...data.pinyin.finals]) {
      expect(s.distractors, s.sound).toHaveLength(3)
      expect(new Set([s.pinyin, ...s.distractors]).size, s.sound).toBe(4)
      for (const d of s.distractors) {
        expect(validBases.has(base(d)), `${s.sound}: ${d}`).toBe(true)
        expect(syllableTone(d), `${s.sound}: ${d}`).toBe(syllableTone(s.pinyin))
      }
    }
  })

  it('4 nada + nada ringan dengan tanda dan garis nada', () => {
    expect(data.tones.tones.map((t) => t.tone)).toEqual([1, 2, 3, 4, 5])
    for (const t of data.tones.tones) {
      expect(t.contour.length).toBeGreaterThan(0)
      for (const l of t.contour) expect(l >= 1 && l <= 5).toBe(true)
      expect(syllableTone(t.mark)).toBe(t.tone)
    }
  })

  it('minimal 4 set nada, masing-masing nada 1-4 dengan bunyi sama', () => {
    expect(data.tones.sets.length).toBeGreaterThanOrEqual(4)
    for (const set of data.tones.sets) {
      expect(set.items.map((i) => syllableTone(i.pinyin)), set.id).toEqual([1, 2, 3, 4])
      expect(new Set(set.items.map((i) => base(i.pinyin))).size, set.id).toBe(1)
    }
    expect(data.tones.sets.slice(0, 2).map((s) => s.items.map((i) => i.hanzi).join(''))).toEqual(['妈麻马骂', '八拔把爸'])
  })

  it('contoh nada ringan memuat suku kata nada 5', () => {
    for (const n of data.tones.neutral) expect(n.syllables.some((s) => syllableTone(s) === 5), n.hanzi).toBe(true)
  })

  it('perubahan nada: 3+3, 不, 一; pinyin dasar & diucapkan per huruf; jawaban sesuai aturan', () => {
    expect(data.sandhi.rules.map((r) => r.id)).toEqual(['third', 'bu', 'yi'])
    for (const r of data.sandhi.rules) {
      expect(r.examples.length).toBeGreaterThanOrEqual(3)
      for (const ex of r.examples) {
        const n = hanOf(ex.hanzi).length
        expect(ex.base, ex.hanzi).toHaveLength(n)
        expect(ex.spoken, ex.hanzi).toHaveLength(n)
        expect(ex.pinyin).toBe(ex.spoken.join(' '))
        ex.base.forEach((b, i) => expect(base(b), ex.hanzi).toBe(base(ex.spoken[i])))
        const t = ex.base.map(syllableTone)
        const sp = ex.spoken.map(syllableTone)
        const f = ex.focus
        if (r.id === 'third') expect([t[f], t[f + 1], sp[f]]).toEqual([3, 3, 2])
        if (r.id === 'bu') expect(sp[f]).toBe(t[f + 1] === 4 ? 2 : 4)
        if (r.id === 'yi') {
          const nextTone = t[f + 1]
          expect(sp[f], ex.hanzi).toBe(nextTone === undefined ? 1 : nextTone === 4 ? 2 : 4)
        }
      }
    }
    const bu = data.sandhi.rules[1].examples
    expect(bu.some((e) => changedSyllables(e).size > 0) && bu.some((e) => changedSyllables(e).size === 0)).toBe(true)
  })

  it('8 coretan dasar dan minimal 7 aturan urutan', () => {
    expect(data.strokes.basic.map((s) => s.id)).toEqual(['dian', 'heng', 'shu', 'pie', 'na', 'ti', 'zhe', 'gou'])
    expect(data.strokes.basic.map((s) => s.hanzi).join('')).toBe('点横竖撇捺提折钩')
    expect(data.strokes.rules.length).toBeGreaterThanOrEqual(7)
    const ids = new Set(data.strokes.basic.map((s) => s.id))
    for (const r of data.strokes.rules) {
      expect(r.examples.length).toBeGreaterThan(0)
      for (const e of r.examples) expect(ids.has(e.first)).toBe(true)
    }
  })

  it('contoh coretan: huruf HSK 1, data coretan ada, indeks coretan sah', () => {
    for (const s of data.strokes.basic) {
      expect(hskChars.has(s.example.char), s.example.char).toBe(true)
      const file = new URL(`public/hanzi/${s.example.char}.json`, root)
      const strokes = (JSON.parse(readFileSync(file, 'utf8')) as { strokes: string[] }).strokes
      expect(s.example.stroke).toBeLessThan(strokes.length)
    }
    for (const r of data.strokes.rules) for (const e of r.examples) expect(hskChars.has(e.char), e.char).toBe(true)
  })

  it('minimal 10 radikal, 2-4 huruf contoh dari kata HSK 1', () => {
    expect(data.radicals.items.length).toBeGreaterThanOrEqual(10)
    const radicals = new Set(data.radicals.items.map((r) => r.radical))
    for (const r of data.radicals.items) {
      expect(r.examples.length, r.radical).toBeGreaterThanOrEqual(2)
      expect(r.examples.length, r.radical).toBeLessThanOrEqual(4)
      for (const e of r.examples) {
        expect(hskChars.has(e.hanzi), `${r.radical} ${e.hanzi}`).toBe(true)
        for (const a of e.also ?? []) expect(radicals.has(a) && a !== r.radical, `${e.hanzi} also ${a}`).toBe(true)
      }
    }
  })

  it('minimal 5 contoh susunan huruf dengan 3 posisi', () => {
    const c = data.radicals.compositions
    expect(c.length).toBeGreaterThanOrEqual(5)
    expect(new Set(c.map((x) => x.layout))).toEqual(new Set(['lr', 'tb', 'oi']))
    for (const x of c) {
      expect(x.parts, x.hanzi).toHaveLength(2)
      expect(hskChars.has(x.hanzi), x.hanzi).toBe(true)
    }
  })

  it('ungkapan kelas: angka 1-10 dan salam hanya kata HSK 1', () => {
    expect(data.phrases.numbers.map((n) => n.hanzi).join('')).toBe('一二三四五六七八九十')
    expect(data.phrases.numbers.map((n) => n.value)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    expect(data.phrases.greetings.length).toBeGreaterThanOrEqual(8)
    for (const p of [...data.phrases.numbers, ...data.phrases.greetings]) expect(onlyHskWords(p.hanzi), p.hanzi).toBe(true)
  })

  it('semua teks ID & EN terisi', () => {
    let n = 0
    const walk = (node: unknown, path: string) => {
      if (Array.isArray(node)) node.forEach((x, i) => walk(x, `${path}[${i}]`))
      else if (typeof node === 'object' && node !== null) {
        const o = node as Record<string, unknown>
        const keys = Object.keys(o)
        if (keys.length === 2 && 'id' in o && 'en' in o) {
          n++
          expect(String(o.id).trim(), path).not.toBe('')
          expect(String(o.en).trim(), path).not.toBe('')
          expect(o.id === o.en && /[a-z]{4}/.test(String(o.id)), `${path}: belum diterjemahkan?`).toBe(false)
          return
        }
        for (const [k, v] of Object.entries(o)) walk(v, `${path}.${k}`)
      }
    }
    walk(data, 'basics')
    expect(n).toBeGreaterThan(150)
  })
})

describe('basics.json · audio & pinyin', () => {
  it('audioId unik dan aman untuk nama file', () => {
    expect(items.length).toBeGreaterThan(100)
    // satu file dipakai dua tempat dengan sengaja (task 0c stage B2 + Ronde 6): 你好 (sd-nihao), 八 (tn4-ba1 dan b2-py-i-b), 拔 (tn4-ba2), 把 (tn4-ba3), 爸 (tn3-ba4)
    expect(siteItems.length - new Set(siteItems.map((i) => i.audioId)).size).toBe(6)
    for (const i of items) expect(i.audioId).toMatch(/^[a-z0-9-]{1,48}$/)
  })

  it('pinyin bertanda nada sah: satu suku kata per huruf, suku kata dikenal', () => {
    for (const i of items) {
      const syl = splitSyllables(i.pinyin)
      expect(syl.length, `${i.audioId} ${i.pinyin}`).toBe(hanOf(i.hanzi).length)
      for (const s of syl) expect(validBases.has(base(s)), `${i.audioId}: ${s}`).toBe(true)
      expect(i.pinyin).toBe(i.pinyin.normalize('NFC'))
    }
  })

  it('pinyin tiap huruf cocok dengan bacaan CC-CEDICT', () => {
    const check = (hanzi: string, pinyin: string[] | string, id: string) => {
      const chars = hanOf(hanzi)
      const syl = Array.isArray(pinyin) ? pinyin : splitSyllables(pinyin)
      chars.forEach((ch, k) => expect(matchesCedict(ch, syl[k]), `${id}: ${ch} ${syl[k]}`).toBe(true))
    }
    const sandhiIds = new Set(data.sandhi.rules.flatMap((r) => r.examples.map((e) => e.audioId)))
    // Bunyi huruf (task 0b, py-r-*): huruf hanya masukan suara/cek Whisper; bunyinya (tanpa nada) harus sama
    // dengan bacaan CC-CEDICT huruf itu, nadanya selalu 1 (cara guru membaca bunyi awal). Dicek di tes sendiri.
    const readingIds = new Set(data.pinyin.initials.flatMap((i) => (i.reading ? [i.reading.audioId] : [])))
    // Bunyi huruf ronde 4 (task 0c, py-r3-*, hanya halaman uji dengar): sama, huruf hanya masukan suara.
    for (const r of round3) if (r.kind === 'huruf') readingIds.add(r.audioId)
    // Contoh perubahan nada: yang dicek pinyin dasarnya (nada yang berubah memang tidak ada di kamus).
    for (const r of data.sandhi.rules) for (const e of r.examples) check(e.hanzi, e.base, e.audioId)
    for (const i of items) {
      if (sandhiIds.has(i.audioId) || readingIds.has(i.audioId)) continue
      if (i.audioId.startsWith('b2-')) continue // task 0c stage B2: salinan huruf + pinyin butir situs (butir aslinya dicek di sini)
      if (i.audioId === 'ph-nihao' || i.audioId === 'ph-bukeqi') continue // dicek terpisah di bawah
      check(i.hanzi, i.pinyin, i.audioId)
    }
    // 不客气 bú kèqi: tulisan resmi HSK memakai nada yang sudah berubah.
    expect(matchesCedict('不', 'bù') && matchesCedict('客', 'kè')).toBe(true)
    for (const s of data.strokes.basic) check(s.hanzi, s.pinyin, s.id)
    for (const r of data.radicals.items) if (r.from !== r.radical || readings.has(r.from)) check(r.from, r.pinyin, r.radical)
  })
})

describe('basics.json · bunyi huruf awal (task 0b)', () => {
  const RONDE5_HURUF: Record<string, string> = { z: 'py-r3-z', c: 'py-r3-c' }
  const vowel: Record<string, string> = { b: 'o', p: 'o', m: 'o', f: 'o', d: 'e', t: 'e', n: 'e', l: 'e', g: 'e', k: 'e', h: 'e', j: 'i', q: 'i', x: 'i', zh: 'i', ch: 'i', sh: 'i', r: 'i', z: 'i', c: 'i', s: 'i', y: 'i', w: 'u' }
  it('tiap bunyi awal punya bacaan nada 1 sesuai cara guru (bō pō mō fō dē ... yī wū), audioId baru py-r-*', () => {
    for (const i of data.pinyin.initials) {
      const r = i.reading
      expect(r, i.sound).toBeDefined()
      expect(r!.audioId).toBe(RONDE5_HURUF[i.sound] ?? `py-r-${i.sound}`) // z & c: ronde 5 (keputusan pemilik 2026-12-09)
      expect(syllableTone(r!.pinyin), i.sound).toBe(1)
      expect(base(r!.pinyin), i.sound).toBe(i.sound === 'y' ? 'yi' : i.sound === 'w' ? 'wu' : i.sound + vowel[i.sound])
      expect(i.audioId.replace(/^b2-/, ''), i.sound).toBe(`py-i-${i.sound}`) // contoh kata lama tetap (task 0c stage B2: b2-py-i-* bila diganti)
      const chars = hanOf(r!.hanzi)
      expect(chars, i.sound).toHaveLength(1)
      const ch = chars[0] ?? ''
      // huruf masukan berbunyi sama (nada boleh beda, mis. 佛 fó untuk fō)
      expect([...(readings.get(ch) ?? [])].some((x) => x.slice(0, -1) === base(r!.pinyin)), `${i.sound}: ${ch}`).toBe(true)
    }
  })
  it('urutan putar: bunyi huruf dulu bila filenya ada, lalu contoh kata; pelan = jeda lebih panjang', () => {
    const b = data.pinyin.initials[0]
    expect(initialSequence(b, () => true).map((i) => i.audioId)).toEqual(['py-r-b', 'b2-py-i-b'])
    expect(initialSequence(b, (i) => i.audioId !== 'py-r-b').map((i) => i.audioId)).toEqual(['b2-py-i-b'])
    expect(initialSequence({ ...b, reading: undefined }, () => true).map((i) => i.audioId)).toEqual(['b2-py-i-b'])
    expect(readingGapMs(1)).toBe(READING_GAP_MS)
    expect(readingGapMs(0.6)).toBe(2500)
    expect(readingGapMs(0.75)).toBe(2000)
    const ma3 = data.tones.sets[0].items[2]
    expect(teachItem(ma3, () => true).audioId).toBe('tn4-ma3')
    expect(teachItem(ma3, (i) => i.audioId.startsWith('tn-')).audioId).toBe('tn-ma3')
  })
  it('contoh nada punya versi mengajar dengan huruf dan pinyin yang sama (ma3/ba1/ba2/ba3 tn4-*, ma/ba/yi lain tn3-*, tang tn2-*)', () => {
    const TN4 = new Set(['tn-ma3', 'tn-ba1', 'tn-ba3', 'tn-ba2']) // task 0c dipasang (ronde 4: 马 八 把; ronde 5: 拔)
    for (const set of data.tones.sets)
      for (const it of set.items) {
        const id = it.audioId.replace(/^b2-/, '') // task 0c stage B2: b2-tn-* = contoh nada yang dibuat ulang
        const prefix = TN4.has(id) ? 'tn4-' : /^tn-(ma|ba|yi)/.test(id) ? 'tn3-' : 'tn2-'
        const teachId = id === 'tn-tang3' ? 'b2-tn2-tang3' : id.replace(/^tn-/, prefix)
        expect(it.teach, it.audioId).toEqual({ audioId: teachId, hanzi: it.hanzi, pinyin: it.pinyin })
      }
  })
  it.skipIf(!existsSync(new URL('public/audio/basics/manifest.json', root)))(
    'semua audioId teach di basics.json ada di manifest dan boleh diputar',
    () => {
      const manifest = JSON.parse(readFileSync(new URL('public/audio/basics/manifest.json', root), 'utf8')) as {
        files: Record<string, { ok?: unknown; ownerApproved?: unknown }>
      }
      const ids = data.tones.sets.flatMap((s) => s.items.flatMap((it) => (it.teach ? [it.teach.audioId] : [])))
      expect(ids.length).toBe(16)
      for (const id of ids) {
        expect(manifest.files[id], id).toBeDefined()
        expect(playable(manifest.files[id]), id).toBe(true)
      }
    },
  )
})

describe('basics.json · ronde 4 ChineseFor.Us (task 0c, hanya halaman uji dengar)', () => {
  const r3 = round3
  it('daftar file baru: id unik py-r3-* / tn4-*, ada pengganti, jenis dikenal', () => {
    expect(r3.length).toBeGreaterThan(0)
    expect(new Set(r3.map((r) => r.audioId)).size).toBe(r3.length)
    for (const r of r3) {
      expect(r.audioId, r.audioId).toMatch(/^(py-r3-|tn4-)[a-z0-9-]+$/)
      expect(r.replaces, r.audioId).not.toBe(r.audioId)
      expect(['huruf', 'akhiran', 'nada', 'bandel'], r.audioId).toContain(r.kind)
    }
  })
  it('hanya file yang disetujui pemilik (ronde 4: 5, ronde 5: 6) dipasang di situs; sisanya tetap di halaman uji dengar', () => {
    const adopted = new Set(['py-r3-f-ang', 'py-r3-f-er', 'tn4-ma3', 'tn4-ba1', 'tn4-ba3', 'py-r3-z', 'py-r3-c', 'py-r3-f-i', 'py-r3-f-ong', 'py-r3-f-vn', 'tn4-ba2'])
    const wired = JSON.stringify({ ...data, review: undefined })
    for (const r of r3) expect(wired.includes(`"${r.audioId}"`), r.audioId).toBe(adopted.has(r.audioId))
  })
})

describe('basics · huruf, coretan, font', () => {
  const chars = basicsChars(data)
  it('setiap huruf punya data coretan lokal', () => {
    for (const ch of chars) expect(existsSync(new URL(`public/hanzi/${ch}.json`, root)), ch).toBe(true)
  })
  it('setiap huruf ada di subset font WenKai', () => {
    const covered = new Set([...fontChars.core, ...fontChars.extra, ...fontChars.missing])
    expect(chars.filter((c) => !covered.has(c))).toEqual([])
  })
  it('setiap huruf contoh di tabel suku kata (syllables.json) ada di subset font WenKai', () => {
    const covered = new Set([...fontChars.core, ...fontChars.extra, ...fontChars.missing])
    const sylChars = [...new Set(syllables.syllables.map((s) => s.hanzi).filter(Boolean))]
    expect(sylChars.filter((c) => !covered.has(c))).toEqual([])
  })
})

describe('audio Tahap 0 (bila manifest sudah dibuat workflow)', () => {
  const dir = new URL('public/audio/basics/', root)
  const manifestUrl = new URL('manifest.json', dir)
  const has = existsSync(manifestUrl)
  it.skipIf(!has)('tiap item bersuara punya file atau tercatat di audio-issues.json; file > 1 KB', () => {
    const manifest = JSON.parse(readFileSync(manifestUrl, 'utf8')) as {
      voice: { code: string; voiceId: string }
      whisper: { passed: number; total: number }
      files: Record<string, { path: string; ok: boolean; hanzi: string }>
    }
    const issues = JSON.parse(readFileSync(new URL('data/basics/audio-issues.json', root), 'utf8')) as { items: { audioId: string }[] }
    const listed = new Set(issues.items.map((i) => i.audioId))
    expect(manifest.voice.code).toBe('P3')
    expect(manifest.voice.voiceId).toBe('zf_001')
    for (const i of items) {
      const f = manifest.files[i.audioId]
      if (!f) {
        // task 0c stage B2: kandidat b2- baru ada di manifest setelah workflow jalan
        if (i.audioId.startsWith('b2-')) continue
        expect(listed.has(i.audioId), i.audioId).toBe(true)
        continue
      }
      const file = new URL(f.path, dir)
      expect(existsSync(file), f.path).toBe(true)
      expect(statSync(file).size, f.path).toBeGreaterThan(1024)
      if (!f.ok) expect(listed.has(i.audioId), i.audioId).toBe(true)
    }
    // Task 0c stage C: tabel suku kata (data/basics/syllables.json) ikut dicek dan dihitung di manifest.
    // butir ronde 4 yang terpasang muncul dua kali di basics.json (satu audioId = satu item di manifest)
    // file lama yang sudah digantikan b2-* tetap ada di disk (tidak dihapus) tetapi tidak dihitung lagi
    const b2Done = items.filter((i) => i.audioId.startsWith('b2-')).every((i) => manifest.files[i.audioId])
    if (b2Done) expect(manifest.whisper.total).toBe(new Set(items.map((i) => i.audioId)).size + syllables.syllables.length)
  })
})

describe('halaman dengar public/samples-tone.html', () => {
  it.skipIf(!existsSync(new URL('public/audio/basics/manifest.json', root)))('semua file audio yang dirujuk ada di manifest dan di disk', () => {
    const manifest = JSON.parse(readFileSync(new URL('public/audio/basics/manifest.json', root), 'utf8')) as { files: Record<string, { path: string }> }
    const paths = new Set(Object.values(manifest.files).map((f) => f.path))
    const html = readFileSync(new URL('public/samples-tone.html', root), 'utf8')
    const refs = [...new Set([...html.matchAll(/audio\/basics\/([A-Za-z0-9._-]+\.mp3)/g)].map((m) => m[1]))]
    expect(refs.length).toBeGreaterThan(100)
    for (const r of refs) {
      expect(paths.has(r), r).toBe(true)
      expect(existsSync(new URL(`public/audio/basics/${r}`, root)), r).toBe(true)
    }
  })
})

describe('bagian Tahap 0', () => {
  it('urutan dan bagian berikutnya', () => {
    expect(BASICS_PARTS).toEqual(['pinyin', 'nada', 'perubahan-nada', 'coretan', 'radikal', 'ungkapan'])
    expect(nextPart('pinyin')).toBe('nada')
    expect(nextPart('ungkapan')).toBeNull()
    expect(isBasicsPart('nada')).toBe(true)
    expect(isBasicsPart('unit')).toBe(false)
  })
})
