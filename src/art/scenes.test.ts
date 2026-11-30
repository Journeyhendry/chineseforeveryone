import { describe, expect, it } from 'vitest'
import scenesData from '../../data/hsk1/scenes.json'
import previewScenes from '../../data/hsk2-preview/scenes.json'
import basicsScenesData from '../../data/basics/scenes.json'
import basicsDialogsData from '../../data/basics/scene-dialogs.json'
import unitsData from '../../data/hsk1/units.json'
import wordsData from '../../data/hsk1/words.json'
import wordSentencesData from '../../data/hsk1/word-sentences.json'
import { checkAllSceneLines, LINE_FITS, mustSayLines, SCENE_UNITS_DONE, type SceneLinesEntry } from '../lib/scene-lines.ts'
import { CHARACTERS, EXPRESSIONS, SCENE_EXTRAS, INK, POSE_IDS, SCENE_EXPRESSIONS, VIEWS } from './characters/index.ts'
import {
  ACT_TARGETS,
  BACKGROUND_IDS,
  buildScenes,
  PLAY_PRESETS,
  PROP_IDS,
  PROP_ROLES,
  SCENE_H,
  SCENE_VIEWBOX,
  SCENE_W,
  type SceneIndex,
  type ScenesFile,
} from './scenes/index.ts'
import { checkXml } from './xml-check.ts'

const data = scenesData as ScenesFile
const units = (unitsData as { units: { id: string; words: string[] }[] }).units
const words = new Map((wordsData as { id: string; hanzi: string }[]).map((w) => [w.id, w]))

const committed = Object.fromEntries(
  Object.entries(import.meta.glob('../../public/art/scenes/*.{svg,json}', { query: '?raw', import: 'default', eager: true }) as Record<string, string>).map(
    ([path, text]) => [path.replace('../../public/art/scenes/', ''), text],
  ),
)
const preview = previewScenes as ScenesFile
// task 6c stage 5: Tahap 0 greeting scenes (ids B0-...), built into the same folder and index after the HSK 1 scenes
const basics = basicsScenesData as ScenesFile
const allScenes = [...data.scenes, ...basics.scenes]
const built = buildScenes({ version: 1, scenes: allScenes })
const previewBuilt = buildScenes(preview)
const svgFiles = [...built].filter(([path]) => path.endsWith('.svg'))
const KB = 1024

/** Number shown by counting words (零 = nothing to count). */
const NUMBERS: Record<string, number> = { 零: 0, 一: 1, 二: 2, 两: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9, 十: 10 }
// task 6c: in these sentences the number is a floor (二楼), an age (八十岁) or a clock time (九点, 十点零五分),
// so nothing is counted; a digit badge, the cake candle or the clock shows the number instead
const NOT_COUNTED = new Set(['二', '八', '九', '零'])

