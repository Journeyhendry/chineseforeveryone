import { CheckIcon } from '../../../components/icons'
import { useT } from '../../../i18n/context'
import { BASICS_MISSION_IDS } from '../../../lib/basics-missions'
import { basicsMissionsDoneCount } from '../../../lib/progress'
import { learnHref } from '../../../lib/router'
import { useProgress } from '../hooks'
import { Stars } from '../parts'
import { BasicsLevelEntry } from '../level/LevelEntry'
import './map-card.css'

/** Kartu Tahap 0 di peta belajar (di atas unit 1): 8 Misi Mini Interaktif + akses Lab Pinyin. */
export function BasicsMapCard() {
  const t = useT()
  const progress = useProgress()
  const done = basicsMissionsDoneCount(progress)
  const total = BASICS_MISSION_IDS.length
  const firstIdx = BASICS_MISSION_IDS.findIndex((id) => (progress.basicsMissions?.[id]?.stars ?? 0) < 1)
  const firstOrder = firstIdx >= 0 ? firstIdx + 1 : null
  return (
    <section className="card basics-map-card" aria-labelledby="basics-map-title">
      <div className="basics-map-head">
        <span className="unit-badge basics-map-badge" aria-hidden="true">
          {done === total ? <CheckIcon /> : '0'}
        </span>
        <div className="unit-body">
          <span className="unit-no">{t('basics.eyebrow')}</span>
          <h2 id="basics-map-title" className="unit-title">
            <a href={learnHref({ screen: 'basics' })}>{t('basics.home.title')}</a>
          </h2>
          <p className="unit-desc">{t('basics.map.desc')}</p>
          <p className="unit-meta">
            <span>{t('basics.mission.progress', { done, total })}</span>
            <span className={`unit-status status-${done === total ? 'done' : 'open'}`}>
              {t(done === total ? 'learn.status.done' : 'learn.status.open')}
            </span>
          </p>
        </div>
      </div>
      <ol className="basics-map-parts">
        {BASICS_MISSION_IDS.map((id, idx) => {
          const order = idx + 1
          const best = progress.basicsMissions?.[id]
          const isDone = (best?.stars ?? 0) >= 1
          return (
            <li key={id}>
              <a className={`basics-chip${isDone ? ' is-done' : ''}`} href={learnHref({ screen: 'basics-mission', n: order })}>
                <span className="basics-chip-no" aria-hidden="true">
                  {isDone ? <CheckIcon /> : order}
                </span>
                <span className="basics-chip-text">
                  <span>{t(`basics.mission.short.${id}`)}</span>
                  {isDone ? <span className="sr-only"> ({t('learn.status.done')})</span> : null}
                </span>
                {best ? <Stars stars={best.stars} className="basics-chip-stars" /> : null}
              </a>
            </li>
          )
        })}
      </ol>
      <div className="basics-map-actions">
        {firstOrder ? (
          <a className="btn btn-white basics-map-go" href={learnHref({ screen: 'basics-mission', n: firstOrder })}>
            {t(done > 0 ? 'basics.map.continue' : 'basics.map.start')}
            <span className="sr-only">: {t('basics.mission.label', { n: firstOrder })}</span>
          </a>
        ) : null}
        <a className="btn btn-purple btn-small" href={learnHref({ screen: 'basics-lab' })}>
          {t('basics.lab.shortBtn')}
        </a>
      </div>
      <BasicsLevelEntry />
    </section>
  )
}
