import { useEffect, useMemo, useRef, useState } from 'react'
import { ArrowLeftIcon, ArrowRightIcon, CheckIcon, SpeakerIcon } from '../../../components/icons'
import { useT } from '../../../i18n/context'
import { BASICS_MISSION_IDS, type BasicsMission, type MissionCard, type MissionQuizItem } from '../../../lib/basics-missions'
import { lessonStarsFor, recordBasicsMission, recordBasicsResult } from '../../../lib/progress'
import { learnHref } from '../../../lib/router'
import { useSettings } from '../../../lib/settings-context'
import { playSfx } from '../../../lib/sfx'
import { ComboBadge } from '../ComboBadge'
import { CultureTipCard } from '../CultureTipCard'
import { go, updateProgress, useDocumentTitle, useFocusOnChange } from '../hooks'
import { BackLink, LessonBar, Stars, TonePinyin } from '../parts'
import { StrokePanel } from '../StrokePanel'
import { useBasicsAudio } from './audio'

type Phase = { kind: 'learn'; i: number } | { kind: 'quiz'; i: number } | { kind: 'done' }

/** Layar satu Misi Mini Interaktif Tahap 0 (3-5 menit): Kenalan -> Latihan + Combo -> Menang + Tahukah kamu? */
export function BasicsMissionScreen({ mission, allMissions }: { mission: BasicsMission; allMissions: BasicsMission[] }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const { playId } = useBasicsAudio()
  const [phase, setPhase] = useState<Phase>({ kind: 'learn', i: 0 })
  const [score, setScore] = useState(0)
  const [combo, setCombo] = useState(0)
  const [bestCombo, setBestCombo] = useState(0)
  const [playingId, setPlayingId] = useState<string | null>(null)
  const playTimer = useRef<number | null>(null)
  const headingRef = useRef<HTMLHeadingElement>(null)
  const saved = useRef(false)

  const totalSteps = mission.cards.length + mission.quiz.length
  const currentPos = phase.kind === 'learn' ? phase.i : phase.kind === 'quiz' ? mission.cards.length + phase.i : totalSteps

  useDocumentTitle(`${t('basics.mission.label', { n: mission.order })}: ${mission.title[lang]} · ${t('basics.eyebrow')}`)
  useFocusOnChange(headingRef, `${mission.id}:${phase.kind}:${phase.kind === 'done' ? 'done' : phase.i}`)

  useEffect(
    () => () => {
      if (playTimer.current !== null) window.clearTimeout(playTimer.current)
    },
    [],
  )

  const triggerPlay = (audioId: string) => {
    playId(audioId)
    setPlayingId(audioId)
    if (playTimer.current !== null) window.clearTimeout(playTimer.current)
    playTimer.current = window.setTimeout(() => setPlayingId(null), 900)
  }

  const finalScore = mission.quiz.length > 0 ? score / mission.quiz.length : 1

  useEffect(() => {
    if (phase.kind !== 'done' || saved.current) return
    saved.current = true
    const now = new Date()
    playSfx('complete', settings.soundEffects)
    updateProgress((p) => {
      const next = recordBasicsMission(p, mission.id, finalScore, now)
      return recordBasicsResult(next, mission.part, Math.max(finalScore, next.basics?.[mission.part]?.bestScore ?? 0), now)
    })
  }, [phase.kind, mission.id, mission.part, finalScore, settings.soundEffects])

  const restart = () => {
    saved.current = false
    setPhase({ kind: 'learn', i: 0 })
    setScore(0)
    setCombo(0)
    setBestCombo(0)
  }

  const onAnswer = (ok: boolean) => {
    playSfx(ok ? 'correct' : 'wrong', settings.soundEffects)
    if (ok) {
      setScore((s) => s + 1)
      setCombo((c) => {
        const next = c + 1
        setBestCombo((b) => Math.max(b, next))
        return next
      })
    } else {
      setCombo(0)
    }
  }

  const nextStep = () => {
    if (phase.kind === 'learn') {
      if (phase.i + 1 < mission.cards.length) setPhase({ kind: 'learn', i: phase.i + 1 })
      else setPhase({ kind: 'quiz', i: 0 })
    } else if (phase.kind === 'quiz') {
      if (phase.i + 1 < mission.quiz.length) setPhase({ kind: 'quiz', i: phase.i + 1 })
      else setPhase({ kind: 'done' })
    }
  }

  const prevLearn = () => {
    if (phase.kind === 'learn' && phase.i > 0) setPhase({ kind: 'learn', i: phase.i - 1 })
  }

  const bar = (
    <LessonBar
      exitHref={learnHref({ screen: 'basics' })}
      exitLabel={t('basics.backToHome')}
      context={`${t('basics.mission.label', { n: mission.order })} · ${mission.title[lang]}`}
      count={t('lesson.count', { n: Math.min(currentPos + 1, totalSteps), total: totalSteps })}
      value={currentPos}
      max={totalSteps}
      barLabel={t('lesson.progress')}
    />
  )

  if (phase.kind === 'learn') {
    const card = mission.cards[phase.i]
    return (
      <div className="learn-basics mission-screen">
        {bar}
        <MissionLearnCard
          card={card}
          headingRef={headingRef}
          playingId={playingId}
          onPlay={triggerPlay}
          onPrev={phase.i > 0 ? prevLearn : null}
          onNext={nextStep}
          isLastCard={phase.i + 1 === mission.cards.length}
        />
      </div>
    )
  }

  if (phase.kind === 'quiz') {
    const q = mission.quiz[phase.i]
    return (
      <div className="learn-basics mission-screen">
        {bar}
        <div className="mission-quiz-meta">
          <span className="muted">
            {t('basics.mission.quizStep', { n: phase.i + 1, total: mission.quiz.length })}
          </span>
          <ComboBadge streak={combo} />
        </div>
        <MissionQuizStep
          key={`${mission.id}-q-${phase.i}`}
          q={q}
          headingRef={headingRef}
          onPlay={triggerPlay}
          onAnswer={onAnswer}
          onNext={nextStep}
          isLast={phase.i + 1 === mission.quiz.length}
        />
      </div>
    )
  }

  const stars = Math.max(1, lessonStarsFor(finalScore)) as 1 | 2 | 3
  const nextMission = allMissions.find((m) => m.order === mission.order + 1)
  const isFinalMission = mission.order >= BASICS_MISSION_IDS.length

  return (
    <div className="learn-basics mission-screen mission-summary">
      <BackLink href={learnHref({ screen: 'basics' })}>{t('basics.backToHome')}</BackLink>
      <section className="card mission-win-card">
        <span className="eyebrow">{t('basics.mission.label', { n: mission.order })}</span>
        <h1 ref={headingRef} tabIndex={-1} className="mission-win-title">
          {t('basics.mission.winTitle', { title: mission.title[lang] })}
        </h1>
        <div className="mission-win-stars">
          <Stars stars={stars} />
        </div>
        <p className="mission-win-score">
          {t('basics.mission.scoreSummary', { right: score, total: mission.quiz.length })}
          {bestCombo >= 2 ? ` · ${t('learn.comboBest', { n: bestCombo })}` : ''}
        </p>
        <div className="mission-win-actions">
          {nextMission ? (
            <button
              type="button"
              className="btn btn-big"
              onClick={() => go(learnHref({ screen: 'basics-mission', n: nextMission.order }))}
            >
              <span>{t('basics.mission.nextBtn', { n: nextMission.order, title: nextMission.title[lang] })}</span>
              <ArrowRightIcon />
            </button>
          ) : isFinalMission ? (
            <button
              type="button"
              className="btn btn-big"
              onClick={() => go(learnHref({ screen: 'unit', unitId: 'u01' }))}
            >
              <span>{t('basics.mission.goHsk1')}</span>
              <ArrowRightIcon />
            </button>
          ) : null}
          <button type="button" className="btn btn-purple" onClick={restart}>
            {t('lesson.summary.retry')}
          </button>
          <a className="btn btn-white" href={learnHref({ screen: 'basics' })}>
            {t('basics.backToHome')}
          </a>
        </div>
      </section>
      <CultureTipCard tip={mission.tip} />
    </div>
  )
}