describe('scenes.json', () => {
  it('has at most one scene per HSK 1 word, listed in unit order with the unit the word is in now', () => {
    const sceneWords = new Set(data.scenes.map((s) => s.wordId))
    expect(sceneWords.size).toBe(data.scenes.length)
    const expected = units.flatMap((u) => u.words.filter((w) => sceneWords.has(w)).map((w) => ({ unitId: u.id, wordId: w })))
    expect(data.version).toBe(1)
    expect(data.scenes.map((s) => ({ unitId: s.unitId, wordId: s.wordId }))).toEqual(expected)
  })

  it('keeps the scenes of the 2021 words that are not in the 300 words in data/hsk2-preview/scenes.json', () => {
    const hsk1 = new Set(words.keys())
    for (const s of data.scenes) expect(hsk1.has(s.wordId), s.wordId).toBe(true)
    for (const s of preview.scenes) expect(hsk1.has(s.wordId), `preview ${s.wordId}`).toBe(false)
    expect(preview.scenes).toHaveLength(12)
  })

  it('matches words.json and has a bilingual alt text', () => {
    for (const s of data.scenes) {
      expect(s.hanzi, s.wordId).toBe(words.get(s.wordId)?.hanzi)
      expect(s.alt.id.trim().length, s.wordId).toBeGreaterThan(10)
      expect(s.alt.en.trim().length, s.wordId).toBeGreaterThan(10)
      expect(['object', 'action', 'pair', 'count', 'position', 'comic']).toContain(s.type)
    }
  })

  it('only uses known characters, poses, props, backgrounds and presets', () => {
    const charIds = [...CHARACTERS, ...SCENE_EXTRAS].map((c) => c.id)
    for (const s of allScenes) {
      const where = `${s.wordId} ${s.hanzi}`
      expect(BACKGROUND_IDS, where).toContain(s.background)
      expect(PLAY_PRESETS, where).toContain(s.play)
      expect([1, 2], where).toContain(s.panels.length)
      for (const p of s.panels) {
        if (p.background) expect(BACKGROUND_IDS, where).toContain(p.background)
        for (const c of p.characters) {
          expect(charIds, where).toContain(c.id)
          if (c.pose) expect(POSE_IDS, where).toContain(c.pose)
          if (c.expression) expect(['neutral', ...EXPRESSIONS, ...SCENE_EXPRESSIONS], where).toContain(c.expression)
          if (c.view) expect(VIEWS, where).toContain(c.view)
          if (c.act) expect(ACT_TARGETS, where).toContain(c.act)
          for (const r of c.roles ?? []) expect(PROP_ROLES, where).toContain(r)
        }
        for (const pr of p.props) {
          expect(PROP_IDS, where).toContain(pr.id)
          for (const r of pr.roles ?? []) expect(PROP_ROLES, where).toContain(r)
          if (pr.hold) expect(p.characters[pr.hold[0]], `${where} hold`).toBeTruthy()
        }
        for (const b of p.bubbles ?? []) if (b.from !== undefined) expect(p.characters[b.from], `${where} bubble`).toBeTruthy()
      }
    }
  })

  it('keeps every position inside the 480x360 viewBox', () => {
    for (const s of allScenes) {
      for (const p of s.panels) {
        for (const c of p.characters) {
          expect(c.x, s.wordId).toBeGreaterThanOrEqual(0)
          expect(c.x, s.wordId).toBeLessThanOrEqual(SCENE_W)
          expect(c.y ?? 336, s.wordId).toBeLessThanOrEqual(SCENE_H)
        }
        for (const pr of p.props) {
          if (pr.hold) continue
          expect(pr.x, `${s.wordId} ${pr.id}`).toBeGreaterThanOrEqual(0)
          expect(pr.x, `${s.wordId} ${pr.id}`).toBeLessThanOrEqual(SCENE_W)
          expect(pr.y, `${s.wordId} ${pr.id}`).toBeGreaterThanOrEqual(0)
          expect(pr.y, `${s.wordId} ${pr.id}`).toBeLessThanOrEqual(SCENE_H)
        }
        for (const b of p.bubbles ?? []) {
          expect(b.x >= 0 && b.y >= 0 && b.x + b.w <= SCENE_W && b.y + b.h <= SCENE_H, `${s.wordId} bubble`).toBe(true)
        }
      }
    }
  })

  it('shows exactly the right number of things for number words', () => {
    for (const s of data.scenes) {
      if (!(s.hanzi in NUMBERS)) continue
      if (NOT_COUNTED.has(s.hanzi)) {
        const shown = s.panels.flatMap((p) => p.props).some((p) => (p.value ?? '').includes(String(NUMBERS[s.hanzi])))
        expect(shown, `${s.hanzi} shows its number`).toBe(true)
        continue
      }
      const counted = s.panels.flatMap((p) => p.props).reduce((n, p) => n + (p.count ?? 0), 0)
      expect(counted, `${s.hanzi}`).toBe(NUMBERS[s.hanzi])
      const digit = s.panels.flatMap((p) => p.props).find((p) => p.id === 'digit')
      expect(digit?.value, `${s.hanzi} digit`).toBe(String(NUMBERS[s.hanzi]))
    }
  })

  it('puts the learned word, highlighted, in a balloon of every comic scene', () => {
    for (const s of allScenes) {
      const bubbles = s.panels.flatMap((p) => p.bubbles ?? [])
      for (const b of bubbles) {
        if (b.highlight) expect(b.text, `${s.hanzi}`).toContain(s.hanzi)
        if (b.text) expect(b.text, s.hanzi).not.toMatch(/[A-Za-z]/)
      }
      if (s.type === 'comic') expect(bubbles.some((b) => b.highlight), s.hanzi).toBe(true)
    }
  })
})

