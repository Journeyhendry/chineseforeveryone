// Task 6c stage 5: adegan kalimat/dialog di Tahap 0 (angka, salam, radikal).
//
// data/basics/scene-links.json  -> tombol "Lihat dalam kalimat": item Tahap 0 -> adegan (sceneId)
// data/basics/scene-dialogs.json -> dialog 4 salam yang bukan entri kata (adegan B0-... di data/basics/scenes.json)
// public/data/basics/scene-lines.json (npm run build:basics-scenes) -> kalimat/dialog semua adegan yang ditautkan,
//   dimuat lewat fetch hanya saat adegan pertama kali dibuka.
// Fungsi di sini murni (tanpa akses file), dipakai UI, skrip, dan tes.
import type { Speaker, UnitData, WordDialog, WordSentence } from './lesson-types.ts'
import type { BasicsData, Greeting, NumberItem, Radical } from './basics.ts'

export interface PhraseLink {
  /** Catatan saja; pencocokan memakai hanzi (audioId bisa berubah di task 4c). */
  audioId: string
  hanzi: string
  sceneId: string
}
export interface RadicalLink extends PhraseLink {
  radical: string
  /** Kata HSK 1 yang memuat huruf contoh (adegan kata itu). */
  word: string
}
export interface SceneLinksFile {
  version: 1
  numbers: PhraseLink[]
  greetings: PhraseLink[]
  radicals: RadicalLink[]
}

/** Satu entri data/basics/scene-dialogs.json (bentuk sama dengan entri word-sentences.json). */
export interface BasicsDialogEntry {
  unit: string
  wordId: string
  hanzi: string
  sentence: WordSentence
  dialog: WordDialog
  scene: { fit: string; note: string }
}
export interface BasicsDialogsFile {
  version: 1
  entries: BasicsDialogEntry[]
}

export interface SceneLine {
  /** Kata/ungkapan adegan (hanzi). */
  word: string
  sentence: WordSentence
  dialog: WordDialog | null
}
export interface SceneLinesFile {
  version: 1
  speakers: Record<string, Speaker>
  scenes: Record<string, SceneLine>
}

/** Kata di luar HSK 1 per baris dialog salam baru (PRD stage 5: maks 1, dicatat di outsideWords). */
export const MAX_OUTSIDE_PER_BASICS_LINE = 1

/** Prefix id adegan Tahap 0 yang bukan entri kata HSK 1. */
export const BASICS_SCENE_PREFIX = 'B0-'

// ---------------------------------------------------------------- mencocokkan tautan

/** Tautan untuk angka / salam (dicocokkan lewat hanzi); null = tanpa tombol. */
export function phraseLink(links: PhraseLink[], item: Pick<NumberItem | Greeting, 'hanzi'>): PhraseLink | null {
  return links.find((l) => l.hanzi === item.hanzi) ?? null
}

/** Tautan radikal: hanya bila huruf contohnya masih ada di daftar contoh radikal itu. */
export function radicalLink(links: RadicalLink[], r: Pick<Radical, 'radical' | 'examples'>): RadicalLink | null {
  const l = links.find((x) => x.radical === r.radical)
  return l && r.examples.some((e) => e.hanzi === l.hanzi) ? l : null
}

/** Huruf yang disorot di kalimat: radikal -> huruf contoh, selain itu seluruh ungkapan. */
export const highlightOf = (link: PhraseLink) => link.hanzi

/** Semua tautan berikut bagian Tahap 0-nya. */
export function allLinks(links: SceneLinksFile): { part: 'numbers' | 'greetings' | 'radicals'; link: PhraseLink }[] {
  return [
    ...links.numbers.map((link) => ({ part: 'numbers' as const, link })),
    ...links.greetings.map((link) => ({ part: 'greetings' as const, link })),
    ...links.radicals.map((link) => ({ part: 'radicals' as const, link })),
  ]
}

// ---------------------------------------------------------------- membangun scene-lines.json

const sortKeys = <T>(o: Record<string, T>): Record<string, T> => Object.fromEntries(Object.entries(o).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)))

/**
 * public/data/basics/scene-lines.json: kalimat/dialog (bentuk layar, sama dengan file unit) untuk setiap adegan
 * yang ditautkan. Kata HSK 1 diambil dari file unit hasil build:lessons; salam B0-... dari scene-dialogs.json.
 */
