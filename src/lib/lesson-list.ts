// Daftar pelajaran kecil per unit (data/hsk1/mini-lessons.json; file ini sudah ikut bundel lewat progress.ts).
import miniLessonsFile from '../../data/hsk1/mini-lessons.json'
import type { MiniLesson } from './mini-lessons.ts'

const ALL: readonly MiniLesson[] = miniLessonsFile.lessons

/** Pelajaran satu unit, urut. */
export const lessonsOfUnit = (unitId: string): MiniLesson[] => ALL.filter((l) => l.unitId === unitId).sort((a, b) => a.order - b.order)

/** Pelajaran yang memuat kata ini (untuk tombol "Belajar lagi" setelah ujian), atau undefined. */
export const lessonOfWord = (wordId: string): MiniLesson | undefined => ALL.find((l) => l.words.includes(wordId))
