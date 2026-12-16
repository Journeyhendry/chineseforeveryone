// Peta belajar (task 11 stage D): jalur berliku. Tiap unit = titik pelajaran (0–3 bintang) + titik ujian;
// titik aktif menonjol; tombol "Lanjut belajar" selalu ke langkah berikutnya (lib/path.ts).
import { useCallback, useEffect, useRef, type ReactNode } from 'react'
import { ArrowRightIcon, CheckIcon, FlameIcon, LockIcon, StarIcon } from '../../components/icons'
import { useT, type TFunction } from '../../i18n/context'
import { formatLongDate } from '../../lib/dates'
import { currentStreak, dueWords, trackedCount } from '../../lib/leitner'
import type { LessonIndex, LessonUnitInfo } from '../../lib/lessons'
import { buildPath, nextStep, type ExamDot, type LessonDot, type NextStep, type UnitPath } from '../../lib/path'
import { hsk1Remaining, levelState } from '../../lib/level'
import { basicsDoneCount, basicsMissionsDoneCount, doneCount, MINI_LESSON_INDEX, type Progress } from '../../lib/progress'
import { hrefFor, learnHref } from '../../lib/router'
import type { Lang } from '../../lib/settings'
import { useSettings } from '../../lib/settings-context'
import { useDocumentTitle, useFocusOnChange, useProgress, useToday, useWordBank } from './hooks'
import { BasicsMapCard } from './basics/MapCard'
import { LevelBadge } from './level/LevelBadge'
import { GoldBadge, Stars } from './parts'
import { WelcomeCard } from './WelcomeCard'
import '../review/review.css'
import './map.css'

export function MapScreen({ index }: { index: LessonIndex }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const progress = useProgress()
  const units = index.units
  const path = buildPath(progress, units, MINI_LESSON_INDEX)
  const next = nextStep(progress, units, MINI_LESSON_INDEX)
  const fresh = Object.keys(progress.lessons ?? {}).length === 0 && doneCount(units, progress) === 0 && !progress.skipUnlockedThrough
  const showWelcome = fresh && !progress.onboarded && basicsMissionsDoneCount(progress) === 0 && basicsDoneCount(progress) === 0
  const done = doneCount(units, progress)
  const bank = useWordBank()
  const today = useToday()
  const streak = currentStreak(progress, today)
  // Kartu ulangan hanya tampil bila ada kata tercatat (di antara kata yang masih ada di data).
  const known = bank.status === 'ready' ? bank.data.knownIds : null
  const hasTracked = known ? trackedCount(progress, known) > 0 : false
  const dueCount = known ? dueWords(progress, today, known).length : 0
  const h1 = useRef<HTMLHeadingElement>(null)
  const pathRef = useRef<HTMLOListElement>(null)
  const didAutoScroll = useRef(false)
  useDocumentTitle(t('page.learn.title'))
  useFocusOnChange(h1, 'map')

  const scrollToActive = useCallback((focus = false) => {
    const root = pathRef.current
    if (!root) return
    const target = root.querySelector<HTMLElement>('.path-step.is-current, .path-unit.is-active')
    if (!target) return
    const reduced = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    target.scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' })
    if (focus) target.querySelector<HTMLElement>('a.dot, a')?.focus({ preventScroll: true })
  }, [])

  // Bila pengguna sudah punya progres (bukan baru mulai di Unit 1 Pelajaran 1), gulir otomatis ke posisi aktif sekali.
  useEffect(() => {
    if (didAutoScroll.current || fresh || next.kind === 'done') return
    didAutoScroll.current = true
    const id = window.requestAnimationFrame(() => scrollToActive(false))
    return () => window.cancelAnimationFrame(id)
  }, [fresh, next.kind, scrollToActive])

  return (
    <div className="learn-map">
      <header className="page-header map-header">
        <div>
          <span className="eyebrow">{t('page.learn.eyebrow')}</span>
          <h1 ref={h1} tabIndex={-1}>
            {t('learn.map.title')}
          </h1>
        </div>
        <p className="streak-chip">
          <FlameIcon />
          <span>{streak > 0 ? t('streak.chip', { n: streak }) : t('streak.chipZero')}</span>
        </p>
        <div className="map-summary">
          <span className="map-summary-text">{t('learn.map.done', { done, total: units.length })}</span>
          <div
            className="progress"
            role="progressbar"
            aria-label={t('learn.map.doneLabel')}
            aria-valuemin={0}
            aria-valuemax={units.length}
            aria-valuenow={done}
          >
            <div className="progress-fill progress-green" style={{ width: `${(100 * done) / units.length}%` }} />
          </div>
        </div>
      </header>

      <div className="map-layout">
        <div className="map-main">
          {showWelcome ? <WelcomeCard /> : null}
          <ContinueBar step={next} units={units} lang={lang} fresh={fresh} onJump={() => scrollToActive(true)} />
          <BasicsMapCard />
          <section className="card unit-path-card" aria-labelledby="path-title">
            <h2 id="path-title" className="sr-only">
              {t('learn.map.pathLabel')}
            </h2>
            <ol className="path" ref={pathRef}>
              {path.map((up) => (
                <UnitRow key={up.unit.id} up={up} lang={lang} />
              ))}
              <LevelRow progress={progress} units={units} current={next.kind === 'level'} />
            </ol>
          </section>
        </div>

        <aside className="map-aside">
          {hasTracked ? (
            <section className="card review-mini" aria-labelledby="review-mini-title">
              <h2 id="review-mini-title" className="card-title">
                {t('learn.map.reviewTitle')}
              </h2>
              <p>{dueCount > 0 ? t('learn.map.reviewDue', { n: dueCount }) : t('learn.map.reviewNone')}</p>
              <a className="btn btn-orange" href={hrefFor('ulang')}>
                {t('learn.map.reviewGo')}
              </a>
            </section>
          ) : null}
          <MapLegend />
          <section className="card card-soft" aria-labelledby="skip-info">
            <h2 id="skip-info" className="card-title">
              {t('learn.map.skipInfoTitle')}
            </h2>
            <p>{t('learn.map.skipInfo')}</p>
          </section>
        </aside>
      </div>
    </div>
  )
}

