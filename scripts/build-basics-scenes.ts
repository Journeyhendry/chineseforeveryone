// Task 6c stage 5: kalimat/dialog untuk adegan Tahap 0 (angka, salam, radikal).
//
//   npm run build:basics-scenes   (sesudah npm run build:lessons)
//
// Membaca data/basics/scene-links.json + data/basics/scene-dialogs.json + public/data/hsk1/units/*.json dan menulis
// public/data/basics/scene-lines.json (dimuat UI hanya saat adegan dibuka). Deterministik; aturannya di
// src/lib/basics-scenes.ts.
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { buildSceneLines, type BasicsDialogsFile, type SceneLinksFile } from '../src/lib/basics-scenes.ts'
import type { Speaker, UnitData } from '../src/lib/lesson-types.ts'

const root = new URL('..', import.meta.url)
const read = <T>(path: string): T => JSON.parse(readFileSync(new URL(path, root), 'utf8')) as T

const units = readdirSync(new URL('public/data/hsk1/units/', root))
  .filter((n) => n.endsWith('.json'))
  .sort()
  .map((n) => read<UnitData>(`public/data/hsk1/units/${n}`))
const text = buildSceneLines(
  read<SceneLinksFile>('data/basics/scene-links.json'),
  read<BasicsDialogsFile>('data/basics/scene-dialogs.json'),
  units,
  read<{ speakers: Record<string, Speaker> }>('data/hsk1/dialogs-natural.json').speakers,
)
mkdirSync(new URL('public/data/basics/', root), { recursive: true })
writeFileSync(new URL('public/data/basics/scene-lines.json', root), text)
const n = Object.keys((JSON.parse(text) as { scenes: object }).scenes).length
console.log(`wrote public/data/basics/scene-lines.json: ${n} scenes, ${(Buffer.byteLength(text) / 1024).toFixed(1)} KB`)
