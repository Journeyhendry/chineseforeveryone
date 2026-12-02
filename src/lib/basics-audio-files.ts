// Aturan file audio Tahap 0 yang boleh diputar (murni, dipakai situs dan scripts/question-bank-input.ts).
const SAFE_ID = /^[a-z0-9-]{1,48}$/
const SAFE_PATH = /^[a-z0-9-]{1,48}\.mp3$/

/** File boleh diputar: lolos cek otomatis (`ok: true`) ATAU disetujui telinga pemilik (`ownerApproved`: tanggal). */
export const playable = (f: { ok?: unknown; ownerApproved?: unknown }) =>
  f.ok === true || (typeof f.ownerApproved === 'string' && f.ownerApproved.length > 0)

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
    if (playable(f as { ok?: unknown; ownerApproved?: unknown }) && SAFE_ID.test(id) && typeof path === 'string' && SAFE_PATH.test(path)) out.set(id, path)
  }
  return out
}
