import { useState } from 'react'
import { SpeakerIcon } from '../../../components/icons'
import { useT } from '../../../i18n/context'
import type { Bilingual } from '../../../lib/lesson-types'
import { useSettings } from '../../../lib/settings-context'
import { useAudio } from '../hooks'
import { ToneHanzi, TonePinyin } from '../parts'

interface TonePairItem {
  t1: 1 | 2 | 3 | 4
  t2: 1 | 2 | 3 | 4 | 5
  hanzi: string
  pinyin: string
  syllables: [string, string]
  meaning: Bilingual
  note?: Bilingual
}

const TONE_PAIRS: TonePairItem[] = [
  // Diawali Nada 1
  { t1: 1, t2: 1, hanzi: '飞机', pinyin: 'fēijī', syllables: ['fēi', 'jī'], meaning: { id: 'pesawat', en: 'airplane' } },
  { t1: 1, t2: 2, hanzi: '非常', pinyin: 'fēicháng', syllables: ['fēi', 'cháng'], meaning: { id: 'sangat', en: 'very' } },
  { t1: 1, t2: 3, hanzi: '中午', pinyin: 'zhōngwǔ', syllables: ['zhōng', 'wǔ'], meaning: { id: 'siang', en: 'noon' } },
  { t1: 1, t2: 4, hanzi: '高兴', pinyin: 'gāoxìng', syllables: ['gāo', 'xìng'], meaning: { id: 'senang', en: 'happy' } },
  { t1: 1, t2: 5, hanzi: '杯子', pinyin: 'bēizi', syllables: ['bēi', 'zi'], meaning: { id: 'gelas', en: 'cup' } },
  // Diawali Nada 2
  { t1: 2, t2: 1, hanzi: '白天', pinyin: 'báitiān', syllables: ['bái', 'tiān'], meaning: { id: 'siang hari', en: 'daytime' } },
  { t1: 2, t2: 2, hanzi: '同学', pinyin: 'tóngxué', syllables: ['tóng', 'xué'], meaning: { id: 'teman sekelas', en: 'classmate' } },
  { t1: 2, t2: 3, hanzi: '牛奶', pinyin: 'niúnǎi', syllables: ['niú', 'nǎi'], meaning: { id: 'susu', en: 'milk' } },
  { t1: 2, t2: 4, hanzi: '不要', pinyin: 'búyào', syllables: ['bú', 'yào'], meaning: { id: 'jangan', en: "don't" } },
  { t1: 2, t2: 5, hanzi: '孩子', pinyin: 'háizi', syllables: ['hái', 'zi'], meaning: { id: 'anak', en: 'child' } },
  // Diawali Nada 3 (setengah nada 3 pada 3+1/2/4/5; 3+3 berubah jadi 2+3)
  { t1: 3, t2: 1, hanzi: '好吃', pinyin: 'hǎochī', syllables: ['hǎo', 'chī'], meaning: { id: 'enak', en: 'delicious' } },
  { t1: 3, t2: 2, hanzi: '起床', pinyin: 'qǐchuáng', syllables: ['qǐ', 'chuáng'], meaning: { id: 'bangun tidur', en: 'get up' } },
  {
    t1: 3,
    t2: 3,
    hanzi: '可以',
    pinyin: 'kěyǐ',
    syllables: ['ké', 'yǐ'],
    meaning: { id: 'boleh', en: 'can, may' },
    note: { id: '3+3 → dibaca 2+3 (kéyǐ)', en: '3+3 → spoken 2+3 (kéyǐ)' },
  },
  { t1: 3, t2: 4, hanzi: '米饭', pinyin: 'mǐfàn', syllables: ['mǐ', 'fàn'], meaning: { id: 'nasi', en: 'cooked rice' } },
  { t1: 3, t2: 5, hanzi: '姐姐', pinyin: 'jiějie', syllables: ['jiě', 'jie'], meaning: { id: 'kakak perempuan', en: 'older sister' } },
  // Diawali Nada 4
  { t1: 4, t2: 1, hanzi: '面包', pinyin: 'miànbāo', syllables: ['miàn', 'bāo'], meaning: { id: 'roti', en: 'bread' } },
  { t1: 4, t2: 2, hanzi: '去年', pinyin: 'qùnián', syllables: ['qù', 'nián'], meaning: { id: 'tahun lalu', en: 'last year' } },
  { t1: 4, t2: 3, hanzi: '电脑', pinyin: 'diànnǎo', syllables: ['diàn', 'nǎo'], meaning: { id: 'komputer', en: 'computer' } },
  { t1: 4, t2: 4, hanzi: '电话', pinyin: 'diànhuà', syllables: ['diàn', 'huà'], meaning: { id: 'telepon', en: 'telephone' } },
  { t1: 4, t2: 5, hanzi: '爸爸', pinyin: 'bàba', syllables: ['bà', 'ba'], meaning: { id: 'ayah', en: 'dad' } },
]

