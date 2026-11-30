// Pemuat adegan kata (task 6c), dipakai kartu adegan dan pelajaran kecil (tebak gambar).
import { useEffect, useState } from 'react'
import type { SceneIndex, SceneIndexEntry } from '../../art/scenes/types'
import { sanitizeSvg } from '../../lib/scene-svg'

const sceneUrl = (file: string) => `${import.meta.env.BASE_URL}art/scenes/${file}`

let indexPromise: Promise<SceneIndex | null> | null = null

/** Indeks adegan (sekali dimuat); null bila gagal. Dipakai juga pelajaran kecil (kata mana yang punya adegan). */
export function loadSceneIndex(): Promise<SceneIndex | null> {
  indexPromise ??= fetch(sceneUrl('index.json'))
    .then((r) => (r.ok ? (r.json() as Promise<SceneIndex>) : null))
    .catch(() => null)
    .then((idx) => {
      if (!idx) indexPromise = null
      return idx
    })
  return indexPromise
}

export type LoadedScene = { wordId: string; entry: SceneIndexEntry; svg: string }

/** SVG adegan satu kata (sudah dibersihkan), atau null selama dimuat / bila tidak ada. */
export function useSceneSvg(wordId: string): LoadedScene | null {
  const [loaded, setLoaded] = useState<LoadedScene | null>(null)
  useEffect(() => {
    let alive = true
    loadSceneIndex()
      .then(async (idx) => {
        const entry = idx?.scenes[wordId]
        if (!entry) return null
        const r = await fetch(sceneUrl(entry.file))
        if (!r.ok) return null
        const svg = sanitizeSvg(await r.text())
        return svg ? { wordId, entry, svg } : null
      })
      .catch(() => null)
      .then((res) => {
        if (alive) setLoaded(res)
      })
    return () => {
      alive = false
    }
  }, [wordId])
  return loaded && loaded.wordId === wordId ? loaded : null
}

