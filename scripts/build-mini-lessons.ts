// Membangun pelajaran kecil per unit (task 11).
//
//   npm run build:mini-lessons
//
// Membaca data/hsk1/{units,words,visuals}.json dan menulis data/hsk1/mini-lessons.json. Deterministik; aturannya ada
// di src/lib/mini-lessons.ts. Unit yang salah satu pelajarannya bertanda `"manual": true` tidak ditimpa.
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { buildMiniLessons, checkMiniLessons, formatMiniLessons, type MiniLessonsFile, type MiniLessonsInput } from '../src/lib/mini-lessons.ts'

const root = new URL('..', import.meta.url)
const read = <T>(name: string): T => JSON.parse(readFileSync(new URL(`data/hsk1/${name}`, root), 'utf8')) as T
const out = new URL('data/hsk1/mini-lessons.json', root)

const input: MiniLessonsInput = {
  units: read<{ units: MiniLessonsInput['units'] }>('units.json').units,
  words: read('words.json'),
  visuals: read<{ items: MiniLessonsInput['visuals'] }>('visuals.json').items,
  existing: existsSync(out) ? (JSON.parse(readFileSync(out, 'utf8')) as MiniLessonsFile) : null,
}
const { file, pairsKept } = buildMiniLessons(input)
const errors = checkMiniLessons(file, input.units, input.words.map((w) => w.id))
if (errors.length > 0) {
  for (const e of errors) console.error(`  - ${e}`)
  process.exit(1)
}
writeFileSync(out, formatMiniLessons(file))
for (const u of input.units) {
  const sizes = file.lessons.filter((l) => l.unitId === u.id).map((l) => l.words.length)
  console.log(`${u.id}: ${u.words.length} kata -> ${sizes.join('+')}`)
}
console.log(`pasangan satu pelajaran (${pairsKept.length}): ${pairsKept.join(', ')}`)
for (const n of file.notes) console.log(`catatan: ${n}`)
console.log(`wrote ${file.lessons.length} lessons to data/hsk1/mini-lessons.json`)