describe('task 6c: balloons say the sentence / dialog of the word', () => {
  const entries = (wordSentencesData as { entries: SceneLinesEntry[] }).entries

  it('every scene says its sentence or dialog, line by line, without covering a face', () => {
    expect(checkAllSceneLines(data.scenes, entries)).toEqual([])
    const lineScenes = data.scenes.filter((s) => s.panels.some((p) => (p.bubbles ?? []).some((b) => b.line !== undefined)))
    // every scene that exists is line-based, and every word that must have one (old scenes + finished units) has one
    expect(lineScenes).toHaveLength(data.scenes.length)
    expect(lineScenes.length).toBeGreaterThanOrEqual(entries.filter(mustSayLines).length)
  })

  it('gives every word of the finished units (SCENE_UNITS_DONE) exactly one scene', () => {
    const done = units.filter((u) => SCENE_UNITS_DONE.includes(u.id))
    expect(done.map((u) => u.id)).toEqual([...SCENE_UNITS_DONE])
    for (const u of done) {
      for (const w of u.words) expect(data.scenes.filter((s) => s.wordId === w), `${u.id} ${words.get(w)?.hanzi}`).toHaveLength(1)
    }
    // scenes exist only for finished units (a unit is added to SCENE_UNITS_DONE when all its scenes are drawn)
    for (const s of data.scenes) expect(SCENE_UNITS_DONE, `${s.wordId} ${s.hanzi}`).toContain(s.unitId)
    expect(data.scenes).toHaveLength(done.reduce((n, u) => n + u.words.length, 0))
  })

  it('gives all 300 HSK 1 words a scene that says its sentence / dialog (stage 4 complete)', () => {
    expect(SCENE_UNITS_DONE).toEqual(units.map((u) => u.id))
    expect(words.size).toBe(300)
    const sceneIds = new Set(data.scenes.map((s) => s.wordId))
    expect([...words.keys()].filter((id) => !sceneIds.has(id))).toEqual([])
    expect(data.scenes).toHaveLength(300)
  })

  it('catches a finished-unit word without a scene', () => {
    const e = entries.find((x) => x.scene.fit === 'new' && SCENE_UNITS_DONE.includes(x.unit))!
    expect(e).toBeTruthy()
    const errors = checkAllSceneLines(data.scenes.filter((s) => s.wordId !== e.wordId), entries)
    expect(errors.join('\n')).toContain(`${e.wordId} (${e.unit}): fit new but no scene`)
  })

  it('catches a balloon too small for its text', () => {
    const e = entries.find((x) => !x.dialog && SCENE_UNITS_DONE.includes(x.unit))!
    const scene = structuredClone(data.scenes.find((s) => s.wordId === e.wordId)!)
    const b = scene.panels.flatMap((p) => p.bubbles ?? [])[0]
    b.w = 24
    expect(checkAllSceneLines([scene], [e]).join('\n')).toContain('too small')
  })

  it('writes line and speaker into index.json so the app can play the lines one by one', () => {
    const index = JSON.parse(built.get('index.json') as string) as SceneIndex
    const dialog = entries.find((e) => e.dialog && LINE_FITS.includes(e.scene.fit))!
    const bubbles = index.scenes[dialog.wordId].bubbles
    expect(bubbles.every((b) => b.line !== undefined)).toBe(true)
    expect(new Set(bubbles.map((b) => b.line)).size).toBe(dialog.dialog!.lines.length)
    const svg = built.get(`${dialog.wordId}.svg`) as string
    for (const b of bubbles) {
      expect(svg).toContain(`line-${b.line}`)
      if (b.char !== undefined) expect(svg).toContain(`c-${b.char} `)
    }
  })

  it('catches a balloon whose text is not the sentence', () => {
    const e = entries.find((x) => !x.dialog && LINE_FITS.includes(x.scene.fit))!
    const scene = structuredClone(data.scenes.find((s) => s.wordId === e.wordId)!)
    const b = scene.panels.flatMap((p) => p.bubbles ?? [])[0]
    b.text = `${b.text}了`
    expect(checkAllSceneLines([scene], [e]).join('\n')).toContain('expected')
  })
})

describe('task 6c stage 5: Tahap 0 greeting scenes (data/basics/scenes.json)', () => {
  const entries = (basicsDialogsData as { entries: (SceneLinesEntry & { hanzi: string })[] }).entries

  it('draws the 4 greetings that are not word entries, each with a 2–3 line dialog', () => {
    expect(basics.version).toBe(1)
    expect(basics.scenes.map((s) => s.hanzi).sort()).toEqual(['你们好', '您好', '早上好', '老师好'].sort())
    expect(entries.map((e) => e.wordId)).toEqual(basics.scenes.map((s) => s.wordId))
    for (const s of basics.scenes) {
      expect(s.wordId, s.hanzi).toMatch(/^B0-[a-z]+$/)
      expect(words.has(s.wordId), s.wordId).toBe(false)
      expect(s.unitId, s.wordId).toBe('basics')
      expect(s.alt.id.trim().length, s.wordId).toBeGreaterThan(10)
      expect(s.alt.en.trim().length, s.wordId).toBeGreaterThan(10)
      const e = entries.find((x) => x.wordId === s.wordId)!
      expect(e.hanzi).toBe(s.hanzi)
      expect(e.dialog!.lines.length, s.hanzi).toBeGreaterThanOrEqual(2)
      expect(e.dialog!.lines.length, s.hanzi).toBeLessThanOrEqual(3)
      // the greeting itself is said (and highlighted) in the first line
      expect(e.dialog!.lines[0].hanzi, s.hanzi).toContain(s.hanzi)
      expect(e.sentence.hanzi).toBe(e.dialog!.lines[0].hanzi)
    }
  })

  it('balloons say the dialog line by line, point at the speaker, fit their text and cover no face', () => {
    expect(checkAllSceneLines(basics.scenes, entries)).toEqual([])
    for (const s of basics.scenes) {
      const lined = s.panels.flatMap((p) => p.bubbles ?? []).filter((b) => b.line !== undefined)
      const e = entries.find((x) => x.wordId === s.wordId)!
      expect(new Set(lined.map((b) => b.line)).size, s.hanzi).toBe(e.dialog!.lines.length)
      // every speaker is drawn, so every balloon has a tail
      for (const b of lined) expect(b.from, `${s.hanzi} line ${b.line}`).toBeTypeOf('number')
    }
  })

  it('catches a Tahap 0 balloon that covers a face or says another text', () => {
    const scene = structuredClone(basics.scenes[0])
    const b = scene.panels[0].bubbles![0]
    b.text = '你好！'
    b.y = 150
    const errors = checkAllSceneLines([scene], entries).join('\n')
    expect(errors).toContain('expected')
    expect(errors).toContain('covers the face')
  })
})

