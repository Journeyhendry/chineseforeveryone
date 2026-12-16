import { lazy, Suspense } from 'react'
import { NotFoundPage } from './NotFoundPage'
import { useT } from '../i18n/context'
import { loadIndex, loadUnit, type LessonIndex, type LessonUnitInfo } from '../lib/lessons'
import { lessonsOfUnit } from '../lib/lesson-list'
import { canOpenExam, canOpenLesson } from '../lib/path'
import { isLessonDone, isUnitUnlocked, MINI_LESSON_INDEX, type Progress } from '../lib/progress'
import { parseLearnRoute, useRoute, type LearnRoute } from '../lib/router'
import { useDocumentTitle, useProgress, useResource } from './learn/hooks'
import { LockedScreen, type LockedStep } from './learn/LockedScreen'
import { MapScreen } from './learn/MapScreen'
import { LoadState } from './learn/parts'
import { UnitScreen } from './learn/UnitScreen'
import { WordScreen } from './learn/WordScreen'

const BasicsRoute = lazy(() => import('./learn/basics/BasicsScreens').then((m) => ({ default: m.BasicsRoute })))
// Game (task 7) dimuat malas supaya bundel awal tidak membengkak.
const GamesRoute = lazy(() => import('./learn/games/GamesRoute'))
// Pelajaran kecil, ujian unit & tes loncat (task 11) juga dimuat malas; bank soal baru diambil saat ujian dibuka.
const LessonRoute = lazy(() => import('./learn/lesson/LessonScreen'))
const ExamScreen = lazy(() => import('./learn/exam/ExamScreen'))
const SkipScreen = lazy(() => import('./learn/SkipScreen'))
// Ujian kelulusan level (stage E): layar kunci, ujian, lencana; bank soal dimuat saat ujian dibuka.
const LevelRoute = lazy(() => import('./learn/level/LevelExamScreen'))

/** Halaman Belajar: peta, Tahap 0, ringkasan unit, kenalan kata, pelajaran kecil, ujian unit, tes loncat, ujian level. */
export function LearnPage() {
  const route = parseLearnRoute(useRoute().segments)
  const index = useResource('index', loadIndex)
  if (route.screen === 'notfound') return <LearnNotFound />
  if (
    route.screen === 'basics' ||
    route.screen === 'basics-part' ||
    route.screen === 'basics-practice' ||
    route.screen === 'basics-mission' ||
    route.screen === 'basics-lab'
  ) {
    return (
      <Suspense fallback={<LoadState status="loading" retry={() => {}} />}>
        <BasicsRoute route={route} />
      </Suspense>
    )
  }
  if (index.status !== 'ready') return <LearnLoading status={index.status} retry={index.retry} />
  if (route.screen === 'map') return <MapScreen index={index.data} />
  if (route.screen === 'level') {
    return (
      <Suspense fallback={<LoadState status="loading" retry={() => {}} />}>
        <LevelRoute key={route.level} level={route.level} index={index.data} />
      </Suspense>
    )
  }
  const info = index.data.units.find((u) => u.id === route.unitId)
  if (!info) return <LearnNotFound />
  if (route.screen === 'skip') {
    return (
      <Suspense fallback={<LoadState status="loading" retry={() => {}} />}>
        <SkipScreen key={info.id} index={index.data} info={info} />
      </Suspense>
    )
  }
  return <UnitRoute key={info.id} route={route} index={index.data} info={info} />
}

function UnitRoute({ route, index, info }: { route: LearnRoute; index: LessonIndex; info: LessonUnitInfo }) {
  const progress = useProgress()
  const unlocked = isUnitUnlocked(info, index.units, progress)
  const data = useResource(`unit:${info.id}`, () => loadUnit(info.id))
  if (!unlocked) return <LockedScreen info={info} />
  if (data.status !== 'ready') return <LearnLoading status={data.status} retry={data.retry} />
  switch (route.screen) {
    case 'unit':
      return <UnitScreen info={info} data={data.data} units={index.units} />
    case 'word':
      if (route.index > data.data.words.length) return <LearnNotFound />
      return <WordScreen info={info} data={data.data} n={route.index} />
    case 'practice':
      // Latihan 12 soal lama diganti ujian unit (rute lama tetap dipakai). Terbuka setelah semua pelajaran selesai.
      if (!canOpenExam(progress, info, index.units, MINI_LESSON_INDEX)) return <LockedScreen info={info} step={examLock(progress, info.id)} />
      return (
        <Suspense fallback={<LoadState status="loading" retry={() => {}} />}>
          <ExamScreen index={index} info={info} />
        </Suspense>
      )
    case 'lesson': {
      const lessons = lessonsOfUnit(info.id)
      const lesson = lessons.find((l) => l.order === route.n)
      if (!lesson) return <LearnNotFound />
      if (!canOpenLesson(progress, info, index.units, MINI_LESSON_INDEX, route.n)) {
        return <LockedScreen info={info} step={{ kind: 'lesson', n: route.n, todo: firstTodo(progress, info.id) }} />
      }
      return (
        <Suspense fallback={<LoadState status="loading" retry={() => {}} />}>
          <LessonRoute info={info} data={data.data} lesson={lesson} lessonCount={lessons.length} />
        </Suspense>
      )
    }
    case 'games':
    case 'game':
      return (
        <Suspense fallback={<LoadState status="loading" retry={() => {}} />}>
          <GamesRoute route={route} info={info} data={data.data} />
        </Suspense>
      )
    default:
      return <LearnNotFound />
  }
}

/** Pelajaran pertama unit ini yang belum selesai (1-based); semua selesai -> 1. */
function firstTodo(p: Progress, unitId: string): number {
  const i = (MINI_LESSON_INDEX[unitId] ?? []).findIndex((id) => !isLessonDone(p, id))
  return i < 0 ? 1 : i + 1
}

function examLock(p: Progress, unitId: string): LockedStep {
  const ids = MINI_LESSON_INDEX[unitId] ?? []
  return { kind: 'exam', done: ids.filter((id) => isLessonDone(p, id)).length, total: ids.length, todo: firstTodo(p, unitId) }
}

function LearnLoading({ status, retry }: { status: 'loading' | 'error'; retry: () => void }) {
  const t = useT()
  useDocumentTitle(t('page.learn.title'))
  return <LoadState status={status} retry={retry} />
}

function LearnNotFound() {
  const t = useT()
  useDocumentTitle(t('notfound.title'))
  return <NotFoundPage />
}
