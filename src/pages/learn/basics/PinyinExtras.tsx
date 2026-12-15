import { useCallback, useEffect, useRef, useState } from 'react'
import { PlayIcon, SpeakerIcon } from '../../../components/icons'
import { useT } from '../../../i18n/context'
import { SLOW_RATE, stopAudio } from '../../../lib/audio'
import type { Bilingual } from '../../../lib/lesson-types'
import { useSettings } from '../../../lib/settings-context'
import { useAudio } from '../hooks'
import { TonePinyin } from '../parts'
import { useBasicsAudio } from './audio'

interface DrillItem {
  audioId: string
  pinyin: string
  hanzi: string
}

interface RepeatSet {
  id: string
  title: Bilingual
  items: DrillItem[]
}

const REPEAT_SETS: RepeatSet[] = [
  {
    id: 'aspiration',
    title: { id: 'Hembusan: b/p · d/t · g/k', en: 'Aspiration: b/p · d/t · g/k' },
    items: [
      { audioId: 'py-s-ba', pinyin: 'bā', hanzi: '八' },
      { audioId: 'py-s-pa', pinyin: 'pā', hanzi: '趴' },
      { audioId: 'py-s-da', pinyin: 'dā', hanzi: '搭' },
      { audioId: 'py-s-ta', pinyin: 'tā', hanzi: '他' },
      { audioId: 'py-s-ga', pinyin: 'gā', hanzi: '嘎' },
      { audioId: 'py-s-ka', pinyin: 'kā', hanzi: '咖' },
    ],
  },
  {
    id: 'jqx',
    title: { id: 'Lidah datar: j · q · x', en: 'Flat tongue: j · q · x' },
    items: [
      { audioId: 'py-s-ji', pinyin: 'jī', hanzi: '机' },
      { audioId: 'py-s-qi', pinyin: 'qī', hanzi: '七' },
      { audioId: 'py-s-xi', pinyin: 'xī', hanzi: '西' },
      { audioId: 'py-s-ju', pinyin: 'jū', hanzi: '居' },
      { audioId: 'py-s-qu', pinyin: 'qū', hanzi: '区' },
      { audioId: 'py-s-xu', pinyin: 'xū', hanzi: '需' },
    ],
  },
  {
    id: 'curled',
    title: { id: 'Lidah ditekuk: zh · ch · sh · r', en: 'Curled tongue: zh · ch · sh · r' },
    items: [
      { audioId: 'py-s-zhi', pinyin: 'zhī', hanzi: '知' },
      { audioId: 'py-s-chi', pinyin: 'chī', hanzi: '吃' },
      { audioId: 'py-s-shi', pinyin: 'shī', hanzi: '诗' },
      { audioId: 'py-s-ri', pinyin: 'rī', hanzi: '日' },
      { audioId: 'py-s-zha', pinyin: 'zhā', hanzi: '扎' },
      { audioId: 'py-s-cha', pinyin: 'chā', hanzi: '插' },
    ],
  },
  {
    id: 'teeth',
    title: { id: 'Gigi datar: z · c · s', en: 'Teeth sounds: z · c · s' },
    items: [
      { audioId: 'py-s-zi', pinyin: 'zī', hanzi: '资' },
      { audioId: 'py-s-ci', pinyin: 'cī', hanzi: '雌' },
      { audioId: 'py-s-si', pinyin: 'sī', hanzi: '思' },
      { audioId: 'py-s-za', pinyin: 'zā', hanzi: '扎' },
      { audioId: 'py-s-ca', pinyin: 'cā', hanzi: '擦' },
      { audioId: 'py-s-sa', pinyin: 'sā', hanzi: '撒' },
    ],
  },
  {
    id: 'newFinals',
    title: { id: '7 bunyi akhir tambahan', en: '7 extra finals' },
    items: [
      { audioId: 'py-s-hua', pinyin: 'huā', hanzi: '花' },
      { audioId: 'py-s-huai', pinyin: 'huāi', hanzi: '怀' },
      { audioId: 'py-s-huan', pinyin: 'huān', hanzi: '欢' },
      { audioId: 'py-s-yuan', pinyin: 'yuān', hanzi: '渊' },
      { audioId: 'py-s-jiang', pinyin: 'jiāng', hanzi: '江' },
      { audioId: 'py-s-huang', pinyin: 'huāng', hanzi: '慌' },
      { audioId: 'py-s-xiong', pinyin: 'xiōng', hanzi: '兄' },
    ],
  },
]

