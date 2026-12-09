#!/usr/bin/env python3
"""Tes task 0b (shape.py) tanpa model: fonem misaki, target panjang, regang vokal saja, ukur hembusan (VOT),
getaran sebelum letupan, hitung suku kata, dan kontur contoh nada mengajar -- dengan bunyi sintetis.

    python scripts/tts-basics/test_shape.py      (atau: python -m pytest scripts/tts-basics/test_shape.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shape as S  # noqa: E402

SR = S.SR
RNG = np.random.default_rng(7)


def vowel(dur: float, hz=280.0, amp: float = 0.3) -> np.ndarray:
    """Bunyi mirip vokal: pulsa glotal (F0 bisa berubah: hz = angka atau fungsi posisi 0..1) disaring
    3 formant (sama dengan test_pitch.synth_vowel), tepi halus."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.array([hz(x / dur) for x in t]) if callable(hz) else np.full(n, float(hz))
    phase = np.cumsum(f) / SR
    pulses = np.diff(np.floor(phase), prepend=0.0)
    y = np.zeros(n)
    for fc, bw in ((700, 110), (1200, 120), (2600, 160)):
        r = np.exp(-np.pi * bw / SR)
        th = 2 * np.pi * fc / SR
        a1, a2 = -2 * r * np.cos(th), r * r
        out = np.zeros(n)
        for i in range(n):
            out[i] = pulses[i] - a1 * (out[i - 1] if i else 0) - a2 * (out[i - 2] if i > 1 else 0)
        y += out
    ramp = int(0.01 * SR)
    env = np.ones(n)
    env[:ramp] = np.linspace(0, 1, ramp)
    env[-4 * ramp:] = np.linspace(1, 0, 4 * ramp)
    y *= env
    return amp * y / np.abs(y).max()


def noise(dur: float, amp: float = 0.08) -> np.ndarray:
    n = int(dur * SR)
    return amp * S.highpass(RNG.standard_normal(n), SR, 2500.0) / 3


def sil(dur: float) -> np.ndarray:
    return np.zeros(int(dur * SR))


def low_hum(dur: float, hz: float = 140.0, amp: float = 0.05) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    return amp * np.sin(2 * np.pi * hz * t)


def syllable(asp: float, vdur: float = 0.3, burst_amp: float = 0.25) -> np.ndarray:
    """Sunyi 150 ms + letupan 4 ms + hembusan `asp` detik + vokal + sunyi."""
    burst = noise(0.004, burst_amp)
    return np.concatenate([sil(0.15), burst, noise(max(0.0, asp - 0.004)), vowel(vdur), sil(0.15)])


def test_phonemes():
    assert S.misaki_phonemes("fō") == "ㄈㄛ1"
    assert S.misaki_phonemes("dē") == "ㄉㄜ1"
    assert S.misaki_phonemes("zhī") == "ㄓ十1"
    assert S.misaki_phonemes("rī") == "ㄖ十1"
    assert S.misaki_phonemes("sī") == "ㄙㄭ1"
    assert S.misaki_phonemes("cī") == "ㄘㄭ1"
    assert S.misaki_phonemes("jī") == "ㄐㄧ1"
    assert S.misaki_phonemes("yī") == "ㄧ1"
    assert S.misaki_phonemes("wū") == "ㄨ1"
    assert S.misaki_phonemes("tè", tone=1) == "ㄊㄜ1"
    for ini, (py, _) in S.READINGS.items():
        assert S.misaki_phonemes(py).endswith("1"), ini


def test_targets():
    assert len(S.READINGS) == 23
    assert S.target_sec("p") == 0.50 and S.target_sec("ch") == 0.50 and S.target_sec("c") == 0.50
    assert S.target_sec("k") == 0.84 and S.target_sec("m") == 0.73
    assert all(S.TARGET_MIN <= S.target_sec(i) <= S.TARGET_MAX for i in S.READINGS)
    assert S.duration_ok("b", 0.70) and not S.duration_ok("b", 0.71)


def test_stretch_plan_hits_target():
    for voiced, protect, target in ((0.24, 0.07, 0.73), (0.35, 0.03, 0.64), (0.42, 0.03, 0.50)):
        t_on = 0.2
        k = S.stretch_factor(voiced, protect, target)
        pts = S.duration_points(t_on, t_on + voiced, protect, k)
        got = S.stretched_length(pts, t_on, t_on + voiced)
        assert abs(got - target) < 0.003, (voiced, target, got)
        # bagian konsonan + protect tidak berubah
        assert abs(S.stretched_length(pts, 0.0, t_on + protect) - (t_on + protect)) < 1e-3