// ---------- tombol lanjut ----------

function stepHref(step: NextStep): string {
  if (step.kind === 'basics-mission') return learnHref({ screen: 'basics-mission', n: step.n })
  if (step.kind === 'lesson') return learnHref({ screen: 'lesson', unitId: step.unitId, n: step.n })
  if (step.kind === 'exam') return learnHref({ screen: 'practice', unitId: step.unitId })
  if (step.kind === 'level') return learnHref({ screen: 'level', level: step.level })
  return hrefFor('ulang')
}

function ContinueBar({ step, units, lang, fresh, onJump }: { step: NextStep; units: LessonUnitInfo[]; lang: Lang; fresh: boolean; onJump: () => void }) {
  const t = useT()
  const unit =
    step.kind === 'done' || step.kind === 'level' || step.kind === 'basics-mission'
      ? undefined
      : units.find((u) => u.id === step.unitId)
  const what =
    step.kind === 'basics-mission'
      ? t('learn.map.nextBasicsMission', { n: step.n })
      : step.kind === 'lesson' && unit
        ? t('learn.map.nextLesson', { u: unit.order, n: step.n })
        : step.kind === 'exam' && unit
          ? t('learn.map.nextExam', { u: unit.order })
          : step.kind === 'level'
            ? t('learn.map.nextLevel')
            : t('learn.map.allDone')
  return (
    <section className="continue-bar" aria-labelledby="continue-title">
      <div className="continue-text">
        <h2 id="continue-title" className="continue-label">
          {t('learn.map.nextLabel')}
        </h2>
        <p className="continue-what">
          <span className="continue-step">{what}</span>{' '}
          {unit ? <span className="continue-unit">{unit.title[lang]}</span> : null}
        </p>
      </div>
      <div className="continue-actions">
        {step.kind !== 'done' ? (
          <button type="button" className="btn btn-white btn-small btn-jump" onClick={onJump}>
            {t('learn.map.jumpToActive')}
          </button>
        ) : null}
        <a className="btn btn-big btn-continue" href={stepHref(step)}>
          <span>{step.kind === 'done' ? t('learn.map.reviewGo') : fresh ? t('learn.map.start') : t('learn.map.continue')}</span>
          <ArrowRightIcon />
        </a>
      </div>
    </section>
  )
}

// ---------- jalur ----------

