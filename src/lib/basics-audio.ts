// Manifest audio Tahap 0 (public/audio/basics/manifest.json, dibuat workflow basics-audio.yml).
import { audioFileMap } from './basics-audio-files.ts'

export interface BasicsAudioFile {
  path: string
  durationSec: number
  transcript: string
  ok: boolean
  attempts: number
  /** Disetujui telinga pemilik walau cek mesin gagal (mis. py-r-j, py-r-r, 2026-12-02): tanggal persetujuan. */
  ownerApproved?: string
}

export interface BasicsAudioManifest {
  version: 1
  generatedAt: string
  voice: { code: string; model: string; modelRevision: string; voiceId: string }
  whisper: { model: string; passed: number; total: number }
  files: Record<string, BasicsAudioFile>
}

export const BASICS_AUDIO_DIR = 'audio/basics/'

export { audioFileMap, playable } from './basics-audio-files.ts'

let cache: Promise<Map<string, string>> | null = null

/** Peta audioId -> path relatif. Tidak pernah gagal: tanpa manifest = peta kosong. */
export function loadBasicsAudio(): Promise<Map<string, string>> {
  cache ??= fetch(`${import.meta.env.BASE_URL}${BASICS_AUDIO_DIR}manifest.json`)
    .then((r) => (r.ok ? r.json() : null))
    .then(audioFileMap, () => new Map<string, string>())
  return cache
}

export const basicsAudioUrl = (path: string) => `${import.meta.env.BASE_URL}${BASICS_AUDIO_DIR}${path}`
