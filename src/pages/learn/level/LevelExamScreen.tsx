// Ujian kelulusan level (task 11 stage E), dimuat malas dari LearnPage di #/belajar/ujian-level/<hsk1|tahap-0>.
// Terkunci -> layar kunci + daftar unit/bagian yang belum selesai. Terbuka -> pembuka -> 40 soal acak dari seluruh level
// (HSK 1: ExamRunner ujian unit; Tahap 0: BasicsQuizRunner) -> lulus (lencana + tanggal, disimpan di perangkat) atau
// belum lulus (unit/bagian yang perlu diulang, masing-masing dengan tautan, + "Ujian ulang" dengan soal lain).
import { useMemo, useRef, useState } from 'react'
import { LockIcon } from '../../../components/icons'
import { useT } from '../../../i18n/context'
import basicsBankUrl from '../../../../data/basics/question-bank.json?url'
import { waitForAudio } from '../../../lib/audio'
import { BASICS_PARTS, type BasicsPart } from '../../../lib/basics'
import { loadBasicsAudio } from '../../../lib/basics-audio'
import type { BasicsBankFile, BasicsBankQuestion } from '../../../lib/basics-bank'
import { formatLongDate, localDay } from '../../../lib/dates'
import { recordAnswers } from '../../../lib/leitner'
import type { LessonIndex, LessonUnitInfo } from '../../../lib/lessons'
import {
  basicsRemaining,
  basicsReviewParts,
  drawBasicsLevel,
  drawHsk1Level,
  hsk1Remaining,
  hsk1ReviewUnits,
  isLevelOpen,
  LEVEL_EXAM_LENGTH,
  type ReviewGroup,
} from '../../../lib/level'
import { recordLevelResult, SKIP_PASS, type LevelId } from '../../../lib/progress'
import type { BankQuestion } from '../../../lib/question-bank'
import { hrefFor, learnHref } from '../../../lib/router'
import { useSettings } from '../../../lib/settings-context'
import { BasicsQuizRunner } from '../basics/BasicsQuiz'
import { loadExamData } from '../exam/data'
import { ExamRunner } from '../exam/ExamRunner'
import { go, isInteractiveTarget, updateProgress, useDocumentTitle, useFocusOnChange, useHotkeys, useProgress, useResource } from '../hooks'
import { BackLink, LoadState } from '../parts'
import { LevelBadge } from './LevelBadge'
import '../quiz.css'
import '../exam/exam.css'
import './level.css'

const pct = (x: number) => Math.round(x * 100)

