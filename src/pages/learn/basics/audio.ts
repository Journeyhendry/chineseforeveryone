import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { playFile, SLOW_RATE, stopAudio } from '../../../lib/audio'
import { basicsAudioUrl, loadBasicsAudioInfo, type BasicsAudioInfo } from '../../../lib/basics-audio'
import { initialSequence, readingGapMs, type AudioItem, type SoundItem } from '../../../lib/basics'
import { useSettings } from '../../../lib/settings-context'
import { useAudio } from '../hooks'

// ---------- suara ----------

export type AudioSource = 'file' | 'device' | null

// Manifest dimuat sekali untuk semua komponen (supaya fungsi play tidak berganti setelah tampil).
let audioInfo: BasicsAudioInfo | null = null
const audioSubs = new Set<() => void>()
function subscribeAudioInfo(cb: () => void) {
  audioSubs.add(cb)
  if (!audioInfo) {
    void loadBasicsAudioInfo().then((info) => {
      if (audioInfo) return
      audioInfo = info
      audioSubs.forEach((f) => f())
    })
  }
  return () => audioSubs.delete(cb)
}
const getAudioInfo = () => audioInfo

/** Suara Tahap 0: file mp3 P3 bila ada di manifest, selain itu suara perangkat (cadangan). */
export function useBasicsAudio() {
  const info = useSyncExternalStore(subscribeAudioInfo, getAudioInfo, getAudioInfo)
  const map = info?.files ?? null
  const { available: device, play: speakDevice } = useAudio()
  const { settings } = useSettings()
  const source = useCallback(
    (item: AudioItem): AudioSource => (map?.has(item.audioId) ? 'file' : device ? 'device' : null),
    [map, device],
  )
  const hasFileId = useCallback((audioId: string) => Boolean(map?.has(audioId)), [map])
  const isCheckerWeak = useCallback((audioId: string) => Boolean(info?.checkerWeak.has(audioId)), [info])
  const durationSec = useCallback((audioId: string) => info?.durations.get(audioId) ?? 0.75, [info])
  const playId = useCallback(
    (audioId: string, slow = false): boolean => {
      const path = map?.get(audioId)
      if (!path) return false
      void playFile(basicsAudioUrl(path), { rate: slow ? SLOW_RATE : settings.voiceSpeed })
      return true
    },
    [map, settings.voiceSpeed],
  )
  const play = useCallback(
    (item: AudioItem, slow = false): boolean => {
      const path = map?.get(item.audioId)
      if (path) {
        void playFile(basicsAudioUrl(path), { rate: slow ? SLOW_RATE : settings.voiceSpeed })
        return true
      }
      return speakDevice(item.hanzi, slow)
    },
    [map, speakDevice, settings.voiceSpeed],
  )
  const has = useCallback((item: AudioItem) => source(item) !== null, [source])
  return { ready: info !== null, source, play, playId, has, hasFileId, isCheckerWeak, durationSec }
}

/** Putar beberapa item berurutan (jeda tetap); berhenti saat komponen hilang. */
export function useSequence(play: (item: AudioItem) => boolean) {
  const timers = useRef<number[]>([])
  const [playing, setPlaying] = useState<string | null>(null)
  const stop = useCallback(() => {
    timers.current.forEach((t) => window.clearTimeout(t))
    timers.current = []
    setPlaying(null)
  }, [])
  useEffect(() => () => {
    timers.current.forEach((t) => window.clearTimeout(t))
    stopAudio()
  }, [])
  const run = useCallback(
    (key: string, items: AudioItem[], gapMs = 1100) => {
      stop()
      setPlaying(key)
      items.forEach((it, i) => timers.current.push(window.setTimeout(() => play(it), i * gapMs)))
      timers.current.push(window.setTimeout(() => setPlaying(null), items.length * gapMs))
    },
    [play, stop],
  )
  return { run, playing }
}


/**
 * Kartu bunyi awal (task 0b): putar bunyi huruf (`py-r-*`, mis. bō) lalu contoh kata (八 bā).
 * `slow` = file yang sama diputar pelan. Hanya file sungguhan yang dipakai untuk bunyi huruf
 * (suara perangkat tidak bisa membaca "bō" tanpa huruf), jadi tanpa file langsung contoh kata.
 */
export function useInitialPlayer() {
  const { source, play } = useBasicsAudio()
  const { settings } = useSettings()
  const timer = useRef<number | null>(null)
  useEffect(
    () => () => {
      if (timer.current !== null) window.clearTimeout(timer.current)
    },
    [],
  )
  return useCallback(
    (item: SoundItem, slow = false) => {
      if (timer.current !== null) window.clearTimeout(timer.current)
      timer.current = null
      const seq = initialSequence(item, (i) => source(i) === 'file')
      play(seq[0], slow)
      if (seq.length > 1) {
        const gap = readingGapMs(slow ? SLOW_RATE : settings.voiceSpeed)
        timer.current = window.setTimeout(() => {
          timer.current = null
          play(seq[1], slow)
        }, gap)
      }
    },
    [source, play, settings.voiceSpeed],
  )
}
