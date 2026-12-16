// Progres belajar di localStorage (kunci xue.progress.v1). Fungsi murni + baca/tulis aman.
//
// Kolom baru cukup ditambah di Progress dan dipulihkan per kolom di normalizeProgress; data lama
// tanpa kolom itu tetap valid. Naikkan `version` hanya bila arti kolom yang sudah ada berubah.
// Kolom task 8 (semuanya opsional): `words` (Leitner), `today` (kata dijawab hari ini), `streak`.
// Kolom task 0 (opsional): `basics` = hasil latihan Tahap 0 per bagian (bentuk sama dengan unit;
// tidak masuk Leitner kata HSK 1).
// Versi 2 (task 11, kunci tetap sama): `lessons` (pelajaran kecil) dan `exams` (ujian unit). Data v1 dimigrasi di
// normalizeProgress (lihat migrateV1); kolom lama tetap dipakai layar yang ada.
import miniLessonsFile from '../../data/hsk1/mini-lessons.json'
import { BASICS_PARTS, type BasicsPart } from './basics.ts'
import { BASICS_MISSION_IDS, isBasicsMissionId, type BasicsMissionId } from './basics-missions.ts'
import { normalizeStreak, normalizeToday, normalizeWords, type LeitnerEntry, type Streak, type TodayList } from './leitner.ts'
import { GAME_KINDS, type GameKind } from '../games/kinds.ts'
import { lessonIndexOf, type LessonIndex } from './mini-lessons.ts'

export type Stars = 0 | 1 | 2 | 3

export interface UnitProgress {
  /** Nilai terbaik 0..1. */
  bestScore: number
  stars: Stars
  /** Waktu pertama kali selesai (>= 1 bintang), ISO. */
  completedAt?: string
}

export interface LessonProgress {
  /** Nilai terbaik 0..1. */
  bestScore: number
  /** Pelajaran yang tercatat selalu selesai, jadi bintang 1..3 (lessonStarsFor). */
  stars: Stars
  completedAt?: string
}

export interface ExamProgress {
  bestScore: number
  lastScore: number
  /** Id soal ujian terakhir, supaya ujian berikut memilih soal lain. */
  lastQuestionIds: string[]
  attempts: number
  /** Waktu pertama kali lulus (>= SKIP_PASS), ISO. */
  passedAt?: string
  /** Pernah 100 %. Tidak pernah dicabut. */
  gold?: boolean
  /** Dibuat dari unit selesai di progres v1: dianggap lulus walau nilainya di bawah SKIP_PASS. */
  migrated?: true
}

export interface Progress {
  version: 2
  units: Record<string, UnitProgress>
  /** Unit dengan order <= nilai ini terbuka lewat tes loncat. */
  skipUnlockedThrough?: number
  /** Jadwal ulang tiap kata (kunci = id kata). Id yang tak ada lagi di data tetap disimpan. */
  words?: Record<string, LeitnerEntry>
  today?: TodayList
  streak?: Streak
  /** Tahap 0 · Dasar: nilai terbaik per bagian. */
  basics?: Partial<Record<BasicsPart, UnitProgress>>
  /** Tahap 0 · 8 Misi Mini Interaktif (m1..m8). */
  basicsMissions?: Partial<Record<BasicsMissionId, LessonProgress>>
  /** Pilihan sambutan pengguna baru: mulai dari nol (Tahap 0) atau langsung HSK 1. */
  onboarded?: 'zero' | 'hsk1'
  /** Task 7: skor terbaik game per unit (bintang 0-3) + berapa kali dimainkan. Tidak memengaruhi bintang unit. */
  games?: Record<string, Partial<Record<GameKind, GameProgress>>>
  /** Task 11: hasil pelajaran kecil (kunci = id pelajaran, mis. u01-l1). */
  lessons?: Record<string, LessonProgress>
  /** Task 11: hasil ujian unit (kunci = id unit). */
  exams?: Record<string, ExamProgress>
  /** Task 11 stage E: hasil ujian kelulusan level (Tahap 0, HSK 1) + lencana (passedAt). Tanpa data pribadi. */
  levels?: Partial<Record<LevelId, LevelResult>>
}

