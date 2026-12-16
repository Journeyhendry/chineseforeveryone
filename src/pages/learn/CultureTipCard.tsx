import { useT } from '../../i18n/context'
import type { CultureTip } from '../../lib/basics-missions'
import { useSettings } from '../../lib/settings-context'

/** Kartu singkat "Tahukah kamu?" dibawakan tokoh keluarga Xiǎo di akhir misi / pelajaran. */
export function CultureTipCard({ tip }: { tip: CultureTip }) {
  const t = useT()
  const lang = useSettings().settings.lang
  const name = t(`lesson.char.${tip.who}`)
  return (
    <aside className="card culture-tip" aria-label={t('learn.tip.label')}>
      <img
        className="culture-tip-img"
        src={`${import.meta.env.BASE_URL}art/characters/${tip.who}/expr-happy.svg`}
        alt=""
        width={76}
        height={118}
      />
      <div className="culture-tip-body">
        <span className="culture-tip-eyebrow">
          {t('learn.tip.eyebrow', { name })}
        </span>
        <h3 className="culture-tip-title">{tip.title[lang]}</h3>
        <p className="culture-tip-text">{tip.body[lang]}</p>
      </div>
    </aside>
  )
}
