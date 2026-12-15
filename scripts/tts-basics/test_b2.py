#!/usr/bin/env python3
"""Tes task 0c stage B2 (measure_b2.py, b2.py) tanpa model: bunyi sintetis.

    python scripts/tts-basics/test_b2.py      (atau: python -m pytest scripts/tts-basics/test_b2.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tts"))
import b2 as B  # noqa: E402
import measure_b2 as M  # noqa: E402
import shape as S  # noqa: E402
from test_shape import noise, sil, vowel  # noqa: E402

SR = S.SR
REF = (93.83, 99.13)


def clean(asp_ms: float = 0.04, vdur: float = 0.30, hz=280.0) -> np.ndarray:
    """Sunyi + letupan + desis `asp_ms` + vokal + sunyi."""
    return np.concatenate([sil(0.15), noise(0.004, 0.3), noise(max(0.0, asp_ms - 0.004), 0.3), vowel(vdur, hz), sil(0.15)])


def with_extra(extra: float = 0.15) -> np.ndarray:
    """Bunyi tambahan bersuara (seperti "5G" sebelum j) lalu jeda, desis, vokal."""
    return np.concatenate([sil(0.15), vowel(extra, 250.0), sil(0.03), noise(0.004, 0.3), noise(0.04, 0.3), vowel(0.30), sil(0.15)])


def test_find_extra_only_when_voiced_sound_precedes_consonant():
    assert M.find_extra(clean()) is None
    ex = M.find_extra(with_extra(0.15))
    assert ex is not None and 0.10 <= ex[1] - ex[0] <= 0.22, ex


def test_measure_reports_extra_and_status_salah():
    x = with_extra(0.15)
    m = M.measure(x, {"n": 1, "initial": "j", "tone": 1})
    assert m["extra"] >= 100
    st, why = M.status(m, {"n": 1, "initial": "j", "tone": 1})
    assert st == M.SALAH and any("sebelum konsonan" in w for w in why)
    m2 = M.measure(clean(0.075, 0.35), {"n": 1, "initial": "j", "tone": 1})
    assert m2["extra"] == 0 and 55 <= m2["fric"] <= 100, m2["fric"]
    st2, why2 = M.status(m2, {"n": 1, "initial": "j", "tone": 1})
    assert st2 == M.LOLOS, why2


def test_friction_status_limits():
    assert M.fric_status("j", 30)[0] == M.SALAH       # < 1/2 x 84
    assert M.fric_status("j", 75)[0] == M.LOLOS
    assert M.fric_status("t", 240)[0] == M.SALAH      # > 2,2 x 102
    assert M.fric_status("sh", 70)[0] == M.TELINGA    # desis lunak: hanya PERLU TELINGA
    assert M.fric_status("b", 5)[0] == M.LOLOS


def test_tone_status_limits():
    def st(tone, **kw):
        return M.tone_status(tone, {f"c_{k}": v for k, v in kw.items()})[0]
    assert st(1, range=1.0) == M.LOLOS and st(1, range=3.0) == M.TELINGA and st(1, range=4.0) == M.SALAH
    assert st(2, rise=5.0) == M.LOLOS and st(2, rise=3.5) == M.TELINGA and st(2, rise=1.0) == M.SALAH
    assert st(3, fall=4.0) == M.LOLOS and st(3, fall=2.5) == M.TELINGA and st(3, fall=1.0) == M.SALAH
    assert st(4, dropToEnd=7.0, earlyRise=0.0) == M.LOLOS and st(4, dropToEnd=4.0, earlyRise=0.0) == M.TELINGA
    assert st(4, dropToEnd=7.0, earlyRise=4.0) == M.TELINGA  # naik dulu
    assert st(4, dropToEnd=2.0, earlyRise=0.0) == M.SALAH


def test_remove_extra_cuts_only_the_extra_sound():
    x = with_extra(0.15)
    y, info = B.remove_extra(x)
    assert info["extraRemoved"] >= 100
    m = M.measure(y, {"n": 1, "initial": "j", "tone": 1})
    assert m["extra"] == 0 and m["single"], m
    assert m["voiced"] > 0.25                       # vokal sebenarnya utuh
    c = clean()
    z, info2 = B.remove_extra(c)
    assert info2["extraRemoved"] == 0 and np.allclose(z, c)


def test_set_noise_and_donor_noise_reach_target():
    y = clean(0.04, 0.30)
    z, _ = B.set_noise(y, 90)
    assert abs(M.measure(z, {"n": 1, "initial": "j", "tone": 1})["fric"] - 90) <= 15
    donor = clean(0.12, 0.30)
    w, info = B.donor_noise(clean(0.02, 0.30), donor, 80)
    mw = M.measure(w, {"n": 1, "initial": "j", "tone": 1})
    assert abs(mw["fric"] - 80) <= 18 and mw["voiced"] > 0.25 and info["noiseTargetMs"] == 80
    try:
        B.set_noise(clean(0.012, 0.30), 90)
        raise AssertionError("derau 12 ms harus ditolak")
    except ValueError:
        pass


def test_pitch_shape_gives_requested_tones():
    x = clean(0.02, 0.45, 280.0)
    for tone, check in ((2, lambda m: m["c_rise"] >= 4.5), (3, lambda m: m["c_fall"] >= 3.5),
                        (4, lambda m: m["c_dropToEnd"] >= 5.0), (1, lambda m: m["c_range"] <= 2.2)):
        y = B.reshape_syllable(x, tone, REF)
        m = M.measure(y, {"n": 1, "initial": "p", "tone": tone})
        assert check(m), (tone, {k: v for k, v in m.items() if k.startswith("c_")})
        assert not m["click"]


def test_mono_variants_fix_extra_and_noise():
    x = with_extra(0.15)
    got = list(B.mono_variants(x, "j", 1, "example", False, {}, REF))
    assert got, "tidak ada kandidat"
    ok = [g for g in got if M.measure(g[1], {"n": 1, "initial": "j", "tone": 1})["extra"] == 0]
    assert len(ok) == len(got)
    assert any(abs(M.measure(g[1], {"n": 1, "initial": "j", "tone": 1})["fric"] - 78) <= 15 for g in got)


def test_syllable_spans_and_word_edit_keep_length_sane():
    x = np.concatenate([sil(0.15), vowel(0.25, 250.0), sil(0.04), noise(0.03), vowel(0.20, 230.0), sil(0.15)])
    sp = M.syllable_spans(x, 2)
    assert len(sp) == 2 and sp[0][1] == sp[1][0] and 0.2 <= sp[0][1] <= 0.5, sp
    y, info = B.edit_word(x, "buyao", REF)
    m = M.measure(y, {"n": 2})
    assert len(m["syllables"]) == 2 and info["spansBefore"]


def test_specs_are_consistent():
    assert len(B.SPECS) == 39
    for sid, sp in B.SPECS.items():
        assert sid == f"b2-{sp['old']}", sid
        assert sp["group"] in (B.GROUP_INSTALL, B.GROUP_R6)
        assert sp["role"] in ("example", "reading", "word")
        assert (sp["role"] == "word") == bool(sp["word"])
        assert sp["old"] in sp["bases"]
        if sp["word"]:
            assert sp["word"] in B.WORD_EDITS
    assert set(B.SWAPS) == {"ph-nihao", "tn-ba1", "tn-ba3", "tn-ba4"}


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


def _strict(x1: str, x3: str, hanzi: str, pinyin: str, reading: bool = False):
    import basics as BS
    from opencc import OpenCC
    from pypinyin import Style, pinyin as pyin

    ck = BS.Checker.__new__(BS.Checker)
    ck.t2s = OpenCC("t2s")
    ck.readings = lambda ch: set(pyin(ch, style=Style.TONE, heteronym=True)[0])
    ck.sounds = lambda ch: {BS.toneless(r) for r in ck.readings(ch)}
    outs = iter([x1, x3])
    ck.transcribe = lambda *a, **k: next(outs)
    BS.ms.run = lambda *a, **k: None
    return BS.b2_strict(ck, Path("x.mp3"), {"hanzi": hanzi, "pinyin": pinyin}, Path("/tmp"), reading)


def test_b2_strict_gate_both_passes():
    # koreksi koordinator: sekali-putar harus 1 huruf DAN x3 harus 3 huruf; bunyi target di salah satu
    assert _strict("过。", "过。过。过。", "国", "guó")["hanOk"]
    assert not _strict("GOOD!", "过。过。过。", "国", "guó")["hanOk"]        # x1 0 huruf Han
    assert not _strict("继续。", "姐。姐。姐。", "姐", "jiě")["hanOk"]        # x1 2 huruf
    assert not _strict("腾音。", "通。通。通。", "躺", "tǎng")["sound"]       # tidak ada tang
    assert _strict("嘶。", "字。字。字。", "资", "zī")["sound"]               # x3 mendengar zi
    assert _strict("哼。", "很。很。很。", "很", "hěn")["sound"]
    assert not _strict("哼。", "哼。哼。哼。", "很", "hěn")["sound"]
    assert _strict("Bo", "bo bo bo", "波", "bō", reading=True)["hanOk"]