function MissionLearnCard({
  card,
  headingRef,
  playingId,
  onPlay,
  onPrev,
  onNext,
  isLastCard,
}: {
  card: MissionCard
  headingRef: React.RefObject<HTMLHeadingElement | null>
  playingId: string | null
  onPlay: (audioId: string) => void
  onPrev: (() => void) | null
  onNext: () => void
  isLastCard: boolean
}) {
  const t = useT()
  const lang = useSettings().settings.lang
  const [strokeChar, setStrokeChar] = useState(card.chars?.[0] ?? '一')

  return (
    <section className="card mission-learn-card">
      <h1 ref={headingRef} tabIndex={-1} className="card-title mission-card-heading">
        {card.title[lang]}
      </h1>
      <p className="mission-card-body">{card.body[lang]}</p>

      {card.kind === 'stroke' && card.chars ? (
        <div className="mission-stroke-wrap">
          <div className="syl-tabs" role="group" aria-label={t('basics.mission.pickChar')}>
            {card.chars.map((ch) => (
              <button
                key={ch}
                type="button"
                className={`syl-tab${strokeChar === ch ? ' is-active' : ''}`}
                aria-pressed={strokeChar === ch}
                onClick={() => setStrokeChar(ch)}
              >
                <span className="hanzi" lang="zh-CN">
                  {ch}
                </span>
              </button>
            ))}
          </div>
          <StrokePanel key={strokeChar} chars={[strokeChar]} />
        </div>
      ) : (
        <ul className="mission-item-grid">
          {(card.items ?? []).map((it) => (
            <li key={`${it.audioId}-${it.wordAudioId ?? ''}`} className="mission-item-tile tone-box">
              {it.wordAudioId ? (
                /* 1 klik = 1 bunyi jelas: tombol bunyi huruf dan tombol contoh kata terpisah! */
                <div className="mission-split-btns">
                  <button
                    type="button"
                    className={`mission-sound-btn${playingId === it.audioId ? ' is-playing' : ''}`}
                    aria-label={t('learn.audio.playLabel', { text: it.sound ?? it.pinyin })}
                    onClick={() => onPlay(it.audioId)}
                  >
                    <SpeakerIcon />
                    <strong className="mission-sound-main" lang="zh-Latn-pinyin">
                      {it.sound}
                    </strong>
                  </button>
                  <button
                    type="button"
                    className={`mission-word-btn${playingId === it.wordAudioId ? ' is-playing' : ''}`}
                    aria-label={t('learn.audio.playLabel', { text: `${it.hanzi} ${it.pinyin}` })}
                    onClick={() => onPlay(it.wordAudioId!)}
                  >
                    <SpeakerIcon />
                    <span className="hanzi" lang="zh-CN">
                      {it.hanzi}
                    </span>
                    <TonePinyin pinyin={it.pinyin} />
                  </button>
                </div>
              ) : (
                <button
                  type="button"
                  className={`mission-single-btn${playingId === it.audioId ? ' is-playing' : ''}`}
                  aria-label={t('learn.audio.playLabel', { text: `${it.hanzi} ${it.pinyin}` })}
                  onClick={() => onPlay(it.audioId)}
                >
                  <span className="mission-single-top">
                    {it.sound ? (
                      <strong className="mission-sound-badge" lang="zh-Latn-pinyin">
                        {it.sound}
                      </strong>
                    ) : null}
                    <span className="hanzi mission-single-hz" lang="zh-CN">
                      {it.hanzi}
                    </span>
                    <TonePinyin pinyin={it.pinyin} className="mission-single-py" />
                  </span>
                  <SpeakerIcon />
                </button>
              )}
              <p className="mission-item-label">{it.label[lang]}</p>
            </li>
          ))}
        </ul>
      )}

      <div className="mission-nav-row">
        {onPrev ? (
          <button type="button" className="btn btn-white" onClick={onPrev}>
            <ArrowLeftIcon />
            <span>{t('basics.mission.prev')}</span>
          </button>
        ) : (
          <span />
        )}
        <button type="button" className="btn btn-big" onClick={onNext}>
          <span>{t(isLastCard ? 'basics.mission.toQuiz' : 'basics.mission.next')}</span>
          <ArrowRightIcon />
        </button>
      </div>
    </section>
  )
}