/** Level yang punya ujian kelulusan: Tahap 0 (`basics`) dan HSK 1. */
export const LEVELS = ['basics', 'hsk1'] as const
export type LevelId = (typeof LEVELS)[number]
export const isLevelId = (s: unknown): s is LevelId => typeof s === 'string' && (LEVELS as readonly string[]).includes(s)

export interface LevelResult {
  bestScore: number
  lastScore: number
  /** Id soal ujian level terakhir, supaya ujian berikut memilih soal lain. */
  lastQuestionIds: string[]
  attempts: number
  /** Lencana: waktu pertama kali lulus (>= SKIP_PASS), ISO. Tidak pernah dicabut. */
  passedAt?: string
}

export interface GameProgress {
  best: Stars
  plays: number
}

export interface UnitRef {
  id: string
  order: number
}

export const PROGRESS_KEY = 'xue.progress.v1'
export const SKIP_PASS = 0.8

export const emptyProgress = (): Progress => ({ version: 2, units: {} })

const UNIT_ID = /^[a-z0-9-]{1,32}$/
/** Id pelajaran: `<unitId>-l<n>`; unitId dipakai untuk saringan knownUnitIds. */
const LESSON_ID = /^([a-z0-9-]{1,32})-l([1-9][0-9]?)$/
const QUESTION_ID = /^[A-Za-z0-9._:-]{1,64}$/
const MAX_LESSONS = 2000
export const MAX_LAST_QUESTIONS = 60
const MAX_ATTEMPTS = 1_000_000

/** Indeks pelajaran per unit dari data/hsk1/mini-lessons.json (dipakai migrasi v1). */
export const MINI_LESSON_INDEX: LessonIndex = lessonIndexOf(miniLessonsFile)

export function starsFor(score: number): Stars {
  if (score >= 0.9) return 3
  if (score >= 0.75) return 2
  if (score >= 0.6) return 1
  return 0
}

/** Bintang pelajaran (task 11): >= 0.9 -> 3, >= 0.7 -> 2, selesai -> 1. */
export function lessonStarsFor(score: number): Stars {
  if (score >= 0.9) return 3
  if (score >= 0.7) return 2
  return 1
}

const clamp01 = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(1, Math.max(0, v)) : 0)
const isTime = (v: unknown): v is string => typeof v === 'string' && v.length > 0 && v.length <= 64
const isRecord = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v)

function normalizeUnit(raw: unknown): UnitProgress | null {
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) return null
  const o = raw as Record<string, unknown>
  const score = typeof o.bestScore === 'number' && Number.isFinite(o.bestScore) ? Math.min(1, Math.max(0, o.bestScore)) : 0
  // Bintang selalu dihitung ulang dari nilai, supaya tidak bisa tidak cocok.
  const out: UnitProgress = { bestScore: score, stars: starsFor(score) }
  if (typeof o.completedAt === 'string' && o.completedAt.length <= 64 && out.stars >= 1) out.completedAt = o.completedAt
  return out
}

/**
 * Pulihkan data apa pun (string JSON, objek, null) menjadi Progress v2 yang valid, per kolom.
 * `knownUnitIds` (opsional): unit di luar daftar dibuang (juga pelajaran & ujiannya).
 * Data tanpa `version: 2` dianggap v1 dan dimigrasi (migrateV1) memakai `lessonIndex`.
 */
