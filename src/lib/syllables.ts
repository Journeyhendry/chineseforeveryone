// Tabel suku kata baku Tahap 0 (data/basics/syllables.json, dibuat oleh scripts/tts-basics/syllables.py).
// Pemeriksaan murni: ejaan awalan + akhiran harus sama dengan suku kata (aturan yi wu yu, you = y+iu, ju = j+ü, ...).
// Ditulis terpisah dari skrip Python supaya ejaan diperiksa oleh dua penulisan yang berbeda.

export interface SyllableEntry {
  syllable: string
  initial: string
  final: string
  audioId: string
  hanzi: string
  tone: number
}

export interface SyllablesFile {
  version: number
  excluded: { reading: string; reason: string }[]
  syllables: SyllableEntry[]
}

export const MIN_SYLLABLES = 395
export const MAX_SYLLABLES = 415

const I_FINALS = new Set(['i', 'ia', 'ie', 'iao', 'iu', 'ian', 'in', 'iang', 'ing', 'iong'])
const U_FINALS = new Set(['u', 'ua', 'uo', 'uai', 'ui', 'uan', 'un', 'uang'])
const V_FINALS = new Set(['ü', 'üe', 'üan', 'ün'])
const ZERO_FINALS = new Set(['a', 'o', 'e', 'ai', 'ei', 'ao', 'ou', 'an', 'en', 'ang', 'eng', 'er'])
const JQX = new Set(['j', 'q', 'x'])
const Y_SPELL: Record<string, string> = { i: 'yi', in: 'yin', ing: 'ying', iu: 'you' }
const W_SPELL: Record<string, string> = { ong: 'weng', u: 'wu', ui: 'wei', un: 'wen' }

/** Ejaan Hanyu Pinyin untuk awalan + akhiran ("" = tanpa awalan); null bila kombinasi tidak sah. */
export function spellSyllable(initial: string, final: string): string | null {
  if (initial === '') return ZERO_FINALS.has(final) ? final : null
  if (initial === 'y') {
    if (V_FINALS.has(final)) return 'y' + final.replace('ü', 'u')
    if (final in Y_SPELL) return Y_SPELL[final]
    return I_FINALS.has(final) ? 'y' + final.slice(1) : null
  }
  if (initial === 'w') {
    if (final in W_SPELL) return W_SPELL[final]
    return U_FINALS.has(final) ? 'w' + final.slice(1) : null
  }
  if (V_FINALS.has(final)) {
    if (JQX.has(initial)) return initial + final.replace('ü', 'u')
    return (initial === 'n' || initial === 'l') && (final === 'ü' || final === 'üe') ? initial + final : null
  }
  if (JQX.has(initial)) return I_FINALS.has(final) ? initial + final : null
  if (final === 'er' || final === 'iong') return null
  return initial + final
}

/** audioId suku kata: py-s-<suku kata>, ü ditulis v. */
export const syllableAudioId = (syllable: string) => `py-s-${syllable.replace(/ü/g, 'v')}`

/**
 * Semua masalah di tabel suku kata (kosong = sah): jumlah 395-415, suku kata unik, awalan/akhiran sah dan terurai benar,
 * audioId sesuai, nada contoh 1, huruf contoh kosong atau satu huruf Han, dan tiap audioId ada di `audioIds`
 * (manifest audio) atau di `issueIds` (audio-issues.json).
 */
export function checkSyllables(file: SyllablesFile, initials: string[], finals: string[], audioIds: Set<string>, issueIds: Set<string>): string[] {
  const errors: string[] = []
  const rows = file.syllables
  if (rows.length < MIN_SYLLABLES || rows.length > MAX_SYLLABLES) errors.push(`syllables.json: ${rows.length} suku kata, harus ${MIN_SYLLABLES}-${MAX_SYLLABLES}`)
  const seen = new Set<string>()
  const ids = new Set<string>()
  const validInitials = new Set(['', ...initials])
  const validFinals = new Set(finals)
  for (const r of rows) {
    const where = `syllables.json ${r.syllable}`
    if (seen.has(r.syllable)) errors.push(`${where}: suku kata ganda`)
    seen.add(r.syllable)
    if (!validInitials.has(r.initial)) errors.push(`${where}: awalan "${r.initial}" bukan salah satu dari ${initials.length} awalan`)
    if (!validFinals.has(r.final)) errors.push(`${where}: akhiran "${r.final}" bukan salah satu dari ${finals.length} akhiran`)
    const spelled = spellSyllable(r.initial, r.final)
    if (spelled !== r.syllable) errors.push(`${where}: ${JSON.stringify(r.initial)} + ${JSON.stringify(r.final)} dieja ${JSON.stringify(spelled)}, bukan ${r.syllable}`)
    if (r.audioId !== syllableAudioId(r.syllable)) errors.push(`${where}: audioId ${r.audioId}, seharusnya ${syllableAudioId(r.syllable)}`)
    if (ids.has(r.audioId)) errors.push(`${where}: audioId ganda ${r.audioId}`)
    ids.add(r.audioId)
    if (r.tone !== 1) errors.push(`${where}: nada contoh ${r.tone}, harus 1`)
    if (r.hanzi !== '' && !/^[㐀-鿿]$/u.test(r.hanzi)) errors.push(`${where}: hanzi "${r.hanzi}" harus kosong atau satu huruf Han`)
    if (!audioIds.has(r.audioId) && !issueIds.has(r.audioId)) errors.push(`${where}: audioId ${r.audioId} tidak ada di manifest audio maupun audio-issues.json`)
  }
  return errors
}

/**
 * Aturan dua pengecek (task 0c stage C ronde 2): `checkerWeak` hanya pada py-s-* / py-f-* dan wajib punya transkrip
 * kedua pengecek (`checkers.whisper` daftar bunyi, `checkers.paraformer` teks); tidak boleh bersama `ok: true` atau
 * `verdict: "suspect"`.
 */
export function checkCheckerWeak(files: Record<string, unknown>): string[] {
  const errors: string[] = []
  for (const [id, raw] of Object.entries(files)) {
    const f = raw as { ok?: unknown; checkerWeak?: unknown; verdict?: unknown; checkers?: { whisper?: unknown; paraformer?: unknown } }
    if (f.checkerWeak === undefined && f.verdict !== 'checkerWeak') continue
    const where = `manifest ${id}`
    if (!/^py-[sf]-/.test(id)) errors.push(`${where}: checkerWeak hanya boleh pada py-s-* / py-f-*`)
    if (f.checkerWeak !== true || f.verdict !== 'checkerWeak') errors.push(`${where}: checkerWeak harus true dan verdict "checkerWeak"`)
    if (f.ok === true) errors.push(`${where}: checkerWeak tidak boleh bersama ok: true`)
    if (!Array.isArray(f.checkers?.whisper) || typeof f.checkers?.paraformer !== 'string') errors.push(`${where}: checkerWeak wajib punya transkrip kedua pengecek (checkers.whisper + checkers.paraformer)`)
  }
  return errors
}
