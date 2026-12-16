// Tahap 0 · 8 Misi Mini Interaktif + Kartu "Tahukah kamu?" (data dimuat malas via dynamic import).
import type { Bilingual } from './lesson-types.ts'
import type { BasicsPart } from './basics.ts'

export const BASICS_MISSION_IDS = ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm8'] as const
export type BasicsMissionId = (typeof BASICS_MISSION_IDS)[number]
export const isBasicsMissionId = (s: string): s is BasicsMissionId => (BASICS_MISSION_IDS as readonly string[]).includes(s)

export type FamilySpeaker = 'mama' | 'baba' | 'gege' | 'meimei' | 'nainai' | 'yeye'

export interface CultureTip {
  who: FamilySpeaker
  title: Bilingual
  body: Bilingual
}

export interface MissionCardItem {
  audioId: string
  /** Untuk kartu bunyi awal (1 klik = 1 bunyi): contoh kata punya tombol terpisah di `wordAudioId`. */
  wordAudioId?: string
  sound?: string
  hanzi: string
  pinyin: string
  label: Bilingual
}

export interface MissionCard {
  kind: 'tone' | 'sound' | 'pair' | 'sandhi' | 'stroke' | 'phrase'
  title: Bilingual
  body: Bilingual
  items?: MissionCardItem[]
  chars?: string[]
}

export type MissionQuizItem =
  | { kind: 'tone-pick'; audioId: string; hanzi: string; pinyin: string; answer: 1 | 2 | 3 | 4 }
  | { kind: 'listen-pick'; audioId: string; answer: string; options: string[] }
  | { kind: 'pair-duel'; audioId: string; answer: string; other: string; hint: Bilingual }
  | { kind: 'sandhi-pick'; audioId: string; hanzi: string; prompt: Bilingual; answer: string; options: string[] }
  | { kind: 'meaning-pick'; audioId: string; hanzi: string; pinyin: string; answer: Bilingual; options: Bilingual[] }
  | { kind: 'write-char'; char: string; pinyin: string; meaning: Bilingual }

export interface BasicsMission {
  id: BasicsMissionId
  order: number
  part: BasicsPart
  minutes: number
  badge: string
  title: Bilingual
  subtitle: Bilingual
  cards: MissionCard[]
  quiz: MissionQuizItem[]
  tip: CultureTip
}

export interface BasicsMissionsFile {
  version: number
  missions: BasicsMission[]
}

export interface CultureTipsFile {
  version: number
  tips: Record<string, CultureTip>
}

let missionsCache: Promise<BasicsMissionsFile> | null = null
export function loadBasicsMissions(): Promise<BasicsMissionsFile> {
  missionsCache ??= import('../../data/basics/missions.json').then((m) => m.default as BasicsMissionsFile)
  return missionsCache
}

let tipsCache: Promise<CultureTipsFile> | null = null
export function loadCultureTips(): Promise<CultureTipsFile> {
  tipsCache ??= import('../../data/hsk1/culture-tips.json').then((m) => m.default as CultureTipsFile)
  return tipsCache
}

/** Validasi struktur data/basics/missions.json terhadap daftar audioId di manifest. */
export function checkBasicsMissions(file: BasicsMissionsFile, playableAudioIds: Set<string>): string[] {
  const errors: string[] = []
  if (file.missions.length !== BASICS_MISSION_IDS.length) {
    errors.push(`missions.json: harus ${BASICS_MISSION_IDS.length} misi, ada ${file.missions.length}`)
  }
  const seen = new Set<string>()
  for (const m of file.missions) {
    if (!isBasicsMissionId(m.id)) errors.push(`missions.json: id tidak dikenal ${m.id}`)
    if (seen.has(m.id)) errors.push(`missions.json: id ganda ${m.id}`)
    seen.add(m.id)
    if (!m.title.id.trim() || !m.title.en.trim()) errors.push(`missions.json ${m.id}: judul kosong`)
    if (!m.tip.title.id.trim() || !m.tip.body.id.trim()) errors.push(`missions.json ${m.id}: tip kosong`)
    if (m.cards.length < 1) errors.push(`missions.json ${m.id}: tanpa kartu belajar`)
    if (m.quiz.length < 4) errors.push(`missions.json ${m.id}: minimal 4 soal kuis`)
    for (const c of m.cards) {
      for (const it of c.items ?? []) {
        if (!playableAudioIds.has(it.audioId)) errors.push(`missions.json ${m.id}: audioId ${it.audioId} tidak boleh diputar / hilang`)
        if (it.wordAudioId && !playableAudioIds.has(it.wordAudioId)) {
          errors.push(`missions.json ${m.id}: wordAudioId ${it.wordAudioId} tidak boleh diputar / hilang`)
        }
      }
    }
    for (const q of m.quiz) {
      if (q.kind !== 'write-char' && !playableAudioIds.has(q.audioId)) {
        errors.push(`missions.json ${m.id}: kuis audioId ${q.audioId} tidak boleh diputar / hilang`)
      }
    }
  }
  return errors
}
