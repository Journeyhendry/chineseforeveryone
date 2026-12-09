#!/usr/bin/env python3
"""Tes task 0c stage B (round3.py) tanpa model: ringkasan rujukan, aturan "beda nyata", arah nada, isi ulang derau
(cermin), pengaturan panjang hembusan + vokal pada bunyi sintetis, dan rencana per file -- dengan data rujukan sungguhan.

    python scripts/tts-basics/test_round3.py      (atau: python -m pytest scripts/tts-basics/test_round3.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import round3 as R  # noqa: E402
import shape as S  # noqa: E402
from test_shape import noise, sil, syllable, vowel  # noqa: E402

SR = S.SR
REF = R.load_ref()


def test_reference_z_numbers():
    z = R.ref_initial(REF, "z")
    assert z["n"] == 2 and 0.65 <= z["dur"] <= 0.73
    assert 0.58 <= z["voiced"] <= 0.66 and 0.074 <= z["vot"] <= 0.117
    assert z["vot_min"] == 74 and z["vot_max"] == 117


def test_unreliable_reference_entries_dropped():
    # h dan w di daftar urut: potongan 0,22-0,46 dtk tanpa bagian bersuara tidak ikut median
    assert R.ref_initial(REF, "h")["dur"] > 0.9
    assert R.ref_initial(REF, "w") is None
    assert R.ref_final(REF, "ui")["n"] >= 1  # ui = uei di rujukan


def test_real_difference_rules():
    ref = {"dur": 0.80, "vot": 0.150}
    ok = R.real_difference({"total": 0.85, "vot": 0.14}, ref, "p")
    assert not ok["real"] and ok["durPct"] == 6.2
    short = R.real_difference({"total": 0.55, "vot": 0.14}, ref, "p")
    assert short["dur"] and short["real"] and not short["vot"]
    weak = R.real_difference({"total": 0.80, "vot": 0.05}, ref, "p")
    assert weak["vot"] and weak["real"] and weak["votRange"] == [0.105, 0.195]
    # hembusan hanya diperiksa untuk p t k q c ch
    assert R.real_difference({"total": 0.80, "vot": 0.01}, ref, "b")["vot"] is None
    assert R.real_difference({"total": 0.8}, None, "p")["noRef"]


def test_tone_direction():
    rise = [0, -0.5, -1, -0.8, 0.5, 2.0, 3.5, 5.0]
    fall = [4, 3.5, 2, 0, -2, -4, -6, -7]
    dip = [1, 0, -2, -4, -4.2, -3, -1, 1.5, 3, 4]
    flat = [0.1, 0, -0.1, 0.05, 0, 0.1, -0.05, 0]
    assert R.tone_direction_ok(2, rise) and not R.tone_direction_ok(2, fall)
    assert R.tone_direction_ok(4, fall) and not R.tone_direction_ok(4, rise)
    assert R.tone_direction_ok(3, dip) and not R.tone_direction_ok(3, rise)
    assert R.tone_direction_ok(1, flat) and not R.tone_direction_ok(1, rise)


def test_range_cap():
    assert R.range_ok(1.9, 0.2)              # rujukan datar: lantai 1,5 st -> batas 1,95 st
    assert not R.range_ok(2.1, 0.2)
    assert R.range_ok(7.5, 6.0) and not R.range_ok(8.5, 6.0)
    assert not R.range_ok(None, 6.0)
    assert R.lufs_ok(-16.8) and not R.lufs_ok(-14.9)


def test_final_tone_ratio():
    r4, r1 = R.tone_ratio(REF, 4), R.tone_ratio(REF, 1)
    assert r1 == 1.0 and 0.4 < r4 < 0.7  # nada 4 jauh lebih pendek dari nada 1
    flat, falling = R.ref_final_tone(REF, "ai", 1), R.ref_final_tone(REF, "ai", 4)
    assert abs(falling["dur"] / flat["dur"] - r4) < 1e-6 and falling["ratio"] == round(r4, 3)
    p = R.plan_item("py-r3-f-ai", "菜", "cài", REF, {})
    assert p["tone"] == 4 and p["rangeRef"] and p["targetVoiced"] < 0.5


def test_mirror_fill_continuous_and_exact_length():
    rng = np.random.default_rng(1)
    n = rng.standard_normal(1200)
    out = R.mirror_fill(n, 5000)
    assert len(out) == 5000
    assert np.allclose(out[:1200 - 48], n[:1200 - 48])
    # sambungan cermin kontinu: tidak ada lompatan jauh di atas selisih biasa
    assert np.abs(np.diff(out)).max() < 1.6 * np.abs(np.diff(n)).max() + 1e-9
    assert len(R.mirror_fill(n, 300)) == 300


def _asp_syllable(asp: float, vdur: float = 0.3) -> np.ndarray:
    return syllable(asp, vdur)


def test_retime_noise_lengthens_and_shortens():
    y = _asp_syllable(0.04)
    m0 = S.measure(y)
    burst, von = m0["burst"], m0["voicedStart"]
    longer = R.retime_noise(y, burst, von, 0.12)
    shorter = R.retime_noise(y, burst, von, 0.025)
    for z, want in ((longer, 0.12), (shorter, 0.025)):
        m = S.measure(z)
        assert abs(m["vot"] - want) < 0.02, (m["vot"], want)
    assert len(longer) > len(y) > len(shorter)


def test_retime_syllable_sets_voiced_and_noise():
    y = _asp_syllable(0.04, 0.30)
    z, info = R.retime_syllable(y, "p", "a", 0.62, 0.11)
    m = R.measure3(z)
    assert abs(m["voicedSec"] - 0.62) < 0.03, m["voicedSec"]
    assert abs(m["vot"] - 0.11) < 0.025, m["vot"]
    assert m["single"] and not m["click"]
    assert info["vowel"]["factor"] > 1.5
    # sasaran None = tidak diubah
    z2, _ = R.retime_syllable(y, "p", "a", None, None)
    assert len(z2) == len(y)


def test_decay_noise_fades_fricative_only():
    y = _asp_syllable(0.10, 0.30)
    z = R.decay_noise(y, 10.0)
    m = S.measure(y)
    a, b = int((m["burst"] + 0.012) * SR), int((m["voicedStart"] - 0.010) * SR)
    first, last = np.abs(z[a:a + 480]).mean(), np.abs(z[b - 480:b]).mean()
    assert last < 0.5 * first, (first, last)
    vs = int((m["voicedStart"] + 0.05) * SR)
    assert np.allclose(z[vs:], y[vs:])           # vokal tidak berubah
    assert np.allclose(R.decay_noise(y, 0.0), y)


def test_plan_items():
    z = R.plan_item("py-r3-z", "资", "zī", REF, {})
    assert z["kind"] == "letter" and z["bases"][0] == "py-r2-z" and 0.58 <= z["targetVoiced"] <= 0.66
    assert 0.074 <= z["targetNoise"] <= 0.117
    p = R.plan_item("py-r3-p", "坡", "pō", REF, {})
    assert p["targetNoise"] and abs(p["targetNoise"] - R.ref_initial(REF, "p")["vot"]) < 1e-9
    b = R.plan_item("py-r3-b", "玻", "bō", REF, {})
    assert b["targetNoise"] is None  # b tidak berhembus
    f = R.plan_item("py-r3-f-ong", "公", "gōng", REF, {})
    assert f["kind"] == "final" and f["bases"] == ["py-f-ong"] and f["targetVoiced"] > 0.8
    t = R.plan_item("tn4-ba2", "拔", "bá", REF, {})
    assert t["kind"] == "tone" and t["tone"] == 2 and t["bases"] == ["tn3-ba2"] and t["rangeRef"]
    ya = R.plan_item("tn4-yi3", "椅", "yǐ", REF, {})
    assert ya["bandel"] and ya["shape"] and ya["bases"][0] == "tn-yi3"
    ji = R.plan_item("tn4-ji1", "机", "jī", REF, {})
    assert ji["squeeze"] and ji["tone"] == 1


def test_shape_override_restores():
    import round2 as r2
    before = list(r2.TEACH2_SHAPES[3])
    with R.shape_override(3, [(0.0, 0.0), (1.0, 1.0)]):
        assert r2.TEACH2_SHAPES[3] == [(0.0, 0.0), (1.0, 1.0)]
    assert r2.TEACH2_SHAPES[3] == before
    pts = R.shape_points(REF, 3)
    assert pts and pts[0][0] == 0.0 and pts[-1][0] == 1.0 and len(pts) == 11


def test_tone2_rises_to_the_end_b2a():
    """Task 0c stage B2a: nada 2 (retune) naik sampai ujung bagian bersuara, tidak tertahan datar di puncak; nada 1/3/4 sama
    persis dengan perhitungan lama (akhir kontur = vowelEnd + 20 ms)."""
    import round2 as r2
    ref = (93.83, 99.13)
    # akhir kontur: nada 2 sampai akhir bersuara, lainnya seperti ronde 2
    seg = {"vowelOn": 0.2, "voiceOff": 0.70, "vowelEnd": 0.62}
    assert abs(r2.voiced_end(seg, 2) - 0.695) < 1e-9
    for t in (1, 3, 4):
        assert abs(r2.voiced_end(seg, t) - 0.64) < 1e-9
    y = _asp_syllable(0.04, 0.50)
    legacy = lambda s, tone: min(s["voiceOff"], s["vowelEnd"] + 0.02)  # noqa: E731
    new_fn = r2.voiced_end
    try:
        for t in (1, 3, 4):
            z_new, _ = r2.retune(y, "b", "a", t, ref, 0.8, target_voiced=0.0)
            r2.voiced_end = legacy
            z_old, _ = r2.retune(y, "b", "a", t, ref, 0.8, target_voiced=0.0)
            r2.voiced_end = new_fn
            assert np.array_equal(z_new, z_old), f"nada {t} berubah"
    finally:
        r2.voiced_end = new_fn
    z, _ = r2.retune(y, "b", "a", 2, ref, 0.8, target_voiced=0.0)
    c = np.asarray(R.measure3(z)["contourSt"])
    last = c[int(len(c) * 0.75):]
    assert last[-1] - last.min() >= 1.0, c.round(1).tolist()  # masih naik >= 1 st di 25 % terakhir
    assert c[-1] - c.min() >= 4.5, c.round(1).tolist()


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
