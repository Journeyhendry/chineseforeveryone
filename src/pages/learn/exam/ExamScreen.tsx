// Ujian unit (task 11 stage C), dimuat malas dari LearnPage di rute latihan lama (#/belajar/unit/<id>/latihan):
// pembuka -> 15 soal acak dari bank soal -> lulus (>= 80 %, unit berikut terbuka; 100 % = emas) atau belum lulus
// (soal yang salah + "Belajar lagi" ke pelajaran yang memuat katanya + "Ujian ulang" dengan soal lain).
import { useEffect, useMemo, useRef, useState } from 'react'
import { closingGame } from '../../../games/kinds'
import { useT } from '../../../i18n/context'
import { waitForAudio } from '../../../lib/audio'
import { localDay } from '../../../lib/dates'
import { drawExam, EXAM_LENGTH } from '../../../lib/exam'
import { recordAnswers } from '../../../lib/leitner'
import { lessonOfWord } from '../../../lib/lesson-list'
import { levelState } from '../../../lib/level'
import type { LessonIndex, LessonUnitInfo, LessonWord } from '../../../lib/lessons'
import { isUnitGold, isUnitUnlocked, recordExamOutcome, SKIP_PASS, starsFor } from '../../../lib/progress'
import type { BankQuestion } from '../../../lib/question-bank'
import { learnHref } from '../../../lib/router'
import { useSettings } from '../../../lib/settings-context'
import { go, isInteractiveTarget, updateProgress, useDocumentTitle, useFocusOnChange, useHotkeys, useProgress, useResource } from '../hooks'
import { BackLink, GoldBadge, LoadState } from '../parts'
import { ResultScreen } from '../ResultScreen'
import { meaningShort } from '../text'
import { loadExamData, type ExamData } from './data'
import { ExamRunner, type ExamResult } from './ExamRunner'

type Phase = { name: 'intro' } | { name: 'exam'; run: number; questions: BankQuestion[] } | { name: 'result'; run: number; r: ExamResult }

const pct = (x: number) => Math.round(x * 100)

export default function ExamScreen({ index, info }: { index: LessonIndex; info: LessonUnitInfo }) {
  const t = useT()
  const { settings } = useSettings()
  const data = useResource('exam-data', loadExamData)
  const progress = useProgress()
  const [phase, setPhase] = useState<Phase>({ name: 'intro' })
  const [run, setRun] = useState(0)
  const unitName = `${t('learn.unitNo', { n: info.order })} · ${info.title[settings.lang]}`
  useDocumentTitle(`${phase.name === 'result' ? t('learn.result.screen') : t('exam.title')} · ${unitName}`)

  const ready = data.status === 'ready' ? data.data : null
  const start = async (nextRun: number) => {
    if (!ready) return
    const audio = await waitForAudio()
    const earlier = index.units.filter((u) => u.order < info.order).map((u) => u.id)
    // Benih dari waktu: tiap ujian berbeda; soal ujian terakhir dihindari.
    const questions = drawExam({ unitId: info.id, earlierUnitIds: earlier, bank: ready.bank, lastIds: progress.exams?.[info.id]?.lastQuestionIds ?? [] }, { seed: Date.now() & 0x7fffffff, audio })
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
        session={`exam:${info.id}:${phase.run}`}
        exitHref={learnHref({ screen: 'unit', unitId: info.id })}
        exitLabel={t('learn.exitToUnit')}
        context={`${t('learn.unitNo', { n: info.order })} · ${t('exam.title')}`}
        onFinish={(r) => setPhase({ name: 'result', run: phase.run, r })}
      />
    )
  }
  if (phase.name === 'result' && ready) {
    return (
      <ExamResultView
        key={phase.run}
        index={index}
        info={info}
        data={ready}
        r={phase.r}
        onRetake={() => void start(run + 1)}
      />
    )
  }
  return <ExamIntro info={info} run={run} status={data.status} retry={data.retry} onStart={() => void start(run)} />
}

function ExamIntro({ info, run, status, retry, onStart }: { info: LessonUnitInfo; run: number; status: 'loading' | 'error' | 'ready'; retry: () => void; onStart: () => void }) {
  const t = useT()
  const { settings } = useSettings()
  const progress = useProgress()
  const h1 = useRef<HTMLHeadingElement>(null)
  useFocusOnChange(h1, `exam-intro:${info.id}:${run}`, run > 0)
  const exam = progress.exams?.[info.id]
  const gold = isUnitGold(progress, info.id)
  useHotkeys((e) => {
    if (e.key === 'Enter' && status === 'ready' && !isInteractiveTarget(e.target)) {
      e.preventDefault()
      onStart()
    }
  })
  return (
    <div className="learn-skip learn-exam-intro">
      <BackLink href={learnHref({ screen: 'unit', unitId: info.id })}>{t('game.backToUnit')}</BackLink>
      <section className="card skip-card exam-card">
        <span className="eyebrow">{t('learn.unitNo', { n: info.order })}</span>
        <h1 ref={h1} tabIndex={-1} className="card-title">
          {t('exam.title')}
        </h1>
        <p className="skip-unit">{info.title[settings.lang]}</p>
        <p>{t('exam.intro', { count: EXAM_LENGTH, pct: pct(SKIP_PASS) })}</p>
        <p className="muted">{t('exam.introNote')}</p>
        {exam && exam.attempts > 0 ? (
          <p className="exam-last">
            {t('exam.last', { last: pct(exam.lastScore), best: pct(exam.bestScore) })}
            {gold ? <GoldBadge /> : null}
          </p>
        ) : gold ? (
          <p className="exam-last">
            <GoldBadge />
          </p>
        ) : null}
        {status === 'ready' ? (
          <div className="row-actions">
            <button type="button" className="btn btn-big" onClick={onStart}>
              {t('exam.start')}
            </button>
            <span className="key-hint">{t('exam.startKey')}</span>
          </div>
        ) : (
          <LoadState status={status} retry={retry} />
        )}
      </section>
    </div>
  )
}

