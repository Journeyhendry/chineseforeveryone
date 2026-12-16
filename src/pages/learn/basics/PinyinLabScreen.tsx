import { useRef, useState } from 'react'
import { useT } from '../../../i18n/context'
import type { BasicsData } from '../../../lib/basics'
import { learnHref } from '../../../lib/router'
import { useSettings } from '../../../lib/settings-context'
import { playSfx } from '../../../lib/sfx'
import { useDocumentTitle, useFocusOnChange } from '../hooks'
import { BackLink } from '../parts'
import { ListenRepeatCard, MinimalPairsCard, PinyinGuidesCard } from './PinyinExtras'
import { SyllableTable } from './SyllableTable'
import { TonePairs } from './TonePairs'

type LabTab = 'table' | 'repeat' | 'pairs' | 'tones' | 'guides'

const TABS: LabTab[] = ['table', 'repeat', 'pairs', 'tones', 'guides']

/** Lab Pinyin & Referensi Lengkap: Tabel 411 Suku Kata, Dengar & Ulangi, Pasangan Bunyi, Pasangan Nada, dan Panduan. */
export function PinyinLabScreen({ data }: { data: BasicsData }) {
  const t = useT()
  const { settings } = useSettings()
  const [tab, setTab] = useState<LabTab>('table')
  const h1 = useRef<HTMLHeadingElement>(null)
  useDocumentTitle(`${t('basics.lab.title')} · ${t('basics.eyebrow')}`)
  useFocusOnChange(h1, 'basics-lab')

  return (
    <div className="learn-basics">
      <BackLink href={learnHref({ screen: 'basics' })}>{t('basics.backToHome')}</BackLink>
      <header className="page-header unit-header">
        <span className="eyebrow">{t('basics.eyebrow')}</span>
        <h1 ref={h1} tabIndex={-1}>
          {t('basics.lab.title')}
        </h1>
        <p className="unit-header-desc">{t('basics.lab.desc')}</p>
      </header>

      <div className="syl-tabs lab-tabs" role="tablist" aria-label={t('basics.lab.tabsLabel')}>
        {TABS.map((k) => (
          <button
            key={k}
            type="button"
            role="tab"
            className={`syl-tab${tab === k ? ' is-active' : ''}`}
            aria-selected={tab === k}
            onClick={() => setTab(k)}
          >
            {t(`basics.lab.tab.${k}`)}
          </button>
        ))}
      </div>

      {tab === 'table' ? <SyllableTable finals={data.pinyin.finals.map((f) => f.sound)} /> : null}
      {tab === 'repeat' ? <ListenRepeatCard /> : null}
      {tab === 'pairs' ? (
        <MinimalPairsCard onQuizAnswer={(ok) => playSfx(ok ? 'correct' : 'wrong', settings.soundEffects)} />
      ) : null}
      {tab === 'tones' ? (
        <TonePairs onQuizAnswer={(ok) => playSfx(ok ? 'correct' : 'wrong', settings.soundEffects)} />
      ) : null}
      {tab === 'guides' ? <PinyinGuidesCard /> : null}
    </div>
  )
}
