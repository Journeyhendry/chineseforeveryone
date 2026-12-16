import { useState } from 'react'
import { ArrowRightIcon, SpeakerIcon } from '../../components/icons'
import { useT } from '../../i18n/context'
import { playFile } from '../../lib/audio'
import { basicsAudioUrl } from '../../lib/basics-audio'
import { setOnboarded } from '../../lib/progress'
import { learnHref } from '../../lib/router'
import { useSettings } from '../../lib/settings-context'
import { playSfx } from '../../lib/sfx'
import { go, updateProgress } from './hooks'

/** Sambutan interaktif 30 detik untuk pengguna baru: 1 tantangan nada seru + pilih mulai dari Nol atau HSK 1. */
export function WelcomeCard() {
  const t = useT()
  const { settings } = useSettings()
  const [picked, setPicked] = useState<'ma1' | 'ma3' | null>(null)

  const playTone = (file: string) => {
    void playFile(basicsAudioUrl(file), { rate: settings.voiceSpeed })
  }

  const chooseDemo = (choice: 'ma1' | 'ma3') => {
    playTone(choice === 'ma1' ? 'tn3-ma1.mp3' : 'tn4-ma3.mp3')
    if (picked !== null) return
    setPicked(choice)
    playSfx(choice === 'ma3' ? 'correct' : 'wrong', settings.soundEffects)
  }

  const startZero = () => {
    updateProgress((p) => setOnboarded(p, 'zero'))
    go(learnHref({ screen: 'basics-mission', n: 1 }))
  }

  const startHsk1 = () => {
    updateProgress((p) => setOnboarded(p, 'hsk1'))
  }

  return (
    <section className="card welcome-card" aria-labelledby="welcome-title">
      <div className="welcome-head">
        <img
          className="welcome-char"
          src={`${import.meta.env.BASE_URL}art/characters/meimei/expr-happy.svg`}
          alt=""
          width={86}
          height={134}
        />
        <div className="welcome-copy">
          <span className="eyebrow">{t('welcome.eyebrow')}</span>
          <h2 id="welcome-title" className="welcome-title">
            {t('welcome.title')}
          </h2>
          <p className="welcome-desc">{t('welcome.desc')}</p>
        </div>
      </div>

      <div className="welcome-hook tone-box">
        <p className="welcome-hook-q">{t('welcome.hookQuestion')}</p>
        <div className="welcome-hook-btns">
          <button
            type="button"
            className={`welcome-tone-btn${picked === 'ma1' ? ' is-wrong' : ''}`}
            onClick={() => chooseDemo('ma1')}
          >
            <SpeakerIcon />
            <span className="welcome-tone-py" style={{ color: 'var(--tone-1)' }} lang="zh-Latn-pinyin">
              mā
            </span>
            <span className="hanzi" lang="zh-CN">
              妈
            </span>
            <small>{t('welcome.tone1Hint')}</small>
          </button>
          <button
            type="button"
            className={`welcome-tone-btn${picked !== null ? ' is-right' : ''}`}
            onClick={() => chooseDemo('ma3')}
          >
            <SpeakerIcon />
            <span className="welcome-tone-py" style={{ color: 'var(--tone-3)' }} lang="zh-Latn-pinyin">
              mǎ
            </span>
            <span className="hanzi" lang="zh-CN">
              马
            </span>
            <small>{t('welcome.tone3Hint')}</small>
          </button>
        </div>
        {picked ? (
          <p className={`welcome-hook-fb ${picked === 'ma3' ? 'is-ok' : 'is-info'}`} aria-live="polite">
            {t(picked === 'ma3' ? 'welcome.hookRight' : 'welcome.hookWrong')}
          </p>
        ) : null}
      </div>

      <div className="welcome-actions">
        <button type="button" className="btn btn-big" onClick={startZero}>
          <span>{t('welcome.startZero')}</span>
          <ArrowRightIcon />
        </button>
        <button type="button" className="btn btn-white" onClick={startHsk1}>
          {t('welcome.startHsk1')}
        </button>
      </div>
    </section>
  )
}