function ExamResultView({ index, info, data, r, onRetake }: { index: LessonIndex; info: LessonUnitInfo; data: ExamData; r: ExamResult; onRetake: () => void }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const score = r.total ? r.correct / r.total : 0
  const pass = score >= SKIP_PASS
  const gold = r.total > 0 && r.correct === r.total
  const saved = useRef(false)
  // Disimpan sekali saat hasil muncul: hasil ujian (+ nilai unit bila lulus) dan jadwal ulang kata.
  useEffect(() => {
    if (saved.current) return
    saved.current = true
    const now = new Date()
    updateProgress((p) => recordAnswers(recordExamOutcome(p, info.id, score, r.ids, now), r.answers, localDay(now), 'practice'))
  }, [info.id, score, r])
  const progress = useProgress()
  const nextUnit = index.units.find((u) => u.order === info.order + 1)
  const nextOpen = nextUnit ? isUnitUnlocked(nextUnit, index.units, progress) : false
  // Semua unit tuntas dan ujian kelulusan HSK 1 belum lulus -> tawarkan ujiannya (stage E).
  const levelOpen = pass && levelState(progress, 'hsk1', index.units) === 'open'

  // Soal yang salah, satu per kata, masing-masing dengan pelajaran yang memuat kata itu.
  const missedWords = useMemo(() => {
    const out: LessonWord[] = []
    for (const q of r.missed) {
      const w = data.words.get(q.wordId)
      if (w && !out.includes(w)) out.push(w)
    }
    return out
  }, [r.missed, data.words])
  const orderOf = (unitId: string) => index.units.find((u) => u.id === unitId)?.order ?? 0
  const lessonLink = (wordId: string) => {
    const l = lessonOfWord(wordId)
    if (!l) return undefined
    const label = l.unitId === info.id ? t('exam.lessonLink', { n: l.order }) : t('exam.lessonLinkUnit', { u: orderOf(l.unitId), n: l.order })
    return { href: learnHref({ screen: 'lesson', unitId: l.unitId, n: l.order }), label, lesson: l }
  }
  const wrongItems = missedWords.map((w) => {
    const link = lessonLink(w.id)
    return { key: w.id, hanzi: w.hanzi, pinyin: w.pinyin, meaning: meaningShort(w, lang), link: link && { href: link.href, label: link.label } }
  })
  // "Belajar lagi": pelajaran unit ini yang memuat kata salah pertama (soal pengulangan unit lain hanya di daftar).
  const relearn = missedWords.map((w) => lessonLink(w.id)).find((l) => l?.lesson.unitId === info.id) ?? (missedWords[0] && lessonLink(missedWords[0].id))
  const relearnHref = relearn?.href ?? learnHref({ screen: 'unit', unitId: info.id })

  useHotkeys((e) => {
    if (e.key !== 'Enter' || isInteractiveTarget(e.target)) return
    e.preventDefault()
    if (!pass) go(relearnHref)
    else if (nextUnit && nextOpen) go(learnHref({ screen: 'unit', unitId: nextUnit.id }))
    else if (levelOpen) go(learnHref({ screen: 'level', level: 'hsk1' }))
  })

  const message = gold ? t('exam.goldMsg') : pass ? (nextUnit ? t('exam.passMsg', { pct: pct(score) }) : t('exam.passMsgLast', { pct: pct(score) })) : t('exam.failMsg', { pct: pct(score), pass: pct(SKIP_PASS) })
  return (
    <ResultScreen
      title={gold ? t('exam.goldTitle') : pass ? t('exam.passTitle') : t('exam.failTitle')}
      stars={pass ? starsFor(score) : null}
      result={{ correct: r.correct, total: r.total, wrong: [] }}
      words={data.words}
      message={message}
      wrongItems={wrongItems}
      wrongTitle={t('exam.wrongTitle')}
      extra={
        <>
          {gold ? <GoldBadge /> : null}
          {pass ? (
            <a className="btn btn-yellow" href={learnHref({ screen: 'game', unitId: info.id, game: closingGame(info.order) })}>
              {`${t('game.short')}: ${t(`game.${closingGame(info.order)}.name`)}`}
            </a>
          ) : null}
        </>
      }
    >
      {pass ? (
        nextUnit && nextOpen ? (
          <a className="btn btn-big" href={learnHref({ screen: 'unit', unitId: nextUnit.id })}>
            {t('learn.result.nextUnit')}
            <span className="sr-only">: {nextUnit.title[lang]}</span>
          </a>
        ) : levelOpen ? (
          <a className="btn btn-big" href={learnHref({ screen: 'level', level: 'hsk1' })}>
            {t('level.cta.hsk1')}
          </a>
        ) : null
      ) : (
        <a className="btn btn-big" href={relearnHref}>
          {t('exam.relearn')}
          {relearn ? <span className="sr-only">: {relearn.label}</span> : null}
        </a>
      )}
      <button type="button" className="btn btn-purple" onClick={onRetake}>
        {t('exam.retake')}
      </button>
      <a className="btn btn-white" href={learnHref({ screen: 'unit', unitId: info.id })}>
        {t('game.backToUnit')}
      </a>
    </ResultScreen>
  )
}
