// Baris kecil "Ujian kelulusan Tahap 0" (task 11 stage E): di kartu Tahap 0 peta dan beranda Tahap 0.
// Tautan selalu bisa dibuka: saat terkunci, layar kunci menyebut bagian yang belum selesai.
import { formatLongDate } from '../../../lib/dates'
import { useT } from '../../../i18n/context'
import { basicsRemaining, levelState } from '../../../lib/level'
import { learnHref } from '../../../lib/router'
import { useSettings } from '../../../lib/settings-context'
import { useProgress } from '../hooks'
import { LevelBadge } from './LevelBadge'
import './level-badge.css'

export function BasicsLevelEntry() {
  const t = useT()
  const { settings } = useSettings()
  const progress = useProgress()
  const state = levelState(progress, 'basics', [])
  const left = basicsRemaining(progress).length
  const passedAt = progress.levels?.basics?.passedAt
  const date = passedAt ? formatLongDate(passedAt, settings.lang) : ''
  return (
    <div className={`level-entry is-${state}`}>
      <LevelBadge level="basics" earned={state === 'passed'} size={52} />
      <div className="level-entry-body">
        <a className="level-entry-link" href={learnHref({ screen: 'level', level: 'basics' })}>
          {t('level.title', { level: t('level.name.basics') })}
        </a>
        <span className="level-entry-state">
          {state === 'passed' ? t('level.passedOn', { date }) : state === 'open' ? t('level.state.openBasics') : t('level.map.left.basics', { n: left })}
        </span>
      </div>
    </div>
  )
}
