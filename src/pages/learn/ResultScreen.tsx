import { useEffect, useRef, type ReactNode } from 'react'
import { useT } from '../../i18n/context'
import type { LessonWord } from '../../lib/lessons'
import { useSettings } from '../../lib/settings-context'
import { playSfx } from '../../lib/sfx'
import type { QuizResult } from './QuizRunner'
import { useFocusOnChange } from './hooks'
import { StarIcon } from '../../components/icons'
import { meaningShort } from './text'

/** Layar nilai: bintang, skor, daftar kata yang salah, lalu tombol aksi (children). */
export function ResultScreen({
  title,
  stars,
  result,
  words,
  message,
  children,
  wrongItems,
  wrongTitle,
  extra,
}: {
  title: string
  stars: number | null
  result: Pick<QuizResult, 'correct' | 'total' | 'wrong'>
  words: Map<string, LessonWord>
  message: string
  children: ReactNode
  /** Pengganti daftar kata salah (mis. Tahap 0, yang tidak memakai kata unit). */
  wrongItems?: { key: string; hanzi: string; pinyin: string; meaning: string; link?: { href: string; label: string } }[]
  wrongTitle?: string
  /** Task 7: "satu game singkat" setelah latihan. */
  extra?: ReactNode
}) {
  const t = useT()
  const { settings } = useSettings()
  const h1 = useRef<HTMLHeadingElement>(null)
  const chimePlayed = useRef(false)
  useFocusOnChange(h1, 'result', true)
  useEffect(() => {
    if (chimePlayed.current) return
    chimePlayed.current = true
    if ((stars === null || stars >= 1) && result.correct > 0) playSfx('complete', settings.soundEffects)
  }, [stars, result.correct, settings.soundEffects])
  const wrong =
    wrongItems ??
    result.wrong
      .map((id) => words.get(id))
      .filter((w) => w !== undefined)
      .map((w) => ({ key: w.id, hanzi: w.hanzi, pinyin: w.pinyin, meaning: meaningShort(w, settings.lang), link: undefined }))
  return (
    <section className="card result-card" aria-labelledby="result-title">
      <h1 id="result-title" ref={h1} tabIndex={-1} className="result-title">
        {title}
      </h1>
      {stars !== null ? (
        <div className="result-stars">
          {[1, 2, 3].map((n) => (
            <span key={n} className={`result-star${n <= stars ? ' is-on' : ''}`} style={{ animationDelay: `${n * 120}ms` }}>
              <StarIcon filled={n <= stars} />
            </span>
          ))}
          <span className="sr-only">{t('learn.stars', { n: stars })}</span>
        </div>
      ) : null}
      <p className="result-score">{t('learn.result.score', { correct: result.correct, total: result.total })}</p>
      <p className="result-message">{message}</p>
      <div className="row-actions result-actions">{children}</div>
      {extra ? <div className="result-extra">{extra}</div> : null}
      {wrong.length > 0 ? (
        <section className="result-wrong" aria-labelledby="wrong-title">
          <h2 id="wrong-title" className="card-title">
            {wrongTitle ?? t('learn.result.wrongTitle')}
          </h2>
          <ul className="wrong-list">
            {wrong.map((w) => (
              <li key={w.key} className="wrong-item">
                <span lang="zh-CN" className="wrong-hanzi">
                  {w.hanzi}
                </span>
                <span lang="zh-Latn-pinyin" className="wrong-pinyin">
                  {w.pinyin}
                </span>
                <span className="wrong-meaning">{w.meaning}</span>
                {w.link ? (
                  <a className="wrong-link" href={w.link.href}>
                    {w.link.label}
                    <span className="sr-only">: {w.hanzi}</span>
                  </a>
                ) : null}
              </li>
            ))}
          </ul>
        </section>
      ) : (
        <p className="muted">{t('learn.result.noWrong')}</p>
      )}
    </section>
  )
}
