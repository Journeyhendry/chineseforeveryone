// Efek suara umpan balik ringan (Web Audio API, tanpa berkas audio tambahan).
// Mematuhi pengaturan `settings.soundEffects` dan aman bila AudioContext tidak tersedia.

export type SfxKind = 'correct' | 'wrong' | 'complete'

type ToneNote = { freq: number; delay: number; dur: number; type?: OscillatorType; gain?: number }

const PATTERNS: Record<SfxKind, ToneNote[]> = {
  correct: [
    { freq: 523.25, delay: 0, dur: 0.09, type: 'triangle', gain: 0.12 },
    { freq: 659.25, delay: 0.075, dur: 0.14, type: 'triangle', gain: 0.12 },
  ],
  wrong: [
    { freq: 277.18, delay: 0, dur: 0.11, type: 'sine', gain: 0.09 },
    { freq: 220, delay: 0.085, dur: 0.15, type: 'sine', gain: 0.08 },
  ],
  complete: [
    { freq: 523.25, delay: 0, dur: 0.09, type: 'triangle', gain: 0.11 },
    { freq: 659.25, delay: 0.08, dur: 0.09, type: 'triangle', gain: 0.11 },
    { freq: 783.99, delay: 0.16, dur: 0.1, type: 'triangle', gain: 0.11 },
    { freq: 1046.5, delay: 0.24, dur: 0.24, type: 'triangle', gain: 0.13 },
  ],
}

let sharedCtx: AudioContext | null = null

function getContext(): AudioContext | null {
  if (typeof window === 'undefined') return null
  const Ctor = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext
  if (!Ctor) return null
  try {
    sharedCtx ??= new Ctor()
    if (sharedCtx.state === 'suspended') void sharedCtx.resume().catch(() => {})
    return sharedCtx
  } catch {
    return null
  }
}

/** Putar efek suara singkat bila `enabled` aktif dan browser mendukung Web Audio. */
export function playSfx(kind: SfxKind, enabled: boolean): boolean {
  if (!enabled) return false
  const ctx = getContext()
  if (!ctx) return false
  try {
    const now = ctx.currentTime
    for (const n of PATTERNS[kind]) {
      const osc = ctx.createOscillator()
      const gain = ctx.createGain()
      const t0 = now + n.delay
      const peak = n.gain ?? 0.1
      osc.type = n.type ?? 'triangle'
      osc.frequency.setValueAtTime(n.freq, t0)
      gain.gain.setValueAtTime(0.0001, t0)
      gain.gain.linearRampToValueAtTime(peak, t0 + 0.015)
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + n.dur)
      osc.connect(gain)
      gain.connect(ctx.destination)
      osc.start(t0)
      osc.stop(t0 + n.dur + 0.02)
    }
    return true
  } catch {
    return false
  }
}

/** Khusus tes: reset konteks tersimpan. */
export function resetSfxForTest(): void {
  sharedCtx = null
}