function statusText(t: TFunction, up: UnitPath): string {
  if (up.status === 'locked') return t('learn.status.locked')
  if (up.clearedBy === 'skip') return t('learn.status.skipped')
  if (up.status === 'cleared') return t('learn.status.done')
  return t('learn.status.open')
}

function UnitRow({ up, lang }: { up: UnitPath<LessonUnitInfo>; lang: Lang }) {
  const t = useT()
  const u = up.unit
  const locked = up.status === 'locked'
  const active = up.exam.current || up.lessons.some((d) => d.current)
  const titleId = `path-unit-${u.id}`
  return (
    <li className={`path-unit is-${up.status}${active ? ' is-active' : ''}`} aria-labelledby={titleId}>
      <div className="path-unit-head">
        <span className="unit-badge" aria-hidden="true">
          {locked ? <LockIcon /> : up.status === 'cleared' ? <CheckIcon /> : u.order}
        </span>
        <div className="unit-body">
          <span className="unit-no">{t('learn.unitNo', { n: u.order })}</span>
          <h3 className="unit-title" id={titleId}>
            {locked ? <span>{u.title[lang]}</span> : <a href={learnHref({ screen: 'unit', unitId: u.id })}>{u.title[lang]}</a>}
          </h3>
          <p className="unit-desc">{u.description[lang]}</p>
          <p className="unit-meta">
            <span>{t('learn.wordCount', { n: u.wordCount })}</span>
            <span className={`unit-status status-${up.status}`}>{statusText(t, up)}</span>
            {up.exam.gold ? <GoldBadge /> : null}
          </p>
          {locked ? (
            <a className="btn-skip" href={learnHref({ screen: 'skip', unitId: u.id })}>
              <ArrowRightIcon />
              <span>
                {t('learn.map.skip')}
                <span className="sr-only">: {t('learn.unitNo', { n: u.order })}</span>
              </span>
            </a>
          ) : null}
        </div>
      </div>
      <ol className="path-steps" aria-label={t('learn.map.stepsLabel', { u: u.order })}>
        {up.lessons.map((d) => (
          <LessonStep key={d.id} up={up} d={d} />
        ))}
        <ExamStep up={up} e={up.exam} />
      </ol>
    </li>
  )
}

function LessonStep({ up, d }: { up: UnitPath; d: LessonDot }) {
  const t = useT()
  const u = up.unit
  const name = t('learn.dot.lesson', { u: u.order, n: d.n })
  const reason = up.status === 'locked' ? t('learn.dot.lockedUnit', { prev: u.order - 1 }) : t('learn.dot.lockedLesson', { prev: d.n - 1 })
  const cls = `path-step step-lesson is-${d.state}${d.current ? ' is-current' : ''}`
  if (d.state === 'locked') {
    return (
      <li className={cls}>
        <span className="dot" role="img" aria-label={`${name}, ${t('learn.dot.locked')}. ${reason}`} title={reason}>
          <LockIcon />
        </span>
        <span className="dot-caption" aria-hidden="true">
          {d.n}
        </span>
      </li>
    )
  }
  const state = d.state === 'done' ? t('learn.stars', { n: d.stars }) : d.current ? t('learn.dot.current').toLowerCase() : t('learn.dot.new')
  return (
    <li className={cls}>
      {d.current ? (
        <span className="dot-flag" aria-hidden="true">
          {t('learn.dot.start')}
        </span>
      ) : null}
      <a className="dot" href={learnHref({ screen: 'lesson', unitId: u.id, n: d.n })} aria-label={`${name}, ${state}`}>
        {d.state === 'done' ? <CheckIcon /> : <span className="dot-no">{d.n}</span>}
      </a>
      <span className="dot-caption" aria-hidden="true">
        {d.state === 'done' ? <Stars stars={d.stars} className="dot-stars" /> : d.current ? null : d.n}
      </span>
    </li>
  )
}

