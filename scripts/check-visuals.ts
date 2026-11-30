// Checks data/hsk1/visuals.json against words.json and the character list, and (task 6c) that the
// scene balloons of data/hsk1/scenes.json say each word's sentence / dialog line by line, and (stage 5) the
// Tahap 0 scenes and scene links (data/basics/scenes.json, scene-dialogs.json, scene-links.json).
//
//   npm run check:visuals
//
// Prints a count per visual type; exits with code 1 if anything is wrong.
import { readFileSync } from 'node:fs'
import type { ScenesFile } from '../src/art/scenes/types.ts'
import type { BasicsData } from '../src/lib/basics.ts'
import { checkSceneLinks, type BasicsDialogsFile, type SceneLinesFile, type SceneLinksFile } from '../src/lib/basics-scenes.ts'
import { checkAllSceneLines, mustSayLines, SCENE_UNITS_DONE, type SceneLinesEntry } from '../src/lib/scene-lines.ts'
import { CHARACTER_IDS, countByType, validateVisuals, type VisualsFile, type WordRef } from '../src/lib/visuals.ts'

const root = new URL('..', import.meta.url)
const readRoot = <T>(path: string) => JSON.parse(readFileSync(new URL(path, root), 'utf8')) as T
const read = <T>(name: string) => readRoot<T>(`data/hsk1/${name}`)

const words = read<WordRef[]>('words.json')
const visuals = read<VisualsFile>('visuals.json')
const speakers = Object.keys(read<{ speakers: Record<string, unknown> }>('dialogs.json').speakers)

const errors = validateVisuals(visuals, words, CHARACTER_IDS)
const missingSpeakers = speakers.filter((s) => !(CHARACTER_IDS as readonly string[]).includes(s))
if (missingSpeakers.length) errors.push(`dialog speakers missing from CHARACTER_IDS: ${missingSpeakers.join(', ')}`)

const scenes = read<ScenesFile>('scenes.json').scenes
const wordSentences = read<{ entries: SceneLinesEntry[] }>('word-sentences.json').entries
errors.push(...checkAllSceneLines(scenes, wordSentences))
const lineScenes = scenes.filter((s) => s.panels.some((p) => (p.bubbles ?? []).some((b) => b.line !== undefined))).length
const mustLine = wordSentences.filter(mustSayLines).length
// task 6c stage 4: every HSK 1 word has its scene
const sceneWordIds = new Set(scenes.map((s) => s.wordId))
const withoutScene = words.filter((w) => !sceneWordIds.has(w.id))
for (const w of withoutScene) errors.push(`${w.id}: no scene`)

// task 6c stage 5: Tahap 0 — 4 greeting scenes (B0-...) say their dialog, and every number / greeting / radical links
// to a scene that exists and says the highlighted character
const basicsScenes = readRoot<ScenesFile>('data/basics/scenes.json').scenes
const basicsDialogs = readRoot<BasicsDialogsFile>('data/basics/scene-dialogs.json')
errors.push(...checkAllSceneLines(basicsScenes, basicsDialogs.entries).map((e) => `Tahap 0: ${e}`))
const basicsSceneIds = new Set(basicsScenes.map((s) => s.wordId))
for (const e of basicsDialogs.entries) if (!basicsSceneIds.has(e.wordId)) errors.push(`Tahap 0: ${e.wordId} ${e.hanzi} has a dialog but no scene`)
for (const s of basicsScenes) if (!basicsDialogs.entries.some((e) => e.wordId === s.wordId)) errors.push(`Tahap 0: scene ${s.wordId} has no dialog`)
const links = readRoot<SceneLinksFile>('data/basics/scene-links.json')
const sceneIndexIds = new Set(Object.keys(readRoot<{ scenes: Record<string, unknown> }>('public/art/scenes/index.json').scenes))
errors.push(
  ...checkSceneLinks(links, readRoot<BasicsData>('data/basics/basics.json'), sceneIndexIds, readRoot<SceneLinesFile>('public/data/basics/scene-lines.json')).map(
    (e) => `Tahap 0 scene link: ${e}`,
  ),
)

const counts = countByType(visuals.items ?? [])
console.log(`visuals.json: ${visuals.items?.length ?? 0} items for ${words.length} words`)
for (const [type, n] of Object.entries(counts)) console.log(`  ${type.padEnd(8)} ${n}`)
const pairs = (visuals.items ?? []).filter((it) => it.pairWordId).length
const props = new Set((visuals.items ?? []).flatMap((it) => it.props)).size
console.log(`  with pairWordId: ${pairs}, distinct props: ${props}`)
console.log(`scenes.json: ${words.length - withoutScene.length} of ${words.length} words have a scene`)
console.log(`scenes.json: ${lineScenes} of ${scenes.length} scenes say their sentence / dialog line by line (${mustLine} must: old scenes + units ${SCENE_UNITS_DONE[0]}–${SCENE_UNITS_DONE.at(-1)})`)
console.log(
  `Tahap 0: ${basicsScenes.length} greeting scenes; links: ${links.numbers.length} numbers, ${links.greetings.length} greetings, ${links.radicals.length} radicals`,
)

if (errors.length) {
  console.error(`\n${errors.length} problem(s):`)
  for (const e of errors) console.error(`  - ${e}`)
  process.exit(1)
}
console.log('OK')
