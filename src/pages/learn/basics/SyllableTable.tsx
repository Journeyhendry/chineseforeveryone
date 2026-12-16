import { useEffect, useMemo, useState } from 'react'
import { useT } from '../../../i18n/context'
import { loadSyllables } from '../../../lib/basics'
import type { SyllableEntry, SyllablesFile } from '../../../lib/syllables'
import { useBasicsAudio } from './audio'

const GROUP_INITIALS: { id: string; initials: string[] }[] = [
  { id: 'zero', initials: [''] },
  { id: 'lips', initials: ['b', 'p', 'm', 'f'] },
  { id: 'tongueTip', initials: ['d', 't', 'n', 'l'] },
  { id: 'throat', initials: ['g', 'k', 'h'] },
  { id: 'flat', initials: ['j', 'q', 'x'] },
  { id: 'curled', initials: ['zh', 'ch', 'sh', 'r'] },
  { id: 'teeth', initials: ['z', 'c', 's'] },
  { id: 'semi', initials: ['y', 'w'] },
]

const ALL_INITIALS = GROUP_INITIALS.flatMap((g) => g.initials)

export function SyllableTable({ finals }: { finals: string[] }) {
  const t = useT()
  const { ready, hasFileId, isCheckerWeak, playId } = useBasicsAudio()
  const [data, setData] = useState<SyllablesFile | null>(null)
  const [group, setGroup] = useState<string>('lips')
  const [query, setQuery] = useState('')
  const [view, setView] = useState<'grouped' | 'matrix'>('grouped')
  const [slow, setSlow] = useState(false)
  const [activeId, setActiveId] = useState<string | null>(null)

  useEffect(() => {
    let alive = true
    void loadSyllables().then((d) => {
      if (alive) setData(d)
    })
    return () => {
      alive = false
    }
  }, [])

  // Sembunyikan suku kata yang tidak ada di peta file playable saat manifest siap (semua 411/411 kini terverifikasi).
  const visible = useMemo(() => {
    if (!data) return [] as SyllableEntry[]
    if (!ready) return data.syllables
    return data.syllables.filter((s) => hasFileId(s.audioId))
  }, [data, ready, hasFileId])

  const hiddenCount = data && ready ? data.syllables.length - visible.length : 0
  const weakCount = useMemo(() => visible.filter((s) => isCheckerWeak(s.audioId)).length, [visible, isCheckerWeak])

  const q = query.trim().toLowerCase().replace(/v/g, 'ü')

  const filtered = useMemo(() => {
    if (q) return visible.filter((s) => s.syllable.includes(q) || s.hanzi.includes(q))
    if (group === 'all') return visible
    const allowed = new Set(GROUP_INITIALS.find((g) => g.id === group)?.initials ?? [])
    return visible.filter((s) => allowed.has(s.initial))
  }, [visible, group, q])

  const byInitial = useMemo(() => {
    const map = new Map<string, SyllableEntry[]>()
    for (const s of filtered) {
      const list = map.get(s.initial)
      if (list) list.push(s)
      else map.set(s.initial, [s])
    }
    return ALL_INITIALS.filter((ini) => map.has(ini)).map((ini) => ({
      initial: ini,
      items: map.get(ini)!,
    }))
  }, [filtered])

  const matrixLookup = useMemo(() => {
    const map = new Map<string, SyllableEntry>()
    for (const s of visible) map.set(`${s.initial}|${s.final}`, s)
    return map
  }, [visible])

  const handlePlay = (entry: SyllableEntry) => {
    setActiveId(entry.audioId)
    playId(entry.audioId, slow)
  }

  return (
    <section className="card" aria-labelledby="py-syllables">
      <h2 id="py-syllables" className="card-title">
        {t('basics.pinyin.syllables.title', { n: visible.length || 411 })}
      </h2>
      <p className="muted">{t('basics.pinyin.syllables.hint')}</p>

      <div className="syl-controls">
        <div className="syl-search-wrap">
          <label htmlFor="syl-search" className="sr-only">
            {t('basics.pinyin.syllables.searchLabel')}
          </label>
          <input
            id="syl-search"
            type="search"
            className="syl-search"
            aria-label={t('basics.pinyin.syllables.searchLabel')}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={t('basics.pinyin.syllables.searchPlaceholder')}
          />
        </div>
        <div className="syl-mode-row">
          <button
            type="button"
            className="btn btn-white btn-small"
            aria-pressed={view === 'grouped'}
            onClick={() => setView('grouped')}
          >
            {t('basics.pinyin.syllables.viewGrouped')}
          </button>
          <button
            type="button"
            className="btn btn-white btn-small"
            aria-pressed={view === 'matrix'}
            onClick={() => setView('matrix')}
          >
            {t('basics.pinyin.syllables.viewMatrix')}
          </button>
          <button
            type="button"
            className="btn btn-white btn-small"
            aria-pressed={slow}
            onClick={() => setSlow((v) => !v)}
          >
            {t('basics.pinyin.slow')}
          </button>
        </div>
      </div>

      {view === 'grouped' && !q ? (
        <div className="syl-tabs" role="group" aria-label={t('basics.pinyin.syllables.filterLabel')}>
          <button
            type="button"
            className={`syl-tab${group === 'all' ? ' is-active' : ''}`}
            aria-pressed={group === 'all'}
            onClick={() => setGroup('all')}
          >
            {t('basics.pinyin.syllables.all', { n: visible.length })}
          </button>
          {GROUP_INITIALS.map((g) => (
            <button
              key={g.id}
              type="button"
              className={`syl-tab${group === g.id ? ' is-active' : ''}`}
              aria-pressed={group === g.id}
              onClick={() => setGroup(g.id)}
            >
              {g.id === 'zero' ? t('basics.pinyin.syllables.zero') : g.initials.join(' ')}
            </button>
          ))}
        </div>
      ) : null}

      {!data ? (
        <p className="muted">{t('learn.loading')}</p>
      ) : view === 'matrix' && !q ? (
        <div className="syl-matrix-wrap" tabIndex={0} role="region" aria-label={t('basics.pinyin.syllables.matrixLabel')}>
          <table className="syl-matrix">
            <thead>
              <tr>
                <th scope="col" className="syl-matrix-corner">
                  {t('basics.pinyin.syllables.corner')}
                </th>
                {finals.map((f) => (
                  <th key={f} scope="col" lang="zh-Latn-pinyin">
                    {f}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {ALL_INITIALS.map((ini) => (
                <tr key={ini || 'zero'}>
                  <th scope="row" lang={ini ? 'zh-Latn-pinyin' : undefined}>
                    {ini || '∅'}
                  </th>
                  {finals.map((f) => {
                    const entry = matrixLookup.get(`${ini}|${f}`)
                    if (!entry) return <td key={f} className="syl-matrix-empty" aria-hidden="true" />
                    const weak = isCheckerWeak(entry.audioId)
                    return (
                      <td key={f}>
                        <button
                          type="button"
                          className={`syl-cell${activeId === entry.audioId ? ' is-playing' : ''}${weak ? ' is-weak' : ''}`}
                          aria-label={
                            weak
                              ? t('basics.pinyin.syllables.playWeakLabel', { syl: entry.syllable })
                              : t('learn.audio.playLabel', { text: `${entry.syllable} ${entry.hanzi}`.trim() })
                          }
                          onClick={() => handlePlay(entry)}
                        >
                          <span lang="zh-Latn-pinyin">{entry.syllable}</span>
                          {weak ? (
                            <span className="syl-weak-mark" aria-hidden="true" title={t('basics.pinyin.syllables.weakLegend')}>
                              ?
                            </span>
                          ) : null}
                        </button>
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : byInitial.length === 0 ? (
        <p className="muted">{t('basics.pinyin.syllables.empty')}</p>
      ) : (
        <div className="syl-groups">
          {byInitial.map(({ initial, items }) => (
            <div key={initial || 'zero'} className="syl-row-block">
              <h3 className="syl-row-head">
                <span lang={initial ? 'zh-Latn-pinyin' : undefined}>
                  {initial || t('basics.pinyin.syllables.zero')}
                </span>
                <span className="syl-row-count">{items.length}</span>
              </h3>
              <ul className="syl-grid">
                {items.map((entry) => {
                  const weak = isCheckerWeak(entry.audioId)
                  return (
                    <li key={entry.audioId}>
                      <button
                        type="button"
                        className={`syl-tile tone-box${activeId === entry.audioId ? ' is-playing' : ''}${weak ? ' is-weak' : ''}`}
                        aria-label={
                          weak
                            ? t('basics.pinyin.syllables.playWeakLabel', { syl: entry.syllable })
                            : t('learn.audio.playLabel', { text: `${entry.syllable} ${entry.hanzi}`.trim() })
                        }
                        onClick={() => handlePlay(entry)}
                      >
                        <span className="syl-pinyin" lang="zh-Latn-pinyin">
                          {entry.syllable}
                        </span>
                        {entry.hanzi ? (
                          <span className="syl-hanzi hanzi" lang="zh-CN">
                            {entry.hanzi}
                          </span>
                        ) : null}
                        {weak ? (
                          <span className="syl-weak-badge" aria-hidden="true" title={t('basics.pinyin.syllables.weakLegend')}>
                            ?
                          </span>
                        ) : null}
                      </button>
                    </li>
                  )
                })}
              </ul>
            </div>
          ))}
        </div>
      )}

      <div className="syl-footnotes">
        {weakCount > 0 ? (
          <p className="muted syl-footnote">
            <span className="syl-weak-badge syl-weak-inline" aria-hidden="true">
              ?
            </span>{' '}
            {t('basics.pinyin.syllables.weakNote', { n: weakCount })}
          </p>
        ) : null}
        {hiddenCount > 0 ? (
          <p className="muted syl-footnote">{t('basics.pinyin.syllables.hiddenNote', { n: hiddenCount })}</p>
        ) : null}
      </div>
    </section>
  )
}