describe('build-scenes', () => {
  it('is deterministic and matches the committed files (run npm run build:scenes)', () => {
    expect([...buildScenes({ version: 1, scenes: allScenes })]).toEqual([...built])
    // the SVG files of the HSK 2 preview scenes stay in the same folder (they are not in index.json)
    const expected = new Map(built)
    for (const [path, src] of previewBuilt) if (path !== 'index.json') expected.set(path, src)
    expect(Object.keys(committed).sort()).toEqual([...expected.keys()].sort())
    for (const [path, src] of expected) expect(committed[path], path).toBe(src)
  })

  it('writes a complete index', () => {
    const index = JSON.parse(built.get('index.json') as string) as SceneIndex
    expect(index.viewBox).toBe(SCENE_VIEWBOX)
    expect(Object.keys(index.scenes)).toEqual(allScenes.map((s) => s.wordId))
    for (const s of allScenes) {
      const e = index.scenes[s.wordId]
      expect(e.file).toBe(`${s.wordId}.svg`)
      expect(built.has(e.file)).toBe(true)
      expect(e.alt).toEqual(s.alt)
      expect(e.play).toBe(s.play)
      const texts = s.panels.flatMap((p) => p.bubbles ?? []).filter((b) => b.text)
      expect(e.bubbles.map((b) => b.text)).toEqual(texts.map((b) => b.text))
      for (const b of e.bubbles) {
        expect(b.x >= 0 && b.y >= 0 && b.x + b.w <= 100.01 && b.y + b.h <= 100.01).toBe(true)
      }
    }
  })
})

describe('scene SVG files', () => {
  const FORBIDDEN = ['style', 'script', 'image', 'foreignObject', 'filter', 'linearGradient', 'radialGradient', 'iframe', 'clipPath', 'mask']

  it.each(svgFiles)('%s is valid, self-contained and small', (path, src) => {
    expect(checkXml(src), path).toBeNull()
    expect(src).toMatch(new RegExp(`^<svg xmlns="http://www\\.w3\\.org/2000/svg" viewBox="${SCENE_VIEWBOX}" role="img" aria-label="[^"]+">`))
    for (const tag of FORBIDDEN) expect(src, `<${tag}>`).not.toMatch(new RegExp(`<${tag}[\\s/>]`))
    expect(src).not.toMatch(/(?:xlink:)?href=/)
    expect(src).not.toMatch(/url\(|\son[a-z]+=|style=/)
    for (const m of src.matchAll(/<text\b[^>]*>([^<]*)<\/text>/g)) expect(m[1], 'text must be digits').toMatch(/^[0-9]+$/)
    const strokes = new Set([...src.matchAll(/\bstroke="([^"]*)"/g)].map((m) => m[1]))
    for (const s of strokes) expect([INK, 'none'], `stroke ${s}`).toContain(s)
    expect(new TextEncoder().encode(src).length, path).toBeLessThanOrEqual(40 * KB)
    expect(src).not.toMatch(/NaN|Infinity/)
  })

  it('marks the parts the animations use', () => {
    for (const [path, src] of svgFiles) {
      const scene = allScenes.find((s) => `${s.wordId}.svg` === path)
      if (scene?.panels.some((p) => p.characters.length)) {
        expect(src, path).toContain('class="char ')
        expect(src, path).toMatch(/class="[^"]*\beyes\b/)
      }
      if (scene?.play === 'count-up') expect(src, path).toContain('count-item')
      if (scene?.play === 'panels') expect(src, path).toContain('class="panel panel-2"')
      if (scene && ['wave', 'bow', 'nod', 'shake-head', 'beckon', 'jump', 'shrug'].includes(scene.play)) expect(src, path).toMatch(/class="[^"]*\bact\b/)
    }
  })

  it('averages 20 KB or less per scene', () => {
    const total = svgFiles.reduce((n, [, src]) => n + new TextEncoder().encode(src).length, 0)
    expect(total / svgFiles.length).toBeLessThanOrEqual(20 * KB)
  })
})

