// Peta jalur (task 11 stage D): aturan kunci + langkah berikutnya.
import { describe, expect, it } from 'vitest'
import oldBackup from './__fixtures__/backup-v1.json'
import oldProgress from './__fixtures__/progress-v1.json'
import { parseBackup } from './backup'
import { buildPath, canOpenExam, canOpenLesson, nextStep, unitClearedBy, unitPathStatus } from './path'
import { emptyProgress, MINI_LESSON_INDEX, normalizeProgress, recordExamOutcome, recordLessonResult, recordLevelResult, recordSkipResult, recordUnitResult, type Progress } from './progress'

const now = new Date('2026-11-30T10:00:00Z')
const units = Array.from({ length: 21 }, (_, i) => ({ id: `u${String(i + 1).padStart(2, '0')}`, order: i + 1 }))
const L = MINI_LESSON_INDEX
const u = (n: number) => units[n - 1]

/** Selesaikan pelajaran 1..k unit n. */
function doLessons(p: Progress, n: number, k = L[u(n).id].length, score = 0.8): Progress {
  return L[u(n).id].slice(0, k).reduce((acc, id) => recordLessonResult(acc, id, score, now), p)
}
const passExam = (p: Progress, n: number, score = 0.8) => recordExamOutcome(p, u(n).id, score, ['q1'], now)

describe('progres baru', () => {
  const p = emptyProgress()
  it('langkah berikut = unit 1 pelajaran 1', () => {
    expect(nextStep(p, units, L)).toEqual({ kind: 'lesson', unitId: 'u01', n: 1, lessonId: 'u01-l1' })
  })
  it('hanya pelajaran 1 unit 1 terbuka; ujian dan unit 2 terkunci', () => {
    expect(canOpenLesson(p, u(1), units, L, 1)).toBe(true)
    expect(canOpenLesson(p, u(1), units, L, 2)).toBe(false)
    expect(canOpenExam(p, u(1), units, L)).toBe(false)
    expect(canOpenLesson(p, u(2), units, L, 1)).toBe(false)
    expect(unitPathStatus(p, u(2), units)).toBe('locked')
  })
  it('pelajaran di luar rentang tidak bisa dibuka', () => {
    expect(canOpenLesson(p, u(1), units, L, 0)).toBe(false)
    expect(canOpenLesson(p, u(1), units, L, 9)).toBe(false)
  })
  it('jalur: satu titik aktif saja', () => {
    const path = buildPath(p, units, L)
    const current = path.flatMap((up) => [...up.lessons.filter((d) => d.current), ...(up.exam.current ? [up.exam] : [])])
    expect(current).toHaveLength(1)
    expect(path[0].lessons[0]).toMatchObject({ state: 'open', current: true })
    expect(path[0].lessons[1].state).toBe('locked')
    expect(path[0].exam.state).toBe('locked')
    expect(path[1].status).toBe('locked')
    expect(path[1].lessons.every((d) => d.state === 'locked')).toBe(true)
  })
})

