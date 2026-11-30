import type { RefObject } from 'react'
import { useT } from '../../i18n/context'
import type { LessonWord } from '../../lib/lessons'
import { useSettings } from '../../lib/settings-context'
import { AudioButtons, MachineTag, NativeButtons, ToneHanzi, TonePinyin, ToneLabels } from './parts'
import { meaningFull } from './text'
import './word.css'

/** Kartu utama kata (huruf berwarna nada = judul h1, pinyin, nada, arti 2 bahasa, suara); dipakai kenalan kata & pelajaran kecil. */
export function WordCard({ word, headingRef }: { word: LessonWord; headingRef: RefObject<HTMLHeadingElement | null> }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const other = lang === 'id' ? 'en' : 'id'
  return (
    <section className="card word-main" aria-labelledby="word-hanzi">
      <div className="word-glyph tone-box">
        <h1 id="word-hanzi" ref={headingRef} tabIndex={-1} className="word-hanzi">
          <ToneHanzi hanzi={word.hanzi} syllables={word.syllables} />
        </h1>
        {settings.showPinyin ? <TonePinyin pinyin={word.pinyin} className="word-pinyin" /> : null}
        <ToneLabels syllables={word.syllables} showPinyin={settings.showPinyin} />
      </div>
      <div className="word-meaning">
        <p className="word-meaning-main">
          <span>{meaningFull(word, lang)}</span> {lang === 'id' && word.idMachine ? <MachineTag /> : null}
        </p>
        <p className="word-meaning-other">
          <span className="lang-tag">{t(`lang.short.${other}`)}:</span> <span lang={other}>{meaningFull(word, other)}</span>{' '}
          {other === 'id' && word.idMachine ? <MachineTag /> : null}
        </p>
        <AudioButtons text={word.hanzi} label={word.hanzi} />
        <NativeButtons id={word.id} label={word.hanzi} />
      </div>
    </section>
  )
}