describe('tahap 2: units u01–u08', () => {
  const UNITS = ['u01', 'u02', 'u03', 'u04', 'u05', 'u06', 'u07', 'u08']
  const byHanzi = (h: string) => data.scenes.find((s) => s.hanzi === h && UNITS.includes(s.unitId))
  const FAMILY = ['家', '家人', '爸爸', '妈妈', '哥哥', '姐姐', '弟弟', '妹妹', '儿子', '女儿']
  const XIAO = ['yeye', 'nainai', 'baba', 'mama', 'gege', 'meimei']

  it('gives every word of units u01–u08 exactly one scene', () => {
    for (const u of units.filter((u) => UNITS.includes(u.id))) {
      for (const w of u.words) expect(data.scenes.filter((s) => s.wordId === w), `${u.id} ${words.get(w)?.hanzi}`).toHaveLength(1)
    }
  })

  it('puts the family words of u08 in the same Xiǎo family living room, full for 家人', () => {
    for (const h of FAMILY) {
      const s = byHanzi(h)
      expect(s, h).toBeTruthy()
      expect(s?.background, h).toBe('living')
      expect(s?.panels.every((p) => (p.background ?? 'living') === 'living'), h).toBe(true)
    }
    const ids = byHanzi('家人')?.panels.flatMap((p) => p.characters.map((c) => c.id)) ?? []
    expect([...new Set(ids)].sort()).toEqual([...XIAO].sort())
  })

  // task 6c: 人 and 家 no longer play the picture-to-character origin animation; they show their
  // sentence (这儿人很多。 in a crowded station, 他不在家。 at the front door)
  it('shows a crowd for 人 and the front door with an empty room for 家', () => {
    const ren = byHanzi('人')
    expect(ren?.background).toBe('metro')
    expect(ren?.panels.flatMap((p) => p.characters).length).toBeGreaterThanOrEqual(6)
    const jia = byHanzi('家')
    expect(jia?.panels.flatMap((p) => p.props).some((p) => p.id === 'door')).toBe(true)
    expect(jia?.panels.flatMap((p) => p.characters).some((c) => c.id === 'gege')).toBe(false)
  })

  it('shows three animals and the digit 3 for 只, and the number 1000 for 千', () => {
    const zhi = byHanzi('只')?.panels.flatMap((p) => p.props) ?? []
    expect(zhi.reduce((n, p) => n + (p.count ?? 0), 0)).toBe(3)
    expect(zhi.find((p) => p.id === 'digit')?.value).toBe('3')
    const qian = byHanzi('千')?.panels.flatMap((p) => p.props) ?? []
    // task 6c: 千 now shows its sentence (a phone priced 1000 in a shop): the price label, no counted boards
    expect(qian.find((p) => p.id === 'badge')?.value).toBe('1000')
  })
})

