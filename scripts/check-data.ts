// Link check of the learning data.
//
//   npm run check:data
//
// Every word / unit id in units, sentences, casual, dialogs, visuals, scenes and public/data/hsk1 must exist,
// every word is in exactly one unit, and the files built from the data agree. Exits with code 1 on any problem.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { checkDataLinks, type DataSet } from '../src/lib/data-links.ts'
import { buildOutputs, checkPinyin, reviewGate, segmentText, type ReviewFile } from '../src/lib/word-sentences.ts'
import { buildSceneLines, MAX_OUTSIDE_PER_BASICS_LINE, type BasicsDialogsFile, type SceneLinksFile } from '../src/lib/basics-scenes.ts'
import type { Speaker, UnitData } from '../src/lib/lesson-types.ts'
import { buildMiniLessons, checkMiniLessons, formatMiniLessons, type MiniLessonsFile, type MiniLessonsInput } from '../src/lib/mini-lessons.ts'
import { buildBasicsBank, checkBasicsBank, type BasicsBankFile } from '../src/lib/basics-bank.ts'
import { bankStats, buildQuestionBank, checkQuestionBank, formatQuestionBank, type QuestionBankFile } from '../src/lib/question-bank.ts'
import { BASICS_BANK, bankUrl, HSK1_BANK, loadBankInput, loadBasicsBankInput } from './question-bank-input.ts'
import { checkCheckerWeak, checkSyllables, type SyllablesFile } from '../src/lib/syllables.ts'
import { checkBasicsMissions, type BasicsMissionsFile, type CultureTipsFile } from '../src/lib/basics-missions.ts'
import { audioFileMap } from '../src/lib/basics-audio-files.ts'
import type { BasicsData } from '../src/lib/basics.ts'
import { fileUrl, loadWordSentencesInput, WORD_SENTENCES, WORD_SENTENCES_REPORT, WORD_SENTENCES_REVIEW } from './word-sentences-input.ts'

const root = new URL('..', import.meta.url)
const read = <T>(path: string): T => JSON.parse(readFileSync(new URL(path, root), 'utf8')) as T
const hsk1 = <T>(name: string): T => read<T>(`data/hsk1/${name}`)
const names = (dir: string, ext: string) => readdirSync(new URL(dir, root)).filter((n) => n.endsWith(ext)).map((n) => n.slice(0, -ext.length))

const lessonUnits: DataSet['lessonUnits'] = {}
for (const id of names('public/data/hsk1/units/', '.json')) lessonUnits[id] = read(`public/data/hsk1/units/${id}.json`)

const data: DataSet = {
  words: hsk1('words.json'),
  units: hsk1<{ units: DataSet['units'] }>('units.json').units,
  sentences: hsk1<{ sentences: DataSet['sentences'] }>('sentences.json').sentences,
  casual: hsk1<{ items: DataSet['casual'] }>('casual.json').items,
  dialogs: hsk1<{ dialogs: DataSet['dialogs'] }>('dialogs.json').dialogs,
  visuals: hsk1<{ items: DataSet['visuals'] }>('visuals.json').items,
  scenes: hsk1<{ scenes: DataSet['scenes'] }>('scenes.json').scenes,
  basicsScenes: read<{ scenes: DataSet['basicsScenes'] }>('data/basics/scenes.json').scenes,
  lessonIndex: read('public/data/hsk1/index.json'),
  lessonUnits,
  sceneIndexIds: Object.keys(read<{ scenes: Record<string, unknown> }>('public/art/scenes/index.json').scenes),
  hanziChars: names('public/hanzi/', '.json'),
  preview: {
    words: read('data/hsk2-preview/words.json'),
    visuals: read<{ items: DataSet['preview']['visuals'] }>('data/hsk2-preview/visuals.json').items,
    scenes: read<{ scenes: DataSet['preview']['scenes'] }>('data/hsk2-preview/scenes.json').scenes,
  },
}

const errors = checkDataLinks(data)

