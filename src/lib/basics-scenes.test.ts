/// <reference types="node" />
import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import basicsRaw from '../../data/basics/basics.json'
import dialogsRaw from '../../data/basics/scene-dialogs.json'
import linksRaw from '../../data/basics/scene-links.json'
import speakersFile from '../../data/hsk1/dialogs-natural.json'
import sceneIndex from '../../public/art/scenes/index.json'
import linesRaw from '../../public/data/basics/scene-lines.json'
import type { BasicsData } from './basics'
import {
  buildSceneLines,
  checkSceneLinks,
  phraseLink,
  radicalLink,
  sceneTexts,
  type BasicsDialogsFile,
  type SceneLinesFile,
  type SceneLinksFile,
} from './basics-scenes'
import type { Speaker, UnitData } from './lesson-types'

const basics = basicsRaw as unknown as BasicsData
const links = linksRaw as SceneLinksFile
const dialogs = dialogsRaw as unknown as BasicsDialogsFile
const lines = linesRaw as unknown as SceneLinesFile
const sceneIds = new Set(Object.keys(sceneIndex.scenes))
const unitFiles = import.meta.glob('../../public/data/hsk1/units/*.json', { eager: true, import: 'default' }) as Record<string, UnitData>
const units = Object.keys(unitFiles)
  .sort()
  .map((k) => unitFiles[k])
const speakers = speakersFile.speakers as Record<string, Speaker>

describe('Tahap 0 scene links (task 6c stage 5)', () => {
  it('gives 10/10 numbers, 10/10 greetings and 14/14 radicals a scene that exists and says the highlighted character', () => {
    expect(checkSceneLinks(links, basics, sceneIds, lines)).toEqual([])
    expect(basics.phrases.numbers.filter((n) => phraseLink(links.numbers, n))).toHaveLength(10)
    expect(basics.phrases.greetings.filter((g) => phraseLink(links.greetings, g))).toHaveLength(10)
    expect(basics.radicals.items.filter((r) => radicalLink(links.radicals, r))).toHaveLength(14)
  })

  it('uses the HSK 1 word scene for numbers and the 6 word greetings, and the 4 new B0 scenes for the others', () => {
    const b0 = links.greetings.filter((l) => l.sceneId.startsWith('B0-')).map((l) => l.hanzi)
    expect(b0.sort()).toEqual(['你们好', '您好', '早上好', '老师好'].sort())
    for (const l of [...links.numbers, ...links.greetings.filter((x) => !x.sceneId.startsWith('B0-'))]) {
      expect(l.sceneId, l.hanzi).toMatch(/^L1-\d{4}$/)
      expect(lines.scenes[l.sceneId].word, l.hanzi).toBe(l.hanzi)
    }
  })

  it('links each radical to an HSK 1 word that contains one of its example characters', () => {
    for (const l of links.radicals) {
      const r = basics.radicals.items.find((x) => x.radical === l.radical)!
      expect(r.examples.map((e) => e.hanzi), l.radical).toContain(l.hanzi)
      expect(l.word, l.radical).toContain(l.hanzi)
      expect(sceneTexts(lines.scenes[l.sceneId]).join(''), l.radical).toContain(l.hanzi)
    }
  })

  it('matches by character, so a renamed audioId keeps the link and a missing example drops only that button', () => {
    const n = basics.phrases.numbers[0]
    expect(phraseLink(links.numbers, { ...n, audioId: 'renamed' } as never)).not.toBeNull()
    expect(phraseLink(links.numbers, { hanzi: '零' })).toBeNull()
    const r = basics.radicals.items.find((x) => x.radical === '女')!
    const l = radicalLink(links.radicals, r)!
    expect(radicalLink(links.radicals, { ...r, examples: r.examples.filter((e) => e.hanzi !== l.hanzi) })).toBeNull()
    expect(radicalLink(links.radicals, { radical: '马', examples: [] })).toBeNull()
  })

  it('reports a link to a missing scene, a missing item and a character the scene does not say', () => {
    const broken = structuredClone(links)
    broken.numbers[0].sceneId = 'L1-9999'
    broken.greetings.pop()
    broken.radicals[0].hanzi = '他'
    const errors = checkSceneLinks(broken, basics, sceneIds, lines).join('\n')
    expect(errors).toContain('no scene in public/art/scenes/index.json')
    expect(errors).toContain('not in public/data/basics/scene-lines.json')
    expect(errors).toContain('greeting 再见: no scene link')
    expect(errors).toContain('is not in the scene')
  })
})

describe('public/data/basics/scene-lines.json', () => {
  it('matches a rebuild from the links, the dialogs and the unit files (npm run build:basics-scenes)', () => {
    const committed = readFileSync(new URL('../../public/data/basics/scene-lines.json', import.meta.url), 'utf8')
    expect(buildSceneLines(links, dialogs, units, speakers)).toBe(committed)
  })

  it('has the sentence / dialog of every linked scene and its speakers, nothing else', () => {
    const ids = new Set([...links.numbers, ...links.greetings, ...links.radicals].map((l) => l.sceneId))
    expect(Object.keys(lines.scenes).sort()).toEqual([...ids].sort())
    for (const [id, s] of Object.entries(lines.scenes)) {
      for (const who of [s.sentence.speaker, ...(s.dialog?.lines.map((l) => l.who) ?? [])]) if (who) expect(lines.speakers[who], `${id} ${who}`).toBeTruthy()
    }
  })

  it('throws on a link to a word without a scene sentence', () => {
    const bad = structuredClone(links)
    bad.numbers[0].sceneId = 'L1-9999'
    expect(() => buildSceneLines(bad, dialogs, units, speakers)).toThrow('no such word')
  })
})
