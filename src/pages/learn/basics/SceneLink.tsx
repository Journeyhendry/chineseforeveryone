// Task 6c stage 5: tombol "Lihat dalam kalimat" di Tahap 0 (angka, salam, radikal). Membuka jendela (dialog modal)
// berisi adegan kata yang sama dengan layar kenalan kata (WordScene). Kalimat/dialog dimuat saat pertama dibuka.
import { useEffect, useId, useRef, useState, type ReactNode } from 'react'
import linksFile from '../../../../data/basics/scene-links.json'
import { CloseIcon } from '../../../components/icons'
import { useT } from '../../../i18n/context'
import type { PhraseLink, SceneLinesFile, SceneLinksFile } from '../../../lib/basics-scenes'
import { useResource } from '../hooks'
import { LoadState } from '../parts'
import { WordScene } from '../WordScene'

export const SCENE_LINKS = linksFile as SceneLinksFile

let linesCache: Promise<SceneLinesFile> | null = null

/** public/data/basics/scene-lines.json (npm run build:basics-scenes), sekali per kunjungan. */
function loadSceneLines(): Promise<SceneLinesFile> {
  if (!linesCache) {
    linesCache = fetch(`${import.meta.env.BASE_URL}data/basics/scene-lines.json`).then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`)
      return r.json() as Promise<SceneLinesFile>
    })
    linesCache.catch(() => (linesCache = null))
  }
  return linesCache
}

const SceneIcon = () => (
  <svg aria-hidden="true" focusable="false" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
    <path d="M4 5h16v10H10l-4 4v-4H4Z" />
    <path d="M8 9h8M8 12h5" />
  </svg>
)

/**
 * Tombol pembuka adegan. `label` = teks untuk pembaca layar (mis. "一 yī"), `title` = judul jendela.
 * Tanpa tautan (link null) tidak menampilkan apa pun.
 */
export function SceneButton({
  link,
  label,
  title,
  className,
  short,
  word,
}: {
  link: PhraseLink | null
  label: string
  title: ReactNode
  className?: string
  /** Teks tombol pendek ("Kalimat") untuk petak sempit (angka). */
  short?: boolean
  /** Kata HSK 1 yang ditampilkan di tombol (radikal: kata yang memuat huruf contoh). */
  word?: string
}) {
  const t = useT()
  const [open, setOpen] = useState(false)
  const btn = useRef<HTMLButtonElement>(null)
  if (!link) return null
  return (
    <>
      <button ref={btn} type="button" className={`btn btn-white btn-scene ${className ?? ''}`} aria-haspopup="dialog" onClick={() => setOpen(true)}>
        <SceneIcon />
        <span>{t(short ? 'basics.scene.openShort' : 'basics.scene.open')}</span>
        {word ? (
          <span className="btn-scene-word" lang="zh-CN">
            {word}
          </span>
        ) : null}
        <span className="sr-only">
          : {short ? `${t('basics.scene.open')}, ` : ''}
          {label}
        </span>
      </button>
      {open ? (
        <SceneDialog
          link={link}
          title={title}
          onClose={() => {
            setOpen(false)
            btn.current?.focus()
          }}
        />
      ) : null}
    </>
  )
}

function SceneDialog({ link, title, onClose }: { link: PhraseLink; title: ReactNode; onClose: () => void }) {
  const t = useT()
  const ref = useRef<HTMLDialogElement>(null)
  const titleId = useId()
  const lines = useResource('basics-scene-lines', loadSceneLines)

  useEffect(() => {
    const d = ref.current
    if (d && !d.open) d.showModal()
    return () => {
      if (d?.open) d.close()
    }
  }, [])

  const scene = lines.status === 'ready' ? lines.data.scenes[link.sceneId] : undefined
  return (
    // Escape and the close button close the native dialog; its close event unmounts it. A click on the dark
    // backdrop (the dialog element itself, outside the inner box) closes it too.
    <dialog
      ref={ref}
      className="scene-dialog"
      aria-labelledby={titleId}
      onClose={onClose}
      onClick={(e) => {
        if (e.target === e.currentTarget) ref.current?.close()
      }}
    >
      <div className="scene-dialog-inner">
        <div className="scene-dialog-head">
          <h2 id={titleId} className="scene-dialog-title">
            {title}
          </h2>
          <button type="button" className="icon-btn icon-btn-sm" aria-label={t('basics.scene.close')} onClick={() => ref.current?.close()}>
            <CloseIcon />
          </button>
        </div>
        {lines.status !== 'ready' ? (
          <LoadState status={lines.status} retry={lines.retry} />
        ) : scene ? (
          <WordScene wordId={link.sceneId} hanzi={link.hanzi} sentence={scene.sentence} dialog={scene.dialog} speakers={lines.data.speakers} />
        ) : (
          <p className="card load-state">{t('basics.scene.missing')}</p>
        )}
      </div>
    </dialog>
  )
}
