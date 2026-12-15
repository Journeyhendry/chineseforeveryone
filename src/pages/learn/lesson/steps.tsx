// Langkah latihan pelajaran kecil. Soal pilihan & susun kalimat memakai komponen yang sudah ada
// (QuestionView, SentenceQuestionView); pasang pasangan memakai logika games/match.
import { useEffect, useRef, useState, type ReactNode } from 'react'
import type HanziWriterType from 'hanzi-writer'
import { ArrowRightIcon, CheckIcon, CloseIcon } from '../../../components/icons'
import { matchDone, selectCard, startMatch, type MatchState, type Side } from '../../../games/match'
import { useT } from '../../../i18n/context'
import type { Voice } from '../../../lib/audio'
import type { PracticeKind, PracticeStep, StepOutcome } from '../../../lib/lesson-flow'
import type { LessonWord, Speaker } from '../../../lib/lessons'
import { useSettings } from '../../../lib/settings-context'
import { playSfx } from '../../../lib/sfx'
import { SentenceQuestionView } from '../games/SentenceGame'
import { isInteractiveTarget, useAudio, useFocusOnChange, useHotkeys, useReducedMotion } from '../hooks'
import { SpeakButton, ToneHanzi, TonePinyin } from '../parts'
import { QuestionView } from '../QuizRunner'
import { useSceneSvg } from '../scene-loader'
import { meaningShort } from '../text'

type Step<K extends PracticeKind> = Extract<PracticeStep, { kind: K }>
interface StepProps {
  last: boolean
  onDone: (o: StepOutcome) => void
}

/** Lencana jenis langkah (+ "Coba lagi" untuk soal ulang). */
function Badges({ step }: { step: PracticeStep }) {
  const t = useT()
  return (
    <span className="lesson-badges">
      <span className="badge badge-purple">{t(`lesson.kind.${step.kind}`)}</span>
      {step.retry ? <span className="badge badge-yellow">{t('lesson.retryBadge')}</span> : null}
    </span>
  )
}

/** Judul langkah (h1, menerima fokus saat langkah berganti). */
function StepHead({ step, title, hint }: { step: PracticeStep; title: string; hint?: ReactNode }) {
  const h1 = useRef<HTMLHeadingElement>(null)
  useFocusOnChange(h1, step.id, true)
  return (
    <div className="question-head">
      <Badges step={step} />
      <h1 ref={h1} tabIndex={-1} className="question-title">
        {title}
      </h1>
      {hint ? <p className="lesson-hint">{hint}</p> : null}
    </div>
  )
}

function NextButton({ last, onClick, btnRef }: { last: boolean; onClick: () => void; btnRef: React.RefObject<HTMLButtonElement | null> }) {
  const t = useT()
  return (
    <button type="button" ref={btnRef} className="btn btn-big" onClick={onClick}>
      <span>{last ? t('learn.q.finish') : t('learn.next')}</span>
      <ArrowRightIcon />
    </button>
  )
}

// ---------- pilihan: tebak gambar, dengar-lalu-pilih, huruf -> arti ----------

export function ChoiceStep({ step, words, last, onDone }: StepProps & { step: Step<'picture' | 'listen' | 'meaning'>; words: Map<string, LessonWord> }) {
  const t = useT()
  const [picked, setPicked] = useState<number | null>(null)
  const q = step.question
  return (
    <div className="lesson-step" data-kind={step.kind}>
      <QuestionView
        q={q}
        words={words}
        picked={picked}
        focusKey={step.id}
        forceFocus
        last={last}
        badge={<Badges step={step} />}
        title={step.kind === 'picture' ? t('lesson.picture.title') : undefined}
        prompt={step.kind === 'picture' ? <PicturePrompt word={words.get(step.wordId)!} /> : undefined}
        onChoose={(c) => picked === null && c >= 0 && c < q.choices.length && setPicked(c)}
        onNext={() => picked !== null && onDone(picked === q.answer ? 'right' : 'wrong')}
      />
    </div>
  )
}

