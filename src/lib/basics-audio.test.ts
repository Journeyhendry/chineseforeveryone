import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { audioDurationMap, audioFileMap, checkerWeakSet, playable } from './basics-audio'

describe('audioFileMap', () => {
  it('hanya file yang lolos cek (ok: true) yang dipakai; yang gagal -> suara perangkat', () => {
    const m = audioFileMap({
      files: {
        'py-i-b': { path: 'py-i-b.mp3', ok: true },
        'py-i-j': { path: 'py-i-j.mp3', ok: false },
        'py-i-x': { path: 'py-i-x.mp3' },
        'py-i-q': { path: 'py-i-q.mp3', ok: 'true' },
      },
    })
    expect([...m.entries()]).toEqual([['py-i-b', 'py-i-b.mp3']])
  })

  it('file yang gagal cek mesin tetapi disetujui telinga pemilik (ownerApproved) tetap diputar', () => {
    const m = audioFileMap({
      files: {
        'py-r-j': { path: 'py-r-j.mp3', ok: false, ownerApproved: '2026-12-02' },
        'py-r-z': { path: 'py-r-z.mp3', ok: false },
        'py-r-x': { path: 'py-r-x.mp3', ok: false, ownerApproved: '' },
      },
    })
    expect([...m.keys()]).toEqual(['py-r-j'])
  })

  it('playable: ok / ownerApproved / checkerWeak diputar; suspect dan gagal tidak', () => {
    expect(playable({ ok: true })).toBe(true)
    expect(playable({ ok: false, ownerApproved: '2026-12-02' })).toBe(true)
    expect(playable({ ok: false, verdict: 'checkerWeak', checkerWeak: true } as never)).toBe(true)
    expect(playable({ ok: false, verdict: 'suspect' } as never)).toBe(false)
    expect(playable({ ok: false })).toBe(false)
    const m = audioFileMap({
      files: {
        'py-s-ca': { path: 'py-s-ca.mp3', ok: false, checkerWeak: true },
        'py-s-kei': { path: 'py-s-kei.mp3', ok: false, verdict: 'suspect' },
      },
    })
    expect([...m.keys()]).toEqual(['py-s-ca'])
  })

  it('id/path tidak aman atau manifest rusak diabaikan', () => {
    expect(audioFileMap(null).size).toBe(0)
    expect(audioFileMap({ files: 'x' }).size).toBe(0)
    expect(audioFileMap({ files: { 'a/b': { path: 'a.mp3', ok: true }, ok1: { path: '../x.mp3', ok: true } } }).size).toBe(0)
  })

  it('manifest nyata: tidak ada file gagal yang masuk peta', () => {
    const raw = JSON.parse(readFileSync(new URL('../../public/audio/basics/manifest.json', import.meta.url), 'utf8')) as {
      files: Record<string, { ok: boolean; ownerApproved?: string; checkerWeak?: boolean }>
    }
    const m = audioFileMap(raw)
    for (const [id, f] of Object.entries(raw.files)) expect(m.has(id), id).toBe(playable(f))
  })

  it('manifest nyata: bunyi huruf j dan r disetujui pemilik 2026-12-02 dan diputar; z belum', () => {
    const raw = JSON.parse(readFileSync(new URL('../../public/audio/basics/manifest.json', import.meta.url), 'utf8')) as {
      files: Record<string, { ok: boolean; ownerApproved?: string; checkerWeak?: boolean }>
    }
    const m = audioFileMap(raw)
    expect(raw.files['py-r-j']?.ownerApproved).toBe('2026-12-02')
    expect(raw.files['py-r-r']?.ownerApproved).toBe('2026-12-02')
    expect(m.has('py-r-j') && m.has('py-r-r')).toBe(true)
    expect(raw.files['py-r-z']?.ownerApproved).toBeUndefined()
    expect(m.has('py-r-z')).toBe(raw.files['py-r-z']?.ok === true)
  })

  it('checkerWeakSet kosong setelah semua 411 suku kata terverifikasi ok (Standar Audio v2)', () => {
    const raw = JSON.parse(readFileSync(new URL('../../public/audio/basics/manifest.json', import.meta.url), 'utf8')) as {
      files: Record<string, { ok: boolean; checkerWeak?: boolean; verdict?: string }>
    }
    const weak = checkerWeakSet(raw)
    expect([...weak]).toEqual([])
    const m = audioFileMap(raw)
    const syl = JSON.parse(readFileSync(new URL('../../data/basics/syllables.json', import.meta.url), 'utf8')) as {
      syllables: { audioId: string }[]
    }
    expect(syl.syllables.filter((s) => m.has(s.audioId)).length).toBe(syl.syllables.length)
    const durs = audioDurationMap(raw)
    expect((durs.get('py-s-ba') ?? 0) > 0).toBe(true)
  })
})
