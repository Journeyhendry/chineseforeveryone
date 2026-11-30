import { useT } from '../../../i18n/context'
import type { BasicsData } from '../../../lib/basics'
import { splitSyllables } from '../../../lib/pinyin'
import { useSettings } from '../../../lib/settings-context'
import { ToneHanzi, TonePinyin } from '../parts'
import { AudioNote, PlayIconButton, SoundTile } from './common'
import { SCENE_LINKS, SceneButton } from './SceneLink'
import { phraseLink } from '../../../lib/basics-scenes'

export function PhrasesPart({ data }: { data: BasicsData }) {
  const t = useT()
  const lang = useSettings().settings.lang
  const d = data.phrases
  return (
    <>
      <section className="card basics-intro" aria-labelledby="ph-what">
        <h2 id="ph-what" className="card-title">
          {t('basics.phrases.what')}
        </h2>
        <p>{d.intro[lang]}</p>
        <AudioNote items={[...d.numbers, ...d.greetings]} />
      </section>

      <section className="card" aria-labelledby="ph-numbers">
        <h2 id="ph-numbers" className="card-title">
          {t('basics.phrases.numbers')}
        </h2>
        <ul className="number-grid">
          {d.numbers.map((n) => (
            <li key={n.audioId} className="number-item">
              <SoundTile item={n} label={`${n.value}: ${n.hanzi} ${n.pinyin}`} className="sound-tile-word number-tile">
                <span className="number-value" aria-hidden="true">
                  {n.value}
                </span>
                <ToneHanzi hanzi={n.hanzi} syllables={[n.pinyin]} className="sound-hanzi" />
                <TonePinyin pinyin={n.pinyin} className="sound-pinyin" />
                <span className="sound-meaning">{n.meaning[lang]}</span>
              </SoundTile>
              <SceneButton
                link={phraseLink(SCENE_LINKS.numbers, n)}
                short
                label={`${n.value}: ${n.hanzi} ${n.pinyin}`}
                title={
                  <>
                    <span lang="zh-CN">{n.hanzi}</span> <span lang="zh-Latn-pinyin">{n.pinyin}</span> · {n.value}
                  </>
                }
              />
            </li>
          ))}
        </ul>
      </section>

      <section className="card" aria-labelledby="ph-greet">
        <h2 id="ph-greet" className="card-title">
          {t('basics.phrases.greetings')}
        </h2>
        <ul className="greet-list">
          {d.greetings.map((g) => (
            <li key={g.audioId} className="greet-item tone-box">
              <div className="greet-main">
                <ToneHanzi hanzi={g.hanzi} syllables={splitSyllables(g.pinyin)} className="greet-hanzi" />
                <TonePinyin pinyin={g.pinyin} className="greet-pinyin" />
              </div>
              <div className="greet-text">
                <b>{g.meaning[lang]}</b>
                <span>{g.use[lang]}</span>
              </div>
              <PlayIconButton item={g} label={`${g.hanzi} ${g.pinyin}`} />
              <SceneButton
                link={phraseLink(SCENE_LINKS.greetings, g)}
                label={`${g.hanzi} ${g.pinyin}`}
                className="greet-scene"
                title={
                  <>
                    <span lang="zh-CN">{g.hanzi}</span> <span lang="zh-Latn-pinyin">{g.pinyin}</span> · {g.meaning[lang]}
                  </>
                }
              />
            </li>
          ))}
        </ul>
      </section>
    </>
  )
}