interface MinimalPair {
  id: string
  a: DrillItem
  b: DrillItem
  tip: Bilingual
}

interface PairGroup {
  id: string
  title: Bilingual
  hint: Bilingual
  pairs: MinimalPair[]
}

const PAIR_GROUPS: PairGroup[] = [
  {
    id: 'aspiration',
    title: { id: 'Hembusan (tes kertas)', en: 'Aspiration (paper test)' },
    hint: {
      id: 'Pegang selembar tisu/kertas di depan mulut. Bunyi kiri (b d g j z zh) tidak menggerakkan kertas; bunyi kanan (p t k q c ch) menghembus kertas dengan kuat.',
      en: 'Hold a tissue or strip of paper in front of your mouth. Left sounds (b d g j z zh) keep it still; right sounds (p t k q c ch) blow it strongly.',
    },
    pairs: [
      { id: 'ba-pa', a: { audioId: 'py-s-ba', pinyin: 'bā', hanzi: '八' }, b: { audioId: 'py-s-pa', pinyin: 'pā', hanzi: '趴' }, tip: { id: 'b tanpa hembusan, p berhembus kuat.', en: 'b has no puff; p has a strong puff.' } },
      { id: 'da-ta', a: { audioId: 'py-s-da', pinyin: 'dā', hanzi: '搭' }, b: { audioId: 'py-s-ta', pinyin: 'tā', hanzi: '他' }, tip: { id: 'd lembut tanpa hembusan, t berhembus kuat.', en: 'd is unaspirated; t pushes air out.' } },
      { id: 'ga-ka', a: { audioId: 'py-s-ga', pinyin: 'gā', hanzi: '嘎' }, b: { audioId: 'py-s-ka', pinyin: 'kā', hanzi: '咖' }, tip: { id: 'g seperti "k" tanpa hembusan, k berhembus kuat.', en: 'g is unaspirated; k has a strong puff.' } },
      { id: 'ji-qi', a: { audioId: 'py-s-ji', pinyin: 'jī', hanzi: '机' }, b: { audioId: 'py-s-qi', pinyin: 'qī', hanzi: '七' }, tip: { id: 'j seperti "c" datar tanpa hembusan, q ditambah hembusan kuat.', en: 'j is flat without puff; q adds a strong puff.' } },
      { id: 'zi-ci', a: { audioId: 'py-s-zi', pinyin: 'zī', hanzi: '资' }, b: { audioId: 'py-s-ci', pinyin: 'cī', hanzi: '雌' }, tip: { id: 'z = "ts" lembut, c = "ts" berhembus kuat.', en: 'z is soft "ts"; c is "ts" with strong air.' } },
      { id: 'zhi-chi', a: { audioId: 'py-s-zhi', pinyin: 'zhī', hanzi: '知' }, b: { audioId: 'py-s-chi', pinyin: 'chī', hanzi: '吃' }, tip: { id: 'Lidah ditekuk: zh tanpa hembusan, ch berhembus kuat.', en: 'Tongue curled: zh no puff, ch strong puff.' } },
    ],
  },
  {
    id: 'tongue',
    title: { id: 'Lidah datar vs ditekuk', en: 'Flat vs curled tongue' },
    hint: {
      id: 'Bandingkan lidah datar di belakang gigi (z c s / j q x) dengan ujung lidah ditekuk ke atas-belakang (zh ch sh).',
      en: 'Compare tongue flat behind the teeth (z c s / j q x) with tongue tip curled up and back (zh ch sh).',
    },
    pairs: [
      { id: 'zi-zhi', a: { audioId: 'py-s-zi', pinyin: 'zī', hanzi: '资' }, b: { audioId: 'py-s-zhi', pinyin: 'zhī', hanzi: '知' }, tip: { id: 'z ujung lidah lurus; zh ditekuk ke atas.', en: 'z tongue flat; zh tongue curled up.' } },
      { id: 'ci-chi', a: { audioId: 'py-s-ci', pinyin: 'cī', hanzi: '雌' }, b: { audioId: 'py-s-chi', pinyin: 'chī', hanzi: '吃' }, tip: { id: 'Keduanya berhembus; beda di lekukan lidah.', en: 'Both have a puff; only tongue curl differs.' } },
      { id: 'si-shi', a: { audioId: 'py-s-si', pinyin: 'sī', hanzi: '思' }, b: { audioId: 'py-s-shi', pinyin: 'shī', hanzi: '诗' }, tip: { id: 's tipis tajam; sh lebih berat dan dalam.', en: 's is sharp and thin; sh is deeper and curled.' } },
      { id: 'ji-zhi', a: { audioId: 'py-s-ji', pinyin: 'jī', hanzi: '机' }, b: { audioId: 'py-s-zhi', pinyin: 'zhī', hanzi: '知' }, tip: { id: 'j bibir tersenyum & bunyi "i" jelas; zh lidah ditekuk.', en: 'j smiles with clear "ee"; zh curls back.' } },
      { id: 'qi-chi', a: { audioId: 'py-s-qi', pinyin: 'qī', hanzi: '七' }, b: { audioId: 'py-s-chi', pinyin: 'chī', hanzi: '吃' }, tip: { id: 'q ringan di depan; ch berat di langit-langit.', en: 'q is light and forward; ch is curled back.' } },
      { id: 'xi-shi', a: { audioId: 'py-s-xi', pinyin: 'xī', hanzi: '西' }, b: { audioId: 'py-s-shi', pinyin: 'shī', hanzi: '诗' }, tip: { id: 'x lidah datar di gigi bawah; sh lidah ditekuk.', en: 'x flat behind lower teeth; sh curled up.' } },
    ],
  },
  {
    id: 'nasal',
    title: { id: 'Akhiran -n vs -ng', en: 'Finals -n vs -ng' },
    hint: {
      id: '-n berakhir dengan ujung lidah menyentuh gusi atas (depan); -ng berakhir di pangkal lidah belakang dengan bunyi lebih bergema.',
      en: '-n ends with the tongue tip touching the upper ridge; -ng ends at the back of the tongue with a resonant ring.',
    },
    pairs: [
      { id: 'ban-bang', a: { audioId: 'py-s-ban', pinyin: 'bān', hanzi: '班' }, b: { audioId: 'py-s-bang', pinyin: 'bāng', hanzi: '帮' }, tip: { id: 'an ringan di depan; ang lebih buka dan bergema.', en: 'an ends forward; ang is wider and nasal.' } },
      { id: 'pan-pang', a: { audioId: 'py-s-pan', pinyin: 'pān', hanzi: '攀' }, b: { audioId: 'py-s-pang', pinyin: 'pāng', hanzi: '乓' }, tip: { id: 'Rasakan ujung lidah menutup pada -n.', en: 'Feel the tongue tip touch for -n.' } },
      { id: 'ben-beng', a: { audioId: 'py-s-ben', pinyin: 'bēn', hanzi: '奔' }, b: { audioId: 'py-s-beng', pinyin: 'bēng', hanzi: '崩' }, tip: { id: 'en pendek di depan; eng bergema di belakang.', en: 'en is short and front; eng rings in the back.' } },
      { id: 'bin-bing', a: { audioId: 'py-s-bin', pinyin: 'bīn', hanzi: '宾' }, b: { audioId: 'py-s-bing', pinyin: 'bīng', hanzi: '冰' }, tip: { id: 'in cepat selesai; ing berdengung "ng".', en: 'in closes cleanly; ing hums at the back.' } },
    ],
  },
  {
    id: 'vowels',
    title: { id: 'Vokal & bibir mirip', en: 'Similar vowels' },
    hint: {
      id: 'Latih beda gerak mulut pada akhiran ao/ou dan u/ü (setelah j q x, huruf u dibaca ü).',
      en: 'Practice mouth shape differences for ao/ou and u vs ü (after j q x, written u is pronounced ü).',
    },
    pairs: [
      { id: 'kao-kou', a: { audioId: 'py-s-kao', pinyin: 'kāo', hanzi: '尻' }, b: { audioId: 'py-s-kou', pinyin: 'kōu', hanzi: '抠' }, tip: { id: 'ao mulai mulut terbuka "a"; ou mulai bulat "o".', en: 'ao starts wide on "a"; ou starts rounded on "o".' } },
      { id: 'mao-mou', a: { audioId: 'py-s-mao', pinyin: 'māo', hanzi: '猫' }, b: { audioId: 'py-s-mou', pinyin: 'mōu', hanzi: '哞' }, tip: { id: 'Dengar beda awal "a" vs "o".', en: 'Hear the opening "a" vs "o".' } },
      { id: 'ju-zhu', a: { audioId: 'py-s-ju', pinyin: 'jū', hanzi: '居' }, b: { audioId: 'py-s-zhu', pinyin: 'zhū', hanzi: '猪' }, tip: { id: 'ju memakai vokal ü (bibir bulat, lidah depan); zhu memakai u biasa.', en: 'ju uses ü (rounded lips, front tongue); zhu uses plain u.' } },
      { id: 'qu-chu', a: { audioId: 'py-s-qu', pinyin: 'qū', hanzi: '区' }, b: { audioId: 'py-s-chu', pinyin: 'chū', hanzi: '出' }, tip: { id: 'qu = q + ü (titik hilang); chu = ch + u.', en: 'qu = q + ü (dots dropped); chu = ch + u.' } },
    ],
  },
]