export function normalizeProgress(raw: unknown, knownUnitIds?: Iterable<string>, lessonIndex: LessonIndex = MINI_LESSON_INDEX): Progress {
  let data: unknown = raw
  if (typeof raw === 'string') {
    try {
      data = JSON.parse(raw)
    } catch {
      return emptyProgress()
    }
  }
  if (typeof data !== 'object' || data === null || Array.isArray(data)) return emptyProgress()
  const o = data as Record<string, unknown>
  const known = knownUnitIds ? new Set(knownUnitIds) : null
  const units: Record<string, UnitProgress> = {}
  if (typeof o.units === 'object' && o.units !== null && !Array.isArray(o.units)) {
    for (const [id, value] of Object.entries(o.units as Record<string, unknown>)) {
      if (!UNIT_ID.test(id) || (known && !known.has(id))) continue
      const u = normalizeUnit(value)
      if (u) units[id] = u
    }
  }
  const out: Progress = { version: 2, units }
  const skip = o.skipUnlockedThrough
  if (typeof skip === 'number' && Number.isInteger(skip) && skip >= 2 && skip <= 1000) out.skipUnlockedThrough = skip
  const words = normalizeWords(o.words)
  if (words) out.words = words
  const today = normalizeToday(o.today)
  if (today) out.today = today
  const streak = normalizeStreak(o.streak)
  if (streak) out.streak = streak
  const basics = normalizeBasics(o.basics)
  if (basics) out.basics = basics
  const basicsMissions = normalizeBasicsMissions(o.basicsMissions)
  if (basicsMissions) out.basicsMissions = basicsMissions
  if (o.onboarded === 'zero' || o.onboarded === 'hsk1') out.onboarded = o.onboarded
  const games = normalizeGames(o.games, known)
  if (games) out.games = games
  const levels = normalizeLevels(o.levels)
  if (levels) out.levels = levels
  if (o.version !== 2) return migrateV1(out, lessonIndex)
  const lessons = normalizeLessons(o.lessons, known)
  if (lessons) out.lessons = lessons
  const exams = normalizeExams(o.exams, known)
  if (exams) out.exams = exams
  return out
}

/**
 * Migrasi v1 -> v2 (murni). Tiap unit selesai di v1 (>= 1 bintang): semua pelajarannya selesai dengan nilai unit lama,
 * dan ujiannya dianggap lulus (`migrated: true`, emas bila nilai 1), supaya tidak ada unit yang terkunci lagi.
 * Kolom v1 lain disalin apa adanya. `p` sudah dinormalisasi (kolom units dkk.).
 */
export function migrateV1(p: Progress, lessonIndex: LessonIndex = MINI_LESSON_INDEX): Progress {
  const lessons: Record<string, LessonProgress> = {}
  const exams: Record<string, ExamProgress> = {}
  for (const [unitId, u] of Object.entries(p.units)) {
    if (u.stars < 1) continue
    for (const lessonId of lessonIndex[unitId] ?? []) {
      const l: LessonProgress = { bestScore: u.bestScore, stars: lessonStarsFor(u.bestScore) }
      if (u.completedAt) l.completedAt = u.completedAt
      lessons[lessonId] = l
    }
    const e: ExamProgress = { bestScore: u.bestScore, lastScore: u.bestScore, lastQuestionIds: [], attempts: 0 }
    if (u.completedAt) e.passedAt = u.completedAt
    if (u.bestScore === 1) e.gold = true
    e.migrated = true
    exams[unitId] = e
  }
  const out: Progress = { ...p, version: 2 }
  if (Object.keys(lessons).length) out.lessons = lessons
  if (Object.keys(exams).length) out.exams = exams
  return out
}

function normalizeLessons(raw: unknown, known: Set<string> | null): Progress['lessons'] | undefined {
  if (!isRecord(raw)) return undefined
  const out: NonNullable<Progress['lessons']> = {}
  let n = 0
  for (const [id, value] of Object.entries(raw)) {
    const m = LESSON_ID.exec(id)
    if (!m || (known && !known.has(m[1])) || !isRecord(value)) continue
    if (n++ >= MAX_LESSONS) break
    const score = clamp01(value.bestScore)
    const l: LessonProgress = { bestScore: score, stars: lessonStarsFor(score) }
    if (isTime(value.completedAt)) l.completedAt = value.completedAt
    out[id] = l
  }
  return Object.keys(out).length ? out : undefined
}

