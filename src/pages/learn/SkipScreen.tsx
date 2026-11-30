import { useEffect, useMemo, useRef, useState } from 'react'
import { useT } from '../../i18n/context'
import { waitForAudio } from '../../lib/audio'
import type { LessonIndex, LessonUnitInfo } from '../../lib/lessons'
import { localDay } from '../../lib/dates'
import { drawSkip, EXAM_LENGTH } from '../../lib/exam'
import { recordAnswers } from '../../lib/leitner'
import { isUnitUnlocked, recordSkipResult, SKIP_PASS } from '../../lib/progress'
import type { BankQuestion } from '../../lib/question-bank'
import { learnHref } from '../../lib/router'
import { useSettings } from '../../lib/settings-context'
import { loadExamData } from './exam/data'
import { ExamRunner, type ExamResult } from './exam/ExamRunner'
import { updateProgress, useDocumentTitle, useFocusOnChange, useProgress, useResource } from './hooks'
import { BackLink, LoadState } from './parts'
import { ResultScreen } from './ResultScreen'

type Phase = { name: 'intro' } | { name: 'quiz'; questions: BankQuestion[]; run: number } | { name: 'result'; r: ExamResult }

/** Tes loncat (dimuat malas): 15 soal acak dari bank soal unit-unit sebelum unit tujuan. */
export default function SkipScreen({ index, info }: { index: LessonIndex; info: LessonUnitInfo }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const progress = useProgress()
  const [phase, setPhase] = useState<Phase>({ name: 'intro' })
  const [run, setRun] = useState(0)
  const before = useMemo(() => index.units.filter((u) => u.order < info.order).map((u) => u.id), [index, info.order])
  const data = useResource('exam-data', loadExamData)
  const ready = data.status === 'ready' ? data.data : null
  const h1 = useRef<HTMLHeadingElement>(null)
  const title = t('learn.skip.title', { n: info.order })
  useDocumentTitle(phase.name === 'result' ? `${t('learn.result.screen')} · ${title}` : title)
  useFocusOnChange(h1, phase.name === 'intro' ? `skip:${info.id}:${run}` : null)

  // Hasil: lolos -> buka sampai unit ini; jawaban masuk jadwal ulang (sekali per hasil).
  const savedFor = useRef<ExamResult | null>(null)
  useEffect(() => {
    if (phase.name !== 'result' || savedFor.current === phase.r) return
    savedFor.current = phase.r
    const r = phase.r
    updateProgress((p) => recordAnswers(recordSkipResult(p, info.order, r.correct / r.total), r.answers, localDay(new Date()), 'skip'))
  }, [phase, info.order])

  const alreadyOpen = isUnitUnlocked(info, index.units, progress)
  const unitHref = learnHref({ screen: 'unit', unitId: info.id })

  if (phase.name === 'quiz' && ready) {
    return (
      <ExamRunner
        questions={phase.questions}
        words={ready.words}
        speakers={ready.speakers}
        session={`skip:${info.id}:${phase.run}`}
        exitHref={learnHref({ screen: 'map' })}
        exitLabel={t('learn.exitToMap')}
        context={title}
        onFinish={(r) => setPhase({ name: 'result', r })}
      />
    )
  }

  if (phase.name === 'result' && ready) {
    const score = phase.r.total ? phase.r.correct / phase.r.total : 0
    const pass = score >= SKIP_PASS
    return (
      <ResultScreen
        title={pass ? t('learn.skip.passTitle') : t('learn.skip.failTitle')}
        stars={null}
        result={{ correct: phase.r.correct, total: phase.r.total, wrong: [...new Set(phase.r.missed.map((q) => q.wordId))] }}
        words={ready.words}
        message={pass ? t('learn.skip.pass', { n: info.order }) : t('learn.skip.fail')}
      >
        {pass ? (
          <a className="btn btn-big" href={unitHref}>
            {t('learn.skip.toUnit', { n: info.order })}
          </a>
        ) : (
          <button
            type="button"
            className="btn btn-purple"
            onClick={() => {
              setRun((r) => r + 1)
              setPhase({ name: 'intro' })
            }}
          >
            {t('learn.skip.retry')}
          </button>
        )}
        <a className="btn btn-white" href={learnHref({ screen: 'map' })}>
          {t('learn.backToMap')}
        </a>
      </ResultScreen>
    )
  }

  const start = async () => {
    if (!ready) return
    const audio = await waitForAudio()
    setPhase({ name: 'quiz', run, questions: drawSkip(ready.bank, before, { seed: Date.now() & 0x7fffffff, audio }) })
  }

  return (
    <div className="learn-skip">
      <BackLink href={learnHref({ screen: 'map' })}>{t('learn.backToMap')}</BackLink>
      <section className="card skip-card">
        <span className="eyebrow">{t('learn.map.skip')}</span>
        <h1 ref={h1} tabIndex={-1} className="card-title">
          {title}
        </h1>
        <p className="skip-unit">{info.title[lang]}</p>
        {alreadyOpen ? (
          <>
            <p>{t('learn.skip.alreadyOpen')}</p>
            <div className="row-actions">
              <a className="btn" href={unitHref}>
                {t('learn.skip.toUnit', { n: info.order })}
              </a>
            </div>
          </>
        ) : (
          <>
            <p>
              {t('learn.skip.intro', {
                count: EXAM_LENGTH,
                from: 1,
                to: info.order - 1,
                pct: Math.round(SKIP_PASS * 100),
                n: info.order,
              })}
            </p>
            <p className="muted">{t('learn.skip.note')}</p>
            {data.status === 'ready' ? (
              <div className="row-actions">
                <button type="button" className="btn btn-big" onClick={() => void start()}>
                  {t('learn.skip.start')}
                </button>
              </div>
            ) : (
              <LoadState status={data.status} retry={data.retry} />
            )}
          </>
        )}
      </section>
    </div>
  )
}
