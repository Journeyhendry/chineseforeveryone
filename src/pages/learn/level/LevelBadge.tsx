// Lencana kelulusan level (task 11 stage E): medali bundar + dua pita, digambar sebagai SVG (tanpa tokoh/gambar luar).
// Dipakai di layar lulus, peta, beranda Tahap 0 dan halaman Progres. Belum lulus = versi abu-abu putus-putus.
import { useT } from '../../../i18n/context'
import type { LevelId } from '../../../lib/progress'
import './level-badge.css'

export function LevelBadge({ level, earned, size = 96, label, pop = false }: { level: LevelId; earned: boolean; size?: number; label?: string; pop?: boolean }) {
  const t = useT()
  const mark = level === 'hsk1' ? 'HSK 1' : t('level.badge.basicsMark')
  return (
    <svg
      className={`level-badge${earned ? ' is-earned' : ' is-unearned'}${pop ? ' is-pop' : ''}`}
      viewBox="0 0 120 140"
      width={size}
      height={(size * 140) / 120}
      role={label ? 'img' : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
      focusable="false"
    >
      <g className="lb-ribbons">
        <path className="lb-ribbon-a" d="M38 84 L22 132 L38 124 L48 138 L60 92 Z" />
        <path className="lb-ribbon-b" d="M82 84 L98 132 L82 124 L72 138 L60 92 Z" />
      </g>
      <circle className="lb-medal" cx="60" cy="56" r="48" />
      <circle className="lb-ring" cx="60" cy="56" r="38" />
      <path className="lb-star" d="M60 17 L63.5 25 L72 25.6 L65.5 31 L67.6 39.4 L60 34.8 L52.4 39.4 L54.5 31 L48 25.6 L56.5 25 Z" />
      <text className="lb-mark" x="60" y="66" textAnchor="middle" fontSize={level === 'hsk1' ? 24 : 16}>
        {mark}
      </text>
      <text className="lb-word" x="60" y="85" textAnchor="middle" fontSize="11">
        {t('level.badge.word')}
      </text>
    </svg>
  )
}