/** Id soal: string aman (huruf, angka, . _ : -), maks 64 huruf, tanpa duplikat, maks MAX_LAST_QUESTIONS. */
function normalizeQuestionIds(raw: unknown): string[] {
  if (!Array.isArray(raw)) return []
  const out: string[] = []
  for (const id of raw) {
    if (out.length >= MAX_LAST_QUESTIONS) break
    if (typeof id === 'string' && QUESTION_ID.test(id) && !out.includes(id)) out.push(id)
  }
  return out
}

function normalizeExam(raw: unknown): ExamProgress | null {
  if (!isRecord(raw)) return null
  const last = clamp01(raw.lastScore)
  const best = Math.max(clamp01(raw.bestScore), last)
  const attempts = typeof raw.attempts === 'number' && Number.isInteger(raw.attempts) ? Math.min(MAX_ATTEMPTS, Math.max(0, raw.attempts)) : 0
  const e: ExamProgress = { bestScore: best, lastScore: last, lastQuestionIds: normalizeQuestionIds(raw.lastQuestionIds), attempts }
  const migrated = raw.migrated === true
  if (isTime(raw.passedAt) && (best >= SKIP_PASS || migrated)) e.passedAt = raw.passedAt
  if (raw.gold === true || best === 1) e.gold = true
  if (migrated) e.migrated = true
  return e
}

function normalizeExams(raw: unknown, known: Set<string> | null): Progress['exams'] | undefined {
  if (!isRecord(raw)) return undefined
  const out: NonNullable<Progress['exams']> = {}
  for (const [unitId, value] of Object.entries(raw)) {
    if (!UNIT_ID.test(unitId) || (known && !known.has(unitId))) continue
    const e = normalizeExam(value)
    if (e) out[unitId] = e
  }
  return Object.keys(out).length ? out : undefined
}

function normalizeLevels(raw: unknown): Progress['levels'] | undefined {
  if (!isRecord(raw)) return undefined
  const out: NonNullable<Progress['levels']> = {}
  for (const level of LEVELS) {
    const v = raw[level]
    if (!isRecord(v)) continue
    const last = clamp01(v.lastScore)
    const best = Math.max(clamp01(v.bestScore), last)
    const attempts = typeof v.attempts === 'number' && Number.isInteger(v.attempts) ? Math.min(MAX_ATTEMPTS, Math.max(0, v.attempts)) : 0
    const r: LevelResult = { bestScore: best, lastScore: last, lastQuestionIds: normalizeQuestionIds(v.lastQuestionIds), attempts }
    if (isTime(v.passedAt) && best >= SKIP_PASS) r.passedAt = v.passedAt
    out[level] = r
  }
  return Object.keys(out).length ? out : undefined
}

function normalizeBasics(raw: unknown): Progress['basics'] | null {
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) return null
  const o = raw as Record<string, unknown>
  const out: NonNullable<Progress['basics']> = {}
  for (const part of BASICS_PARTS) {
    const u = normalizeUnit(o[part])
    if (u) out[part] = u
  }
  return Object.keys(out).length > 0 ? out : null
}

function normalizeBasicsMissions(raw: unknown): Progress['basicsMissions'] | undefined {
  if (!isRecord(raw)) return undefined
  const out: NonNullable<Progress['basicsMissions']> = {}
  for (const [id, value] of Object.entries(raw)) {
    if (!isBasicsMissionId(id) || !isRecord(value)) continue
    const score = clamp01(value.bestScore)
    const l: LessonProgress = { bestScore: score, stars: lessonStarsFor(score) }
    if (isTime(value.completedAt)) l.completedAt = value.completedAt
    out[id] = l
  }
  return Object.keys(out).length ? out : undefined
}