describe('pelajaran berurutan -> ujian -> unit berikut', () => {
  it('pelajaran n+1 terbuka setelah pelajaran n selesai', () => {
    const p = doLessons(emptyProgress(), 1, 1)
    expect(canOpenLesson(p, u(1), units, L, 2)).toBe(true)
    expect(canOpenLesson(p, u(1), units, L, 3)).toBe(false)
    expect(nextStep(p, units, L)).toMatchObject({ kind: 'lesson', unitId: 'u01', n: 2 })
  })
  it('pelajaran bintang 1 (nilai rendah) tetap dihitung selesai', () => {
    const p = recordLessonResult(emptyProgress(), 'u01-l1', 0.1, now)
    expect(canOpenLesson(p, u(1), units, L, 2)).toBe(true)
  })
  it('ujian terbuka setelah semua pelajaran selesai', () => {
    const k = L.u01.length
    const almost = doLessons(emptyProgress(), 1, k - 1)
    expect(canOpenExam(almost, u(1), units, L)).toBe(false)
    const all = doLessons(emptyProgress(), 1)
    expect(canOpenExam(all, u(1), units, L)).toBe(true)
    expect(nextStep(all, units, L)).toEqual({ kind: 'exam', unitId: 'u01' })
    expect(buildPath(all, units, L)[0].exam).toMatchObject({ state: 'open', current: true })
  })
  it('ujian belum lulus (< 80 %) tidak membuka unit 2; langkah berikut tetap ujian', () => {
    const p = passExam(doLessons(emptyProgress(), 1), 1, 0.73)
    expect(unitPathStatus(p, u(2), units)).toBe('locked')
    expect(nextStep(p, units, L)).toEqual({ kind: 'exam', unitId: 'u01' })
  })
  it('lulus ujian (>= 80 %) membuka pelajaran 1 unit 2', () => {
    const p = passExam(doLessons(emptyProgress(), 1), 1)
    expect(unitClearedBy(p, u(1))).toBe('exam')
    expect(canOpenLesson(p, u(2), units, L, 1)).toBe(true)
    expect(canOpenLesson(p, u(2), units, L, 2)).toBe(false)
    expect(nextStep(p, units, L)).toMatchObject({ kind: 'lesson', unitId: 'u02', n: 1 })
  })
  it('unit tuntas: semua pelajaran & ujian terbuka untuk diulang', () => {
    const p = passExam(doLessons(emptyProgress(), 1, 1), 1)
    for (let n = 1; n <= L.u01.length; n++) expect(canOpenLesson(p, u(1), units, L, n)).toBe(true)
    expect(canOpenExam(p, u(1), units, L)).toBe(true)
  })
  it('ujian yang pernah dicoba tetap terbuka walau pelajaran belum semua (data lama)', () => {
    const p = recordExamOutcome(doLessons(emptyProgress(), 1, 1), 'u01', 0.5, [], now)
    expect(canOpenExam(p, u(1), units, L)).toBe(true)
  })
  it('emas tampil di titik ujian', () => {
    const p = passExam(doLessons(emptyProgress(), 1), 1, 1)
    expect(buildPath(p, units, L)[0].exam).toMatchObject({ state: 'passed', gold: true })
  })
})

describe('progres di tengah unit 2', () => {
  const p = doLessons(passExam(doLessons(emptyProgress(), 1), 1), 2, 2, 0.95)
  it('langkah berikut = unit 2 pelajaran 3', () => {
    expect(nextStep(p, units, L)).toMatchObject({ kind: 'lesson', unitId: 'u02', n: 3 })
  })
  it('jalur unit 2: 2 selesai (3 bintang), 1 aktif, sisanya terkunci, ujian terkunci', () => {
    const u2 = buildPath(p, units, L)[1]
    expect(u2.status).toBe('open')
    expect(u2.lessons.slice(0, 2).map((d) => [d.state, d.stars])).toEqual([
      ['done', 3],
      ['done', 3],
    ])
    expect(u2.lessons[2]).toMatchObject({ state: 'open', current: true })
    expect(u2.lessons.slice(3).every((d) => d.state === 'locked')).toBe(true)
    expect(u2.exam.state).toBe('locked')
  })
})

describe('tes loncat', () => {
  it('lolos tes loncat ke unit 5: unit 1-4 tuntas (semua pelajaran terbuka), unit 5 pelajaran 1 aktif', () => {
    const p = recordSkipResult(emptyProgress(), 5, 0.87)
    for (let n = 1; n <= 4; n++) {
      expect(unitClearedBy(p, u(n))).toBe('skip')
      expect(canOpenLesson(p, u(n), units, L, L[u(n).id].length)).toBe(true)
      expect(canOpenExam(p, u(n), units, L)).toBe(true)
    }
    expect(unitPathStatus(p, u(5), units)).toBe('open')
    expect(canOpenLesson(p, u(5), units, L, 2)).toBe(false)
    expect(unitPathStatus(p, u(6), units)).toBe('locked')
    expect(nextStep(p, units, L)).toMatchObject({ kind: 'lesson', unitId: 'u05', n: 1 })
    const path = buildPath(p, units, L)
    expect(path[0].exam.state).toBe('skipped')
    expect(path[0].lessons.every((d) => d.state === 'open' && !d.current)).toBe(true)
  })
  it('tes loncat gagal tidak membuka apa pun', () => {
    const p = recordSkipResult(emptyProgress(), 5, 0.6)
    expect(unitPathStatus(p, u(2), units)).toBe('locked')
    expect(nextStep(p, units, L)).toMatchObject({ unitId: 'u01', n: 1 })
  })
  it('ujian lulus setelah tes loncat: titik ujian jadi lulus', () => {
    const p = passExam(recordSkipResult(emptyProgress(), 3, 0.9), 1)
    expect(buildPath(p, units, L)[0].exam.state).toBe('passed')
    expect(buildPath(p, units, L)[1].exam.state).toBe('skipped')
  })
})