// Audio freshness: audio-items.json must match the text data, and the generated audio must match audio-items.json.
{
  type AudioItem = { key: string; kind: string; text: string; voice: string; hash: string }
  const audioItems = hsk1<{ items: AudioItem[] }>('audio-items.json').items
  const textWords = hsk1<{ id: string; hanzi: string }[]>('words.json')
  const textSentences = hsk1<{ sentences: { tatoebaId: number; cmn: string }[] }>('sentences.json').sentences
  const textCasual = hsk1<{ items: { id: string; hanzi: string }[] }>('casual.json').items
  const textDialogs = hsk1<{ dialogs: { id: string; lines: { cmn: string; gender: string }[] }[] }>('dialogs.json').dialogs
  const expected: string[] = [
    ...textWords.map((w) => `word|${w.id}|${w.hanzi}|P3`),
    ...textWords.map((w) => `word-slow|${w.id}|${w.hanzi}|P3`),
    ...textSentences.map((s) => `sentence|${s.tatoebaId}|${s.cmn}|P3`),
    ...textCasual.map((c) => `casual|${c.id}|${c.hanzi}|P3`),
    ...textCasual.map((c) => `casual-slow|${c.id}|${c.hanzi}|P3`),
    ...textDialogs.flatMap((d) =>
      d.lines.map((l, n) => `dialog|${d.id}-${String(n + 1).padStart(2, '0')}|${l.cmn}|${l.gender === 'male' ? 'L3' : 'P3'}`),
    ),
  ]
  // Word-scene lines (task 6c stage 3, same rule as scripts/tts-hsk1/hsk1_items.py add_scene_lines): sentence + dialog
  // lines of data/hsk1/word-sentences.json then data/basics/scene-dialogs.json; voice from the speaker's gender
  // (dialogs-natural.json, as WordScene); a text + voice pair that already has an item is skipped.
  {
    type SceneEntry = { wordId: string; sentence: { hanzi: string; speaker: string | null }; dialog: { lines: { who: string; hanzi: string }[] } | null }
    const genders = hsk1<{ speakers: Record<string, { gender: string }> }>('dialogs-natural.json').speakers
    const have = new Set(expected.filter((e) => !e.startsWith('word-slow|') && !e.startsWith('casual-slow|')).map((e) => e.split('|').slice(2).join('|')))
    const scenes = [
      ...(existsSync(fileUrl(WORD_SENTENCES)) ? read<{ entries: SceneEntry[] }>(WORD_SENTENCES).entries : []),
      ...read<{ entries: SceneEntry[] }>('data/basics/scene-dialogs.json').entries,
    ]
    for (const e of scenes) {
      const lines = [{ part: 's', who: e.sentence.speaker, hanzi: e.sentence.hanzi }, ...(e.dialog?.lines ?? []).map((l, n) => ({ part: `d${String(n + 1).padStart(2, '0')}`, who: l.who, hanzi: l.hanzi }))]
      for (const l of lines) {
        const voice = l.who && genders[l.who]?.gender === 'male' ? 'L3' : 'P3'
        if (have.has(`${l.hanzi}|${voice}`)) continue
        have.add(`${l.hanzi}|${voice}`)
        expected.push(`scene|${e.wordId}-${l.part}|${l.hanzi}|${voice}`)
      }
    }
  }
  const actual = audioItems.map((i) => `${i.kind}|${i.key.slice(i.kind.length + 1)}|${i.text}|${i.voice}`)
  if (JSON.stringify(expected) !== JSON.stringify(actual)) {
    errors.push('data/hsk1/audio-items.json is out of date with words/sentences/casual/dialogs: run `python3 scripts/tts-hsk1/hsk1_items.py` and commit, then run the "Build HSK 1 audio" workflow')
  } else if (existsSync(new URL('public/audio/hsk1/manifest.json', root))) {
    const manifest = read<{ files: Record<string, { hash: string; path: string }> }>('public/audio/hsk1/manifest.json')
    const stale = audioItems.filter((i) => manifest.files[i.key]?.hash !== i.hash)
    if (stale.length > 0) {
      errors.push(`${stale.length} audio file(s) are stale or missing (data or settings changed without regenerating audio, e.g. ${stale.slice(0, 3).map((i) => i.key).join(', ')}): run the "Build HSK 1 audio" workflow`)
    }
    for (const [key, e] of Object.entries(manifest.files)) {
      const f = new URL(`public/audio/hsk1/${e.path}`, root)
      if (!existsSync(f) || statSync(f).size <= 1024) errors.push(`audio file missing or too small: ${key} (${e.path})`)
    }
  }
}
// Word sentences (task 6c): only once the merged file exists. Must equal a rebuild from the drafts, have no
// validation errors, and pass the review gate.
if (existsSync(fileUrl(WORD_SENTENCES))) {
  const { ctx, drafts } = loadWordSentencesInput()
  const { result, json, report } = buildOutputs(drafts, ctx)
  if (readFileSync(fileUrl(WORD_SENTENCES), 'utf8') !== json || !existsSync(fileUrl(WORD_SENTENCES_REPORT)) || readFileSync(fileUrl(WORD_SENTENCES_REPORT), 'utf8') !== report) {
    errors.push(`${WORD_SENTENCES} or its report is out of date with data/hsk1/word-sentences/*.json: run \`npm run build:word-sentences\``)
  }
  for (const p of result.problems.filter((x) => x.level === 'error')) errors.push(`word-sentences ${p.unit} ${p.wordId}: ${p.message}`)
  const review = existsSync(fileUrl(WORD_SENTENCES_REVIEW)) ? read<ReviewFile>(WORD_SENTENCES_REVIEW) : null
  errors.push(...reviewGate(result.file.entries, review))
  console.log(`word sentences: ${result.file.entries.length} entries checked`)
} else {
  console.log(`word sentences: ${WORD_SENTENCES} not built yet, skipped`)
}
// Tahap 0 scenes (task 6c stage 5): public/data/basics/scene-lines.json is up to date, and the 4 new greeting dialogs
// use HSK 1 words only, with at most 1 outside word per line and every outside word recorded in outsideWords.
{
  const links = read<SceneLinksFile>('data/basics/scene-links.json')
  const dialogs = read<BasicsDialogsFile>('data/basics/scene-dialogs.json')
  const unitFiles = Object.keys(lessonUnits)
    .sort()
    .map((id) => lessonUnits[id] as unknown as UnitData)
  let built = ''
  try {
    built = buildSceneLines(links, dialogs, unitFiles, hsk1<{ speakers: Record<string, Speaker> }>('dialogs-natural.json').speakers)
  } catch (e) {
    errors.push(`data/basics/scene-links.json: ${(e as Error).message}`)
  }
  const out = new URL('public/data/basics/scene-lines.json', root)
  if (built && (!existsSync(out) || readFileSync(out, 'utf8') !== built)) {
    errors.push('public/data/basics/scene-lines.json is out of date: run `npm run build:basics-scenes` (after `npm run build:lessons`)')
  }
  const { ctx } = loadWordSentencesInput()
  let lines = 0
  for (const e of dialogs.entries) {
    for (const l of e.dialog.lines) {
      lines++
      const where = `data/basics/scene-dialogs.json ${e.wordId} "${l.hanzi}"`
      const seg = segmentText(l.hanzi, ctx.lex, ctx.forms)
      const outside = seg.segments.filter((x) => x.kind === 'outside').map((x) => x.text)
      if (outside.length > MAX_OUTSIDE_PER_BASICS_LINE) errors.push(`${where}: ${outside.length} words outside HSK 1 (${outside.join(', ')}), max ${MAX_OUTSIDE_PER_BASICS_LINE}`)
      if ([...outside].sort().join() !== [...l.outsideWords].sort().join()) errors.push(`${where}: outsideWords ${JSON.stringify(l.outsideWords)} but the line has ${JSON.stringify(outside)}`)
      for (const issue of checkPinyin(l.pinyin, seg, ctx.words)) if (issue.level === 'error') errors.push(`${where}: pinyin ${issue.message}`)
      if (!ctx.speakers[l.who]) errors.push(`${where}: unknown speaker ${l.who}`)
    }
  }
  console.log(`Tahap 0 scenes: ${dialogs.entries.length} greeting dialogs (${lines} lines) checked, scene-lines.json ${built ? 'rebuilt and compared' : 'not built'}`)
}
// Tabel suku kata Tahap 0 (task 0c stage C): 395-415 suku kata unik, terurai benar menjadi awalan x akhiran, dan tiap audioId
// ada di manifest audio atau tercatat di audio-issues.json.
{
  const basics = read<BasicsData>('data/basics/basics.json')
  const syl = read<SyllablesFile>('data/basics/syllables.json')
  const manifestFiles = existsSync(new URL('public/audio/basics/manifest.json', root)) ? Object.keys(read<{ files: Record<string, unknown> }>('public/audio/basics/manifest.json').files) : []
  const issues = read<{ items: { audioId: string }[] }>('data/basics/audio-issues.json').items.map((i) => i.audioId)
  errors.push(...checkSyllables(syl, basics.pinyin.initials.map((i) => i.sound), basics.pinyin.finals.map((f) => f.sound), new Set(manifestFiles), new Set(issues)))
  if (existsSync(new URL('public/audio/basics/manifest.json', root))) errors.push(...checkCheckerWeak(read<{ files: Record<string, unknown> }>('public/audio/basics/manifest.json').files))
  console.log(`syllables: ${syl.syllables.length} suku kata checked (${basics.pinyin.finals.length} akhiran, ${basics.pinyin.initials.length} awalan)`)
}
// 8 Misi Mini Tahap 0 & 21 Tips Budaya HSK 1
{
  const missions = read<BasicsMissionsFile>('data/basics/missions.json')
  const manifestRaw = read<unknown>('public/audio/basics/manifest.json')
  const playableIds = new Set(audioFileMap(manifestRaw).keys())
  errors.push(...checkBasicsMissions(missions, playableIds))
  const tips = read<CultureTipsFile>('data/hsk1/culture-tips.json')
  for (const u of data.units) {
    const tip = tips.tips[u.id]
    if (!tip || !tip.title.id.trim() || !tip.title.en.trim() || !tip.body.id.trim() || !tip.body.en.trim()) {
      errors.push(`data/hsk1/culture-tips.json: tip untuk ${u.id} tidak lengkap`)
    }
  }
  console.log(`Tahap 0 missions: ${missions.missions.length} missions checked; culture tips: ${Object.keys(tips.tips).length} units checked`)
}
// Pelajaran kecil (task 11): tiap kata tepat satu pelajaran milik unitnya, 3-5 pelajaran per unit, 3-4 kata, dan file
// sama dengan hasil build ulang (unit `manual` disalin apa adanya).
{
  const text = readFileSync(new URL('data/hsk1/mini-lessons.json', root), 'utf8')
  const file = JSON.parse(text) as MiniLessonsFile
  const visuals = hsk1<{ items: MiniLessonsInput['visuals'] }>('visuals.json').items
  errors.push(...checkMiniLessons(file, data.units, data.words.map((w) => w.id)))
  if (formatMiniLessons(buildMiniLessons({ units: data.units, words: data.words, visuals, existing: file }).file) !== text) {
    errors.push('data/hsk1/mini-lessons.json is out of date: run `npm run build:mini-lessons`')
  }
  console.log(`mini lessons: ${file.lessons.length} lessons checked`)
}
// Bank soal ujian (task 11 stage C): >= 40 soal per unit, jawaban unik, tanpa pilihan kembar, tanpa kebocoran, id unik,
// dan file sama dengan hasil build ulang (id & pengecoh stabil). Sama untuk bank Tahap 0.
{
  const stale = (path: string) => `${path} is missing or out of date: run \`npm run build:question-bank\` (after \`npm run build:lessons\`)`
  const input = loadBankInput()
  const bank = buildQuestionBank(input)
  const text = existsSync(bankUrl(HSK1_BANK)) ? readFileSync(bankUrl(HSK1_BANK), 'utf8') : ''
  if (text !== formatQuestionBank(bank)) errors.push(stale(HSK1_BANK))
  if (text) errors.push(...checkQuestionBank(JSON.parse(text) as QuestionBankFile, input))
  const counts = Object.values(bankStats(bank).perUnit)
  console.log(`question bank: ${bank.questions.length} questions, ${Math.min(...counts)}-${Math.max(...counts)} per unit`)

  const b = loadBasicsBankInput()
  const basics = buildBasicsBank(b.data, b.hasAudio)
  const btext = existsSync(bankUrl(BASICS_BANK)) ? readFileSync(bankUrl(BASICS_BANK), 'utf8') : ''
  if (btext !== formatQuestionBank(basics)) errors.push(stale(BASICS_BANK))
  if (btext) errors.push(...checkBasicsBank(JSON.parse(btext) as BasicsBankFile, b.hasAudio))
  console.log(`Tahap 0 question bank: ${basics.questions.length} questions`)
}
console.log(
  `words ${data.words.length}, units ${data.units.length}, sentences ${data.sentences.length}, casual ${data.casual.length}, dialogs ${data.dialogs.length}, visuals ${data.visuals.length}, scenes ${data.scenes.length}, HSK 2 preview words ${data.preview.words.length}`,
)
if (errors.length > 0) {
  console.error(`\n${errors.length} problem(s):`)
  for (const e of errors) console.error(`  - ${e}`)
  process.exit(1)
}
console.log('OK: all ids and links are fine')