export function buildSceneLines(links: SceneLinksFile, dialogs: BasicsDialogsFile, units: UnitData[], speakers: Record<string, Speaker>): string {
  const words = new Map(units.flatMap((u) => u.words.map((w) => [w.id, { w, speakers: u.speakers }] as const)))
  const basics = new Map(dialogs.entries.map((e) => [e.wordId, e]))
  const scenes: Record<string, SceneLine> = {}
  const used: Record<string, Speaker> = {}
  const useSpeaker = (id: string | null, from: Record<string, Speaker>) => {
    if (!id) return
    const sp = from[id]
    if (!sp) throw new Error(`speaker ${id} unknown`)
    used[id] = { name: { id: sp.name.id, en: sp.name.en }, gender: sp.gender }
  }
  for (const { link } of allLinks(links)) {
    if (scenes[link.sceneId]) continue
    const b = basics.get(link.sceneId)
    if (b) {
      scenes[link.sceneId] = { word: b.hanzi, sentence: b.sentence, dialog: b.dialog }
      useSpeaker(b.sentence.speaker, speakers)
      for (const l of b.dialog.lines) useSpeaker(l.who, speakers)
      continue
    }
    const hit = words.get(link.sceneId)
    if (!hit) throw new Error(`scene link ${link.hanzi} -> ${link.sceneId}: no such word or basics dialog`)
    if (!hit.w.sentence) throw new Error(`scene link ${link.hanzi} -> ${link.sceneId}: word has no sentence`)
    scenes[link.sceneId] = { word: hit.w.hanzi, sentence: hit.w.sentence, dialog: hit.w.dialog }
    useSpeaker(hit.w.sentence.speaker, hit.speakers)
    for (const l of hit.w.dialog?.lines ?? []) useSpeaker(l.who, hit.speakers)
  }
  const file: SceneLinesFile = { version: 1, speakers: sortKeys(used), scenes: sortKeys(scenes) }
  return `${JSON.stringify(file, null, 2)}\n`
}

// ---------------------------------------------------------------- pemeriksaan

/** The lines a scene says (sentence or dialog), as text. */
export const sceneTexts = (s: Pick<SceneLine, 'sentence' | 'dialog'>): string[] => (s.dialog ? s.dialog.lines.map((l) => l.hanzi) : [s.sentence.hanzi])

/**
 * Problems with the links: every item of the numbers / greetings / radicals has a link, every link resolves to a
 * scene in the scene index and to a sentence / dialog in scene-lines.json, and the highlighted character is in the
 * scene's lines.
 */
export function checkSceneLinks(links: SceneLinksFile, basics: BasicsData, sceneIds: Set<string>, lines: SceneLinesFile): string[] {
  const errors: string[] = []
  const need = (what: string, l: PhraseLink | null) => {
    if (!l) errors.push(`${what}: no scene link`)
  }
  for (const n of basics.phrases.numbers) need(`number ${n.hanzi}`, phraseLink(links.numbers, n))
  for (const g of basics.phrases.greetings) need(`greeting ${g.hanzi}`, phraseLink(links.greetings, g))
  for (const r of basics.radicals.items) need(`radical ${r.radical}`, radicalLink(links.radicals, r))
  for (const { part, link } of allLinks(links)) {
    const where = `${part} ${link.hanzi} -> ${link.sceneId}`
    if (!sceneIds.has(link.sceneId)) errors.push(`${where}: no scene in public/art/scenes/index.json`)
    const s = lines.scenes[link.sceneId]
    if (!s) {
      errors.push(`${where}: not in public/data/basics/scene-lines.json`)
      continue
    }
    if (!sceneTexts(s).some((t) => t.includes(highlightOf(link)))) errors.push(`${where}: "${link.hanzi}" is not in the scene's lines`)
    if (part === 'radicals') {
      const r = link as RadicalLink
      if (s.word !== r.word) errors.push(`${where}: scene word is ${s.word}, link says ${r.word}`)
      if (!r.word.includes(r.hanzi)) errors.push(`${where}: ${r.word} does not contain ${r.hanzi}`)
    } else if (s.word !== link.hanzi) {
      errors.push(`${where}: scene word is ${s.word}`)
    }
    for (const id of [s.sentence.speaker, ...(s.dialog?.lines.map((l) => l.who) ?? [])]) {
      if (id && !lines.speakers[id]) errors.push(`${where}: speaker ${id} missing`)
    }
  }
  return errors
}

// ---------------------------------------------------------------- pemuat (UI)

let linesCache: Promise<SceneLinesFile> | null = null

/** Kalimat/dialog adegan Tahap 0; dimuat sekali, saat adegan pertama dibuka. */
export function loadSceneLines(): Promise<SceneLinesFile> {
  if (!linesCache) {
    linesCache = fetch(`${import.meta.env.BASE_URL}data/basics/scene-lines.json`).then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`)
      return r.json() as Promise<SceneLinesFile>
    })
    linesCache.catch(() => (linesCache = null))
  }
  return linesCache
}
