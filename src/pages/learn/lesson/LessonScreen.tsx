// Layar satu pelajaran kecil (task 11 stage B), dimuat malas dari LearnPage:
// kenalan kata -> latihan campur (lib/lesson-flow) -> soal yang salah diulang -> ringkasan + bintang.
import { useEffect, useMemo, useRef, useState } from 'react'
import { ArrowLeftIcon, ArrowRightIcon } from '../../../components/icons'
import { useT } from '../../../i18n/context'
import { waitForAudio } from '../../../lib/audio'
import { localDay } from '../../../lib/dates'
import { recordAnswers } from '../../../lib/leitner'
import { advance, flowAnswers, flowDone, flowScore, flowWrongWords, planLesson, practiceTarget, startFlow, type FlowState, type PracticeStep, type StepOutcome } from '../../../lib/lesson-flow'
import type { LessonUnitInfo, LessonWord, UnitData } from '../../../lib/lessons'
import type { MiniLesson } from '../../../lib/mini-lessons'
import { isExamPassed, lessonStarsFor, recordLessonResult } from '../../../lib/progress'
import { learnHref } from '../../../lib/router'
import { useSettings } from '../../../lib/settings-context'
import { closingGame } from '../../../games/kinds'
import { buildLexicon } from '../../../games/sentence'
import { loadCultureTips } from '../../../lib/basics-missions'
import { ComboBadge } from '../ComboBadge'
import { CultureTipCard } from '../CultureTipCard'
import { go, isInteractiveTarget, updateProgress, useAudio, useDocumentTitle, useFocusOnChange, useHotkeys, useProgress, useResource, useWordBank } from '../hooks'
import { LessonBar, LoadState } from '../parts'
import { ResultScreen } from '../ResultScreen'
import { loadSceneIndex } from '../scene-loader'
import { WordCard } from '../WordCard'
import { WordScene } from '../WordScene'
import { ChoiceStep, DialogStep, MatchStep, SentenceStep, WriteStep } from './steps'
import '../games/games.css'
import './lesson.css'

const newSeed = () => Math.floor(Math.random() * 0x7fffffff)
const strokeUrl = (ch: string) => `${import.meta.env.BASE_URL}hanzi/${encodeURIComponent(ch)}.json`
/** Keluarga Xiǎo yang bergiliran menyemangati di ringkasan. */
const FAMILY = ['meimei', 'gege', 'mama', 'baba', 'nainai', 'yeye'] as const

interface Props {
  info: LessonUnitInfo
  data: UnitData
  lesson: MiniLesson
  lessonCount: number
}

export default function LessonRoute(props: Props) {
  const [attempt, setAttempt] = useState(0)
  return <LessonRunner key={`${props.lesson.id}:${attempt}`} {...props} attempt={attempt} onRestart={() => setAttempt((a) => a + 1)} />
}

type Phase = { kind: 'intro'; i: number } | { kind: 'practice' } | { kind: 'summary' }