function normalizeGames(raw: unknown, known: Set<string> | null): Progress['games'] | undefined {
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) return undefined
  const out: NonNullable<Progress['games']> = {}
  for (const [unitId, value] of Object.entries(raw as Record<string, unknown>)) {
    if (!UNIT_ID.test(unitId) || (known && !known.has(unitId))) continue
    if (typeof value !== 'object' || value === null || Array.isArray(value)) continue
    const unit: Partial<Record<GameKind, GameProgress>> = {}
    for (const kind of GAME_KINDS) {
      const g = (value as Record<string, unknown>)[kind]
      if (typeof g !== 'object' || g === null || Array.isArray(g)) continue
      const { best, plays } = g as Record<string, unknown>
      if (typeof best !== 'number' || !Number.isInteger(best) || best < 0 || best > 3) continue
      if (typeof plays !== 'number' || !Number.isInteger(plays) || plays < 1 || plays > 1_000_000) continue
      unit[kind] = { best: best as Stars, plays }
    }
    if (Object.keys(unit).length) out[unitId] = unit
  }
  return Object.keys(out).length ? out : undefined
}

/** Simpan hasil satu game: bintang terbaik + jumlah main. Bintang unit & jadwal ulang tidak berubah. */
export function recordGameResult(p: Progress, unitId: string, kind: GameKind, stars: number): Progress {
  const s = Math.min(3, Math.max(0, Math.round(Number.isFinite(stars) ? stars : 0))) as Stars
  const unit = p.games?.[unitId] ?? {}
  const old = unit[kind]
  const next: GameProgress = { best: old ? (Math.max(old.best, s) as Stars) : s, plays: (old?.plays ?? 0) + 1 }
  return { ...p, games: { ...p.games, [unitId]: { ...unit, [kind]: next } } }
}

// ---------- aturan buka unit ----------

/**
 * Unit selesai = ujian unit lulus (task 11), atau unit sudah selesai lewat latihan 12 soal lama (`units[...]` >= 1 bintang,
 * juga yang tercatat setelah progres dipindah ke v2): kemajuan lama tidak pernah terkunci lagi.
 */
export function isUnitDone(p: Progress, unitId: string): boolean {
  return isExamPassed(p, unitId) || (p.units[unitId]?.stars ?? 0) >= 1
}

/** Unit order 1 selalu terbuka; unit N terbuka bila unit N-1 selesai atau skipUnlockedThrough >= N. */
export function isUnitUnlocked(unit: UnitRef, units: UnitRef[], p: Progress): boolean {
  if (unit.order <= 1) return true
  if ((p.skipUnlockedThrough ?? 0) >= unit.order) return true
  const prev = units.find((u) => u.order === unit.order - 1)
  return prev ? isUnitDone(p, prev.id) : false
}

export type UnitStatus = 'locked' | 'open' | 'done'

export function unitStatus(unit: UnitRef, units: UnitRef[], p: Progress): UnitStatus {
  if (isUnitDone(p, unit.id)) return 'done'
  return isUnitUnlocked(unit, units, p) ? 'open' : 'locked'
}

/**
 * Unit yang disarankan: unit terbuka pertama yang belum selesai, mulai dari unit hasil tes loncat
 * (lolos tes loncat ke unit 3 -> unit 3 disarankan, bukan unit 1).
 */
export function suggestedUnit<T extends UnitRef>(units: T[], p: Progress): T | undefined {
  const open = [...units].sort((a, b) => a.order - b.order).filter((u) => unitStatus(u, units, p) === 'open')
  const from = p.skipUnlockedThrough ?? 0
  return open.find((u) => u.order >= from) ?? open[0]
}

export const doneCount = (units: UnitRef[], p: Progress) => units.filter((u) => isUnitDone(p, u.id)).length

// ---------- hasil latihan & tes loncat ----------

