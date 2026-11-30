import { useRef } from 'react'
import { useT } from '../../i18n/context'
import { CheckIcon, LockIcon } from '../../components/icons'
import { lessonsOfUnit } from '../../lib/lesson-list'
import type { LessonUnitInfo, UnitData } from '../../lib/lessons'
import { buildPath } from '../../lib/path'
import { isUnitGold, MINI_LESSON_INDEX, type UnitRef } from '../../lib/progress'
import { learnHref } from '../../lib/router'
import { useSettings } from '../../lib/settings-context'
import { CasualBox } from './CasualCard'
import { DialogCard } from './DialogCard'
import { GameCards } from './games/GameCards'
import { useDocumentTitle, useFocusOnChange, useProgress } from './hooks'
import { BackLink, GoldBadge, Stars, ToneHanzi, TonePinyin } from './parts'
import { meaningShort } from './text'
import './unit.css'

export function UnitScreen({ info, data, units }: { info: LessonUnitInfo; data: UnitData; units: readonly UnitRef[] }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const progress = useProgress()
  const best = progress.units[info.id]
  // Status kunci sama dengan peta jalur (task 11 stage D).
  const path = buildPath(progress, units, MINI_LESSON_INDEX).find((u) => u.unit.id === info.id)
  const examOpen = path ? path.exam.state !== 'locked' : true
  const lessonsDone = path ? path.lessons.filter((d) => d.state === 'done').length : 0
  const h1 = useRef<HTMLHeadingElement>(null)
  useDocumentTitle(`${t('learn.unitNo', { n: info.order })} · ${info.title[lang]}`)
  useFocusOnChange(h1, `unit:${info.id}`)

  return (
    <div className="learn-unit">
      <BackLink href={learnHref({ screen: 'map' })}>{t('learn.backToMap')}</BackLink>
      <header className="page-header unit-header">
        <span className="eyebrow">
          {t('learn.unitNo', { n: info.order })} · {t('learn.wordCount', { n: data.words.length })}
        </span>
        <h1 ref={h1} tabIndex={-1}>
          {info.title[lang]}
        </h1>
        <p className="unit-header-desc">{info.description[lang]}</p>
        {best ? (
          <p className="unit-best">
            {t('learn.unit.best')} <Stars stars={best.stars} />
            {isUnitGold(progress, info.id) ? <GoldBadge /> : null}
          </p>
        ) : null}
        <div className="unit-actions">
          <a className="btn" href={learnHref({ screen: 'word', unitId: info.id, index: 1 })}>
            {t('learn.unit.startWords')}
          </a>
          {examOpen ? (
            <a className={`btn btn-purple${path?.exam.current ? ' btn-big' : ''}`} href={learnHref({ screen: 'practice', unitId: info.id })}>
              {t('learn.unit.practice')}
            </a>
          ) : null}
        </div>
        {examOpen ? null : (
          <p className="unit-exam-locked">
            <LockIcon />
            <span>{t('learn.unit.examLocked', { done: lessonsDone, total: path?.lessons.length ?? 0 })}</span>
          </p>
        )}
      </header>

      <section className="card" aria-labelledby="lessons-title">
        <h2 id="lessons-title" className="card-title">
          {t('lesson.section.title')}
        </h2>
        <p className="muted">{t('lesson.section.intro')}</p>
        <ol className="lesson-list">
          {lessonsOfUnit(info.id).map((l) => {
            const dot = path?.lessons.find((d) => d.id === l.id)
            const state = dot?.state ?? 'open'
            const done = state === 'done'
            const hanzi = l.words.map((id) => data.words.find((w) => w.id === id)?.hanzi ?? '').filter(Boolean)
            const inner = (
              <>
                <span className="lesson-tile-no" aria-hidden="true">
                  {state === 'locked' ? <LockIcon /> : l.order}
                </span>
                <span className="lesson-tile-main">
                  <span className="lesson-tile-head">
                    <span className="lesson-tile-title">{t('lesson.title', { n: l.order })}</span>
                    {done ? (
                      <span className="lesson-tile-status">
                        <Stars stars={dot?.stars ?? 0} />
                        <span className="lesson-tile-done">
                          <CheckIcon />
                          <span>{t('lesson.section.done')}</span>
                        </span>
                      </span>
                    ) : state === 'locked' ? (
                      <span className="lesson-tile-status muted">{t('learn.dot.lockedLesson', { prev: l.order - 1 })}</span>
                    ) : dot?.current ? (
                      <span className="lesson-tile-status lesson-tile-next">{t('learn.dot.current')}</span>
                    ) : (
                      <span className="lesson-tile-status muted">{t('lesson.section.new')}</span>
                    )}
                  </span>
                  <span className="lesson-tile-words">
                    <span className="sr-only">{t('lesson.section.words')} </span>
                    {hanzi.map((h, i) => (
                      <span key={i} className="lesson-tile-word" lang="zh-CN">
                        {h}
                        {i < hanzi.length - 1 ? <span className="sr-only">, </span> : null}
                      </span>
                    ))}
                  </span>
                </span>
              </>
            )
            return (
              <li key={l.id}>
                {state === 'locked' ? (
                  <div className="lesson-tile is-locked">
                    <span className="sr-only">{t('learn.dot.locked')}: </span>
                    {inner}
                  </div>
                ) : (
                  <a className={`lesson-tile${done ? ' is-done' : ''}${dot?.current ? ' is-current' : ''}`} href={learnHref({ screen: 'lesson', unitId: info.id, n: l.order })}>
                    {inner}
                  </a>
                )}
              </li>
            )
          })}
        </ol>
      </section>

      <section className="card" aria-labelledby="words-title">
        <h2 id="words-title" className="card-title">
          {t('learn.unit.words')}
        </h2>
        <ul className="word-grid">
          {data.words.map((w, i) => (
            <li key={w.id}>
              <a className="word-tile tone-box" href={learnHref({ screen: 'word', unitId: info.id, index: i + 1 })}>
                <ToneHanzi hanzi={w.hanzi} syllables={w.syllables} className="word-tile-hanzi" />
                {settings.showPinyin ? <TonePinyin pinyin={w.pinyin} className="word-tile-pinyin" /> : null}
                <span className="word-tile-meaning">{meaningShort(w, lang)}</span>
              </a>
            </li>
          ))}
        </ul>
      </section>

      <section className="card" aria-labelledby="games-title">
        <h2 id="games-title" className="card-title">
          {t('game.section.title')}
        </h2>
        <p className="muted">{t('game.section.intro')}</p>
        <GameCards unitId={info.id} />
      </section>

      <CasualBox items={data.casual} />
      {data.dialog ? <DialogCard dialog={data.dialog} /> : null}
    </div>
  )
}