const MAIN_VOWELS = [
  { written: 'ui', full: 'u + ei', example: { audioId: 'py-s-dui', pinyin: 'duī', hanzi: '堆' }, note: { id: 'Ditulis ui, diucapkan uei (huruf e singkat di tengah).', en: 'Written ui, pronounced uei (a brief e in the middle).' } },
  { written: 'iu', full: 'i + ou', example: { audioId: 'py-s-liu', pinyin: 'liū', hanzi: '溜' }, note: { id: 'Ditulis iu, diucapkan iou (huruf o singkat di tengah).', en: 'Written iu, pronounced iou (a brief o in the middle).' } },
  { written: 'un', full: 'u + en', example: { audioId: 'py-s-dun', pinyin: 'dūn', hanzi: '蹲' }, note: { id: 'Ditulis un, diucapkan uen (huruf e singkat sebelum n).', en: 'Written un, pronounced uen (a brief e before n).' } },
]

const ERHUA_EXAMPLES = [
  { hanzi: '好玩儿', pinyin: 'hǎowánr', meaning: { id: 'menyenangkan, seru', en: 'fun' } },
  { hanzi: '面条儿', pinyin: 'miàntiáor', meaning: { id: 'mi', en: 'noodles' } },
  { hanzi: '一点儿', pinyin: 'yìdiǎnr', meaning: { id: 'sedikit', en: 'a little' } },
  { hanzi: '这儿', pinyin: 'zhèr', meaning: { id: 'di sini', en: 'here' } },
]