/** Simpan hasil latihan; hanya nilai terbaik yang disimpan. */
export function recordUnitResult(p: Progress, unitId: string, score: number, now: Date): Progress {
  const s = Math.min(1, Math.max(0, Number.isFinite(score) ? score : 0))
  const old = p.units[unitId]
  if (old && old.bestScore >= s) return p
  const stars = starsFor(s)
  const next: UnitProgress = { bestScore: s, stars }
  const completedAt = old?.completedAt ?? (stars >= 1 ? now.toISOString() : undefined)
  if (completedAt) next.completedAt = completedAt
  return { ...p, units: { ...p.units, [unitId]: next } }
}

/** Tes loncat ke unit order N: >= 0.8 membuka sampai N; di bawahnya tidak mengubah apa pun. */
export function recordSkipResult(p: Progress, targetOrder: number, score: number): Progress {
  if (!(score >= SKIP_PASS) || targetOrder < 2) return p
  if ((p.skipUnlockedThrough ?? 0) >= targetOrder) return p
  return { ...p, skipUnlockedThrough: targetOrder }
}

// ---------- Tahap 0 ----------

export const isBasicsDone = (p: Progress, part: BasicsPart) => (p.basics?.[part]?.stars ?? 0) >= 1
export const basicsDoneCount = (p: Progress) => BASICS_PARTS.filter((part) => isBasicsDone(p, part)).length

export const isBasicsMissionDone = (p: Progress, id: BasicsMissionId) => p.basicsMissions?.[id] !== undefined
export const basicsMissionsDoneCount = (p: Progress) => BASICS_MISSION_IDS.filter((id) => isBasicsMissionDone(p, id)).length
export const allBasicsMissionsDone = (p: Progress) => basicsMissionsDoneCount(p) === BASICS_MISSION_IDS.length

/** Simpan hasil satu Misi Mini Tahap 0 (m1..m8); hanya nilai terbaik. */
export function recordBasicsMission(p: Progress, id: BasicsMissionId, score: number, now: Date): Progress {
  const s = clamp01(score)
  const old = p.basicsMissions?.[id]
  if (old && old.bestScore >= s) return p
  const next: LessonProgress = { bestScore: s, stars: lessonStarsFor(s), completedAt: old?.completedAt ?? now.toISOString() }
  return { ...p, basicsMissions: { ...p.basicsMissions, [id]: next } }
}

/** Catat pilihan sambutan pengguna baru ('zero' = mulai dari Tahap 0, 'hsk1' = langsung HSK 1). */
export function setOnboarded(p: Progress, mode: 'zero' | 'hsk1'): Progress {
  if (p.onboarded === mode) return p
  return { ...p, onboarded: mode }
}

/** Simpan hasil latihan Tahap 0; hanya nilai terbaik yang disimpan. Tidak mengubah unit/Leitner. */
export function recordBasicsResult(p: Progress, part: BasicsPart, score: number, now: Date): Progress {
  const s = Math.min(1, Math.max(0, Number.isFinite(score) ? score : 0))
  const old = p.basics?.[part]
  if (old && old.bestScore >= s) return p
  const stars = starsFor(s)
  const next: UnitProgress = { bestScore: s, stars }
  const completedAt = old?.completedAt ?? (stars >= 1 ? now.toISOString() : undefined)
  if (completedAt) next.completedAt = completedAt
  return { ...p, basics: { ...p.basics, [part]: next } }
}

// ---------- pelajaran kecil & ujian unit (task 11) ----------

export const isLessonDone = (p: Progress, lessonId: string) => p.lessons?.[lessonId] !== undefined
/** Lulus = pernah >= SKIP_PASS, atau unit selesai di progres v1 (migrated). */
export function isExamPassed(p: Progress, unitId: string): boolean {
  const e = p.exams?.[unitId]
  return e !== undefined && (e.bestScore >= SKIP_PASS || e.migrated === true)
}
export const isUnitGold = (p: Progress, unitId: string) => p.exams?.[unitId]?.gold === true