/** Gambar adegan kata tanpa balon teks (supaya hurufnya tidak terlihat) + terjemahan kalimatnya. */
export function PicturePrompt({ word }: { word: LessonWord }) {
  const t = useT()
  const { settings } = useSettings()
  const scene = useSceneSvg(word.id)
  const tr = word.sentence ? (word.dialog ? word.dialog.lines.map((l) => l[settings.lang]).join(' — ') : word.sentence[settings.lang]) : null
  return (
    <div className="lesson-picture">
      <div className="lesson-picture-frame" role="img" aria-label={t('lesson.picture.label')}>
        {scene ? <span className="lesson-picture-svg" aria-hidden="true" dangerouslySetInnerHTML={{ __html: scene.svg }} /> : null}
      </div>
      {tr ? (
        <p className="lesson-picture-tr">
          <span className="lesson-picture-label">{t('lesson.picture.sentence')}</span> <span lang={settings.lang}>{tr}</span>
        </p>
      ) : null}
    </div>
  )
}

// ---------- pasang pasangan ----------

const clock = () => Date.now()

export function MatchStep({ step, words, last, onDone }: StepProps & { step: Step<'match'>; words: Map<string, LessonWord> }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const [s, setS] = useState<MatchState>(() => startMatch(step.round))
  const [status, setStatus] = useState('')
  const board = useRef<HTMLDivElement>(null)
  const nextBtn = useRef<HTMLButtonElement>(null)
  const done = matchDone(s)
  const round = s.round

  useEffect(() => {
    if (done) nextBtn.current?.focus()
  }, [done])

  const finish = () => onDone(s.mistakes === 0 ? 'right' : 'wrong')
  useHotkeys((e) => {
    if (done && e.key === 'Enter' && !isInteractiveTarget(e.target)) {
      e.preventDefault()
      finish()
    }
  })

  const pick = (side: Side, id: string) => {
    const next = selectCard(s, side, id, clock())
    if (next === s) return
    if (next.matched.length > s.matched.length) {
      playSfx('correct', settings.soundEffects)
      const w = words.get(id)!
      setStatus(`${t('game.jodohkan.ok')} ${w.hanzi} = ${meaningShort(w, lang)}`)
      const nextLeft = round.left.find((x) => !next.matched.includes(x))
      if (nextLeft) board.current?.querySelector<HTMLButtonElement>(`[data-side="left"][data-id="${nextLeft}"]`)?.focus()
    } else if (next.mistakes > s.mistakes) {
      playSfx('wrong', settings.soundEffects)
      setStatus(t('game.jodohkan.no'))
    }
    setS(next)
  }

  const cardState = (side: Side, id: string) => {
    if (s.matched.includes(id)) return ' is-matched'
    if ((side === 'left' ? s.selLeft : s.selRight) === id) return ' is-selected'
    if (s.lastWrong && s.lastWrong[side] === id) return ` is-wrong shake-${s.wrongSeq % 2}`
    return ''
  }

  return (
    <div className="lesson-step question" data-kind={step.kind}>
      <StepHead step={step} title={t('lesson.match.title')} hint={t('lesson.match.hint')} />
      <div className="match-board lesson-match" ref={board}>
        {(['left', 'right'] as const).map((side) => (
          <div key={side} className="match-col" role="group" aria-label={side === 'left' ? t('game.jodohkan.left') : t('game.jodohkan.right')}>
            <h2 className="match-col-title" aria-hidden="true">
              {side === 'left' ? t('game.jodohkan.left') : t('game.jodohkan.right')}
            </h2>
            {(side === 'left' ? round.left : round.right).map((id) => {
              const w = words.get(id)!
              const st = cardState(side, id)
              const matched = st === ' is-matched'
              return (
                <button
                  key={id}
                  data-side={side}
                  data-id={id}
                  type="button"
                  className={`match-card tone-box${st}${side === 'left' ? ' is-hanzi' : ''}`}
                  aria-pressed={st === ' is-selected'}
                  aria-disabled={matched || undefined}
                  onClick={() => !matched && pick(side, id)}
                >
                  {side === 'left' ? <ToneHanzi hanzi={w.hanzi} syllables={w.syllables} className="match-hanzi" /> : <span className="match-meaning">{meaningShort(w, lang)}</span>}
                  {matched ? (
                    <span className="match-mark">
                      <CheckIcon />
                      <span className="sr-only">{t('game.jodohkan.matched')}</span>
                    </span>
                  ) : st.startsWith(' is-wrong') ? (
                    <span className="match-mark">
                      <CloseIcon />
                    </span>
                  ) : null}
                </button>
              )
            })}
          </div>
        ))}
      </div>
      <p className="match-status" role="status">
        {done ? (s.mistakes === 0 ? t('lesson.match.done') : t('lesson.match.doneMistakes', { n: s.mistakes })) : status}
      </p>
      {done ? (
        <div className={`feedback ${s.mistakes === 0 ? 'is-right' : 'is-wrong'}`}>
          <div className="feedback-text">
            <strong className="feedback-title">{s.mistakes === 0 ? t('learn.q.right') : t('learn.q.wrong')}</strong>
          </div>
          <NextButton last={last} onClick={finish} btnRef={nextBtn} />
        </div>
      ) : null}
      <p className="key-hint">{t('lesson.match.keys')}</p>
    </div>
  )
}