/** Latihan Dengar & Ulangi: putar satu bunyi lalu beri jeda menirukan. */
export function ListenRepeatCard() {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const { playId, durationSec } = useBasicsAudio()
  const [setId, setSetId] = useState(REPEAT_SETS[0].id)
  const [slow, setSlow] = useState(false)
  const [idx, setIdx] = useState<number>(-1)
  const [phase, setPhase] = useState<'idle' | 'listen' | 'repeat'>('idle')
  const timers = useRef<number[]>([])

  const clearTimers = useCallback(() => {
    timers.current.forEach((id) => window.clearTimeout(id))
    timers.current = []
  }, [])

  const stop = useCallback(() => {
    clearTimers()
    stopAudio()
    setIdx(-1)
    setPhase('idle')
  }, [clearTimers])

  useEffect(() => () => {
    clearTimers()
    stopAudio()
  }, [clearTimers])

  const activeSet = REPEAT_SETS.find((s) => s.id === setId) ?? REPEAT_SETS[0]

  const start = () => {
    stop()
    const rate = slow ? SLOW_RATE : settings.voiceSpeed
    let elapsed = 0
    activeSet.items.forEach((item, i) => {
      const durMs = Math.max(700, Math.round((durationSec(item.audioId) * 1000) / Math.max(0.5, rate)))
      const repeatGapMs = Math.max(1000, Math.round(durMs * 1.2))
      timers.current.push(
        window.setTimeout(() => {
          setIdx(i)
          setPhase('listen')
          playId(item.audioId, slow)
        }, elapsed),
      )
      timers.current.push(
        window.setTimeout(() => {
          setPhase('repeat')
        }, elapsed + durMs),
      )
      elapsed += durMs + repeatGapMs
    })
    timers.current.push(
      window.setTimeout(() => {
        setIdx(-1)
        setPhase('idle')
      }, elapsed),
    )
  }

  return (
    <section className="card" aria-labelledby="py-repeat">
      <h2 id="py-repeat" className="card-title">
        {t('basics.pinyin.repeat.title')}
      </h2>
      <p className="muted">{t('basics.pinyin.repeat.hint')}</p>

      <div className="syl-tabs" role="group" aria-label={t('basics.pinyin.repeat.setsLabel')}>
        {REPEAT_SETS.map((s) => (
          <button
            key={s.id}
            type="button"
            className={`syl-tab${setId === s.id ? ' is-active' : ''}`}
            aria-pressed={setId === s.id}
            onClick={() => {
              stop()
              setSetId(s.id)
            }}
          >
            {s.title[lang]}
          </button>
        ))}
      </div>

      <div className="repeat-bar">
        <button type="button" className="btn btn-yellow" onClick={phase === 'idle' ? start : stop}>
          <PlayIcon />
          <span>{t(phase === 'idle' ? 'basics.pinyin.repeat.start' : 'basics.pinyin.repeat.stop')}</span>
        </button>
        <button
          type="button"
          className="btn btn-white btn-small"
          aria-pressed={slow}
          onClick={() => {
            stop()
            setSlow((v) => !v)
          }}
        >
          {t('basics.pinyin.slow')}
        </button>
        <span className={`repeat-status is-${phase}`} aria-live="polite">
          {phase === 'listen'
            ? t('basics.pinyin.repeat.listen')
            : phase === 'repeat'
              ? t('basics.pinyin.repeat.yourTurn')
              : t('basics.pinyin.repeat.ready')}
        </span>
      </div>

      <ul className="repeat-strip">
        {activeSet.items.map((item, i) => {
          const isCur = i === idx
          return (
            <li key={item.audioId}>
              <button
                type="button"
                className={`repeat-pill tone-box${isCur ? ` is-active is-${phase}` : ''}`}
                aria-label={t('learn.audio.playLabel', { text: `${item.pinyin} ${item.hanzi}` })}
                onClick={() => {
                  stop()
                  playId(item.audioId, slow)
                }}
              >
                <TonePinyin pinyin={item.pinyin} className="repeat-pinyin" />
                <span className="hanzi repeat-hanzi" lang="zh-CN">
                  {item.hanzi}
                </span>
              </button>
            </li>
          )
        })}
      </ul>
    </section>
  )
}