/** Simpan hasil pelajaran yang selesai; hanya nilai terbaik. Pelajaran selesai selalu >= 1 bintang. */
export function recordLessonResult(p: Progress, lessonId: string, score: number, now: Date): Progress {
  const s = clamp01(score)
  const old = p.lessons?.[lessonId]
  if (old && old.bestScore >= s) return p
  const next: LessonProgress = { bestScore: s, stars: lessonStarsFor(s), completedAt: old?.completedAt ?? now.toISOString() }
  return { ...p, lessons: { ...p.lessons, [lessonId]: next } }
}

/**
 * Simpan hasil ujian unit: percobaan +1, nilai & soal terakhir selalu ditimpa, nilai terbaik dijaga;
 * >= SKIP_PASS memberi passedAt (sekali), 100 % memberi emas (tidak pernah dicabut).
 */
export function recordExamResult(p: Progress, unitId: string, score: number, questionIds: readonly string[], now: Date): Progress {
  const s = clamp01(score)
  const old = p.exams?.[unitId]
  const next: ExamProgress = {
    bestScore: Math.max(old?.bestScore ?? 0, s),
    lastScore: s,
    lastQuestionIds: normalizeQuestionIds(questionIds),
    attempts: Math.min(MAX_ATTEMPTS, (old?.attempts ?? 0) + 1),
  }
  const passedAt = old?.passedAt ?? (s >= SKIP_PASS ? now.toISOString() : undefined)
  if (passedAt) next.passedAt = passedAt
  if (old?.gold || s === 1) next.gold = true
  if (old?.migrated) next.migrated = true
  return { ...p, exams: { ...p.exams, [unitId]: next } }
}

/**
 * Hasil ujian unit dari layar ujian: dicatat di `exams`; bila lulus (>= SKIP_PASS) juga sebagai nilai unit (bintang di
 * peta/progres). Ujian yang belum lulus tidak menyentuh `units`, supaya nilai 60-79 % tidak membuka unit berikut.
 */
export function recordExamOutcome(p: Progress, unitId: string, score: number, questionIds: readonly string[], now: Date): Progress {
  const next = recordExamResult(p, unitId, score, questionIds, now)
  return clamp01(score) >= SKIP_PASS ? recordUnitResult(next, unitId, score, now) : next
}

// ---------- ujian kelulusan level (task 11 stage E) ----------

export const isLevelPassed = (p: Progress, level: LevelId) => p.levels?.[level]?.passedAt !== undefined

/**
 * Simpan hasil ujian level: percobaan +1, nilai & soal terakhir ditimpa, nilai terbaik dijaga;
 * >= SKIP_PASS memberi lencana (passedAt, sekali; tidak pernah dicabut walau ujian ulang gagal).
 */
export function recordLevelResult(p: Progress, level: LevelId, score: number, questionIds: readonly string[], now: Date): Progress {
  const s = clamp01(score)
  const old = p.levels?.[level]
  const next: LevelResult = {
    bestScore: Math.max(old?.bestScore ?? 0, s),
    lastScore: s,
    lastQuestionIds: normalizeQuestionIds(questionIds),
    attempts: Math.min(MAX_ATTEMPTS, (old?.attempts ?? 0) + 1),
  }
  const passedAt = old?.passedAt ?? (s >= SKIP_PASS ? now.toISOString() : undefined)
  if (passedAt) next.passedAt = passedAt
  return { ...p, levels: { ...p.levels, [level]: next } }
}

// ---------- penyimpanan ----------

export function loadProgress(): Progress {
  try {
    return normalizeProgress(window.localStorage.getItem(PROGRESS_KEY))
  } catch {
    return emptyProgress()
  }
}

export function saveProgress(p: Progress): void {
  try {
    window.localStorage.setItem(PROGRESS_KEY, JSON.stringify(p))
  } catch {
    /* localStorage tidak tersedia: progres hanya berlaku di sesi ini */
  }
}
