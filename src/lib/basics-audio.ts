// Manifest audio Tahap 0 (public/audio/basics/manifest.json, dibuat workflow basics-audio.yml).
import { audioDurationMap, audioFileMap, checkerWeakSet } from './basics-audio-files.ts'

export interface BasicsAudioFile {
  path: string
  durationSec: number
  transcript: string
  ok: boolean
  attempts: number
  /** Disetujui telinga pemilik walau cek mesin gagal (mis. py-r-j, py-r-r, 2026-12-02): tanggal persetujuan. */
  ownerApproved?: string
  /** Gagal Whisper & Paraformer tanpa sepakat pada bunyi lain: diputar dengan tanda di UI (stage D). */
  checkerWeak?: boolean
}

export interface BasicsAudioManifest {
  version: number
  generatedAt: string
  voice: { code: string; model: string; modelRevision: string; voiceId: string }
  whisper: { model: string; passed: number; total: number }
  files: Record<string, BasicsAudioFile>
}

export interface BasicsAudioInfo {
  files: Map<string, string>
  checkerWeak: Set<string>
  durations: Map<string, number>
}

export const BASICS_AUDIO_DIR = 'audio/basics/'

export { audioDurationMap, audioFileMap, checkerWeakSet, playable } from './basics-audio-files.ts'

let infoCache: Promise<BasicsAudioInfo> | null = null

/** Muat peta file + tanda `checkerWeak` + durasi dari manifest. Tidak pernah gagal. */
export function loadBasicsAudioInfo(): Promise<BasicsAudioInfo> {
  infoCache ??= fetch(`${import.meta.env.BASE_URL}${BASICS_AUDIO_DIR}manifest.json`)
    .then((r) => (r.ok ? r.json() : null))
    .then(
      (raw) => ({
        files: audioFileMap(raw),
        checkerWeak: checkerWeakSet(raw),
        durations: audioDurationMap(raw),
      }),
      () => ({ files: new Map<string, string>(), checkerWeak: new Set<string>(), durations: new Map<string, number>() }),
    )
  return infoCache
}

/** Peta audioId -> path relatif. Tidak pernah gagal: tanpa manifest = peta kosong. */
export function loadBasicsAudio(): Promise<Map<string, string>> {
  return loadBasicsAudioInfo().then((i) => i.files)
}

export const basicsAudioUrl = (path: string) => `${import.meta.env.BASE_URL}${BASICS_AUDIO_DIR}${path}`