const TONE_KEYS = { '1': 'tone.1', '2': 'tone.2', '3': 'tone.3', '4': 'tone.4' } as const

function MissionQuizStep({
  q,
  headingRef,
  onPlay,
  onAnswer,
  onNext,
  isLast,
}: {
  q: MissionQuizItem
  headingRef: React.RefObject<HTMLHeadingElement | null>
  onPlay: (audioId: string) => void
  onAnswer: (ok: boolean) => void
  onNext: () => void
  isLast: boolean
}) {
  const t = useT()
  const lang = useSettings().settings.lang
  const [picked, setPicked] = useState<string | null>(null)
  const [wroteDone, setWroteDone] = useState(false)

  useEffect(() => {
    if (q.kind !== 'write-char') onPlay(q.audioId)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q])

  const options = useMemo(() => {
    if (q.kind === 'tone-pick') return ['1', '2', '3', '4']
    if (q.kind === 'pair-duel') {
      // Stabil acak deterministik berdasar panjang string agar posisi kiri/kanan bervariasi
      return q.audioId.charCodeAt(q.audioId.length - 1) % 2 === 0 ? [q.answer, q.other] : [q.other, q.answer]
    }
    if (q.kind === 'listen-pick' || q.kind === 'sandhi-pick') {
      const copy = [...q.options]
      const shift = q.audioId.charCodeAt(q.audioId.length - 1) % copy.length
      return [...copy.slice(shift), ...copy.slice(0, shift)]
    }
    if (q.kind === 'meaning-pick') {
      const copy = [...q.options]
      const shift = q.audioId.charCodeAt(q.audioId.length - 1) % copy.length
      return [...copy.slice(shift), ...copy.slice(0, shift)].map((o) => o[lang])
    }
    return []
  }, [q, lang])

  if (q.kind === 'write-char') {
    const finishWrite = () => {
      if (wroteDone) return
      setWroteDone(true)
      onAnswer(true)
    }
    return (
      <section className="card mission-quiz-card">
        <h2 ref={headingRef} tabIndex={-1} className="card-title">
          {t('basics.mission.writePrompt', { char: q.char, pinyin: q.pinyin })}
        </h2>
        <p className="muted">{q.meaning[lang]}</p>
        <StrokePanel key={q.char} chars={[q.char]} />
        <div className="mission-nav-row">
          {!wroteDone ? (
            <button type="button" className="btn btn-big" onClick={finishWrite}>
              <CheckIcon />
              <span>{t('basics.mission.writeDone')}</span>
            </button>
          ) : (
            <button type="button" className="btn btn-big" onClick={onNext}>
              <span>{t(isLast ? 'basics.mission.finish' : 'basics.mission.next')}</span>
              <ArrowRightIcon />
            </button>
          )}
        </div>
      </section>
    )
  }

  const answerKey =
    q.kind === 'tone-pick' ? String(q.answer) : q.kind === 'meaning-pick' ? q.answer[lang] : q.answer

  const choose = (opt: string) => {
    if (picked !== null) return
    setPicked(opt)
    onAnswer(opt === answerKey)
  }

  const promptText =
    q.kind === 'tone-pick'
      ? t('basics.mission.tonePrompt')
      : q.kind === 'pair-duel'
        ? t('basics.mission.pairPrompt')
        : q.kind === 'sandhi-pick'
          ? q.prompt[lang]
          : q.kind === 'meaning-pick'
            ? t('basics.mission.meaningPrompt')
            : t('basics.mission.listenPrompt')

  return (
    <section className="card mission-quiz-card">
      <h2 ref={headingRef} tabIndex={-1} className="card-title">
        {promptText}
      </h2>
      {q.kind === 'pair-duel' ? <p className="muted">{q.hint[lang]}</p> : null}

      <div className="mission-quiz-audio">
        <button type="button" className="btn btn-yellow btn-big" onClick={() => onPlay(q.audioId)}>
          <SpeakerIcon />
          <span>{t('basics.pinyin.pairs.replay')}</span>
        </button>
        {q.kind === 'sandhi-pick' || q.kind === 'meaning-pick' ? (
          <span className="hanzi mission-quiz-hz" lang="zh-CN">
            {q.hanzi}
          </span>
        ) : null}
      </div>

      <div className={`mission-choices${options.length === 2 ? ' is-duel' : ''}`}>
        {options.map((opt) => {
          const isRight = picked !== null && opt === answerKey
          const isWrong = picked === opt && opt !== answerKey
          return (
            <button
              key={opt}
              type="button"
              className={`pair-choice mission-choice${isRight ? ' is-right' : ''}${isWrong ? ' is-wrong' : ''}`}
              disabled={picked !== null}
              onClick={() => choose(opt)}
            >
              {q.kind === 'tone-pick' ? (
                <span style={{ color: `var(--tone-${opt})` }}>{t(TONE_KEYS[opt as keyof typeof TONE_KEYS])}</span>
              ) : q.kind === 'meaning-pick' ? (
                <span>{opt}</span>
              ) : (
                <TonePinyin pinyin={opt} />
              )}
            </button>
          )
        })}
      </div>

      {picked !== null ? (
        <div className="mission-fb-bar" aria-live="polite">
          <p className={picked === answerKey ? 'pair-fb-ok' : 'pair-fb-no'}>
            {t(picked === answerKey ? 'basics.pinyin.pairs.correct' : 'basics.pinyin.pairs.wrong')}
            {picked !== answerKey ? ` — ${t('basics.mission.correctIs', { ans: q.kind === 'tone-pick' ? t(TONE_KEYS[answerKey as keyof typeof TONE_KEYS]) : answerKey })}` : ''}
          </p>
          <button type="button" className="btn btn-big" onClick={onNext}>
            <span>{t(isLast ? 'basics.mission.finish' : 'basics.mission.next')}</span>
            <ArrowRightIcon />
          </button>
        </div>
      ) : null}
    </section>
  )
}
