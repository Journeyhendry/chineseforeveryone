// Halaman Progres (task 11 stage E): lencana level, unit emas, dan hasil ujian unit.
import { useT } from '../../i18n/context'
import { formatLongDate } from '../../lib/dates'
import { levelState } from '../../lib/level'
import type { LessonUnitInfo } from '../../lib/lessons'
import { unitClearedBy } from '../../lib/path'
import { isUnitGold, LEVELS, type Progress } from '../../lib/progress'
import { learnHref } from '../../lib/router'
import { useSettings } from '../../lib/settings-context'
import { GoldBadge } from '../learn/parts'
import { LevelBadge } from '../learn/level/LevelBadge'

const pct = (x: number) => `${Math.round(x * 100)}%`

export function LevelsCard({ progress, units }: { progress: Progress; units: LessonUnitInfo[] }) {
  const t = useT()
  const { settings } = useSettings()
  const fmt = (iso: string) => formatLongDate(iso, settings.lang)
  return (
    <section className="card progress-levels" aria-labelledby="levels-title">
      <h2 id="levels-title" className="card-title">
        {t('progress.levels.title')}
      </h2>
      <ul className="level-cards">
        {LEVELS.map((level) => {
          const r = progress.levels?.[level]
          const state = levelState(progress, level, units)
          const name = t(`level.name.${level}`)
          return (
            <li key={level} className={`level-card is-${state}`}>
              <LevelBadge level={level} earned={state === 'passed'} size={84} />
              <div className="level-card-body">
                <h3 className="level-card-name">{t('level.badgeName', { level: name })}</h3>
                <p className="level-card-state">
                  {r?.passedAt ? t('level.passedOn', { date: fmt(r.passedAt) }) : state === 'open' ? t('progress.levels.open') : t('progress.levels.notYet')}
                </p>
                {r && r.attempts > 0 ? <p className="level-card-score">{t('exam.last', { last: Math.round(r.lastScore * 100), best: Math.round(r.bestScore * 100) })}</p> : null}
                <a className="level-card-link" href={learnHref({ screen: 'level', level })}>
                  {state === 'locked' ? t('progress.levels.whatsLeft') : state === 'open' ? t('level.start') : t('level.startAgain')}
                  <span className="sr-only">: {t('level.title', { level: name })}</span>
                </a>
              </div>
            </li>
          )
        })}
      </ul>
    </section>
  )
}

type ExamStatus = 'gold' | 'passed' | 'skipped' | 'failed' | 'none'

export function ExamsCard({ progress, units }: { progress: Progress; units: LessonUnitInfo[] }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const gold = units.filter((u) => isUnitGold(progress, u.id))
  const status = (u: LessonUnitInfo): ExamStatus => {
    if (isUnitGold(progress, u.id)) return 'gold'
    const by = unitClearedBy(progress, u)
    if (by === 'exam' || by === 'legacy') return 'passed'
    if (by === 'skip') return 'skipped'
    return progress.exams?.[u.id] ? 'failed' : 'none'
  }
  return (
    <section className="card progress-exams" aria-labelledby="exams-title">
      <h2 id="exams-title" className="card-title">
        {t('progress.exams.title')}
      </h2>
      <div className="gold-summary">
        <p className="gold-count">
          <GoldBadge />
          <span>{t('progress.gold.count', { n: gold.length, total: units.length })}</span>
        </p>
        {gold.length > 0 ? (
          <ul className="gold-list" aria-label={t('progress.gold.listLabel')}>
            {gold.map((u) => (
              <li key={u.id}>
                <a href={learnHref({ screen: 'unit', unitId: u.id })}>{t('learn.unitNo', { n: u.order })}</a>
              </li>
            ))}
          </ul>
        ) : (
          <p className="muted gold-none">{t('progress.gold.none')}</p>
        )}
      </div>
      <div className="exam-table-wrap">
        <table className="box-table exam-table">
          <caption className="sr-only">{t('progress.exams.caption')}</caption>
          <thead>
            <tr>
              <th scope="col">{t('progress.exams.colUnit')}</th>
              <th scope="col">{t('progress.exams.colLast')}</th>
              <th scope="col">{t('progress.exams.colBest')}</th>
              <th scope="col">{t('progress.exams.colStatus')}</th>
            </tr>
          </thead>
          <tbody>
            {units.map((u) => {
              const e = progress.exams?.[u.id]
              const s = status(u)
              const tried = e !== undefined && e.attempts > 0
              return (
                <tr key={u.id} className={`exam-row is-${s}`}>
                  <th scope="row">
                    <a href={learnHref({ screen: 'unit', unitId: u.id })}>
                      <span className="exam-unit-no">{t('learn.unitNo', { n: u.order })}</span>
                      <span className="exam-unit-title">{u.title[lang]}</span>
                    </a>
                  </th>
                  <td>{tried ? pct(e.lastScore) : '–'}</td>
                  <td>{e ? pct(e.bestScore) : '–'}</td>
                  <td>
                    <span className={`exam-status status-${s}`}>{t(`progress.exams.status.${s}`)}</span>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <p className="muted box-note">{t('progress.exams.note')}</p>
    </section>
  )
}