/** Pasangan pembeda (b/p, z/zh, -n/-ng, ao/ou) + latihan mendengar singkat. */
export function MinimalPairsCard({ onQuizAnswer }: { onQuizAnswer?: (correct: boolean) => void }) {
  const t = useT()
  const lang = useSettings().settings.lang
  const { playId } = useBasicsAudio()
  const [groupId, setGroupId] = useState(PAIR_GROUPS[0].id)
  const [mode, setMode] = useState<'compare' | 'quiz'>('compare')
  const [qIndex, setQIndex] = useState(0)
  const [targetSide, setTargetSide] = useState<'a' | 'b'>('a')
  const [picked, setPicked] = useState<'a' | 'b' | null>(null)
  const [score, setScore] = useState({ right: 0, total: 0 })
  const seqTimer = useRef<number | null>(null)

  useEffect(
    () => () => {
      if (seqTimer.current !== null) window.clearTimeout(seqTimer.current)
    },
    [],
  )

  const group = PAIR_GROUPS.find((g) => g.id === groupId) ?? PAIR_GROUPS[0]
  const currentPair = group.pairs[qIndex % group.pairs.length]

  const playPair = (pair: MinimalPair) => {
    if (seqTimer.current !== null) window.clearTimeout(seqTimer.current)
    playId(pair.a.audioId)
    seqTimer.current = window.setTimeout(() => {
      seqTimer.current = null
      playId(pair.b.audioId)
    }, 950)
  }

  const nextQuestion = (g: PairGroup, nextIdx: number) => {
    const side: 'a' | 'b' = (nextIdx + Math.floor(Math.random() * 2)) % 2 === 0 ? 'a' : 'b'
    const pair = g.pairs[nextIdx % g.pairs.length]
    setQIndex(nextIdx)
    setTargetSide(side)
    setPicked(null)
    playId(side === 'a' ? pair.a.audioId : pair.b.audioId)
  }

  const startQuiz = () => {
    setMode('quiz')
    setScore({ right: 0, total: 0 })
    nextQuestion(group, 0)
  }

  const choose = (side: 'a' | 'b') => {
    if (picked) return
    const ok = side === targetSide
    setPicked(side)
    setScore((s) => ({ right: s.right + (ok ? 1 : 0), total: s.total + 1 }))
    onQuizAnswer?.(ok)
  }

  return (
    <section className="card" aria-labelledby="py-pairs">
      <h2 id="py-pairs" className="card-title">
        {t('basics.pinyin.pairs.title')}
      </h2>
      <p className="muted">{group.hint[lang]}</p>

      <div className="syl-tabs" role="group" aria-label={t('basics.pinyin.pairs.groupsLabel')}>
        {PAIR_GROUPS.map((g) => (
          <button
            key={g.id}
            type="button"
            className={`syl-tab${groupId === g.id ? ' is-active' : ''}`}
            aria-pressed={groupId === g.id}
            onClick={() => {
              setGroupId(g.id)
              if (mode === 'quiz') nextQuestion(g, 0)
            }}
          >
            {g.title[lang]}
          </button>
        ))}
      </div>

      <div className="syl-mode-row pairs-mode-row">
        <button
          type="button"
          className="btn btn-white btn-small"
          aria-pressed={mode === 'compare'}
          onClick={() => setMode('compare')}
        >
          {t('basics.pinyin.pairs.compare')}
        </button>
        <button
          type="button"
          className="btn btn-purple btn-small"
          aria-pressed={mode === 'quiz'}
          onClick={startQuiz}
        >
          {t('basics.pinyin.pairs.quiz')}
        </button>
      </div>

      {mode === 'compare' ? (
        <ul className="pair-grid">
          {group.pairs.map((p) => (
            <li key={p.id} className="pair-card tone-box">
              <div className="pair-btns">
                <button
                  type="button"
                  className="pair-btn"
                  aria-label={t('learn.audio.playLabel', { text: `${p.a.pinyin} ${p.a.hanzi}` })}
                  onClick={() => playId(p.a.audioId)}
                >
                  <TonePinyin pinyin={p.a.pinyin} className="pair-pinyin" />
                  <span className="hanzi pair-hanzi" lang="zh-CN">
                    {p.a.hanzi}
                  </span>
                </button>
                <button
                  type="button"
                  className="icon-btn icon-btn-sm pair-both"
                  aria-label={t('basics.pinyin.pairs.playBoth', { a: p.a.pinyin, b: p.b.pinyin })}
                  onClick={() => playPair(p)}
                >
                  ↔
                </button>
                <button
                  type="button"
                  className="pair-btn"
                  aria-label={t('learn.audio.playLabel', { text: `${p.b.pinyin} ${p.b.hanzi}` })}
                  onClick={() => playId(p.b.audioId)}
                >
                  <TonePinyin pinyin={p.b.pinyin} className="pair-pinyin" />
                  <span className="hanzi pair-hanzi" lang="zh-CN">
                    {p.b.hanzi}
                  </span>
                </button>
              </div>
              <p className="pair-tip">{p.tip[lang]}</p>
            </li>
          ))}
        </ul>
      ) : (
        <div className="pair-quiz tone-box">
          <div className="pair-quiz-head">
            <button
              type="button"
              className="btn btn-yellow"
              onClick={() => playId(targetSide === 'a' ? currentPair.a.audioId : currentPair.b.audioId)}
            >
              <SpeakerIcon />
              <span>{t('basics.pinyin.pairs.replay')}</span>
            </button>
            <span className="pair-score">
              {t('basics.pinyin.pairs.score', { right: score.right, total: score.total })}
            </span>
          </div>
          <p className="pair-quiz-prompt">{t('basics.pinyin.pairs.whichSound')}</p>
          <div className="pair-quiz-choices">
            {(['a', 'b'] as const).map((side) => {
              const item = currentPair[side]
              const isRight = picked !== null && side === targetSide
              const isWrong = picked === side && side !== targetSide
              return (
                <button
                  key={side}
                  type="button"
                  className={`pair-choice${isRight ? ' is-right' : ''}${isWrong ? ' is-wrong' : ''}`}
                  disabled={picked !== null}
                  onClick={() => choose(side)}
                >
                  <TonePinyin pinyin={item.pinyin} className="pair-pinyin" />
                  <span className="hanzi pair-hanzi" lang="zh-CN">
                    {item.hanzi}
                  </span>
                </button>
              )
            })}
          </div>
          {picked ? (
            <div className="pair-quiz-foot" aria-live="polite">
              <p className={picked === targetSide ? 'pair-fb-ok' : 'pair-fb-no'}>
                {t(picked === targetSide ? 'basics.pinyin.pairs.correct' : 'basics.pinyin.pairs.wrong')} — {currentPair.tip[lang]}
              </p>
              <button
                type="button"
                className="btn btn-small"
                onClick={() => nextQuestion(group, qIndex + 1)}
              >
                {t('basics.pinyin.pairs.next')}
              </button>
            </div>
          ) : null}
        </div>
      )}
    </section>
  )
}