// ---------- tulis huruf (Hanzi Writer, mode kuis) ----------

type Writer = InstanceType<typeof HanziWriterType>
const strokeUrl = (ch: string) => `${import.meta.env.BASE_URL}hanzi/${encodeURIComponent(ch)}.json`
const cssVar = (name: string) => getComputedStyle(document.documentElement).getPropertyValue(name).trim()
/** Coretan meleset yang masih dihitung "benar". */
const WRITE_OK_MISTAKES = 2

export function WriteStep({ step, word, last, onDone }: StepProps & { step: Step<'write'>; word: LessonWord }) {
  const t = useT()
  const { settings } = useSettings()
  const { available, play } = useAudio()
  const reduced = useReducedMotion()
  const box = useRef<HTMLDivElement>(null)
  const target = useRef<HTMLDivElement>(null)
  const writer = useRef<Writer | null>(null)
  const nextBtn = useRef<HTMLButtonElement>(null)
  const [mistakes, setMistakes] = useState<number | null>(null)
  const onDoneRef = useRef(onDone)
  useEffect(() => {
    onDoneRef.current = onDone
  })
  const reducedRef = useRef(reduced)
  const char = step.char

  useEffect(() => {
    const el = target.current
    const outer = box.current
    if (!el || !outer) return
    let alive = true
    let ro: ResizeObserver | null = null
    // Data coretan tidak ada / gagal dimuat -> langkah dilewati diam-diam (tidak dinilai).
    const skip = () => alive && onDoneRef.current('skipped')
    void import('hanzi-writer').then(({ default: HanziWriter }) => {
      if (!alive) return
      el.innerHTML = ''
      const size = Math.max(160, Math.floor(outer.clientWidth))
      const w = HanziWriter.create(el, char, {
        width: size,
        height: size,
        padding: Math.round(size * 0.08),
        showOutline: true,
        showCharacter: false,
        strokeColor: cssVar('--text'),
        outlineColor: cssVar('--surface-3'),
        drawingColor: cssVar('--btn-purple'),
        highlightColor: cssVar('--btn-green'),
        strokeAnimationSpeed: reducedRef.current ? 4 : 1,
        charDataLoader: (c: string) =>
          fetch(strokeUrl(c)).then((r) => {
            if (!r.ok) throw new Error(`HTTP ${r.status}`)
            return r.json()
          }),
        onLoadCharDataError: skip,
      })
      writer.current = w
      void w.quiz({
        showHintAfterMisses: 2,
        highlightOnComplete: !reducedRef.current,
        onComplete: ({ totalMistakes }) => alive && setMistakes(totalMistakes),
      })
      ro = new ResizeObserver(() => {
        const s = Math.max(160, Math.floor(outer.clientWidth))
        w.updateDimensions({ width: s, height: s, padding: Math.round(s * 0.08) })
      })
      ro.observe(outer)
    }, skip)
    return () => {
      alive = false
      ro?.disconnect()
      void writer.current?.cancelQuiz()
      writer.current = null
      el.innerHTML = ''
    }
  }, [char])

  const finished = mistakes !== null
  const right = finished && mistakes <= WRITE_OK_MISTAKES
  useEffect(() => {
    if (!finished) return
    nextBtn.current?.focus()
    playSfx(right ? 'correct' : 'wrong', settings.soundEffects)
    if (available) play(word.hanzi)
  }, [finished, right, available, play, word.hanzi, settings.soundEffects])

  const next = () => mistakes !== null && onDone(right ? 'right' : 'wrong')
  useHotkeys((e) => {
    if (finished && e.key === 'Enter' && !isInteractiveTarget(e.target)) {
      e.preventDefault()
      next()
    }
  })

  return (
    <div className="lesson-step question" data-kind={step.kind}>
      <StepHead step={step} title={t('lesson.write.title')} hint={t('lesson.write.hint')} />
      <div className="lesson-write">
        <div className="lesson-write-info card tone-box">
          {settings.showPinyin ? <TonePinyin pinyin={word.pinyin} className="prompt-pinyin" /> : null}
          <span className="prompt-meaning">{meaningShort(word, settings.lang)}</span>
          <SpeakButton text={word.hanzi} label={word.hanzi} />
        </div>
        <div className="stroke-box lesson-write-box" ref={box} role="img" aria-label={t('lesson.write.box', { char })}>
          <svg className="stroke-grid" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
            <path d="M50 0v100M0 50h100M0 0l100 100M100 0 0 100" />
          </svg>
          <div className="stroke-target" ref={target} aria-hidden="true" />
        </div>
      </div>
      {!finished ? (
        <div className="lesson-write-skip">
          <button type="button" className="btn btn-white" onClick={() => onDone('skipped')}>
            {t('lesson.write.skip')}
          </button>
          <p className="muted">{t('lesson.write.skipNote')}</p>
        </div>
      ) : null}
      <div className={`feedback${finished ? (right ? ' is-right' : ' is-wrong') : ''}`} role="status">
        {finished ? (
          <>
            <div className="feedback-text">
              <strong className="feedback-title">{right ? t('lesson.write.right') : t('learn.q.wrong')}</strong>
              <span>
                {t('lesson.write.result', { n: mistakes })} ·{' '}
                <span lang="zh-CN" className="hanzi-inline">
                  {word.hanzi}
                </span>{' '}
                = <span lang="zh-Latn-pinyin">{word.pinyin}</span> · {meaningShort(word, settings.lang)}
              </span>
            </div>
            <NextButton last={last} onClick={next} btnRef={nextBtn} />
          </>
        ) : null}
      </div>
    </div>
  )
}

