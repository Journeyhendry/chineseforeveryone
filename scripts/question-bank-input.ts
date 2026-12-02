// Bahan bank soal (dipakai scripts/build-question-bank.ts dan scripts/check-data.ts).
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { audioFileMap } from '../src/lib/basics-audio-files.ts'
import type { AudioItem, BasicsData } from '../src/lib/basics.ts'
import type { LessonIndex, UnitData } from '../src/lib/lesson-types.ts'
import type { BankInput } from '../src/lib/question-bank.ts'

const root = new URL('..', import.meta.url)
const read = <T>(path: string): T => JSON.parse(readFileSync(new URL(path, root), 'utf8')) as T

export const HSK1_BANK = 'data/hsk1/question-bank.json'
export const BASICS_BANK = 'data/basics/question-bank.json'
export const bankUrl = (path: string) => new URL(path, root)

/** Unit dari public/data/hsk1 (hasil build:lessons), suara P3 dari public/audio/hsk1/index.json, adegan dari public/art/scenes, jenis visual dari data/hsk1/visuals.json. */
export function loadBankInput(): BankInput {
  const index = read<LessonIndex>('public/data/hsk1/index.json')
  const files = new Set(readdirSync(new URL('public/data/hsk1/units/', root)))
  const units = index.units
    .filter((u) => files.has(`${u.id}.json`))
    .map((u) => {
      const d = read<UnitData>(`public/data/hsk1/units/${u.id}.json`)
      return { id: u.id, order: u.order, words: d.words, dialog: d.dialog }
    })
  const p3 = existsSync(new URL('public/audio/hsk1/index.json', root)) ? read<{ P3: Record<string, string> }>('public/audio/hsk1/index.json').P3 : {}
  const scenes = read<{ scenes: Record<string, unknown> }>('public/art/scenes/index.json').scenes
  const visuals = new Map(read<{ items: { wordId: string; type: string }[] }>('data/hsk1/visuals.json').items.map((v) => [v.wordId, v.type]))
  return { units, hasAudio: (hanzi) => p3[hanzi] !== undefined, hasScene: (id) => scenes[id] !== undefined, visualType: (id) => visuals.get(id) }
}

export function loadBasicsBankInput(): { data: BasicsData; hasAudio: (item: AudioItem) => boolean } {
  const data = read<BasicsData>('data/basics/basics.json')
  // Sama dengan situs (audioFileMap, src/lib/basics-audio.ts): file yang lolos cek otomatis atau disetujui pemilik.
  const manifest = existsSync(new URL('public/audio/basics/manifest.json', root)) ? read<unknown>('public/audio/basics/manifest.json') : { files: {} }
  const files = audioFileMap(manifest)
  return { data, hasAudio: (item) => files.has(item.audioId) }
}
