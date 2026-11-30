import { useRef } from 'react'
import { LockIcon } from '../../components/icons'
import { useT } from '../../i18n/context'
import type { LessonUnitInfo } from '../../lib/lessons'
import { learnHref } from '../../lib/router'
import { useSettings } from '../../lib/settings-context'
import { useDocumentTitle, useFocusOnChange } from './hooks'

/** Langkah terkunci di dalam unit yang sudah terbuka (task 11 stage D). `todo` = pelajaran yang perlu diselesaikan dulu. */
export type LockedStep = { kind: 'lesson'; n: number; todo: number } | { kind: 'exam'; done: number; total: number; todo: number }

export function LockedScreen({ info, step }: { info: LessonUnitInfo; step?: LockedStep }) {
  const t = useT()
  const { settings } = useSettings()
  const h1 = useRef<HTMLHeadingElement>(null)
  const title = !step ? t('learn.locked.title') : step.kind === 'lesson' ? t('learn.locked.lessonTitle', { n: step.n }) : t('learn.locked.examTitle')
  useDocumentTitle(title)
  useFocusOnChange(h1, `locked:${info.id}:${step ? `${step.kind}:${step.todo}` : 'unit'}`)
  return (
    <section className="card locked-card">
      <span className="locked-icon" aria-hidden="true">
        <LockIcon />
      </span>
      <h1 ref={h1} tabIndex={-1} className="card-title">
        {title}
      </h1>
      {!step ? (
        <>
          <p>{t('learn.locked.body', { n: info.order, title: info.title[settings.lang], prev: info.order - 1 })}</p>
          <div className="row-actions">
            <a className="btn btn-purple" href={learnHref({ screen: 'skip', unitId: info.id })}>
              {t('learn.map.skip')}
            </a>
            <a className="btn btn-white" href={learnHref({ screen: 'map' })}>
              {t('learn.backToMap')}
            </a>
          </div>
        </>
      ) : (
        <>
          <p>
            {step.kind === 'lesson'
              ? t('learn.locked.lessonBody', { n: step.n, prev: step.n - 1, unit: info.order })
              : t('learn.locked.examBody', { unit: info.order, done: step.done, total: step.total })}
          </p>
          <div className="row-actions">
            <a className="btn btn-big" href={learnHref({ screen: 'lesson', unitId: info.id, n: step.todo })}>
              {t('learn.locked.toLesson', { n: step.todo })}
            </a>
            <a className="btn btn-white" href={learnHref({ screen: 'unit', unitId: info.id })}>
              {t('game.backToUnit')}
            </a>
          </div>
        </>
      )}
    </section>
  )
}