describe('progres v1 termigrasi (fixture)', () => {
  // u01-u03 selesai (bintang 3/2/1), u04 nilai 0.75 (bintang 2 = selesai), u05 0 bintang, tes loncat sampai unit 7.
  const p = normalizeProgress(oldProgress)
  it('unit selesai di v1 tetap tuntas, tidak terkunci lagi', () => {
    for (const n of [1, 2, 3, 4]) expect(unitPathStatus(p, u(n), units)).toBe('cleared')
    expect(unitClearedBy(p, u(3))).toBe('exam') // migrated -> lulus
    expect(unitClearedBy(p, u(5))).toBe('skip')
    expect(unitClearedBy(p, u(6))).toBe('skip')
  })
  it('semua pelajaran unit yang sudah selesai terbuka dan bertanda selesai', () => {
    const path = buildPath(p, units, L)
    expect(path[0].lessons.every((d) => d.state === 'done')).toBe(true)
    expect(path[0].exam).toMatchObject({ state: 'passed', gold: true })
    expect(path[4].lessons.every((d) => d.state === 'open')).toBe(true)
    expect(path[4].exam.state).toBe('skipped')
  })
  it('langkah berikut = unit 7 pelajaran 1 (unit tujuan tes loncat)', () => {
    expect(nextStep(p, units, L)).toMatchObject({ kind: 'lesson', unitId: 'u07', n: 1 })
    expect(unitPathStatus(p, u(8), units)).toBe('locked')
  })
  it('unit selesai lewat latihan lama setelah pembaruan (tanpa data ujian) tetap tuntas', () => {
    const q = recordUnitResult(emptyProgress(), 'u01', 0.7, now)
    expect(unitClearedBy(q, u(1))).toBe('legacy')
    expect(canOpenLesson(q, u(2), units, L, 1)).toBe(true)
    expect(buildPath(q, units, L)[0].exam.state).toBe('passed')
    expect(nextStep(q, units, L)).toMatchObject({ unitId: 'u02', n: 1 })
  })
  it('cadangan lama yang dipulihkan: langkah berikut tidak mundur', () => {
    const r = parseBackup(JSON.stringify(oldBackup))
    expect(r.ok).toBe(true)
    if (!r.ok) return
    const step = nextStep(r.progress, units, L)
    expect(step.kind).not.toBe('done')
    if (step.kind === 'done' || step.kind === 'level' || step.kind === 'basics-mission') return
    const target = units.find((x) => x.id === step.unitId)!
    // Semua unit sebelum langkah berikut tuntas.
    for (const x of units.filter((x) => x.order < target.order)) expect(unitPathStatus(r.progress, x, units)).toBe('cleared')
  })
})

describe('semua tuntas', () => {
  it('nextStep -> ujian kelulusan HSK 1, lalu done setelah lulus', () => {
    const p = units.reduce((acc, x) => recordExamOutcome(acc, x.id, 0.9, [], now), emptyProgress())
    expect(nextStep(p, units, L)).toEqual({ kind: 'level', level: 'hsk1' })
    expect(nextStep(recordLevelResult(p, 'hsk1', 0.7, [], now), units, L)).toEqual({ kind: 'level', level: 'hsk1' })
    expect(nextStep(recordLevelResult(p, 'hsk1', 0.85, [], now), units, L)).toEqual({ kind: 'done' })
  })
})
