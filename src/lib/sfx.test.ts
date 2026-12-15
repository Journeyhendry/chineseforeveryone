import { afterEach, describe, expect, it, vi } from 'vitest'
import { playSfx, resetSfxForTest } from './sfx'

describe('playSfx', () => {
  afterEach(() => {
    resetSfxForTest()
    vi.unstubAllGlobals()
  })

  it('tidak memutar apa pun bila soundEffects dimatikan', () => {
    expect(playSfx('correct', false)).toBe(false)
    expect(playSfx('wrong', false)).toBe(false)
    expect(playSfx('complete', false)).toBe(false)
  })

  it('aman (mengembalikan false) bila AudioContext tidak tersedia', () => {
    vi.stubGlobal('window', {})
    expect(playSfx('correct', true)).toBe(false)
  })

  it('memainkan rangkaian nada saat AudioContext tersedia dan aktif', () => {
    const start = vi.fn()
    const stop = vi.fn()
    const connect = vi.fn()
    const setValueAtTime = vi.fn()
    const linearRampToValueAtTime = vi.fn()
    const exponentialRampToValueAtTime = vi.fn()
    class FakeAudioContext {
      state = 'running'
      currentTime = 1
      destination = {}
      createOscillator() {
        return {
          type: 'sine',
          frequency: { setValueAtTime },
          connect,
          start,
          stop,
        }
      }
      createGain() {
        return {
          gain: { setValueAtTime, linearRampToValueAtTime, exponentialRampToValueAtTime },
          connect,
        }
      }
    }
    vi.stubGlobal('window', { AudioContext: FakeAudioContext })
    expect(playSfx('correct', true)).toBe(true)
    expect(start).toHaveBeenCalledTimes(2)
    expect(playSfx('complete', true)).toBe(true)
    expect(start).toHaveBeenCalledTimes(6)
  })
})
