// Aturan file audio Tahap 0 yang boleh diputar (murni, dipakai situs dan scripts/question-bank-input.ts).
const SAFE_ID = /^[a-z0-9-]{1,48}$/
const SAFE_PATH = /^[a-z0-9-]{1,48}\.mp3$/

/**
 * File boleh diputar: lolos cek otomatis (`ok: true`), disetujui telinga pemilik (`ownerApproved`: tanggal), ATAU
 * `checkerWeak: true` (suku kata tabel yang gagal Whisper dan Paraformer tanpa sepakat pada bunyi lain: kelemahan
 * pengecek, diputar dengan tanda). `verdict: "suspect"` (kedua pengecek sepakat mendengar bunyi lain) tidak diputar.
 */
export const playable = (f: { ok?: unknown; ownerApproved?: unknown; checkerWeak?: unknown }) =>
  f.ok === true || f.checkerWeak === true || (typeof f.ownerApproved === 'string' && f.ownerApproved.length > 0)

/**
 * Ambil hanya entri yang aman dipakai sebagai URL DAN boleh diputar (lolos cek otomatis, atau disetujui pemilik).
 * File yang gagal cek tanpa persetujuan pemilik tidak pernah diputar: item itu memakai suara perangkat / contoh kata.
 * Manifest rusak -> tanpa file (pakai suara perangkat).
 */
export function audioFileMap(raw: unknown): Map<string, string> {
  const out = new Map<string, string>()
  if (typeof raw !== 'object' || raw === null) return out
  const files = (raw as { files?: unknown }).files
  if (typeof files !== 'object' || files === null) return out
  for (const [id, f] of Object.entries(files as Record<string, unknown>)) {
    if (typeof f !== 'object' || f === null) continue
    const { path } = f as { path?: unknown }
    if (playable(f as { ok?: unknown; ownerApproved?: unknown; checkerWeak?: unknown }) && SAFE_ID.test(id) && typeof path === 'string' && SAFE_PATH.test(path)) out.set(id, path)
  }
  return out
}

/** Kumpulan audioId yang diputar dengan tanda "pengecek ragu" (`checkerWeak: true`). */
export function checkerWeakSet(raw: unknown): Set<string> {
  const out = new Set<string>()
  if (typeof raw !== 'object' || raw === null) return out
  const files = (raw as { files?: unknown }).files
  if (typeof files !== 'object' || files === null) return out
  for (const [id, f] of Object.entries(files as Record<string, unknown>)) {
    if (typeof f !== 'object' || f === null) continue
    const entry = f as { checkerWeak?: unknown; ok?: unknown; path?: unknown }
    if (entry.checkerWeak === true && entry.ok !== true && SAFE_ID.test(id) && typeof entry.path === 'string' && SAFE_PATH.test(entry.path)) {
      out.add(id)
    }
  }
  return out
}

/** Durasi (detik) tiap file audio yang aman di manifest. */
export function audioDurationMap(raw: unknown): Map<string, number> {
  const out = new Map<string, number>()
  if (typeof raw !== 'object' || raw === null) return out
  const files = (raw as { files?: unknown }).files
  if (typeof files !== 'object' || files === null) return out
  for (const [id, f] of Object.entries(files as Record<string, unknown>)) {
    if (typeof f !== 'object' || f === null) continue
    const { durationSec } = f as { durationSec?: unknown }
    if (SAFE_ID.test(id) && typeof durationSec === 'number' && Number.isFinite(durationSec) && durationSec > 0) {
      out.set(id, durationSec)
    }
  }
  return out
}