function LessonRunner({ info, data, lesson, lessonCount, attempt, onRestart }: Props & { attempt: number; onRestart: () => void }) {
  const t = useT()
  const { settings } = useSettings()
  const bank = useWordBank()
  const unitWords = useMemo(() => new Map(data.words.map((w) => [w.id, w])), [data])
  const words = useMemo(() => lesson.words.map((id) => unitWords.get(id)).filter((w): w is LessonWord => w !== undefined), [lesson, unitWords])
  const [seed] = useState(newSeed)
  // Ulangi (attempt > 0) langsung ke latihan; kenalan kata tetap bisa dibaca lewat halaman unit.
  const [phase, setPhase] = useState<Phase>(attempt > 0 ? { kind: 'practice' } : { kind: 'intro', i: 0 })
  const [flow, setFlow] = useState<FlowState | null>(null)
  const [combo, setCombo] = useState(0)
  const lessonName = `${t('learn.unitNo', { n: info.order })} · ${t('lesson.title', { n: lesson.order })}`
  useDocumentTitle(`${phase.kind === 'summary' ? t('lesson.summary.screen') : t('lesson.title', { n: lesson.order })} · ${info.title[settings.lang]}`)

  // Rencana latihan disiapkan selama kenalan kata: suara, adegan, data coretan, kamus HSK 1.
  const all = bank.status === 'ready' ? bank.data : null
  useEffect(() => {
    if (!all) return
    let alive = true
    const singles = [...new Set(words.filter((w) => [...w.hanzi].length === 1).map((w) => w.hanzi))]
    void Promise.all([
      waitForAudio(),
      loadSceneIndex(),
      Promise.all(singles.map((c) => fetch(strokeUrl(c)).then((r) => (r.ok ? c : null), () => null))),
    ]).then(([audio, scenes, strokes]) => {
      if (!alive) return
      const steps = planLesson({
        words,
        unitWords: data.words,
        allWords: [...all.words.values()],
        lexicon: buildLexicon(all.words.values()),
        seed,
        audio,
        hasScene: (id) => scenes?.scenes[id] !== undefined,
        hasStrokes: (c) => strokes.includes(c),
      })
      setFlow(startFlow(steps, seed))
    })
    return () => {
      alive = false
    }
  }, [all, words, data, seed])

  if (bank.status === 'error') return <LoadState status="error" retry={bank.retry} />

  const exitHref = learnHref({ screen: 'unit', unitId: info.id })
  const practiceTotal = flow ? flow.steps.length : practiceTarget(words.length)
  const total = words.length + practiceTotal
  const at = phase.kind === 'intro' ? phase.i : phase.kind === 'practice' && flow ? words.length + flow.pos : total
  const bar = (
    <LessonBar
      exitHref={exitHref}
      exitLabel={t('learn.exitToUnit')}
      context={lessonName}
      count={t('lesson.count', { n: Math.min(at + 1, total), total })}
      value={at}
      max={total}
      barLabel={t('lesson.progress')}
    />
  )

  if (phase.kind === 'intro') {
    const i = phase.i
    return (
      <div className="learn-lesson">
        {bar}
        <IntroStep
          key={i}
          word={words[i]}
          data={data}
          n={i + 1}
          total={words.length}
          forceFocus={i > 0 || attempt > 0}
          onPrev={i > 0 ? () => setPhase({ kind: 'intro', i: i - 1 }) : null}
          onNext={() => setPhase(i + 1 < words.length ? { kind: 'intro', i: i + 1 } : { kind: 'practice' })}
        />
      </div>
    )
  }

  if (phase.kind === 'practice') {
    if (!flow) return <LoadState status="loading" retry={() => {}} />
    const step = flow.steps[flow.pos]
    const done = (o: StepOutcome) => {
      setCombo((c) => (o === 'right' ? c + 1 : 0))
      const next = advance(flow, o)
      setFlow(next)
      if (flowDone(next)) setPhase({ kind: 'summary' })
    }
    // Langkah terakhir hanya pasti "terakhir" bila tidak ada yang salah sebelumnya (soal ulang menyusul).
    const last = flow.pos + 1 === flow.steps.length && (flow.retryAdded || !Object.values(flow.first).includes('wrong'))
    return (
      <div className="learn-lesson">
        {bar}
        {combo >= 2 ? (
          <div className="quiz-combo-bar">
            <ComboBadge streak={combo} />
          </div>
        ) : null}
        <PracticeStepView key={step.id} step={step} words={unitWords} data={data} last={last} onDone={done} />
      </div>
    )
  }

  return <Summary info={info} lesson={lesson} lessonCount={lessonCount} flow={flow!} words={unitWords} onRestart={onRestart} />
}

// ---------- kenalan kata ----------

function IntroStep({ word, data, n, total, forceFocus, onPrev, onNext }: { word: LessonWord; data: UnitData; n: number; total: number; forceFocus: boolean; onPrev: (() => void) | null; onNext: () => void }) {
  const t = useT()
  const { available, play } = useAudio()
  const h1 = useRef<HTMLHeadingElement>(null)
  useFocusOnChange(h1, `intro:${word.id}`, forceFocus)
  useHotkeys((e) => {
    if (e.key === ' ' || e.code === 'Space') {
      if (isInteractiveTarget(e.target)) return
      e.preventDefault()
      if (available) play(word.hanzi)
    } else if (e.key === 'Enter') {
      if (isInteractiveTarget(e.target)) return
      e.preventDefault()
      onNext()
    } else if (e.key === 'ArrowRight') {
      e.preventDefault()
      onNext()
    } else if (e.key === 'ArrowLeft' && onPrev) {
      e.preventDefault()
      onPrev()
    }
  })
  const lastWord = n === total
  return (
    <div className="lesson-intro" data-kind="intro">
      <p className="lesson-badges">
        <span className="badge badge-purple">{t('lesson.intro.badge', { n, total })}</span>
      </p>
      <div className="lesson-intro-grid">
        <WordCard word={word} headingRef={h1} />
        <WordScene key={word.id} wordId={word.id} hanzi={word.hanzi} sentence={word.sentence} dialog={word.dialog} speakers={data.speakers} />
      </div>
      <footer className="word-foot">
        {onPrev ? (
          <button type="button" className="btn btn-white" onClick={onPrev}>
            <ArrowLeftIcon />
            <span>{t('learn.prev')}</span>
          </button>
        ) : (
          <span />
        )}
        <span className="key-hint">{t('lesson.intro.keys')}</span>
        <button type="button" className="btn btn-big" onClick={onNext}>
          <span>{lastWord ? t('lesson.intro.toPractice') : t('lesson.intro.next')}</span>
          <ArrowRightIcon />
        </button>
      </footer>
    </div>
  )
}