/** Konsep tambahan: vokal utama (ui/iu/un), letak tanda nada, akhiran -r (儿化), bentuk mulut ü. */
export function PinyinGuidesCard() {
  const t = useT()
  const lang = useSettings().settings.lang
  const { playId } = useBasicsAudio()
  const hskAudio = useAudio()

  return (
    <section className="card" aria-labelledby="py-guides">
      <h2 id="py-guides" className="card-title">
        {t('basics.pinyin.guides.title')}
      </h2>

      <div className="guide-grid">
        {/* 1. Vokal utama */}
        <article className="guide-box tone-box">
          <h3 className="sound-group-title">{t('basics.pinyin.guides.mainVowelTitle')}</h3>
          <p className="muted">{t('basics.pinyin.guides.mainVowelDesc')}</p>
          <ul className="main-vowel-list">
            {MAIN_VOWELS.map((v) => (
              <li key={v.written} className="main-vowel-row">
                <span className="mv-eq" lang="zh-Latn-pinyin">
                  <strong>{v.written}</strong> = {v.full}
                </span>
                <button
                  type="button"
                  className="btn btn-white btn-small mv-play"
                  aria-label={t('learn.audio.playLabel', { text: `${v.example.pinyin} ${v.example.hanzi}` })}
                  onClick={() => playId(v.example.audioId)}
                >
                  <SpeakerIcon />
                  <TonePinyin pinyin={v.example.pinyin} />
                  <span className="hanzi" lang="zh-CN">
                    {v.example.hanzi}
                  </span>
                </button>
                <span className="mv-note">{v.note[lang]}</span>
              </li>
            ))}
          </ul>
        </article>

        {/* 2. Bentuk mulut ü (SVG) */}
        <article className="guide-box tone-box">
          <h3 className="sound-group-title">{t('basics.pinyin.guides.mouthTitle')}</h3>
          <p className="muted">{t('basics.pinyin.guides.mouthDesc')}</p>
          <div className="mouth-diagram-row">
            <svg
              className="mouth-svg"
              viewBox="0 0 320 128"
              role="img"
              aria-label={t('basics.pinyin.guides.mouthAlt')}
            >
              {/* Step 1: Bibir bulat u */}
              <g transform="translate(8, 8)">
                <rect x="0" y="0" width="90" height="112" rx="16" className="mouth-panel" />
                <ellipse cx="45" cy="46" rx="22" ry="18" className="mouth-lip" />
                <circle cx="45" cy="46" r="8" className="mouth-hole" />
                <text x="45" y="88" textAnchor="middle" className="mouth-letter">
                  u
                </text>
                <text x="45" y="104" textAnchor="middle" className="mouth-cap">
                  {t('basics.pinyin.guides.mouthStep1')}
                </text>
              </g>
              <text x="107" y="66" textAnchor="middle" className="mouth-op">
                +
              </text>
              {/* Step 2: Lidah depan i */}
              <g transform="translate(116, 8)">
                <rect x="0" y="0" width="90" height="112" rx="16" className="mouth-panel" />
                <path d="M18 46 Q45 30 72 46 Q45 62 18 46 Z" className="mouth-lip" />
                <path d="M26 48 Q48 38 66 48" className="mouth-tongue" fill="none" />
                <text x="45" y="88" textAnchor="middle" className="mouth-letter">
                  i
                </text>
                <text x="45" y="104" textAnchor="middle" className="mouth-cap">
                  {t('basics.pinyin.guides.mouthStep2')}
                </text>
              </g>
              <text x="215" y="66" textAnchor="middle" className="mouth-op">
                =
              </text>
              {/* Hasil: ü */}
              <g transform="translate(224, 8)">
                <rect x="0" y="0" width="90" height="112" rx="16" className="mouth-panel mouth-panel-hi" />
                <circle cx="45" cy="46" r="18" className="mouth-lip" />
                <circle cx="45" cy="46" r="6" className="mouth-hole" />
                <path d="M35 50 Q45 42 55 50" className="mouth-tongue" fill="none" />
                <text x="45" y="88" textAnchor="middle" className="mouth-letter mouth-letter-hi">
                  ü
                </text>
                <text x="45" y="104" textAnchor="middle" className="mouth-cap">
                  {t('basics.pinyin.guides.mouthStep3')}
                </text>
              </g>
            </svg>
            <button
              type="button"
              className="btn btn-yellow btn-small"
              aria-label={t('learn.audio.playLabel', { text: 'yū 迂' })}
              onClick={() => playId('py-s-yu')}
            >
              <SpeakerIcon />
              <span>{t('basics.pinyin.guides.playUmlaut')}</span>
            </button>
          </div>
        </article>

        {/* 3. Aturan letak tanda nada */}
        <article className="guide-box tone-box">
          <h3 className="sound-group-title">{t('basics.pinyin.guides.toneMarkTitle')}</h3>
          <p className="muted">{t('basics.pinyin.guides.toneMarkDesc')}</p>
          <p className="tone-mark-order" aria-label={t('basics.pinyin.guides.toneMarkOrderLabel')}>
            <span>a</span> → <span>o</span> / <span>e</span> → <span>i</span> / <span>u</span> / <span>ü</span>
          </p>
          <p className="tone-mark-ex">
            <TonePinyin pinyin="hǎo" /> · <TonePinyin pinyin="mèi" /> · <TonePinyin pinyin="liù" /> · <TonePinyin pinyin="duì" />
          </p>
          <p className="muted">{t('basics.pinyin.guides.toneMarkRule2')}</p>
        </article>

        {/* 4. Akhiran -r (儿化) */}
        <article className="guide-box tone-box">
          <h3 className="sound-group-title">{t('basics.pinyin.guides.erhuaTitle')}</h3>
          <p className="muted">{t('basics.pinyin.guides.erhuaDesc')}</p>
          <ul className="erhua-list">
            {ERHUA_EXAMPLES.map((ex) => (
              <li key={ex.hanzi}>
                <button
                  type="button"
                  className="erhua-chip"
                  disabled={!hskAudio.available}
                  aria-label={t('learn.audio.playLabel', { text: `${ex.hanzi} ${ex.pinyin}` })}
                  onClick={() => hskAudio.play(ex.hanzi)}
                >
                  <span className="hanzi erhua-hanzi" lang="zh-CN">
                    {ex.hanzi}
                  </span>
                  <TonePinyin pinyin={ex.pinyin} className="erhua-py" />
                  <span className="erhua-mean">{ex.meaning[lang]}</span>
                </button>
              </li>
            ))}
          </ul>
        </article>
      </div>
    </section>
  )
}