// ---------- susun kalimat ----------

export function SentenceStep({ step, last, onDone }: StepProps & { step: Step<'sentence'> }) {
  const t = useT()
  return (
    <div className="lesson-step lesson-sentence game-susun" data-kind={step.kind}>
      <StepHead step={step} title={t('lesson.sentence.title')} hint={t('game.susun.hint')} />
      <SentenceQuestionView q={step.question} last={last} onDone={(r) => onDone(r ? 'right' : 'wrong')} />
    </div>
  )
}

// ---------- mini dialog ----------

export function DialogStep({ step, speakers, last, onDone }: StepProps & { step: Step<'dialog'>; speakers: Record<string, Speaker> }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const { available, play } = useAudio()
  const [picked, setPicked] = useState<number | null>(null)
  const nextBtn = useRef<HTMLButtonElement>(null)
  const answered = picked !== null
  const right = answered && picked === step.answer
  const voiceOf = (who: string): Voice => (speakers[who]?.gender === 'male' ? 'male' : 'female')
  const prompt = step.prompt
  const reply = step.choices[step.answer]
  const name = speakers[prompt.who]?.name[lang] ?? prompt.who

  const replyVoice = voiceOf(reply.who)
  useEffect(() => {
    if (!answered) return
    nextBtn.current?.focus()
    playSfx(right ? 'correct' : 'wrong', settings.soundEffects)
    if (available) play(reply.hanzi, false, replyVoice)
  }, [answered, right, available, play, reply.hanzi, replyVoice, settings.soundEffects])

  const choose = (c: number) => {
    if (picked === null && c >= 0 && c < step.choices.length) setPicked(c)
  }
  const next = () => picked !== null && onDone(right ? 'right' : 'wrong')
  useHotkeys((e) => {
    if (/^[1-9]$/.test(e.key)) {
      const n = Number(e.key) - 1
      if (n < step.choices.length) {
        e.preventDefault()
        choose(n)
      }
    } else if (e.key === 'Enter') {
      if (!answered || isInteractiveTarget(e.target)) return
      e.preventDefault()
      next()
    } else if (e.key === ' ' || e.code === 'Space') {
      if (isInteractiveTarget(e.target)) return
      e.preventDefault()
      if (available) play(prompt.hanzi, false, voiceOf(prompt.who))
    }
  })

  return (
    <div className="lesson-step question" data-kind={step.kind}>
      <StepHead step={step} title={t('lesson.dialog.title')} />
      <div className="prompt card tone-box lesson-dialog-prompt">
        <div className="prompt-body">
          <span className="lesson-dialog-who">{t('lesson.dialog.says', { name })}</span>
          <span className="lesson-dialog-line">
            <span lang="zh-CN" className="lesson-dialog-hanzi">
              {prompt.hanzi}
            </span>
            <SpeakButton text={prompt.hanzi} label={prompt.hanzi} voice={voiceOf(prompt.who)} />
          </span>
          {settings.showPinyin ? <TonePinyin pinyin={prompt.pinyin} className="lesson-dialog-pinyin" /> : null}
          <span className="lesson-dialog-tr" lang={lang}>
            {prompt[lang]}
          </span>
        </div>
      </div>

      <div className="choices lesson-dialog-choices" role="group" aria-label={t('learn.q.choices')}>
        {step.choices.map((c, ci) => {
          const isPicked = picked === ci
          const state = !answered ? '' : ci === step.answer ? ' is-correct' : isPicked ? ' is-wrong' : ' is-dim'
          return (
            <button key={c.key} type="button" className={`choice-btn${state}`} aria-pressed={isPicked} aria-disabled={answered || undefined} onClick={() => choose(ci)}>
              <span className="choice-key" aria-hidden="true">
                {ci + 1}
              </span>
              <span className="choice-body">
                <span className="choice-hanzi lesson-reply" lang="zh-CN">
                  {c.hanzi}
                </span>
                {settings.showPinyin ? (
                  <span className="choice-pinyin" lang="zh-Latn-pinyin">
                    {c.pinyin}
                  </span>
                ) : null}
              </span>
              {answered && ci === step.answer ? (
                <span className="choice-mark">
                  <CheckIcon />
                  <span className="sr-only">{t('learn.q.correctMark')}</span>
                </span>
              ) : null}
              {answered && isPicked && ci !== step.answer ? (
                <span className="choice-mark">
                  <CloseIcon />
                  <span className="sr-only">{t('learn.q.yourAnswer')}</span>
                </span>
              ) : null}
            </button>
          )
        })}
      </div>

      <div className={`feedback${answered ? (right ? ' is-right' : ' is-wrong') : ''}`} role="status">
        {answered ? (
          <>
            <div className="feedback-text">
              <strong className="feedback-title">{right ? t('learn.q.right') : t('learn.q.wrong')}</strong>
              <span>
                {t('lesson.dialog.answer')}{' '}
                <span lang="zh-CN" className="hanzi-inline">
                  {reply.hanzi}
                </span>{' '}
                · <span lang={lang}>{reply[lang]}</span>
              </span>
            </div>
            <NextButton last={last} onClick={next} btnRef={nextBtn} />
          </>
        ) : null}
      </div>
      <p className="key-hint">{t('lesson.dialog.keys')}</p>
    </div>
  )
}