describe('tahap 3: units u09–u12', () => {
  const UNITS = ['u01', 'u02', 'u03', 'u04', 'u05', 'u06', 'u07', 'u08', 'u09', 'u10', 'u11', 'u12']
  const byHanzi = (h: string) => {
    const s = data.scenes.find((s) => s.hanzi === h && UNITS.includes(s.unitId))
    if (!s) throw new Error(`no scene for ${h}`)
    return s
  }
  const props = (h: string) => byHanzi(h).panels.flatMap((p) => p.props)
  const prop = (h: string, id: string) => props(h).filter((p) => p.id === id)

  it('gives every word of units u01–u12 exactly one scene (177 HSK 1 scenes in all)', () => {
    for (const u of units.filter((u) => UNITS.includes(u.id))) {
      for (const w of u.words) expect(data.scenes.filter((s) => s.wordId === w), `${u.id} ${words.get(w)?.hanzi}`).toHaveLength(1)
    }
    expect(units.filter((u) => UNITS.includes(u.id)).flatMap((u) => u.words)).toHaveLength(176)
    // 176 words of u01–u12 + 一下 (u14, drawn in tahap 1) = 177 scenes after tahap 3; tahap 4 adds u13–u16
    expect(data.scenes.filter((s) => UNITS.includes(s.unitId) || s.hanzi === '一下')).toHaveLength(177)
  })

  // task 6c: 日 and 月 show their sentences (今天是十月一日。 on the blackboard, 今天是五月一号。 on a May
  // calendar) instead of the picture-to-character origin animation
  it('writes the date of 日 on the blackboard and the month of 月 on the calendar', () => {
    expect(prop('日', 'blackboard')[0]?.value).toBe('10月1日')
    expect(byHanzi('日').background).toBe('classroom')
    expect(prop('月', 'calendar')[0]).toMatchObject({ variant: '5', value: '1' })
    // the picture characters are drawn as filled outlines, never as SVG text
    for (const h of ['日', '月']) expect(built.get(`${byHanzi(h).wordId}.svg`), h).toMatch(/<g transform="matrix\(0\.0\d+ 0 0 -0\.0\d+/)
  })

  it('shows the right time on the clocks of the time words', () => {
    const TIMES: Record<string, string> = {
      现在: '0800', 分: '0305', 分钟: '0405', 小时: '0400', 时间: '0755', 时候: '0300',
      早上: '0600', 上午: '1000', 中午: '1200', 下午: '0300', 晚上: '0800', 早: '0700', 晚: '0820',
    }
    for (const [h, t] of Object.entries(TIMES)) {
      const clocks = prop(h, 'clock')
      expect(clocks.map((c) => c.value), h).toEqual([t])
    }
    // 点 (task 6c): the question at five, the answer 六点 at six
    expect(prop('点', 'clock').map((c) => c.value)).toEqual(['0500', '0600'])
    // the sun / moon dial puts the parts of the day in order
    const hours = ['早上', '上午', '中午', '下午', '晚上'].map((h) => Number(prop(h, 'day-dial')[0]?.value))
    expect(hours).toEqual([...hours].sort((a, b) => a - b))
    expect(prop('分', 'clock')[0].variant).toBe('m5')
    expect(prop('分', 'digit')[0].value).toBe('5')
    expect(prop('分钟', 'clock')[0].variant).toBe('m5')
    expect(prop('分钟', 'digit')[0].value).toBe('5')
    expect(prop('小时', 'clock')[0].variant).toBe('hour')
    for (const h of ['分', '分钟', '小时']) expect(byHanzi(h).play, h).toBe('clock')
  })

  it('draws clock hands that point at the time', () => {
    const svg = built.get(`${byHanzi('分').wordId}.svg`) as string
    // 3:05 -> hour hand at 92.5 degrees, minute hand at 30 degrees
    expect(svg).toMatch(/class="hand-h"><g transform="rotate\(92\.5\)"/)
    expect(svg).toMatch(/class="hand-m sweep-m5"><g transform="rotate\(30\)"/)
  })

  it('tells today, tomorrow and yesterday (and this, next and last year) apart', () => {
    expect(prop('今天', 'days3')[0].variant).toBeUndefined()
    expect(prop('明天', 'days3')[0].variant).toBe('tomorrow')
    expect(prop('昨天', 'days3')[0].variant).toBe('yesterday')
    const hl = (h: string) => prop(h, 'year-cal').filter((p) => p.variant === 'hl').map((p) => p.value)
    for (const h of ['今年', '明年', '去年']) expect(hl(h), h).toEqual(['2026'])
    expect(prop('明年', 'year-cal').find((p) => p.color)?.value).toBe('2027')
    expect(prop('去年', 'year-cal').find((p) => p.color)?.value).toBe('2025')
    const week = prop('星期', 'day-box').reduce((n, p) => n + (p.count ?? 0), 0)
    expect(week).toBe(7)
    expect(built.get(`${byHanzi('星期天').wordId}.svg`)).not.toBe(built.get(`${byHanzi('星期日').wordId}.svg`))
  })

  it('draws the position pairs with the same things in different places', () => {
    // 里 / 外 (task 6c) show their own sentences (water in the cup, someone outside the door); each still has one arrow
    for (const h of ['里', '外']) expect(prop(h, 'marker'), h).toHaveLength(1)
    for (const [a, b] of [['上', '下'], ['前', '后']]) {
      const ids = (h: string) => [...new Set(props(h).map((p) => p.id))].sort()
      expect(ids(a), `${a}/${b}`).toEqual(ids(b))
      expect(byHanzi(a).background, `${a}/${b}`).toBe(byHanzi(b).background)
      expect(prop(a, 'marker'), a).toHaveLength(1)
      expect(prop(b, 'marker'), b).toHaveLength(1)
    }
    for (const h of ['来', '去', '回', '到']) {
      const s = byHanzi(h)
      expect(s.play, h).toBe('move-to')
      expect(s.panels.some((p) => p.characters.some((c) => c.roles?.includes('mover'))), h).toBe(true)
    }
  })
})

describe('tahap 4: units u13–u16', () => {
  const UNITS = ['u01', 'u02', 'u03', 'u04', 'u05', 'u06', 'u07', 'u08', 'u09', 'u10', 'u11', 'u12', 'u13', 'u14', 'u15', 'u16']
  const byHanzi = (h: string) => {
    const s = data.scenes.find((s) => s.hanzi === h && UNITS.includes(s.unitId))
    if (!s) throw new Error(`no scene for ${h}`)
    return s
  }
  const props = (h: string) => byHanzi(h).panels.flatMap((p) => p.props)
  const prop = (h: string, id: string) => props(h).filter((p) => p.id === id)
  const chars = (h: string) => byHanzi(h).panels.flatMap((p) => p.characters)
  const charIds = (h: string) => chars(h).map((c) => c.id)
  const texts = (h: string) => byHanzi(h).panels.flatMap((p) => p.bubbles ?? []).map((b) => b.text ?? '')
  const svg = (h: string) => built.get(`${byHanzi(h).wordId}.svg`) as string

  it('gives every word of units u01–u16 exactly one scene (233 HSK 1 scenes in all)', () => {
    for (const u of units.filter((u) => UNITS.includes(u.id))) {
      for (const w of u.words) expect(data.scenes.filter((s) => s.wordId === w), `${u.id} ${words.get(w)?.hanzi}`).toHaveLength(1)
    }
    expect(units.filter((u) => UNITS.includes(u.id)).flatMap((u) => u.words)).toHaveLength(233)
    expect(data.scenes.filter((s) => UNITS.includes(s.unitId))).toHaveLength(233)
    // every scene of the 56 new words is its own picture
    const fresh = data.scenes.filter((s) => ['u13', 'u14', 'u15', 'u16'].includes(s.unitId) && s.hanzi !== '一下')
    expect(fresh).toHaveLength(56)
    expect(new Set(fresh.map((s) => built.get(`${s.wordId}.svg`))).size).toBe(56)
  })

  it('tells places apart by what is in them, and draws the vehicles without writing', () => {
    expect(prop('店', 'shopfront')).toHaveLength(1)
    expect(prop('商店', 'counter')[0]?.variant).toBe('qr')
    expect(prop('书店', 'shop-shelf').every((p) => p.variant === 'books')).toBe(true)
    expect(prop('超市', 'cart')).toHaveLength(1)
    expect(prop('饭店', 'round-table')).toHaveLength(1)
    expect(charIds('饭店')).toContain('waiter')
    expect(prop('电影院', 'cinema-screen')).toHaveLength(1)
    expect(prop('公司', 'office-building')).toHaveLength(1)
    const vehicles = props('车').filter((p) => ['car', 'bus', 'bicycle'].includes(p.id))
    expect(new Set(vehicles.map((p) => p.id)).size).toBe(3)
    expect(prop('出租车', 'car')[0]?.variant).toBe('taxi')
    expect(prop('火车', 'train')).toHaveLength(1)
    expect(prop('飞机', 'plane')).toHaveLength(1)
    for (const h of ['店', '商店', '书店', '超市', '饭店', '电影院', '公司', '车', '出租车', '火车', '飞机']) expect(svg(h), h).not.toContain('<text')
  })

  it('draws 上课 and 下课 differently: sitting down at the desks vs running out of the door', () => {
    const shang = byHanzi('上课')
    const xia = byHanzi('下课')
    expect(shang.background).toBe('classroom')
    expect(xia.background).toBe('classroom')
    expect(prop('上课', 'desk').length).toBeGreaterThan(0)
    expect(chars('上课').filter((c) => c.pose === 'sit').length).toBeGreaterThanOrEqual(2)
    expect(prop('上课', 'door')).toHaveLength(0)
    expect(prop('下课', 'door')[0]?.variant).toBe('open')
    expect(chars('下课').some((c) => c.pose === 'sit')).toBe(false)
    expect(chars('下课').filter((c) => c.roles?.includes('mover')).length).toBeGreaterThanOrEqual(2)
    expect(xia.play).toBe('move-to')
    expect(texts('上课').join('')).toContain('上课了！')
    expect(texts('下课').join('')).toContain('下课了！')
  })

  it('draws 睡 (a nap in the armchair) and 睡觉 (lying in bed at night) differently', () => {
    expect(prop('睡', 'armchair')).toHaveLength(1)
    expect(prop('睡', 'bed')).toHaveLength(0)
    // task 6c: 他睡了。 Grandpa naps in the armchair while Grandma whispers to Little Sister
    expect(chars('睡').find((c) => c.id === 'yeye')?.expression).toBe('sleep')
    expect(chars('睡').find((c) => c.id === 'nainai')?.pose).toBe('shush')
    expect(prop('睡觉', 'bed')).toHaveLength(1)
    expect(prop('睡觉', 'blanket')[0]?.front).toBe(true)
    const sleeper = chars('睡觉')[0]
    expect(sleeper.expression).toBe('sleep')
    expect(sleeper.rotate).toBe(-90)
    expect(byHanzi('睡觉').background).toBe('room-night')
    expect(charIds('睡')).not.toEqual(charIds('睡觉'))
    // 起床 uses the same bed, sitting up
    expect(prop('起床', 'bed')).toHaveLength(1)
    expect(chars('起床')[0].rotate).toBeUndefined()
    expect(prop('起床', 'clock')[0]?.variant).toBe('alarm')
  })

  it('tells breakfast, lunch and dinner apart by the food, the clock and the sun / moon', () => {
    const meals = ['早饭', '午饭', '晚饭']
    expect(meals.map((h) => prop(h, 'clock')[0]?.value)).toEqual(['0730', '1200', '0700'])
    const hours = meals.map((h) => Number(prop(h, 'day-dial')[0]?.value))
    expect(hours).toEqual([7, 12, 19])
    expect(prop('早饭', 'youtiao')).toHaveLength(1)
    expect(prop('午饭', 'noodle-bowl')).toHaveLength(1)
    expect(prop('晚饭', 'fish-plate')).toHaveLength(1)
    const food = (h: string) => new Set(props(h).filter((p) => p.front && !['table'].includes(p.id)).map((p) => p.id))
    expect(food('早饭')).not.toEqual(food('午饭'))
    expect(food('午饭')).not.toEqual(food('晚饭'))
    for (const h of meals) expect(texts(h).join(''), h).toContain(h)
  })

  it('shows 了 as before → after, 正在 as in the middle of it, 再 as asking for more and 还 as still up at night', () => {
    expect(byHanzi('了').panels).toHaveLength(2)
    expect(byHanzi('了').play).toBe('panels')
    expect(prop('了', 'bowl').map((p) => p.variant)).toEqual(['rice', undefined])
    expect(texts('正在').join('')).toContain('我正在吃饭')
    expect(texts('再').join('')).toContain('再来')
    // task 6c: 十点了，还不起床？ ten in the morning and Big Brother is still in bed
    expect(prop('还', 'clock')[0]?.value).toBe('1000')
    expect(prop('还', 'bed')).toHaveLength(1)
    expect(texts('还').join('')).toContain('还不起床')
  })

  it('keeps 爱 (a family hug) and 喜欢 (liking a thing) apart', () => {
    expect(charIds('爱').sort()).toEqual(['mama', 'meimei'])
    expect(chars('爱').every((c) => c.pose === 'hug')).toBe(true)
    expect(charIds('喜欢')).toEqual(['meimei'])
    expect(prop('喜欢', 'toy-panda')).toHaveLength(1)
    expect(prop('爱', 'toy-panda')).toHaveLength(0)
    expect(texts('爱').join('')).toContain('我爱你')
    expect(texts('喜欢').join('')).toContain('喜欢')
  })

  it('keeps 要 / 不要 and 会 / 能 clearly apart', () => {
    expect(texts('要').join('')).toContain('我要')
    expect(texts('要').join('')).not.toContain('不要')
    expect(texts('不要').join('')).toContain('不要')
    expect(prop('不要', 'cross')).toHaveLength(1)
    expect(prop('要', 'cross')).toHaveLength(0)
    expect(byHanzi('要').play).not.toBe(byHanzi('不要').play)
    expect(byHanzi('不要').play).toBe('shake-head')
    // task 6c: 会 = a learned skill (哥哥会开车。 Big Brother drives); 能 = able to (我能吃三个包子！)
    expect(prop('会', 'car')).toHaveLength(1)
    expect(charIds('会')).toContain('gege')
    expect(prop('能', 'baozi').reduce((n, p) => n + (p.count ?? 1), 0)).toBe(3)
    expect(prop('能', 'car')).toHaveLength(0)
    expect(texts('会').join('')).toContain('会开车')
    expect(texts('能').join('')).toContain('我能')
    // 学 = still learning (哥哥在学做饭。 Mom shows Big Brother how to cook)
    expect(charIds('学')).toEqual(expect.arrayContaining(['mama', 'gege']))
    expect(prop('学', 'wok')).toHaveLength(1)
  })

  it('draws 高兴 as one happy panel (task 6c: the sentence is 我很高兴。)', () => {
    const s = byHanzi('高兴')
    expect(s.panels).toHaveLength(1)
    expect(chars('高兴').map((c) => c.expression)).toEqual(['happy'])
    expect(prop('高兴', 'balloon')).toHaveLength(1)
    expect(texts('高兴')).toEqual(['我很高兴。'])
  })

  it('gives each school level a matching age: Little Sister at primary, never Big Brother at secondary, Big Brother at university', () => {
    for (const h of ['小学', '小学生']) expect(charIds(h), h).toContain('meimei')
    for (const h of ['中学', '中学生']) expect(charIds(h), h).not.toContain('gege')
    expect(charIds('中学生')).toContain('classmate')
    // task 6c: 妹妹明年上中学。 Mom and Little Sister look at the middle school she starts next year
    expect(charIds('中学')).toEqual(expect.arrayContaining(['mama', 'meimei']))
    for (const h of ['大学', '大学生']) expect(charIds(h), h).toContain('gege')
    expect(prop('小学', 'school-small')).toHaveLength(1)
    expect(prop('中学', 'school-tall')).toHaveLength(1)
    expect(prop('大学', 'university')).toHaveLength(1)
    for (const [h, t] of [['小学生', '我是小学生'], ['中学生', '我是中学生'], ['大学生', '我是大学生']]) expect(texts(h).join(''), h).toContain(t)
  })
})
