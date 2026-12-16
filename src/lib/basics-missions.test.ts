import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { audioFileMap } from './basics-audio'
import { BASICS_MISSION_IDS, checkBasicsMissions, type BasicsMissionsFile, type CultureTipsFile } from './basics-missions'
import { basicsRemaining, levelState } from './level'
import { nextStep } from './path'
import {
  allBasicsMissionsDone,
  basicsMissionsDoneCount,
  emptyProgress,
  isBasicsMissionDone,
  normalizeProgress,
  recordBasicsMission,
  setOnboarded,
} from './progress'
import { learnHref, parseLearnRoute } from './router'

describe('Tahap 0 8 Misi Mini & Tips Budaya', () => {
  it('data/basics/missions.json sah dan semua audioId ada di manifest playable', () => {
    const missions = JSON.parse(
      readFileSync(new URL('../../data/basics/missions.json', import.meta.url), 'utf8'),
    ) as BasicsMissionsFile
    const manifest = JSON.parse(
      readFileSync(new URL('../../public/audio/basics/manifest.json', import.meta.url), 'utf8'),
    ) as unknown
    const playable = new Set(audioFileMap(manifest).keys())
    expect(missions.missions).toHaveLength(8)
    expect(checkBasicsMissions(missions, playable)).toEqual([])
  })

  it('data/hsk1/culture-tips.json lengkap untuk semua 21 unit HSK 1 (u01..u21)', () => {
    const tips = JSON.parse(
      readFileSync(new URL('../../data/hsk1/culture-tips.json', import.meta.url), 'utf8'),
    ) as CultureTipsFile
    for (let i = 1; i <= 21; i++) {
      const id = `u${String(i).padStart(2, '0')}`
      const tip = tips.tips[id]
      expect(tip, id).toBeDefined()
      expect(tip.title.id.trim().length).toBeGreaterThan(0)
      expect(tip.title.en.trim().length).toBeGreaterThan(0)
      expect(tip.body.id.trim().length).toBeGreaterThan(0)
      expect(tip.body.en.trim().length).toBeGreaterThan(0)
    }
  })

  it('progres misi & onboarding kompatibel mundur dengan progress v2', () => {
    const old = normalizeProgress({ version: 2, units: {}, updatedAt: '2026-12-01T00:00:00.000Z' })
    expect(old.basicsMissions).toBeUndefined()
    expect(old.onboarded).toBeUndefined()

    const now = new Date('2026-12-15T10:00:00Z')
    let p = setOnboarded(emptyProgress(), 'zero')
    expect(p.onboarded).toBe('zero')
    expect(basicsMissionsDoneCount(p)).toBe(0)

    p = recordBasicsMission(p, 'm1', 0.85, now)
    expect(isBasicsMissionDone(p, 'm1')).toBe(true)
    expect(p.basicsMissions?.m1?.stars).toBe(2)
    // Skor lebih rendah tidak menurunkan bestScore
    p = recordBasicsMission(p, 'm1', 0.5, now)
    expect(p.basicsMissions?.m1?.bestScore).toBe(0.85)
    expect(p.basicsMissions?.m1?.stars).toBe(2)

    const roundTrip = normalizeProgress(JSON.parse(JSON.stringify(p)))
    expect(roundTrip.onboarded).toBe('zero')
    expect(roundTrip.basicsMissions?.m1?.stars).toBe(2)
  })

  it('menyelesaikan semua 8 misi membuka Ujian Kelulusan Tahap 0', () => {
    const now = new Date('2026-12-15T10:00:00Z')
    let p = emptyProgress()
    expect(allBasicsMissionsDone(p)).toBe(false)
    expect(basicsRemaining(p).length).toBe(6)

    for (const id of BASICS_MISSION_IDS) {
      p = recordBasicsMission(p, id, 1, now)
    }
    expect(allBasicsMissionsDone(p)).toBe(true)
    expect(basicsRemaining(p)).toEqual([])
    expect(levelState(p, 'basics', [])).toBe('open')
  })

  it('nextStep mengarahkan pengguna "zero" ke misi Tahap 0 berikutnya', () => {
    const now = new Date('2026-12-15T10:00:00Z')
    const units = [{ id: 'u01', order: 1 }]
    const mini = { u01: ['u01-l1'] }

    let p = setOnboarded(emptyProgress(), 'zero')
    expect(nextStep(p, units, mini)).toEqual({ kind: 'basics-mission', missionId: 'm1', n: 1 })

    p = recordBasicsMission(p, 'm1', 1, now)
    expect(nextStep(p, units, mini)).toEqual({ kind: 'basics-mission', missionId: 'm2', n: 2 })

    for (const id of BASICS_MISSION_IDS) p = recordBasicsMission(p, id, 1, now)
    expect(nextStep(p, units, mini)).toEqual({ kind: 'lesson', unitId: 'u01', lessonId: 'u01-l1', n: 1 })
  })

  it('router mendukung #/belajar/dasar/misi/1..8 dan #/belajar/dasar/lab', () => {
    expect(parseLearnRoute(['dasar', 'misi', '1'])).toEqual({ screen: 'basics-mission', n: 1 })
    expect(parseLearnRoute(['dasar', 'misi', '8'])).toEqual({ screen: 'basics-mission', n: 8 })
    expect(parseLearnRoute(['dasar', 'misi', '9'])).toEqual({ screen: 'notfound' })
    expect(parseLearnRoute(['dasar', 'lab'])).toEqual({ screen: 'basics-lab' })
    expect(learnHref({ screen: 'basics-mission', n: 3 })).toBe('#/belajar/dasar/misi/3')
    expect(learnHref({ screen: 'basics-lab' })).toBe('#/belajar/dasar/lab')
  })
})