function ExamStep({ up, e }: { up: UnitPath; e: ExamDot }) {
  const t = useT()
  const u = up.unit
  const name = t('learn.dot.exam', { u: u.order })
  const cls = `path-step step-exam is-${e.state}${e.current ? ' is-current' : ''}${e.gold ? ' is-gold' : ''}`
  if (e.state === 'locked') {
    const reason = up.status === 'locked' ? t('learn.dot.lockedUnit', { prev: u.order - 1 }) : t('learn.dot.lockedExam')
    return (
      <li className={cls}>
        <span className="dot" role="img" aria-label={`${name}, ${t('learn.dot.locked')}. ${reason}`} title={reason}>
          <LockIcon />
        </span>
        <span className="dot-caption" aria-hidden="true">
          {t('learn.dot.examShort')}
        </span>
      </li>
    )
  }
  const state =
    e.state === 'passed' ? (e.gold ? t('learn.dot.gold') : t('learn.dot.passed')) : e.state === 'skipped' ? t('learn.dot.skipped') : e.current ? t('learn.dot.current').toLowerCase() : t('learn.dot.open')
  return (
    <li className={cls}>
      {e.current ? (
        <span className="dot-flag" aria-hidden="true">
          {t('learn.dot.examShort')}
        </span>
      ) : null}
      <a className="dot" href={learnHref({ screen: 'practice', unitId: u.id })} aria-label={`${name}, ${state}`}>
        {e.state === 'passed' ? e.gold ? <StarIcon filled /> : <CheckIcon /> : e.state === 'skipped' ? <ArrowRightIcon /> : <StarIcon filled={false} />}
      </a>
      <span className="dot-caption" aria-hidden="true">
        {e.gold ? t('exam.gold') : t('learn.dot.examShort')}
      </span>
    </li>
  )
}

// ---------- ujian kelulusan HSK 1 (stage E): titik terakhir jalur ----------

function LevelRow({ progress, units, current }: { progress: Progress; units: LessonUnitInfo[]; current: boolean }) {
  const t = useT()
  const { settings } = useSettings()
  const state = levelState(progress, 'hsk1', units)
  const left = hsk1Remaining(progress, units).length
  const name = t('level.name.hsk1')
  const passedAt = progress.levels?.hsk1?.passedAt
  const href = learnHref({ screen: 'level', level: 'hsk1' })
  const date = passedAt ? formatLongDate(passedAt, settings.lang) : ''
  return (
    <li className={`path-unit path-level is-${state === 'passed' ? 'cleared' : state}${current ? ' is-active' : ''}`} aria-labelledby="path-level-title">
      <div className="path-unit-head">
        <LevelBadge level="hsk1" earned={state === 'passed'} size={64} />
        <div className="unit-body">
          <span className="unit-no">{t('level.eyebrow')}</span>
          <h3 className="unit-title" id="path-level-title">
            <a href={href}>{t('level.title', { level: name })}</a>
          </h3>
          <p className="unit-desc">{t('level.map.desc.hsk1')}</p>
          <p className="unit-meta">
            <span className={`unit-status status-${state === 'passed' ? 'done' : state}`}>
              {state === 'passed' ? t('level.passedOn', { date }) : state === 'open' ? t('level.state.open') : t('level.map.left.hsk1', { n: left })}
            </span>
          </p>
          {state !== 'locked' ? (
            <a className={`btn ${state === 'open' ? 'btn-orange' : 'btn-white'} level-map-go`} href={href}>
              {state === 'open' ? t('level.start') : t('level.startAgain')}
            </a>
          ) : null}
        </div>
      </div>
    </li>
  )
}

// ---------- keterangan ----------

function MapLegend() {
  const t = useT()
  const items: [string, string, ReactNode][] = [
    ['is-current', t('learn.map.legendCurrent'), <span key="1" className="dot-no">1</span>],
    ['is-done', t('learn.map.legendDone'), <CheckIcon key="c" />],
    ['is-open', t('learn.map.legendOpen'), <span key="2" className="dot-no">2</span>],
    ['is-locked', t('learn.map.legendLocked'), <LockIcon key="l" />],
  ]
  return (
    <section className="card map-legend" aria-labelledby="legend-title">
      <h2 id="legend-title" className="card-title">
        {t('learn.map.legendTitle')}
      </h2>
      <ul className="legend-list">
        {items.map(([cls, label, icon]) => (
          <li key={cls} className={`path-step step-lesson ${cls}`}>
            <span className="dot" aria-hidden="true">
              {icon}
            </span>
            <span>{label}</span>
          </li>
        ))}
        <li className="path-step step-exam is-passed">
          <span className="dot" aria-hidden="true">
            <CheckIcon />
          </span>
          <span>{t('learn.map.legendExam')}</span>
        </li>
      </ul>
      <p className="legend-rules">{t('learn.map.rules')}</p>
    </section>
  )
}