def test_vot_aspirated_and_unaspirated():
    asp = S.measure(syllable(0.085))
    assert 0.06 <= asp["vot"] <= 0.11, asp
    assert S.vot_ok("t", asp) and not S.vot_ok("d", asp)
    una = S.measure(syllable(0.010))
    assert -0.005 <= una["vot"] <= 0.03, una
    assert S.vot_ok("d", una) and not S.vot_ok("t", una)
    assert not una["prevoiced"]
    assert S.vot_ok("m", una) is None


def test_prevoicing_detected():
    x = np.concatenate([sil(0.15), low_hum(0.08), noise(0.004, 0.25), sil(0.004), vowel(0.3), sil(0.15)])
    m = S.measure(x)
    assert m["prevoiced"], m
    assert not S.vot_ok("b", m)


def test_syllable_count():
    one = S.measure(syllable(0.02, 0.4))
    assert S.single_syllable(one), one
    two = np.concatenate([syllable(0.02, 0.25), syllable(0.02, 0.25)])
    m = S.measure(two)
    assert not S.single_syllable(m), m


def test_stretch_vowel_only():
    for ini, asp in (("t", 0.085), ("b", 0.010), ("q", 0.07)):
        x = syllable(asp, 0.25)
        before = S.measure(x)
        y, info = S.stretch_vowel(x, SR, ini)
        after = S.measure(y)
        assert abs(after["voicedSec"] - S.target_sec(ini)) <= 0.02, (ini, after, info)
        assert info["factor"] > 1.5
        # konsonan (sampai awal getaran) persis sama dengan aslinya
        c = int((before["voicedStart"]) * SR) - int(0.005 * SR)
        assert np.allclose(x[:c], y[:c]), ini
        assert abs(after["vot"] - before["vot"]) <= 0.006, (ini, before["vot"], after["vot"])
        assert S.single_syllable(after), after
        assert abs(after["f0Hz"] - before["f0Hz"]) < 5, (before["f0Hz"], after["f0Hz"])


def test_stretch_flatten():
    x = np.concatenate([sil(0.15), noise(0.01, 0.25), vowel(0.3, lambda p: 300 - 60 * p), sil(0.15)])
    y, _ = S.stretch_vowel(x, SR, "d", flat_st=12 * np.log2(290.0))
    m = S.measure(y)
    assert m["rangeSt"] < 0.6, m
    assert abs(m["f0Hz"] - 290) < 6, m


def test_stretch_squeeze_noisy_middle():
    """Vokal dengan desis di tengah (seperti P3 jī/zī): squeeze memampatkan desis, panjang tetap tepat target."""
    v = vowel(0.33, 300.0)
    a, b = int(0.14 * SR), int(0.19 * SR)
    v[a:b] = 0.3 * v[a:b] + noise(0.05, 0.15)  # 50 ms lebih lemah + desis, getaran tetap ada
    x = np.concatenate([sil(0.15), noise(0.01, 0.25), v, sil(0.15)])
    spans = S.vowel_spans(x, SR, "j")
    assert spans and all(0.28 <= a and b <= 0.40 for a, b in spans), spans
    y, info = S.stretch_vowel(x, SR, "j", flat_st=12 * np.log2(300.0), squeeze=True)
    m = S.measure(y)
    assert abs(m["voicedSec"] - S.target_sec("j")) <= 0.02, (m, info)
    assert info["squeezedSec"] > 0.03, info
    # tanpa squeeze: tidak ada perubahan perilaku lama
    _, info0 = S.stretch_vowel(x, SR, "j", flat_st=12 * np.log2(300.0))
    assert info0["squeezedSec"] == 0


def own_rng(fn):
    """Tes stage C memakai derau sendiri: urutan acak RNG bersama untuk tes lain tetap sama."""
    def run():
        state = RNG.bit_generator.state
        try:
            fn()
        finally:
            RNG.bit_generator.state = state
    run.__name__ = fn.__name__
    return run


@own_rng
def test_stretch_hold_keeps_tail():
    """hold: ekor bagian bersuara tidak diregang; panjang bersuara tetap tepat target."""
    x = syllable(0.02, 0.25)
    y, info = S.stretch_vowel(x, SR, "b", target=0.53, hold=0.06)
    m = S.measure(y)
    assert abs(m["voicedSec"] - 0.53) <= 0.02, (m, info)
    assert info["holdSec"] == 0.06
    _, info0 = S.stretch_vowel(x, SR, "b", target=0.53)
    assert info["factor"] > info0["factor"], (info, info0)  # bagian yang diregang lebih pendek -> faktor lebih besar