let basicsBankPromise: Promise<BasicsBankQuestion[]> | null = null
function loadBasicsBank(): Promise<BasicsBankQuestion[]> {
  basicsBankPromise ??= fetch(basicsBankUrl)
    .then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`)
      return r.json() as Promise<BasicsBankFile>
    })
    .then((f) => f.questions)
  basicsBankPromise.catch(() => (basicsBankPromise = null))
  return basicsBankPromise
}

/** Hasil satu ujian level, bentuk sama untuk kedua level. `groups` = unit/bagian asal soal yang salah. */
interface LevelOutcome {
  correct: number
  total: number
  ids: string[]
  groups: ReviewGroup[]
}

type Phase<Q> = { name: 'intro' } | { name: 'exam'; run: number; questions: Q[] } | { name: 'result'; run: number; r: LevelOutcome }

export default function LevelRoute({ level, index }: { level: LevelId; index: LessonIndex }) {
  const progress = useProgress()
  if (!isLevelOpen(progress, level, index.units)) return <LevelLocked level={level} index={index} />
  return level === 'hsk1' ? <Hsk1Level index={index} /> : <BasicsLevel />
}

// ---------- terkunci ----------

function LevelLocked({ level, index }: { level: LevelId; index: LessonIndex }) {
  const t = useT()
  const { settings } = useSettings()
  const progress = useProgress()
  const h1 = useRef<HTMLHeadingElement>(null)
  const name = t(`level.name.${level}`)
  const title = t('level.locked.title', { level: name })
  useDocumentTitle(title)
  useFocusOnChange(h1, `level-locked:${level}`)
  const units = level === 'hsk1' ? hsk1Remaining(progress, index.units) : []
  const parts = level === 'basics' ? basicsRemaining(progress) : []
  const left = level === 'hsk1' ? units.length : parts.length
  const total = level === 'hsk1' ? index.units.length : BASICS_PARTS.length
  return (
    <div className="learn-level">
      <BackLink href={level === 'hsk1' ? learnHref({ screen: 'map' }) : learnHref({ screen: 'basics' })}>{level === 'hsk1' ? t('learn.backToMap') : t('basics.backToHome')}</BackLink>
      <section className="card locked-card level-locked" aria-labelledby="level-locked-title">
        <div className="level-locked-head">
          <span className="locked-icon" aria-hidden="true">
            <LockIcon />
          </span>
          <h1 id="level-locked-title" ref={h1} tabIndex={-1} className="card-title">
            {title}
          </h1>
        </div>
        <p>{t(`level.locked.body.${level}`, { total, n: left })}</p>
        <h2 className="level-list-title">{t(`level.locked.remaining.${level}`, { n: left })}</h2>
        <ul className="level-todo">
          {level === 'hsk1'
            ? units.map((u) => (
                <li key={u.id}>
                  <a className="level-todo-link" href={learnHref({ screen: 'unit', unitId: u.id })}>
                    <span className="level-todo-no">{t('learn.unitNo', { n: u.order })}</span>
                    <span className="level-todo-name">{u.title[settings.lang]}</span>
                  </a>
                </li>
              ))
            : parts.map((part) => (
                <li key={part}>
                  <a className="level-todo-link" href={learnHref({ screen: 'basics-part', part })}>
                    <span className="level-todo-no">{t('basics.partNo', { n: BASICS_PARTS.indexOf(part) + 1 })}</span>
                    <span className="level-todo-name">{t(`basics.part.${part}.title`)}</span>
                  </a>
                </li>
              ))}
        </ul>
        {level === 'hsk1' ? <p className="muted">{t('level.locked.skipHint')}</p> : null}
        <div className="row-actions">
          {level === 'hsk1' ? (
            <a className="btn btn-big" href={learnHref({ screen: 'unit', unitId: units[0]?.id ?? 'u01' })}>
              {t('level.locked.toFirst', { n: units[0]?.order ?? 1 })}
            </a>
          ) : (
            <a className="btn btn-big" href={learnHref({ screen: 'basics-part', part: parts[0] ?? 'pinyin' })}>
              {t('level.locked.toPart', { n: BASICS_PARTS.indexOf(parts[0] ?? 'pinyin') + 1 })}
            </a>
          )}
          <a className="btn btn-white" href={learnHref({ screen: 'map' })}>
            {t('learn.backToMap')}
          </a>
        </div>
      </section>
    </div>
  )
}

// ---------- HSK 1 ----------

function Hsk1Level({ index }: { index: LessonIndex }) {
  const t = useT()
  const data = useResource('exam-data', loadExamData)
  const progress = useProgress()
  const [phase, setPhase] = useState<Phase<BankQuestion>>({ name: 'intro' })
  const [run, setRun] = useState(0)
  const ready = data.status === 'ready' ? data.data : null
  useLevelTitle('hsk1', phase.name)
  const start = async (nextRun: number) => {
    if (!ready) return
    const audio = await waitForAudio()
    const questions = drawHsk1Level(
      ready.bank,
      index.units.map((u) => u.id),
      progress.levels?.hsk1?.lastQuestionIds ?? [],
      { seed: Date.now() & 0x7fffffff, audio },
    )
    setRun(nextRun)
    setPhase({ name: 'exam', run: nextRun, questions })
  }
  if (phase.name === 'exam' && ready) {
    return (
      <ExamRunner
        key={phase.run}
        questions={phase.questions}
        words={ready.words}
        speakers={ready.speakers}
        session={`level:hsk1:${phase.run}`}
        exitHref={learnHref({ screen: 'map' })}
        exitLabel={t('learn.backToMap')}
        context={t('level.title', { level: t('level.name.hsk1') })}
        onFinish={(r) => {
          const now = new Date()
          // Disimpan sekali: hasil ujian level (+ lencana bila lulus) dan jadwal ulang kata (seperti ujian unit).
          updateProgress((p) => recordAnswers(recordLevelResult(p, 'hsk1', r.total ? r.correct / r.total : 0, r.ids, now), r.answers, localDay(now), 'practice'))
          setPhase({ name: 'result', run: phase.run, r: { correct: r.correct, total: r.total, ids: r.ids, groups: hsk1ReviewUnits(r.missed, index.units) } })
        }}
      />
    )
  }
  if (phase.name === 'result') {
    return <LevelResultView key={phase.run} level="hsk1" r={phase.r} units={index.units} onRetake={() => void start(run + 1)} />
  }
  return <LevelIntro level="hsk1" run={run} status={data.status} retry={data.retry} onStart={() => void start(run)} />
}

// ---------- Tahap 0 ----------

function BasicsLevel() {
  const t = useT()
  const bank = useResource('basics-bank', loadBasicsBank)
  const progress = useProgress()
  const [phase, setPhase] = useState<Phase<BasicsBankQuestion>>({ name: 'intro' })
  const [run, setRun] = useState(0)
  useLevelTitle('basics', phase.name)
  const start = async (nextRun: number) => {
    if (bank.status !== 'ready') return
    const [device, files] = await Promise.all([waitForAudio(), loadBasicsAudio()])
    // Soal dengar hanya bila suaranya bisa diputar (file, atau suara perangkat).
    const playable = bank.data.filter((q) => !q.kind.startsWith('listen-') || (q.audio !== undefined && (files.has(q.audio.audioId) || device)))
    const questions = drawBasicsLevel(playable, progress.levels?.basics?.lastQuestionIds ?? [], { seed: Date.now() & 0x7fffffff })
    setRun(nextRun)
    setPhase({ name: 'exam', run: nextRun, questions })
  }
  if (phase.name === 'exam') {
    const questions = phase.questions
    return (
      <BasicsQuizRunner
        key={phase.run}
        questions={questions}
        session={`level:basics:${phase.run}`}
        exitHref={learnHref({ screen: 'basics' })}
        exitLabel={t('basics.backToHome')}
        context={t('level.title', { level: t('level.name.basics') })}
        onFinish={(r) => {
          const ids = questions.map((q) => q.id)
          updateProgress((p) => recordLevelResult(p, 'basics', r.total ? r.correct / r.total : 0, ids, new Date()))
          setPhase({ name: 'result', run: phase.run, r: { correct: r.correct, total: r.total, ids, groups: basicsReviewParts(r.wrong as BasicsBankQuestion[]) } })
        }}
      />
    )
  }
  if (phase.name === 'result') {
    return <LevelResultView key={phase.run} level="basics" r={phase.r} units={[]} onRetake={() => void start(run + 1)} />
  }
  return <LevelIntro level="basics" run={run} status={bank.status} retry={bank.retry} onStart={() => void start(run)} />
}

// ---------- bersama ----------

function useLevelTitle(level: LevelId, phase: 'intro' | 'exam' | 'result') {
  const t = useT()
  const title = t('level.title', { level: t(`level.name.${level}`) })
  useDocumentTitle(phase === 'result' ? `${t('learn.result.screen')} · ${title}` : title)
}

function LevelIntro({ level, run, status, retry, onStart }: { level: LevelId; run: number; status: 'loading' | 'error' | 'ready'; retry: () => void; onStart: () => void }) {
  const t = useT()
  const { settings } = useSettings()
  const progress = useProgress()
  const h1 = useRef<HTMLHeadingElement>(null)
  useFocusOnChange(h1, `level-intro:${level}:${run}`, run > 0)
  const name = t(`level.name.${level}`)
  const last = progress.levels?.[level]
  const passedAt = last?.passedAt
  useHotkeys((e) => {
    if (e.key === 'Enter' && status === 'ready' && !isInteractiveTarget(e.target)) {
      e.preventDefault()
      onStart()
    }
  })
  return (
    <div className="learn-level">
      <BackLink href={level === 'hsk1' ? learnHref({ screen: 'map' }) : learnHref({ screen: 'basics' })}>{level === 'hsk1' ? t('learn.backToMap') : t('basics.backToHome')}</BackLink>
      <section className="card level-intro" aria-labelledby="level-intro-title">
        <LevelBadge level={level} earned={passedAt !== undefined} size={120} label={passedAt ? t('level.badgeLabel', { level: name, date: formatLongDate(passedAt, settings.lang) }) : t('level.badgeLocked', { level: name })} />
        <div className="level-intro-body">
          <span className="eyebrow">{t('level.eyebrow')}</span>
          <h1 id="level-intro-title" ref={h1} tabIndex={-1} className="card-title">
            {t('level.title', { level: name })}
          </h1>
          <p>{t(`level.intro.${level}`, { count: LEVEL_EXAM_LENGTH, pct: pct(SKIP_PASS) })}</p>
          <p className="muted">{t('level.introNote')}</p>
          {last && last.attempts > 0 ? <p className="exam-last">{t('exam.last', { last: pct(last.lastScore), best: pct(last.bestScore) })}</p> : null}
          {passedAt ? <p className="level-passed-on">{t('level.passedOn', { date: formatLongDate(passedAt, settings.lang) })}</p> : null}
          {status === 'ready' ? (
            <div className="row-actions">
              <button type="button" className="btn btn-big" onClick={onStart}>
                {passedAt ? t('level.startAgain') : t('level.start')}
              </button>
              <span className="key-hint">{t('exam.startKey')}</span>
            </div>
          ) : (
            <LoadState status={status} retry={retry} />
          )}
        </div>
      </section>
    </div>
  )
}

function LevelResultView({ level, r, units, onRetake }: { level: LevelId; r: LevelOutcome; units: readonly LessonUnitInfo[]; onRetake: () => void }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const progress = useProgress()
  const h1 = useRef<HTMLHeadingElement>(null)
  useFocusOnChange(h1, 'level-result', true)
  const score = r.total ? r.correct / r.total : 0
  const pass = score >= SKIP_PASS
  const name = t(`level.name.${level}`)
  const passedAt = progress.levels?.[level]?.passedAt
  const date = passedAt ? formatLongDate(passedAt, lang) : ''
  const byId = useMemo(() => new Map(units.map((u) => [u.id, u])), [units])
  const reviewHref = (id: string) => (level === 'hsk1' ? learnHref({ screen: 'unit', unitId: id }) : learnHref({ screen: 'basics-part', part: id as BasicsPart }))
  const groupName = (id: string) => {
    if (level === 'basics') return { no: t('basics.partNo', { n: BASICS_PARTS.indexOf(id as BasicsPart) + 1 }), title: t(`basics.part.${id as BasicsPart}.title`) }
    const u = byId.get(id)
    return { no: t('learn.unitNo', { n: u?.order ?? 0 }), title: u?.title[lang] ?? id }
  }
  const first = r.groups[0]
  useHotkeys((e) => {
    if (e.key !== 'Enter' || isInteractiveTarget(e.target)) return
    e.preventDefault()
    if (pass) go(hrefFor('progres'))
    else if (first) go(reviewHref(first.id))
  })
  return (
    <section className={`card result-card level-result${pass ? ' is-pass' : ' is-fail'}`} aria-labelledby="level-result-title">
      {pass ? (
        <div className="level-result-badge">
          <LevelBadge level={level} earned size={150} pop label={t('level.badgeLabel', { level: name, date })} />
          <span className="level-result-date">{t('level.passedOn', { date })}</span>
        </div>
      ) : null}
      <h1 id="level-result-title" ref={h1} tabIndex={-1} className="result-title">
        {pass ? t('level.passTitle', { level: name }) : t('exam.failTitle')}
      </h1>
      <p className="result-score">{t('learn.result.score', { correct: r.correct, total: r.total })}</p>
      <p className="result-message">{pass ? t(`level.passMsg.${level}`, { pct: pct(score) }) : t(`level.failMsg.${level}`, { pct: pct(score), pass: pct(SKIP_PASS) })}</p>
      <div className="row-actions result-actions">
        {pass ? (
          <a className="btn btn-big" href={hrefFor('progres')}>
            {t('level.toProgress')}
          </a>
        ) : first ? (
          <a className="btn btn-big" href={reviewHref(first.id)}>
            {t('level.reviewFirst', { what: groupName(first.id).no })}
          </a>
        ) : null}
        <button type="button" className={`btn ${pass ? 'btn-white' : 'btn-purple'}`} onClick={onRetake}>
          {t('exam.retake')}
        </button>
        <a className="btn btn-white" href={level === 'hsk1' ? learnHref({ screen: 'map' }) : learnHref({ screen: 'basics' })}>
          {level === 'hsk1' ? t('learn.backToMap') : t('basics.backToHome')}
        </a>
      </div>
      {!pass && r.groups.length > 0 ? (
        <section className="result-wrong level-review" aria-labelledby="level-review-title">
          <h2 id="level-review-title" className="card-title">
            {t(`level.reviewTitle.${level}`)}
          </h2>
          <ul className="level-todo">
            {r.groups.map((g) => {
              const n = groupName(g.id)
              return (
                <li key={g.id}>
                  <a className="level-todo-link" href={reviewHref(g.id)}>
                    <span className="level-todo-no">{n.no}</span>
                    <span className="level-todo-name">{n.title}</span>
                    <span className="level-todo-count">{t('level.wrongCount', { n: g.wrong })}</span>
                  </a>
                </li>
              )
            })}
          </ul>
        </section>
      ) : null}
    </section>
  )
}
