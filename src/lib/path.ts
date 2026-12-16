// Peta jalur (task 11 stage D): aturan kunci pelajaran/ujian + langkah berikutnya. Fungsi murni, dites di path.test.ts.
//
// Aturan:
// - Unit terbuka (isUnitUnlocked): unit 1, unit yang unit sebelumnya selesai, atau unit <= skipUnlockedThrough (tes loncat).
// - Unit "tuntas" (cleared): ujian lulus (>= 80 %, juga hasil migrasi v1), selesai lewat latihan 12 soal lama
//   (units[...] >= 1 bintang), atau terlewati tes loncat (order < skipUnlockedThrough). Di unit tuntas semua pelajaran
//   dan ujiannya terbuka untuk mengulang bebas.
// - Di unit terbuka yang belum tuntas: pelajaran 1 terbuka; pelajaran n+1 terbuka setelah pelajaran n selesai
//   (>= 1 bintang); ujian terbuka setelah semua pelajaran unit itu selesai (atau bila ujian pernah dicoba).
// - Unit terkunci: semua pelajaran dan ujiannya terkunci (bisa dibuka lewat tes loncat).
import { isBasicsMissionDone, isExamPassed, isLessonDone, isLevelPassed, isUnitDone, isUnitGold, isUnitUnlocked, type Progress, type Stars, type UnitRef } from './progress.ts'
import { BASICS_MISSION_IDS, type BasicsMissionId } from './basics-missions.ts'
import type { LessonIndex } from './mini-lessons.ts'

export type ClearedBy = 'exam' | 'legacy' | 'skip'
export type UnitPathStatus = 'locked' | 'open' | 'cleared'
export type LessonState = 'locked' | 'open' | 'done'
export type ExamState = 'locked' | 'open' | 'passed' | 'skipped'

export interface LessonDot {
  id: string
  /** 1-based. */
  n: number
  state: LessonState
  stars: Stars
  current: boolean
}

export interface ExamDot {
  state: ExamState
  gold: boolean
  current: boolean
}

export interface UnitPath<T extends UnitRef = UnitRef> {
  unit: T
  status: UnitPathStatus
  clearedBy: ClearedBy | null
  lessons: LessonDot[]
  exam: ExamDot
}

export type NextStep =
  | { kind: 'basics-mission'; missionId: BasicsMissionId; n: number }
  | { kind: 'lesson'; unitId: string; n: number; lessonId: string }
  | { kind: 'exam'; unitId: string }
  /** Semua unit HSK 1 tuntas, ujian kelulusan HSK 1 belum lulus (stage E). */
  | { kind: 'level'; level: 'hsk1' }
  | { kind: 'done' }

const byOrder = <T extends UnitRef>(units: readonly T[]) => [...units].sort((a, b) => a.order - b.order)

/** Cara unit tuntas, atau null. Lulus ujian/latihan lama didahulukan dari tes loncat. */
export function unitClearedBy(p: Progress, unit: UnitRef): ClearedBy | null {
  if (isExamPassed(p, unit.id)) return 'exam'
  if (isUnitDone(p, unit.id)) return 'legacy'
  if (unit.order < (p.skipUnlockedThrough ?? 0)) return 'skip'
  return null
}

export const isUnitCleared = (p: Progress, unit: UnitRef) => unitClearedBy(p, unit) !== null

/** Status unit di jalur: tuntas, terbuka (sedang dijalani), atau terkunci. */
export function unitPathStatus(p: Progress, unit: UnitRef, units: readonly UnitRef[]): UnitPathStatus {
  if (isUnitCleared(p, unit)) return 'cleared'
  return isUnitUnlocked(unit, [...units], p) ? 'open' : 'locked'
}

/** Pelajaran ke-n (1-based) unit ini boleh dibuka? */
export function canOpenLesson(p: Progress, unit: UnitRef, units: readonly UnitRef[], lessons: LessonIndex, n: number): boolean {
  const ids = lessons[unit.id] ?? []
  if (n < 1 || n > ids.length) return false
  const status = unitPathStatus(p, unit, units)
  if (status === 'cleared') return true
  if (status === 'locked') return false
  return n === 1 || isLessonDone(p, ids[n - 1]) || isLessonDone(p, ids[n - 2])
}

/** Ujian unit boleh dibuka? */
export function canOpenExam(p: Progress, unit: UnitRef, units: readonly UnitRef[], lessons: LessonIndex): boolean {
  const status = unitPathStatus(p, unit, units)
  if (status === 'cleared') return true
  if (status === 'locked') return false
  if (p.exams?.[unit.id]) return true
  return (lessons[unit.id] ?? []).every((id) => isLessonDone(p, id))
}

/**
 * Langkah berikutnya: unit pertama (urut) yang belum tuntas -> pelajaran pertama yang belum selesai, atau ujiannya.
 * Unit sesudah unit tuntas selalu terbuka, jadi langkah ini selalu bisa dibuka. Semua tuntas -> ujian kelulusan HSK 1
 * (bila belum lulus), lalu done.
 */
export function nextStep(p: Progress, units: readonly UnitRef[], lessons: LessonIndex): NextStep {
  if (p.onboarded === 'zero') {
    const mi = BASICS_MISSION_IDS.findIndex((id) => !isBasicsMissionDone(p, id))
    if (mi >= 0) return { kind: 'basics-mission', missionId: BASICS_MISSION_IDS[mi], n: mi + 1 }
  }
  for (const u of byOrder(units)) {
    if (isUnitCleared(p, u)) continue
    if (!isUnitUnlocked(u, [...units], p)) return { kind: 'done' }
    const ids = lessons[u.id] ?? []
    const i = ids.findIndex((id) => !isLessonDone(p, id))
    if (i >= 0) return { kind: 'lesson', unitId: u.id, n: i + 1, lessonId: ids[i] }
    return { kind: 'exam', unitId: u.id }
  }
  return units.length > 0 && !isLevelPassed(p, 'hsk1') ? { kind: 'level', level: 'hsk1' } : { kind: 'done' }
}

/** Seluruh jalur untuk peta: status unit, titik pelajaran, titik ujian, dan titik aktif (langkah berikutnya). */
export function buildPath<T extends UnitRef>(p: Progress, units: readonly T[], lessons: LessonIndex): UnitPath<T>[] {
  const next = nextStep(p, units, lessons)
  return byOrder(units).map((unit) => {
    const clearedBy = unitClearedBy(p, unit)
    const status: UnitPathStatus = clearedBy ? 'cleared' : isUnitUnlocked(unit, [...units], p) ? 'open' : 'locked'
    const ids = lessons[unit.id] ?? []
    const dots: LessonDot[] = ids.map((id, i) => {
      const done = isLessonDone(p, id)
      const open = canOpenLesson(p, unit, units, lessons, i + 1)
      return {
        id,
        n: i + 1,
        state: done ? 'done' : open ? 'open' : 'locked',
        stars: (p.lessons?.[id]?.stars ?? 0) as Stars,
        current: next.kind === 'lesson' && next.unitId === unit.id && next.n === i + 1,
      }
    })
    const examState: ExamState =
      clearedBy === 'skip' && !isExamPassed(p, unit.id)
        ? 'skipped'
        : isExamPassed(p, unit.id) || clearedBy === 'legacy'
          ? 'passed'
          : canOpenExam(p, unit, units, lessons)
            ? 'open'
            : 'locked'
    return {
      unit,
      status,
      clearedBy,
      lessons: dots,
      exam: { state: examState, gold: isUnitGold(p, unit.id), current: next.kind === 'exam' && next.unitId === unit.id },
    }
  })
}