@own_rng
def test_trim_tail_and_boost():
    x = syllable(0.07, 0.3)
    m0 = S.measure(x)
    y = S.trim_tail(x, SR, 0.7)
    m = S.measure(y)
    assert len(y) == len(x)
    assert abs(m["voicedSec"] - 0.7 * m0["voicedSec"]) <= 0.04, (m0, m)
    assert np.all(y[int(m["voicedEnd"] * SR) + int(0.02 * SR):] == 0)
    z = S.boost_consonant(x, SR, 6.0)
    a, b = int(m0["soundStart"] * SR) + int(0.012 * SR), int(m0["voicedStart"] * SR) - int(0.012 * SR)
    assert b > a
    assert np.allclose(z[a:b], x[a:b] * 10 ** (6 / 20))
    v = int((m0["voicedStart"] + 0.02) * SR)
    assert np.allclose(z[v:], x[v:])


def test_drift_keep():
    steady = np.concatenate([sil(0.15), vowel(0.4, 280.0), sil(0.15)])
    assert S.drift_keep(steady, SR) is None
    # vokal yang di ujungnya berubah warna (F1 turun, F2 naik: a -> i): luncuran terdeteksi di bagian akhir
    n = int(0.4 * SR)
    a = vowel(0.4, 280.0)
    t = np.arange(n) / SR
    pulses = np.diff(np.floor(np.cumsum(np.full(n, 280.0)) / SR), prepend=0.0)
    i_like = np.zeros(n)
    for fc, bw in ((300, 80), (2300, 120), (3000, 160)):
        r = np.exp(-np.pi * bw / SR)
        th = 2 * np.pi * fc / SR
        out = np.zeros(n)
        for i in range(n):
            out[i] = pulses[i] + 2 * r * np.cos(th) * (out[i - 1] if i else 0) - r * r * (out[i - 2] if i > 1 else 0)
        i_like += out
    i_like *= 0.3 / np.abs(i_like).max()
    w = np.clip((t / 0.4 - 0.7) / 0.1, 0, 1)
    glide = np.concatenate([sil(0.15), a * (1 - w) + i_like * w * np.where(t > 0.36, np.linspace(1, 0, n), 1), sil(0.15)])
    k = S.drift_keep(glide, SR)
    assert k is not None and 0.5 <= k <= 0.85, k


def test_teach_shapes_on_target():
    ref = (93.83, 99.13)  # rentang P3 di manifest Tahap 0
    for tone in (1, 2, 3, 4):
        m = S.shape_metrics(S.teach_contour(tone, ref, 100))
        ok, why = S.shape_ok(tone, m)
        assert ok, (tone, why, m)
    # kontur P3 lama yang lemah (nada 2 turun dulu lalu naik 5 st) tidak lolos
    weak2 = 96 + np.interp(np.linspace(0, 1, 50), [0, 0.4, 1], [0, -2.5, 2.5])
    assert not S.shape_ok(2, S.shape_metrics(weak2))[0]
    # nada 4 yang naik dulu sebelum turun tidak lolos
    late4 = 96 + np.interp(np.linspace(0, 1, 50), [0, 0.35, 1], [0, 3, -6])
    assert not S.shape_ok(4, S.shape_metrics(late4))[0]
    # nada 3 yang hanya turun (tanpa naik lagi) tidak lolos
    fall3 = 96 + np.interp(np.linspace(0, 1, 50), [0, 1], [0, -7])
    assert not S.shape_ok(3, S.shape_metrics(fall3))[0]


def test_reshape_synthetic():
    ref = (93.83, 99.13)
    x = np.concatenate([sil(0.15), vowel(0.42, 270.0), sil(0.15)])
    for tone in (1, 2, 3, 4):
        y, _ = S.reshape_tone(x, SR, tone, ref)
        assert abs(len(y) - len(x)) <= 2, "durasi tetap"
        m = S.shape_metrics(S.contour_st(y))
        ok, why = S.shape_ok(tone, m)
        assert ok, (tone, why, m)


def main() -> int:
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok   {name}")
            except AssertionError as e:
                fails += 1
                print(f"GAGAL {name}: {e}")
    print("semua lolos" if not fails else f"{fails} gagal")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
