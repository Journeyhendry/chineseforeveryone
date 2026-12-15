import { useState } from 'react'
import { useT } from '../../../i18n/context'
import type { AudioItem, BasicsData, SoundItem } from '../../../lib/basics'
import { useSettings } from '../../../lib/settings-context'
import { playSfx } from '../../../lib/sfx'
import { TonePinyin } from '../parts'
import { useInitialPlayer } from './audio'
import { AudioNote, SoundTile } from './common'
import { ListenRepeatCard, MinimalPairsCard, PinyinGuidesCard } from './PinyinExtras'
import { SyllableTable } from './SyllableTable'

const INITIAL_GROUPS = ['lips', 'tongueTip', 'throat', 'flat', 'curled', 'teeth', 'semi'] as const
const FINAL_GROUPS = ['simple', 'compound', 'nasal'] as const

export function PinyinPart({ data }: { data: BasicsData }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const p = data.pinyin
  return (
    <>
      <section className="card basics-intro" aria-labelledby="py-what">
        <h2 id="py-what" className="card-title">
          {t('basics.pinyin.what')}
        </h2>
        <p>{p.intro[lang]}</p>
        <p className="syllable-formula tone-box" aria-label={t('basics.pinyin.formulaLabel')}>
          <span className="formula-part">
            <b>m</b>
            <small>{t('basics.pinyin.initial')}</small>
          </span>
          <span aria-hidden="true">+</span>
          <span className="formula-part">
            <b>a</b>
            <small>{t('basics.pinyin.final')}</small>
          </span>
          <span aria-hidden="true">+</span>
          <span className="formula-part">
            <b style={{ color: 'var(--tone-1)' }}>¯</b>
            <small>{t('tone.1')}</small>
          </span>
          <span aria-hidden="true">=</span>
          <span className="formula-part">
            <b lang="zh-Latn-pinyin" style={{ color: 'var(--tone-1)' }}>
              mā
            </b>
            <small lang="zh-CN" className="hanzi">
              妈
            </small>
          </span>
        </p>
        <AudioNote items={[...p.initials, ...p.finals, ...p.initials.flatMap((i) => (i.reading ? [i.reading] : []))]} />
      </section>

      <SoundTable
        id="py-initials"
        title={t('basics.pinyin.initials', { n: p.initials.length })}
        hint={t('basics.pinyin.initialsHint')}
        items={p.initials}
        groups={INITIAL_GROUPS.map((g) => ({ id: g, label: t(`basics.pinyin.group.${g}`) }))}
        withReading
      />
      <SoundTable
        id="py-finals"
        title={t('basics.pinyin.finals', { n: p.finals.length })}
        hint={t('basics.pinyin.finalsHint')}
        items={p.finals}
        groups={FINAL_GROUPS.map((g) => ({ id: g, label: t(`basics.pinyin.group.${g}`) }))}
      />
      <SyllableTable finals={p.finals.map((f) => f.sound)} />
      <ListenRepeatCard />
      <MinimalPairsCard onQuizAnswer={(ok) => playSfx(ok ? 'correct' : 'wrong', settings.soundEffects)} />
      <PinyinGuidesCard />
    </>
  )
}

function SoundTable({
  id,
  title,
  hint,
  items,
  groups,
  withReading = false,
}: {
  id: string
  title: string
  hint: string
  items: SoundItem[]
  groups: { id: string; label: string }[]
  /** Bunyi awal (task 0b): kartu memutar bunyi huruf (bō) lalu contoh kata (八 bā); ada tombol "Pelan". */
  withReading?: boolean
}) {
  const t = useT()
  const lang = useSettings().settings.lang
  const notes = items.filter((i) => i.note)
  const playInitial = useInitialPlayer()
  const [slow, setSlow] = useState(false)
  const label = (s: SoundItem) => {
    const word = `${s.hanzi} ${s.pinyin}`
    if (!withReading || !s.reading) return `${s.sound}: ${word}`
    return `${s.sound}: ${t('basics.pinyin.readingLabel', { reading: s.reading.pinyin, word })}${slow ? ` (${t('learn.audio.slow')})` : ''}`
  }
  return (
    <section className="card" aria-labelledby={id}>
      <h2 id={id} className="card-title">
        {title}
      </h2>
      <p className="muted">{hint}</p>
      {withReading ? (
        <p className="sound-slow-row">
          <button type="button" className="btn btn-white btn-small" aria-pressed={slow} onClick={() => setSlow((v) => !v)}>
            {t('basics.pinyin.slow')}
          </button>
          <span className="muted">{t(slow ? 'basics.pinyin.slowOn' : 'basics.pinyin.slowOff')}</span>
        </p>
      ) : null}
      {groups.map((g) => {
        const list = items.filter((i) => i.group === g.id)
        if (list.length === 0) return null
        return (
          <div key={g.id} className="sound-group">
            <h3 className="sound-group-title">{g.label}</h3>
            <ul className="sound-grid">
              {list.map((s) => (
                <li key={s.audioId}>
                  <SoundTile
                    item={s}
                    label={label(s)}
                    className="sound-tile-pinyin"
                    playItem={withReading ? () => playInitial(s, slow) : undefined}
                  >
                    <span className="sound-big" lang="zh-Latn-pinyin">
                      {s.sound}
                    </span>
                    {withReading && s.reading ? <ReadingLine reading={s.reading} /> : null}
                    <span className="sound-example">
                      <span lang="zh-CN" className="hanzi">
                        {s.hanzi}
                      </span>{' '}
                      <TonePinyin pinyin={s.pinyin} />
                    </span>
                    {s.note ? (
                      <span className="sound-flag" aria-hidden="true">
                        !
                      </span>
                    ) : null}
                  </SoundTile>
                </li>
              ))}
            </ul>
          </div>
        )
      })}
      {notes.length > 0 ? (
        <div className="sound-notes">
          <h3 className="sound-group-title">
            <span className="sound-flag sound-flag-inline" aria-hidden="true">
              !
            </span>{' '}
            {t('basics.pinyin.notes')}
          </h3>
          <dl className="note-list">
            {notes.map((s) => (
              <div key={s.audioId} className="note-item">
                <dt lang="zh-Latn-pinyin">{s.sound}</dt>
                <dd>{s.note![lang]}</dd>
              </div>
            ))}
          </dl>
        </div>
      ) : null}
    </section>
  )
}

/** Cara membaca bunyi awal (mis. "→ bō"), berwarna nada 1. */
function ReadingLine({ reading }: { reading: AudioItem }) {
  return (
    <span className="sound-reading">
      <span aria-hidden="true">→ </span>
      <TonePinyin pinyin={reading.pinyin} />
    </span>
  )
}
