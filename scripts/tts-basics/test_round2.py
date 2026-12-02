#!/usr/bin/env python3
"""Tes task 0b ronde 2 (round2.py, quality.py) tanpa model: kurva PCHIP halus, bentuk kontur mengajar ronde 2,
buang dengung sebelum letupan b, ukuran kehalusan kontur, dan aturan cek kealamian -- dengan bunyi sintetis.

    python scripts/tts-basics/test_round2.py      (atau: python -m pytest scripts/tts-basics/test_round2.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quality as Q  # noqa: E402
import round2 as R  # noqa: E402
import shape as S  # noqa: E402
from test_shape import low_hum, noise, sil, vowel  # noqa: E402

SR = S.SR


def test_pchip_smooth_no_overshoot():
    px, py = [0.0, 0.3, 0.5, 0.8, 1.0], [-2.2, -2.6, -1.6, 3.6, 7.0]
    xs = np.linspace(0, 1, 201)
    ys = R.pchip(px, py, xs)
    assert abs(ys[0] - py[0]) < 1e-9 and abs(ys[-1] - py[-1]) < 1e-9
    assert ys.min() >= min(py) - 1e-9 and ys.max() <= max(py) + 1e-9, (ys.min(), ys.max())
    # tanpa sudut: selisih kedua kecil di mana-mana (garis patah ronde 1 punya lonjakan di tiap titik)
    d2 = np.abs(np.diff(ys, 2))
    assert d2.max() < 0.02, d2.max()
    # dua titik: kurva S kosinus
    two = R.pchip([0, 1], [0, 4], [0, 0.5, 1])
    assert np.allclose(two, [0, 2, 4])


def test_teach2_shapes():
    ref = (60.0, 70.0)
    mid = 65.0
    for tone in (1, 2, 3, 4):
        c = R.teach2_contour(tone, ref) - mid
        assert len(c) == R.N_CONTOUR
        span = c.max() - c.min()
        if tone == 1:
            assert span < 1e-6
        elif tone == 2:
            assert c[-1] - c.min() >= 8, c          # naik tajam di akhir
            assert np.argmin(c) < len(c) * 0.5      # rendah di separuh awal
        elif tone == 3:
            assert c[0] - c.min() >= 6, c           # turun jauh
            assert c[-1] > c.min() + 2              # naik lagi di akhir
        elif tone == 4:
            assert c[0] - c[-1] >= 8, c             # langsung turun dari atas
            assert np.argmax(c) <= 2
        assert span <= 10.0, (tone, span)           # lebih kecil dari ronde 1 (10-11,5 st)
    light = R.teach2_contour(2, ref, 0.8) - mid
    full = R.teach2_contour(2, ref, 1.0) - mid
    assert np.allclose(light, 0.8 * full)


def b_with_prevoicing(hum: float) -> np.ndarray:
    """Sunyi + dengung (getaran bibir tertutup) + letupan + vokal + sunyi."""
    return np.concatenate([sil(0.15), low_hum(hum, amp=0.2), sil(0.006), noise(0.004, 0.3), vowel(0.32), sil(0.15)])


def test_clean_removes_prevoicing():
    x = b_with_prevoicing(0.12)
    s0 = R.segment(x, "b", "a")
    assert s0["prevoiceMs"] >= 60, s0
    y, info = R.clean(x, "b", "a")
    assert info["trimmedHeadSec"] >= 0.08, info
    s1 = R.segment(y, "b", "a")
    assert s1["prevoiceMs"] <= R.PREVOICE_MAX_MS, s1
    # vokal tetap utuh (panjang file turun kira-kira sebesar dengung yang dibuang)
    assert len(y) < len(x) and len(y) > len(x) - int(0.2 * SR)


def test_clean_keeps_clean_b():
    x = np.concatenate([sil(0.15), noise(0.004, 0.3), vowel(0.32), sil(0.15)])
    y, info = R.clean(x, "b", "a")
    assert info["trimmedHeadSec"] <= 0.01, info


def test_fade_edges():
    y = np.ones(SR)
    z = R.fade(y, SR, 0.1, 0.5, fin=0.01, fout=0.04)
    assert len(z) == int(0.4 * SR)
    assert z[0] == 0 and abs(z[-1]) < 1e-9 and z[len(z) // 2] == 1


def test_contour_smooth_vs_jumpy():
    smooth = np.concatenate([sil(0.15), vowel(0.4, hz=lambda u: 220 * 2 ** (6 * u / 12)), sil(0.15)])
    c = Q.contour(smooth)
    assert c["ok"] and c["breaks"] == 0, c
    assert c["maxJump"] <= 1.0, c
    assert 4.5 <= c["span"] <= 7.5, c
    jumpy = np.concatenate([sil(0.15), vowel(0.2, hz=220), vowel(0.2, hz=300), sil(0.15)])
    cj = Q.contour(jumpy)
    assert cj["ok"] and cj["maxJump"] >= 3.0, cj


def test_voice_quality_clean_vowel():
    x = np.concatenate([sil(0.15), vowel(0.4, hz=250), sil(0.15)])
    vq = Q.voice_quality(x)
    assert vq["hnr"] is not None and vq["hnr"] > 15, vq
    assert vq["jitter"] is not None and vq["jitter"] < 1.0, vq


def test_formant_distance_guard():
    a = {"p50": [800, 1500]}
    assert Q.formant_distance(a, a) == 0.0
    assert Q.formant_distance(a, {"p50": [300, 3200]}) > 3
    assert Q.formant_distance(a, {"p50": [2900, 4100]}) is None   # pelacak kacau -> tidak dipakai
    assert Q.formant_distance(a, {"p50": [None, 1500]}) is None


def test_natural_checks_rules():
    base = {"quality": {"hnr": 20.0, "jitter": 1.0}}
    good = {"single": True, "click": False, "quality": {"hnr": 19.0, "jitter": 1.3},
            "contour": {"ok": True, "maxJump": 0.6, "breaks": 0}, "seg": {"offglideBark": 0.5, "prevoiceMs": 0}}
    ch = R.natural_checks(good, base, "b")
    assert all(ch.values()), ch
    bad = {**good, "single": False, "quality": {"hnr": 17.9, "jitter": 1.6},
           "contour": {"ok": True, "maxJump": 2.0, "breaks": 1}, "seg": {"offglideBark": 2.0, "prevoiceMs": 120}}
    ch = R.natural_checks(bad, base, "b")
    assert not any(ch[k] for k in ("single", "hnr", "jitter", "smooth", "offglide", "noPrevoice")), ch
    assert "noPrevoice" not in R.natural_checks(good, base, "m")


def test_tone_duration_and_vowel_rank():
    assert R.tone_duration_ok(0.40) and not R.tone_duration_ok(0.17) and not R.tone_duration_ok(None)
    closer = {"formants": {"p50": [310, 3200]}}
    open_ = {"formants": {"p50": [480, 3000]}}
    assert R.vowel_rank("i", closer) > R.vowel_rank("i", open_)
    assert R.vowel_rank("i", {"formants": {"p50": [421, 3100]}}) == R.vowel_rank("i", {"formants": {"p50": [429, 3100]}})
    assert R.vowel_rank("i", {}) < R.vowel_rank("i", open_)
    cmn = {"formants": {"p50": [850, 1550]}}
    near, far = {"formants": {"p50": [820, 1540]}}, {"formants": {"p50": [600, 1900]}}
    assert R.vowel_rank("a", near, cmn) > R.vowel_rank("a", far, cmn)
    assert R.vowel_rank("a", near, None) == 0.0


def test_vowel_of():
    assert R.vowel_of("má") == "a"
    assert R.vowel_of("yí") == "i"
    assert R.vowel_of("zī") == "ii"
    assert R.vowel_of("bà") == "a"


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
