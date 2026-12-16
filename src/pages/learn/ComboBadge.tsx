import { FlameIcon } from '../../components/icons'
import { useT } from '../../i18n/context'

/** Lencana combo benar beruntun (muncul mulai 2 benar berturut-turut). */
export function ComboBadge({ streak }: { streak: number }) {
  const t = useT()
  if (streak < 2) return null
  return (
    <span className="combo-badge" role="status" aria-live="polite">
      <FlameIcon />
      <span>{t('learn.combo', { n: streak })}</span>
    </span>
  )
}