// ---------- latihan ----------

function PracticeStepView({ step, words, data, last, onDone }: { step: PracticeStep; words: Map<string, LessonWord>; data: UnitData; last: boolean; onDone: (o: StepOutcome) => void }) {
  switch (step.kind) {
    case 'picture':
    case 'listen':
    case 'meaning':
      return <ChoiceStep step={step} words={words} last={last} onDone={onDone} />
    case 'match':
      return <MatchStep step={step} words={words} last={last} onDone={onDone} />
    case 'write':
      return <WriteStep step={step} word={words.get(step.wordId)!} last={last} onDone={onDone} />
    case 'sentence':
      return <SentenceStep step={step} last={last} onDone={onDone} />
    case 'dialog':
      return <DialogStep step={step} speakers={data.speakers} last={last} onDone={onDone} />
  }
}

// ---------- ringkasan ----------

function Summary({ info, lesson, lessonCount, flow, words, onRestart }: { info: LessonUnitInfo; lesson: MiniLesson; lessonCount: number; flow: FlowState; words: Map<string, LessonWord>; onRestart: () => void }) {
  const t = useT()
  const { settings } = useSettings()
  const { correct, total, score } = flowScore(flow)
  // Pelajaran selesai selalu >= 1 bintang.
  const stars = Math.max(1, lessonStarsFor(score)) as 1 | 2 | 3
  const saved = useRef(false)
  // Disimpan sekali saat ringkasan muncul: nilai terbaik pelajaran + jadwal ulang kata (seperti latihan unit).
  useEffect(() => {
    if (saved.current) return
    saved.current = true
    const now = new Date()
    updateProgress((p) => recordAnswers(recordLessonResult(p, lesson.id, score, now), flowAnswers(flow), localDay(now), 'practice'))
  }, [lesson.id, score, flow])

  const who = FAMILY[(info.order + lesson.order) % FAMILY.length]
  const name = t(`lesson.char.${who}`)
  const tips = useResource('culture-tips', loadCultureTips)
  const unitTip = tips.status === 'ready' ? tips.data.tips[info.id] : undefined
  const unitHref = learnHref({ screen: 'unit', unitId: info.id })
  const hasNext = lesson.order < lessonCount
  // Pelajaran terakhir -> ujian unit (terbuka karena semua pelajaran selesai), kecuali ujian sudah lulus.
  const progress = useProgress()
  const toExam = !hasNext && !isExamPassed(progress, info.id)
  const nextHref = hasNext ? learnHref({ screen: 'lesson', unitId: info.id, n: lesson.order + 1 }) : toExam ? learnHref({ screen: 'practice', unitId: info.id }) : unitHref
  // Hadiah: satu game singkat dengan kata unit ini (bergiliran per pelajaran); hub game tetap di halaman unit.
  const game = closingGame(info.order + lesson.order)

  useHotkeys((e) => {
    if (e.key === 'Enter' && !isInteractiveTarget(e.target)) {
      e.preventDefault()
      go(nextHref)
    }
  })

  return (
    <div className="learn-lesson lesson-summary">
      <figure className="lesson-cheer" aria-label={t('lesson.cheer.label', { name })}>
        <img className="lesson-cheer-img" src={`${import.meta.env.BASE_URL}art/characters/${who}/expr-happy.svg`} alt="" width={150} height={235} />
        <figcaption className="lesson-cheer-bubble">
          <span className="lesson-cheer-name">{name}</span>
          <span lang={settings.lang}>{t(`lesson.cheer.${stars}`)}</span>
        </figcaption>
      </figure>
      <ResultScreen
        title={t('lesson.summary.title', { n: lesson.order })}
        stars={stars}
        result={{ correct, total, wrong: flowWrongWords(flow) }}
        words={words}
        message={t(`lesson.summary.msg${stars}`)}
        wrongTitle={t('lesson.summary.wrongTitle')}
      >
        <a className="btn btn-big" href={nextHref}>
          {hasNext ? t('lesson.summary.next') : toExam ? t('lesson.summary.toExam') : t('lesson.summary.back')}
        </a>
        <a className="btn btn-yellow" href={learnHref({ screen: 'game', unitId: info.id, game })}>
          {t('lesson.summary.game')}
          <span className="sr-only">: {t(`game.${game}.name`)}</span>
        </a>
        <button type="button" className="btn btn-purple" onClick={onRestart}>
          {t('lesson.summary.retry')}
        </button>
        {hasNext || toExam ? (
          <a className="btn btn-white" href={unitHref}>
            {t('lesson.summary.back')}
          </a>
        ) : null}
      </ResultScreen>
      {unitTip ? <CultureTipCard tip={unitTip} /> : null}
    </div>
  )
}