// Soal latihan tebak pasangan nada: kecualikan 3+3 (yang berubah nada) supaya tidak membingungkan.
const DRILL_POOL = TONE_PAIRS.filter((p) => !(p.t1 === 3 && p.t2 === 3))

const toneTag = (n: number, neutralLabel: string) => (n === 5 ? neutralLabel : String(n))

export function TonePairs({ onQuizAnswer }: { onQuizAnswer?: (correct: boolean) => void }) {
  const t = useT()
  const lang = useSettings().settings.lang
  const { available, play } = useAudio()
  const [firstTone, setFirstTone] = useState<0 | 1 | 2 | 3 | 4>(0)
  const [mode, setMode] = useState<'explore' | 'drill'>('explore')
  const [qIdx, setQIdx] = useState(0)
  const [picked, setPicked] = useState<string | null>(null)
  const [score, setScore] = useState({ right: 0, total: 0 })

  const visible = firstTone === 0 ? TONE_PAIRS : TONE_PAIRS.filter((p) => p.t1 === firstTone)
  const neutralShort = t('basics.tones.pairs.neutralShort')

  const cur = DRILL_POOL[qIdx % DRILL_POOL.length]
  const curKey = `${cur.t1}+${cur.t2}`
  const choices = [cur.t2, ((cur.t2 % 4) + 1) as 1 | 2 | 3 | 4, (((cur.t2 + 1) % 4) + 1) as 1 | 2 | 3 | 4]
  const optionKeys = [...new Set([curKey, `${cur.t1}+${choices[1]}`, `${((cur.t1 % 4) + 1)}+${cur.t2}`, `${((cur.t1 + 1) % 4) + 1}+${choices[2]}`])].sort()

  const startDrill = () => {
    setMode('drill')
    setQIdx(0)
    setPicked(null)
    setScore({ right: 0, total: 0 })
    play(DRILL_POOL[0].hanzi)
  }

  const nextDrill = () => {
    const next = qIdx + 1
    setQIdx(next)
    setPicked(null)
    play(DRILL_POOL[next % DRILL_POOL.length].hanzi)
  }

  const pickOption = (key: string) => {
    if (picked) return
    const ok = key === curKey
    setPicked(key)
    setScore((s) => ({ right: s.right + (ok ? 1 : 0), total: s.total + 1 }))
    onQuizAnswer?.(ok)
  }

  return (
    <section className="card" aria-labelledby="tn-pairs">
      <h2 id="tn-pairs" className="card-title">
        {t('basics.tones.pairs.title')}
      </h2>
      <p className="muted">{t('basics.tones.pairs.hint')}</p>

      <div className="tone-pair-notes">
        <p className="tone-pair-callout">{t('basics.tones.pairs.halfThirdNote')}</p>
        <p className="tone-pair-callout">{t('basics.tones.pairs.neutralAfterNote')}</p>
      </div>

      <div className="syl-mode-row pairs-mode-row">
        <button
          type="button"
          className="btn btn-white btn-small"
          aria-pressed={mode === 'explore'}
          onClick={() => setMode('explore')}
        >
          {t('basics.tones.pairs.explore')}
        </button>
        <button
          type="button"
          className="btn btn-purple btn-small"
          disabled={!available}
          aria-pressed={mode === 'drill'}
          onClick={startDrill}
        >
          {t('basics.tones.pairs.drill')}
        </button>
      </div>

      {mode === 'explore' ? (
        <>
          <div className="syl-tabs" role="group" aria-label={t('basics.tones.pairs.filterLabel')}>
            {([0, 1, 2, 3, 4] as const).map((n) => (
              <button
                key={n}
                type="button"
                className={`syl-tab${firstTone === n ? ' is-active' : ''}`}
                aria-pressed={firstTone === n}
                onClick={() => setFirstTone(n)}
              >
                {n === 0 ? t('basics.tones.pairs.all') : t('basics.tones.pairs.startWith', { n })}
              </button>
            ))}
          </div>

          <ul className="sound-grid sound-grid-wide">
            {visible.map((it) => (
              <li key={`${it.t1}-${it.t2}`}>
                <button
                  type="button"
                  className="sound-tile tone-box tone-pair-tile"
                  disabled={!available}
                  aria-label={t('learn.audio.playLabel', { text: `${it.hanzi} ${it.pinyin}` })}
                  onClick={() => play(it.hanzi)}
                >
                  <span className="tone-pair-tag">
                    <span style={{ color: `var(--tone-${it.t1})` }}>{it.t1}</span>
                    <span>+</span>
                    <span style={{ color: `var(--tone-${it.t2})` }}>{toneTag(it.t2, neutralShort)}</span>
                  </span>
                  <ToneHanzi hanzi={it.hanzi} syllables={it.syllables} className="sound-hanzi-sm" />
                  <TonePinyin pinyin={it.pinyin} className="sound-pinyin" />
                  <span className="sound-meaning">{it.meaning[lang]}</span>
                  {it.note ? <span className="tone-pair-sub">{it.note[lang]}</span> : null}
                </button>
              </li>
            ))}
          </ul>
        </>
      ) : (
        <div className="pair-quiz tone-box">
          <div className="pair-quiz-head">
            <button type="button" className="btn btn-yellow" onClick={() => play(cur.hanzi)}>
              <SpeakerIcon />
              <span>{t('basics.pinyin.pairs.replay')}</span>
            </button>
            <span className="pair-score">
              {t('basics.pinyin.pairs.score', { right: score.right, total: score.total })}
            </span>
          </div>
          <p className="pair-quiz-prompt">{t('basics.tones.pairs.drillPrompt')}</p>
          <p className="tone-drill-word">
            <span className="hanzi" lang="zh-CN">
              {cur.hanzi}
            </span>
            <span className="muted">{cur.meaning[lang]}</span>
          </p>
          <div className="tone-drill-choices">
            {optionKeys.map((k) => {
              const [a, b] = k.split('+').map(Number)
              const isRight = picked !== null && k === curKey
              const isWrong = picked === k && k !== curKey
              return (
                <button
                  key={k}
                  type="button"
                  className={`pair-choice${isRight ? ' is-right' : ''}${isWrong ? ' is-wrong' : ''}`}
                  disabled={picked !== null}
                  onClick={() => pickOption(k)}
                >
                  <span className="tone-pair-choice-label">
                    <span style={{ color: `var(--tone-${a})` }}>{a}</span>
                    <span> + </span>
                    <span style={{ color: `var(--tone-${b})` }}>{toneTag(b, neutralShort)}</span>
                  </span>
                </button>
              )
            })}
          </div>
          {picked ? (
            <div className="pair-quiz-foot" aria-live="polite">
              <p className={picked === curKey ? 'pair-fb-ok' : 'pair-fb-no'}>
                {t(picked === curKey ? 'basics.pinyin.pairs.correct' : 'basics.pinyin.pairs.wrong')} —{' '}
                <TonePinyin pinyin={cur.pinyin} /> ({cur.t1}+{toneTag(cur.t2, neutralShort)})
              </p>
              <button type="button" className="btn btn-small" onClick={nextDrill}>
                {t('basics.pinyin.pairs.next')}
              </button>
            </div>
          ) : null}
        </div>
      )}
    </section>
  )
}
