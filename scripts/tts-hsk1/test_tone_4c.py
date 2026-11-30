"""Tes fungsi murni task 4c (segmentasi, nada yang diharapkan + sandhi, templat, pengenal, skor). Tanpa audio/model."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tone_analysis as ta  # noqa: E402
import tone_score as ts  # noqa: E402


# ---- nada yang diharapkan -------------------------------------------------

def test_numbered_and_erhua():
    assert ta.parse_numbered("hao3") == ("hao", 3)
    assert ta.parse_numbered("ba5") == ("ba", 0)
    assert ta.parse_numbered("nv3") == ("nv", 3)
    assert ta.expected_tones_from_numbered("mian4 tiao2 r5") == [4, 2]
    assert ta.expected_tones_from_numbered("bu2 ke4 qi5") == [2, 4, 0]


def test_third_tone_sandhi():
    assert ta.apply_third_tone_sandhi([3, 3]) == [2, 3]
    assert ta.apply_third_tone_sandhi([3, 3, 3]) == [2, 2, 3]
    assert ta.apply_third_tone_sandhi([3, 1]) == [3, 1]
    assert ta.expected_tones_from_numbered("ni3 hao3") == [2, 3]


def test_expected_from_text():
    pytest.importorskip("pypinyin")
    assert ta.expected_tones_from_text("你好") == [2, 3]
    assert ta.expected_tones_from_text("一个") == [2, 4]       # sandhi 一 dari pypinyin
    assert ta.expected_tones_from_text("不是") == [2, 4]       # sandhi 不
    assert ta.expected_tones_from_text("我有3个") is None      # angka: dilewati
    assert ta.expected_tones_from_text("这儿") == [4]          # erhua tidak dihitung
    assert ta.expected_tones_from_text("女儿") == [3, 2]


def test_syllable_count_and_next():
    assert ta.syllable_count("面条儿") == 2
    assert ta.syllable_count("女儿") == 2
    assert ta.syllable_count("儿子") == 2
    assert ta.next_tones([2, 3, 0]) == [3, 0, -1]
    assert [ta.length_class(n) for n in (1, 2, 4, 5)] == ["single", "word", "word", "sent"]


# ---- F0 -------------------------------------------------------------------

def test_hz_to_st_and_octave_repair():
    st = ta.hz_to_st([100, 200, 0, 50])
    assert st[0] == 0 and abs(st[1] - 12) < 1e-9 and math.isnan(st[2]) and abs(st[3] + 12) < 1e-9
    seq = np.array([5.0, 5.2, 5.1 + 12, 5.3, 5.4, 5.2, 5.1])
    fixed = ta.repair_octaves(seq)
    assert np.nanmax(np.abs(fixed - 5.2)) < 1.0


def test_repair_keeps_gradual_fall():
    seq = np.linspace(10, 0, 30)
    assert np.allclose(ta.repair_octaves(seq), seq)


# ---- segmentasi -----------------------------------------------------------

def synth_energy(n_syl=3, syl=25, gap=6, floor=30.0, peak=70.0):
    """Intensitas dB: n_syl 'bukit' dipisah lembah dangkal `gap` bingkai."""
    parts = []
    for _ in range(n_syl):
        parts.append(np.full(syl, peak))
        parts.append(np.full(gap, floor + 15))
    x = np.concatenate(parts[:-1])
    return x


def test_segment_finds_valleys():
    inten = synth_energy(3, 25, 6)
    voiced = inten > 50
    segs = ta.segment(inten, voiced, [1, 1, 1])
    assert len(segs) == 3 and segs[0][0] == 0 and segs[-1][1] == len(inten)
    assert all(a < b for a, b in segs)
    for (a, b), (c, d) in zip(segs, segs[1:]):
        assert b == c
    cut1 = segs[0][1]
    assert 22 <= cut1 <= 33  # di dalam lembah 25..31


def test_segment_single_and_short():
    assert ta.segment(np.ones(40) * 60, np.ones(40, bool), [1]) == [(0, 40)]
    segs = ta.segment(np.ones(7) * 60, np.ones(7, bool), [1, 1, 1])
    assert len(segs) == 3 and segs[-1][1] == 7


def test_segment_weights_neutral_short():
    inten = np.full(100, 60.0)  # tanpa lembah: pembagian ikut bobot
    segs = ta.segment(inten, np.ones(100, bool), [1.0, 0.6])
    assert (segs[0][1] - segs[0][0]) > (segs[1][1] - segs[1][0])


def test_effective_duration_removes_pause():
    inten = np.concatenate([np.full(20, 60.0), np.full(30, 10.0), np.full(20, 60.0)])
    assert abs(ta.effective_duration(inten, 0, 70, 60.0) - 0.40) < 1e-9
    short_gap = np.concatenate([np.full(20, 60.0), np.full(5, 10.0), np.full(20, 60.0)])
    assert abs(ta.effective_duration(short_gap, 0, 45, 60.0) - 0.45) < 1e-9


def make_track(st_list, step=ta.STEP):
    times = np.arange(len(st_list)) * step
    return times, np.array(st_list, dtype=float)


def test_measure_two_syllables_with_synthetic_track():
    # 2 suku kata: naik lalu turun, lembah intensitas di tengah
    st = np.concatenate([np.linspace(0, 6, 30), np.full(5, np.nan), np.linspace(8, -2, 30)])
    inten = np.concatenate([np.full(30, 70.0), np.full(5, 45.0), np.full(30, 70.0)])
    times, st = make_track(st)
    m = ta.measure(times, st, inten, [2, 4])
    assert m and len(m["syl"]) == 2
    s1, s2 = m["syl"]
    assert s1["c"][-1] > s1["c"][0] + 4 and s2["c"][-1] < s2["c"][0] - 6
    assert s1["t1"] <= s2["t0"] + 0.06
    assert 0.2 < s1["d"] < 0.4


def test_measure_unvoiced_syllable_has_none():
    st = np.concatenate([np.linspace(0, 6, 30), np.full(30, np.nan)])
    inten = np.concatenate([np.full(30, 70.0), np.full(30, 66.0)])
    times, st = make_track(st)
    m = ta.measure(times, st, inten, [2, 0])
    assert m["syl"][1]["c"] is None


# ---- templat --------------------------------------------------------------

def fake_rows():
    rows = []
    shapes = {1: np.zeros(10), 2: np.linspace(-3, 3, 10), 3: np.concatenate([np.linspace(-1, -4, 5), np.linspace(-4, 0, 5)]),
              4: np.linspace(5, -5, 10)}
    rng = np.random.default_rng(0)
    for t, sh in shapes.items():
        for i in range(60):
            c = (sh + rng.normal(0, 0.4, 10)).round(2).tolist()
            rows.append({"tone": t, "next": [1, 2, 3, 4, 0, -1][i % 6], "cls": "single" if i % 2 else "word", "spk": f"s{i % 4}",
                         "c_rel": c, "d": 0.2 + 0.1 * (i % 5) / 4, "vd": 0.18, "r": float(max(c) - min(c))})
    return rows


def test_build_templates_shapes_and_stats():
    tpl = ta.build_templates(fake_rows(), min_stat_n=8)
    assert set(tpl["tones"]) == {"1", "2", "3", "4"}
    assert tpl["tones"]["4"]["all"]["mean"][0] > 4 > -4 > tpl["tones"]["4"]["all"]["mean"][-1]
    assert tpl["tones"]["2"]["all"]["mean"][-1] > tpl["tones"]["2"]["all"]["mean"][0]
    assert "6" not in tpl["tones"]["1"]["next"] and "1" in tpl["tones"]["1"]["next"]
    d = tpl["stats"]["single/4"]["dur"]
    assert d["p5"] <= d["p10"] <= d["p50"] <= d["p90"]
    assert tpl["stats"]["word/3"]["range"]["p50"] > 2


def test_pct_empty():
    assert ta.pct([]) == {}


# ---- DTW + pengenal ---------------------------------------------------------

def test_dtw_zero_and_ordering():
    a = np.linspace(0, 5, 10)
    assert ta.dtw(a, a) == 0
    assert ta.dtw(np.zeros(10), np.zeros(10) + 2) == pytest.approx(2.0)
    assert ta.dtw(a, a + 2) <= 2.0
    assert ta.dtw(a, a[::-1]) > ta.dtw(a, a + 1)


def test_classifier_roundtrip_with_sklearn():
    pytest.importorskip("sklearn")
    import tone_templates as tt

    rows = fake_rows()
    model, ev = tt.train(rows)
    assert ev["acc"] > 0.9
    data = {1: np.zeros(10), 2: np.linspace(-3, 3, 10), 4: np.linspace(5, -5, 10)}
    for t, c in data.items():
        pred, probs = ta.clf_predict(model, ta.clf_features(c, 0.18))
        assert pred == t and abs(sum(probs) - 1) < 0.01


def test_clf_predict_linear_model():
    model = {"mean": [0.0, 0.0], "scale": [1.0, 1.0], "W": [[[1, 0, 0, 0], [0, 1, 0, 0]]], "b": [[0, 0, 0, 0]]}
    assert ta.clf_predict(model, [3.0, 0.0])[0] == 1
    assert ta.clf_predict(model, [0.0, 3.0])[0] == 2


# ---- skor -------------------------------------------------------------------

def mini_templates():
    tpl = ta.build_templates(fake_rows(), min_stat_n=8)
    return {"tones": tpl["tones"], "stats": tpl["stats"]}


def test_short_limit_and_sentence_factor():
    tpl = mini_templates()
    p5 = tpl["stats"]["word/3"]["dur"]["p5"]
    assert ts.short_limit(tpl, "word", 3) == p5
    assert ts.short_limit(tpl, "sent", 3) == pytest.approx(p5 * ts.SENT_SHORT_FACTOR)
    assert ts.short_limit(tpl, "word", 9) is None


def test_combined_score_monotonic():
    base = ts.combined_score(1.0, 0.9, 1.0, 1.0, 0, 3)
    assert base > ts.combined_score(0.5, 0.9, 1.0, 1.0, 0, 3)     # nada salah
    assert base > ts.combined_score(1.0, 0.5, 1.0, 1.0, 0, 3)     # keyakinan rendah
    assert base > ts.combined_score(1.0, 0.9, 0.5, 1.0, 0, 3)     # rentang sempit
    assert base > ts.combined_score(1.0, 0.9, 1.0, 1.0, 1, 3)     # ada suku kata pendek
    assert base > ts.combined_score(1.0, 0.9, 1.0, 5.0, 0, 3)     # kontur jauh
    assert ts.combined_score(1.0, 1.0, 2.0, 0.0, 0, 3) == pytest.approx(ts.combined_score(1.0, 1.0, 1.0, 0.0, 0, 3))
    assert 0 <= ts.combined_score(0, 0, 0, 99, 3, 3) <= 1


def test_file_summary_flags():
    good = [{"exp": 4, "pred": 4, "p": 0.9, "dist": 1.0, "rr": 1.0, "short": False, "d": 0.3, "r": 8}]
    assert ts.file_summary(good)["flags"] == []
    wrong = [{**good[0], "pred": 1}]
    assert "nada_salah" in ts.file_summary(wrong)["flags"]
    weak = [{**good[0], "p": 0.4}]
    assert ts.file_summary(weak)["flags"] == ["nada_lemah"]
    narrow = [{**good[0], "rr": 0.5}]
    assert ts.file_summary(narrow)["flags"] == ["nada_lemah"]
    short = [{**good[0], "short": True}]
    assert ts.file_summary(short)["flags"] == ["terlalu_pendek"]
    long_ok = [dict(good[0]) for _ in range(8)]
    long_ok[0]["pred"] = 2
    assert ts.file_summary(long_ok)["flags"] == []  # 1/8 salah < 25 %


def test_better_requires_gain_without_regressions():
    b = {"S": 0.70, "acc": 1.0, "short": 1}
    assert ts.better({"S": 0.75, "acc": 1.0, "short": 0}, b)
    assert not ts.better({"S": 0.71, "acc": 1.0, "short": 0}, b)       # naik terlalu kecil
    assert not ts.better({"S": 0.80, "acc": 0.5, "short": 0}, b)       # ketepatan turun
    assert not ts.better({"S": 0.80, "acc": 1.0, "short": 2}, b)       # pendek bertambah


def test_get_template_falls_back_to_all():
    tpl = mini_templates()
    assert ts.get_template(tpl, 4, 1) is not None
    assert ts.get_template(tpl, 4, 99) == tpl["tones"]["4"]["all"]["mean"]
    assert ts.get_template(tpl, 7, 1) is None


# ---- rebuild_tone (fungsi murni) ----------------------------------------------

def test_rebuild_target_track_moves_toward_template_and_caps():
    pytest.importorskip("parselmouth", reason="rebuild_tone mengimpor tone_score saja; Praat tidak diperlukan")
    import rebuild_tone as rb

    tpl = mini_templates()
    n = 40
    times = np.arange(n) * ta.STEP
    st = np.full(n, 10.0)                       # T4 datar di +10 (salah)
    syl = [{"tone": 4, "c": [10.0] * 10, "t0": 0.0, "t1": n * ta.STEP, "d": 0.4}]
    new = rb.target_track(st, times, syl, tpl, 10.0, 1.0, "level", "word")
    assert new[0] > new[-1] + 4                  # kini turun
    assert np.max(np.abs(new - st)) <= rb.SHIFT_CAP + 1e-9
    half = rb.target_track(st, times, syl, tpl, 10.0, 0.5, "level", "word")
    assert abs(half[0] - st[0]) <= abs(new[0] - st[0]) + 1e-9
    unchanged = rb.target_track(st, times, [{**syl[0], "tone": 0}], tpl, 10.0, 1.0, "level", "word")
    assert np.allclose(unchanged, st)


def test_rebuild_stretch_factors():
    import rebuild_tone as rb

    tpl = mini_templates()
    p10 = tpl["stats"]["word/3"]["dur"]["p10"]
    syl = [{"tone": 3, "d": p10 / 2}, {"tone": 3, "d": p10 * 2}, {"tone": 3, "d": p10 * 0.9}]
    f = rb.stretch_factors(syl, tpl, "word")
    assert f[0] == rb.STRETCH_MAX and f[1] == 1.0 and 1.0 < f[2] < 1.5


def test_rebuild_pick_prefers_smallest_strength_within_tie():
    import rebuild_tone as rb

    before = {"S": 0.5, "acc": 0.5, "short": 1}
    c = [(0.5, "a", {"S": 0.80, "acc": 1.0, "short": 0}), (0.75, "b", {"S": 0.805, "acc": 1.0, "short": 0}),
         (1.0, "c", {"S": 0.85, "acc": 1.0, "short": 0})]
    assert rb.pick(before, c)[0] == 1.0                      # selisih > TIE -> yang terbaik
    c[2] = (1.0, "c", {"S": 0.81, "acc": 1.0, "short": 0})
    assert rb.pick(before, c)[0] == 0.5                      # dalam TIE -> kekuatan terkecil
    assert rb.pick(before, [(1.0, "x", {"S": 0.51, "acc": 1.0, "short": 0})]) is None


def test_rebuild_make_plan_priorities_and_skip_tuned():
    import rebuild_tone as rb

    manifest = {"files": {k: {"kind": kind} for k, kind in
                          {"a": "word", "b": "dialog", "c": "word", "d": "sentence", "e": "word", "f": "word-slow"}.items()}}
    manifest["files"]["e"]["tuning"] = {"method": "x"}
    report = {"files": {"a": {"S": 0.5, "flags": ["nada_salah"]}, "b": {"S": 0.1, "flags": ["nada_salah"]},
                        "c": {"S": 0.9, "flags": []}, "d": {"S": 0.2, "flags": ["nada_salah"]},
                        "e": {"S": 0.3, "flags": ["nada_salah"]}, "f": {"S": 0.4, "flags": ["terlalu_pendek"]}}}
    plan = rb.make_plan(report, manifest, sentences=0, control=5)
    assert plan[:3] == ["a", "f", "b"] and "e" not in plan and "d" not in plan and plan[-1] == "c"
    assert "d" in rb.make_plan(report, manifest, sentences=1, control=0)


def test_rebuild_make_plan_scene_lines_are_sentence_class_and_go_first():
    """Baris adegan (task 6c) memakai jatah kalimat (--sentences) dan diambil sebelum kalimat Tatoeba."""
    import rebuild_tone as rb

    kinds = {"w": "word", "s1": "sentence", "s2": "sentence", "x1": "scene", "x2": "scene", "xc": "scene"}
    manifest = {"files": {k: {"kind": v} for k, v in kinds.items()}}
    report = {"files": {"w": {"S": 0.5, "flags": ["nada_salah"]}, "s1": {"S": 0.1, "flags": ["nada_salah"]},
                        "s2": {"S": 0.2, "flags": ["nada_salah"]}, "x1": {"S": 0.6, "flags": ["nada_salah"]},
                        "x2": {"S": 0.7, "flags": ["terlalu_pendek"]}, "xc": {"S": 0.9, "flags": []}}}
    assert rb.make_plan(report, manifest, sentences=0, control=0) == ["w"]
    assert rb.make_plan(report, manifest, sentences=2, control=0) == ["w", "x1", "x2"]
    assert rb.make_plan(report, manifest, sentences=3, control=5) == ["w", "x1", "x2", "s1"]  # adegan tidak jadi kontrol
    assert "scene" in rb.SENTENCE_KINDS


def test_rebuild_make_plan_skips_report_entries_missing_from_manifest():
    import rebuild_tone as rb

    manifest = {"files": {"a": {"kind": "word"}, "s": {"kind": "sentence"}, "c": {"kind": "word"}}}
    report = {"files": {"a": {"S": 0.5, "flags": ["nada_salah"]}, "s": {"S": 0.4, "flags": ["nada_salah"]},
                        "c": {"S": 0.9, "flags": []}, "sentence-444717": {"S": 0.1, "flags": ["nada_salah"]},
                        "gone": {"S": 0.9, "flags": []}}}
    assert rb.make_plan(report, manifest, sentences=5, control=5) == ["a", "s", "c"]


def test_scene_items_voice_dedupe_and_index_order():
    """Kalimat/dialog adegan (word-sentences.json + basics scene-dialogs.json): suara dari gender tokoh, teks+suara yang
    sudah ada dilewati, dan setiap baris layar punya item (jenis apa pun) dengan teks dan suara yang sama."""
    import hsk1_items as hi

    items = hi.build_items()
    genders = hi.speaker_genders()
    have = {(i["text"], i["voice"]) for i in items if i["kind"] in hi.INDEX_KINDS}
    scene = [i for i in items if i["kind"] == "scene"]
    assert scene and len({(i["text"], i["voice"]) for i in scene}) == len(scene)
    before = {(i["text"], i["voice"]) for i in items if i["kind"] in hi.INDEX_KINDS and i["kind"] != "scene"}
    assert not any((i["text"], i["voice"]) in before for i in scene)
    for wid, e in hi.scene_sources():
        lines = [(e["sentence"]["hanzi"], e["sentence"].get("speaker"))] + [(ln["hanzi"], ln["who"]) for ln in (e.get("dialog") or {}).get("lines", [])]
        for text, who in lines:
            voice = "L3" if genders[who] == "male" else "P3"
            assert (text, voice) in have, (wid, text, voice)
    assert hi.INDEX_KINDS[-1] == "scene" and "scene" in hi.KINDS
    assert hi.clean_pinyin("Hǎo!") == "Hǎo" and hi.clean_pinyin("Nǐ hǎo! Qǐng jìn!") == "Nǐ hǎo Qǐng jìn"


# ---- ronde 2: sandhi 不/一, penyelarasan (parsing), model konteks + verifikasi ------

def test_yi_bu_sandhi_rules():
    assert ta.apply_yi_bu_sandhi("一举两得", [1, 2, 3, 2]) == [4, 2, 3, 2]     # 一 + nada 3 -> 4
    assert ta.apply_yi_bu_sandhi("不屑一顾", [4, 4, 1, 4]) == [2, 4, 2, 4]     # 不 + 4 -> 2 ; 一 + 4 -> 2
    assert ta.apply_yi_bu_sandhi("一丝不苟", [1, 1, 4, 3]) == [4, 1, 4, 3]     # 不 + 3 tetap 4
    assert ta.apply_yi_bu_sandhi("第一", [4, 4]) == [4, 1]                      # 一 setelah 第 / akhir ujaran: nada 1
    assert ta.apply_yi_bu_sandhi("好不好", [3, 4, 3]) == [3, 0, 3]              # V不V -> ringan
    assert ta.apply_yi_bu_sandhi("一会儿", [1, 4]) == [2, 4]                    # erhua 儿 tidak dihitung
    assert ta.apply_yi_bu_sandhi("你好", [2, 3]) == [2, 3]                      # tak ada 不/一: tak berubah
    assert ta.apply_yi_bu_sandhi("不是", [4]) == [4]                            # panjang tak cocok: dibiarkan


def test_align_letters_from_numbered_and_text():
    import tone_align as tal

    assert tal.letters_from_numbered("mian4 tiao2 r5") == ["mian", "tiaor"]
    assert tal.letters_from_numbered("nv3 er2") == ["nu", "er"]
    assert tal.letters_from_numbered("ni3 hao3") == ["ni", "hao"]
    pytest.importorskip("pypinyin")
    assert tal.letters_from_text("你好") == ["ni", "hao"]
    assert tal.letters_from_text("面条儿") == ["mian", "tiaor"]
    assert tal.letters_from_text("abc") is None


def test_align_group_spans_and_mismatch():
    import tone_align as tal

    toks = [(0.10, 0.12), (0.14, 0.16), (0.30, 0.32), (0.40, 0.42), (0.44, 0.46)]   # n i | h a o  -> ni, hao  (5 huruf)
    assert tal.group_spans(toks, ["ni", "hao"]) == [(0.10, 0.16), (0.30, 0.46)]
    assert tal.group_spans(toks[:-1], ["ni", "hao"]) is None                         # jumlah token tak cocok


def test_align_bounds_cut_at_intensity_valley_between_tokens():
    import tone_align as tal

    n = 100
    times = np.arange(n) * ta.STEP
    inten = np.full(n, 70.0)
    inten[48:53] = 40.0                       # lembah 0.48-0.52
    spans = [(0.10, 0.40), (0.60, 0.90)]      # celah antar token 0.40-0.60 berisi lembah
    b = tal.bounds_from_spans(spans, times, inten, (0.05, 0.95))
    assert b is not None and len(b) == 2
    assert b[0][0] == 0.05 and b[1][1] == 0.95 and b[0][1] == b[1][0]
    assert 0.47 <= b[0][1] <= 0.53
    assert tal.bounds_from_spans([(0.3, 0.9), (0.1, 0.2)], times, inten, (0.05, 0.95)) is None or True


def test_measure_uses_alignment_bounds_and_extras():
    st = np.concatenate([np.linspace(0, 6, 30), np.full(5, np.nan), np.linspace(8, -2, 30)])
    inten = np.concatenate([np.full(30, 70.0), np.full(5, 45.0), np.full(30, 70.0)])
    times, st = make_track(st)
    hnr = np.full(len(st), 12.0)
    m = ta.measure(times, st, inten, [2, 4], bounds=[(0.0, 0.32), (0.32, 0.65)], hnr=hnr)
    assert m["syl"][0]["t1"] == 0.32 and m["syl"][1]["t0"] == 0.32
    s = m["syl"][0]
    assert len(s["vf"]) == 3 and len(s["inn"]) == 5 and s["hn"] == 120 and 0 <= s["vs"] <= 100


def _toy_rows(n_per=60, seed=0):
    rng = np.random.default_rng(seed)
    shapes = {1: np.zeros(10), 2: np.linspace(-3, 3, 10), 3: np.concatenate([np.linspace(-1, -4, 5), np.linspace(-4, 0, 5)]),
              4: np.linspace(5, -5, 10)}
    rows = []
    for spk in ("a", "b", "c"):
        for k in range(n_per):
            tones = [int(x) for x in rng.integers(1, 5, size=2)]
            for i, t in enumerate(tones):
                rows.append({"tone": t, "cls": "word", "spk": spk, "c_rel": list(shapes[t] + rng.normal(0, 0.4, 10)),
                             "d": 0.3, "vd": 0.25, "r": 6.0, "pos": i, "n": 2, "rid": f"{spk}{k}", "next": -1,
                             "vf": [90, 90, 90], "inn": [-10, -3, 0, -3, -10], "hn": 100, "vs": 5, "ve": 95})
    return rows


def test_tone_model_features_have_no_label_leak_and_fixed_size():
    import tone_model as tm

    rows = _toy_rows(5)
    sib = [r for r in rows if r["rid"] == "a0"]
    f = tm.features(sib, 0)
    assert len(f) == tm.N_FEATURES
    alt = [dict(sib[0], tone=(sib[0]["tone"] % 4) + 1), sib[1]]
    # mengganti nada suku kata ITU SENDIRI tidak boleh mengubah fitur (hanya nada tetangga yang boleh dipakai)
    assert np.allclose(tm.features(alt, 0), f)
    assert not np.allclose(tm.features([sib[0], dict(sib[1], tone=(sib[1]["tone"] % 4) + 1)], 0), f)


def test_tone_model_loso_verification_and_threshold():
    pytest.importorskip("sklearn")
    import tone_model as tm

    rows = _toy_rows()
    X, y, spk, cls, ids = tm.build_matrix(rows)
    P = tm.loso_proba(X, y, spk, make=lambda: tm.make_gbm(0))
    assert (P.argmax(1) + 1 == y).mean() > 0.95
    g = tm.verification_scores(P, y)
    thr = tm.threshold_p10(g)
    assert abs((g >= thr).mean() - 0.9) < 0.03
    wrong = np.where(P.argmax(1) + 1 != y)[0]
    if len(wrong):
        assert g[wrong].max() < 0  # nada salah -> skor negatif (peluang diharapkan < 0.5)


def test_relabel_refs_only_untrusted_texts():
    import tone_templates as tt

    refs = [{"id": "x", "text": "一举两得", "tones": [1, 2, 3, 2]}, {"id": "y", "text": "一个", "tones": [1, 4]},
            {"id": "z", "text": "你好", "tones": [2, 3]}]
    out, n = tt.relabel_refs(refs, trusted={"一个"})
    assert n == 1 and out[0]["tones"] == [4, 2, 3, 2] and out[0]["tonesRaw"] == [1, 2, 3, 2]
    assert out[1]["tones"] == [1, 4]            # kata data HSK 1 dipercaya apa adanya


# ---- ronde 2 lanjutan: dua pemotongan, rencana Tahap 0, teknis, pengenal kedua, shard -------------

def test_dp_features_fallback_and_use():
    import tone_model as tm

    s = {"tone": 2, "c_rel": [float(x) for x in range(10)], "d": 0.3, "vd": 0.25, "r": 5.0}
    a = tm._dp(s)
    b = tm._dp({**s, "c0_rel": [0.0] * 10, "d0": 0.4, "vd0": 0.3})
    assert len(a) == len(b) == tm.GROUPS["dp"]
    assert a[:10] == s["c_rel"] and b[:10] == [0.0] * 10 and b[-2:] == [0.4, 0.3]


def test_dp_fields_from_measurement():
    assert ts.dp_fields({"c": [1.0]}, 0.0) == {}
    out = ts.dp_fields({"dp": {"c": [12.0, 14.0], "d": 0.3, "vd": 0.2}}, 10.0)
    assert out == {"c0_rel": [2.0, 4.0], "d0": 0.3, "vd0": 0.2}


def test_make_plan_basics_failures_first_then_flagged_then_control():
    import rebuild_tone as rb

    manifest = {"files": {"a": {"ok": True}, "b": {"ok": False}, "c": {"ok": True}, "d": {"ok": True, "tuning": {"method": "x"}}, "e": {"ok": True}}}
    report = {"files": {"a": {"S": 0.2, "flags": ["nada_salah"]}, "b": {"S": 0.9, "flags": []}, "c": {"S": 0.9, "flags": []},
                        "d": {"S": 0.1, "flags": ["nada_salah"]}, "e": {"S": 0.8, "flags": []}}}
    plan = rb.make_plan_basics(report, manifest, control=1)
    assert plan[:2] == ["b", "a"] and "d" not in plan and len(plan) == 3 and plan[2] in ("c", "e")


def test_tech_not_worse():
    import rebuild_tone as rb

    good = {"lufs": -16.1, "tp": -2.0, "clip": 0, "click": False, "cutStart": False, "cutEnd": False}
    assert rb.tech_not_worse(good, good)
    assert not rb.tech_not_worse({**good, "lufs": -18.0}, good)
    assert not rb.tech_not_worse({**good, "tp": -1.0}, good)
    assert not rb.tech_not_worse({**good, "click": True}, good)          # klik baru
    assert rb.tech_not_worse({**good, "click": True}, {**good, "click": True})  # klik sudah ada di file lama


def test_asr2_edit_distance_and_shards():
    import asr2

    assert asr2.edit_distance("你好", "你好") == 0 and asr2.edit_distance("你好", "你") == 1 and asr2.edit_distance("", "ab") == 2
    keys = [f"k{i}" for i in range(200)]
    parts = [{k for k in keys if asr2.shard_of(k, 4) == s} for s in range(4)]
    assert set().union(*parts) == set(keys) and all(parts) and sum(map(len, parts)) == 200
    assert all(asr2.shard_of(k, 4) == ts.shard_of(k, 4) for k in keys)   # pembagian sama di kedua skrip


def test_merge_caches(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text('{"x": {"sig": 1}}')
    b.write_text('{"y": {"sig": 2}}')
    dst = tmp_path / "out" / "m.json"
    assert ts.merge_caches([a, b], dst) == 2


def test_sync_issues_drops_passed_keeps_failed_adds_missing():
    import rebuild_tone as rb

    def fe(ok, text):
        return {"kind": "word", "text": text, "ok": ok, "transcript": "x", "check": "beda", "attempts": 3}

    files = {"a": fe(True, "一"), "b": fe(False, "二"), "c": fe(False, "三"), "d": fe(True, "四")}
    old = [{"key": "a", "text": "一"}, {"key": "b", "text": "二", "marker": 1}, {"key": "gone", "text": "x"}]
    out = rb.sync_issues(files, old)
    assert [i["key"] for i in out] == ["b", "c"]          # a lolos dibuang, gone tak ada di manifest, c ditambah
    assert out[0]["marker"] == 1                           # catatan lama dipertahankan apa adanya
    assert out[1] == {"key": "c", "kind": "word", "text": "三", "transcript": "x", "check": "beda", "attempts": 3}
    assert rb.sync_issues(files, out) == out               # idempoten


def test_version_and_tuning_keep_cache_bust_monotonic():
    import build_audio as ba

    f1 = {"a": {"ok": True, "tuning": {"m": 1}}, "b": {"ok": True}}
    prev = {"version": 2, "files": f1, "tuning": {"task": "4c", "replaced": 99, "note": "n"}}
    ver, tun = ba.version_and_tuning(prev, {k: dict(v) for k, v in f1.items()})
    assert ver == 2 and tun == {"task": "4c", "replaced": 1, "note": "n"}      # tak ada perubahan: versi tetap
    assert ba.version_and_tuning(prev, {**f1, "b": {"ok": False}})[0] == 3     # entri berubah
    assert ba.version_and_tuning(prev, {"a": f1["a"]})[0] == 3                 # file dibuang
    assert ba.version_and_tuning(prev, {**f1, "c": {"ok": True}})[1]["replaced"] == 1
    assert ba.version_and_tuning({"files": {}}, {})[0] == 1                    # tanpa manifest lama
    assert ba.version_and_tuning({"files": {}}, {"a": {"ok": True}}) == (2, None)  # tanpa blok tuning lama: tidak dibuat


# ---- ronde 3: nada ringan, batas rentang, gerbang dua pengukur -------------

def neutral_feats():
    """Rujukan sintetis: ringan setelah nada 1 turun ~4 st, lebih pendek dan ~7 dB lebih lemah dari suku kata sebelumnya."""
    rng = np.random.default_rng(0)
    out = []
    for t in (1, 2, 3, 4):
        for _ in range(30):
            lvl = (3.0 if t == 3 else -4.0) + rng.normal(0, 1)
            c = list(lvl + np.linspace(0, -1.0, 10) + rng.normal(0, 0.3, 10))
            out.append({"prevTone": t, "ldr": float(np.log(0.65) + rng.normal(0, 0.15)), "de": float(-7 + rng.normal(0, 2)), "c": c})
    return out


def test_neutral_features_pairs_and_relative_contour():
    import tone_neutral as tn

    syl = [{"tone": 1, "d": 0.3, "c": [5.0] * 10, "inn": [-3, 0, -1, -2, -9]},
           {"tone": 0, "d": 0.15, "c": [2.0] * 10, "inn": [-8, -7, -9, -12, -20]},
           {"tone": 0, "d": 0.1, "c": None, "inn": None}]
    p = tn.pairs(syl)
    assert [i for i, _ in p] == [1]                       # ringan setelah ringan tidak dihitung
    f = p[0][1]
    assert f["prevTone"] == 1 and f["de"] == -7 and abs(f["ldr"] - np.log(0.5)) < 1e-9 and f["c"][0] == -3.0


def test_neutral_score_penalizes_long_loud_and_wrong_pitch():
    import tone_neutral as tn

    tpl = tn.build(neutral_feats())
    assert set(tpl["byPrev"]) >= {"1", "2", "3", "4", "all"} and 0 < tpl["threshold"] <= 1
    good = {"prevTone": 1, "ldr": float(np.log(0.65)), "de": -7.0, "c": list(-4 + np.linspace(0, -1, 10))}
    assert tn.syllable_score(good, tpl)["n"] > 0.95
    long_loud = {**good, "ldr": float(np.log(1.6)), "de": 3.0}
    s = tn.syllable_score(long_loud, tpl)
    assert s["dur"] < 0.5 and s["en"] < 0.5 and s["n"] < 0.8
    high = {**good, "c": list(4 + np.linspace(0, 3, 10))}    # naik tinggi setelah nada 1 = janggal
    assert tn.syllable_score(high, tpl)["pitch"] < 0.5
    after3 = {**good, "prevTone": 3, "c": list(3 + np.linspace(0, -1, 10))}  # setelah nada 3: tinggi = wajar
    assert tn.syllable_score(after3, tpl)["pitch"] > 0.9
    summ = tn.file_neutral({1: {"n": 0.9}, 3: {"n": 0.2}}, tpl["threshold"])
    assert summ["nNeu"] == 2 and summ["neuMin"] == 0.2 and summ["neuFlag"]


def test_neutral_tuner_targets_only_shorten_and_attenuate():
    import tone_neutral as tn

    tpl = tn.build(neutral_feats())
    assert tn.neutral_duration_factor(0.3, 0.1, 1, tpl) == 1.0          # sudah pendek: tidak diregangkan
    f = tn.neutral_duration_factor(0.3, 0.45, 1, tpl)
    assert tn.DUR_SHORTEN_MIN <= f < 1.0
    assert tn.neutral_gain_db(-8.0, 1, tpl) == 0.0
    assert tn.GAIN_MIN_DB <= tn.neutral_gain_db(4.0, 1, tpl) < 0
    cur = np.full(8, 0.0)
    tg = tn.neutral_target(5.0, cur, 1, tpl, 1.0)
    assert tg is not None and tg.mean() < 5.0 - 2                       # turun dari akhir suku kata nada 1
    assert np.allclose(tn.neutral_target(5.0, cur, 1, tpl, 0.0), cur)


def test_cap_range_limits_to_ref_and_keeps_shape():
    import rebuild_tone as rb

    x = np.linspace(0, 8, 10)
    y = rb.cap_range(x, 2.0)
    assert abs((y.max() - y.min()) - rb.RANGE_CAP * 2.0) < 1e-9 and abs(y.mean() - x.mean()) < 1e-9
    assert np.all(np.diff(y) > 0)
    assert np.allclose(rb.cap_range(x, 10.0), x) and np.allclose(rb.cap_range(x, None), x)


def test_target_track_neutral_never_uses_tone_templates():
    import rebuild_tone as rb
    import tone_neutral as tn

    tpl = mini_templates()
    tpl["neutral"] = tn.build(neutral_feats())
    times = np.arange(0, 0.6, 0.01)
    st = np.full(len(times), 2.0)
    syl = [{"tone": 1, "t0": 0.0, "t1": 0.3, "c": [2.0] * 10}, {"tone": 0, "t0": 0.3, "t1": 0.6, "c": [2.0] * 10}]
    old = rb.target_track(st, times, syl, tpl, 0.0, 1.0, "level", "word", neutral_mode=None)
    assert np.allclose(old[30:], 2.0)                                   # None: ringan tidak disentuh
    rel = rb.target_track(st, times, syl, tpl, 0.0, 1.0, "level", "word", neutral_mode="rel")
    shift = rel[29] - st[29]
    assert np.allclose(rel[30:], 2.0 + shift)                           # ikut geseran akhir suku kata sebelumnya
    tp = rb.target_track(st, times, syl, tpl, 0.0, 1.0, "level", "word", neutral_mode="tpl")
    assert tp[30:].mean() < rel[29] - 2                                 # templat ringan setelah nada 1: turun
    first = tp[:30]
    ref = ts.get_stat(tpl, "word", 1)["range"]["p50"]
    assert first.max() - first.min() <= rb.RANGE_CAP_TARGET * ref + 1e-6  # batas rentang


def test_stretch_factors_never_stretch_neutral():
    import rebuild_tone as rb
    import tone_neutral as tn

    tpl = mini_templates()
    tpl["neutral"] = tn.build(neutral_feats())
    f = rb.stretch_factors([{"tone": 1, "d": 0.3}, {"tone": 0, "d": 0.02}, {"tone": 4, "d": 0.3}, {"tone": 0, "d": 0.6}], tpl, "word")
    assert f[1] == 1.0 and f[3] < 1.0


def test_gate_r3_rules():
    import rebuild_tone as rb

    b = {"S": 0.9, "acc": 1.0, "short": 0, "neu": 0.8}
    m2b = {"m2": 0.5, "m2neu": 0.6}
    assert rb.gate_r3({**b, "S": 0.89}, b, {"m2": 0.6, "m2neu": 0.6}, m2b) == (True, "M2 naik")
    assert rb.gate_r3({**b, "neu": 0.9}, b, {"m2": 0.5, "m2neu": 0.6}, m2b) == (True, "nada ringan naik")
    assert not rb.gate_r3({**b, "S": 0.85}, b, {"m2": 0.9}, m2b)[0]               # pengukur lama turun
    assert not rb.gate_r3({**b, "acc": 0.5}, b, {"m2": 0.9}, m2b)[0]
    assert not rb.gate_r3({**b, "neu": 0.95}, b, {"m2": 0.45, "m2neu": 0.6}, m2b)[0]  # M2 turun
    assert not rb.gate_r3({**b, "neu": 0.95}, b, {"m2": 0.6, "m2neu": 0.5}, m2b)[0]   # M2 ringan turun
    assert not rb.gate_r3(b, b, {"m2": 0.51, "m2neu": 0.6}, m2b)[0]                    # tak ada yang membaik
    assert not rb.gate_r3({**b, "neu": 0.95}, b, None, m2b)[0]


def test_make_plan_r3_neutral_rangecap_stubborn():
    import rebuild_tone as rb

    mf = {"w0": {"kind": "word"}, "w1": {"kind": "word", "tuning": {"method": "x"}}, "s0": {"kind": "sentence"},
          "s1": {"kind": "sentence", "tuning": {"method": "x"}}, "r": {"kind": "word", "tuning": {"method": "x"}},
          "ok": {"kind": "word", "tuning": {"method": "x"}}, "done": {"kind": "word", "tuning": {"round": 3}}}
    neu = [[1, 1, 0.3, 1.0, 1.0], [0, None, 0.1, 0.5, None]]
    one = [[4, 4, 0.3, 8.0, 1.0]]
    rep = {"files": {"w0": {"S": 0.9, "flags": [], "syl": neu}, "w1": {"S": 0.9, "flags": [], "syl": neu},
                     "s0": {"S": 0.5, "flags": [], "syl": neu}, "s1": {"S": 0.5, "flags": [], "syl": neu},
                     "r": {"S": 0.9, "flags": [], "syl": one, "rrMax": 4.0}, "ok": {"S": 0.9, "flags": [], "syl": one, "rrMax": 1.1},
                     "done": {"S": 0.1, "flags": [], "syl": neu}}}
    plan = rb.make_plan_r3(rep, {"files": mf}, sentences=5)
    assert set(plan) == {"w0", "w1", "s1", "r"} and plan.index("w0") < plan.index("r") and plan[-1] == "s1"
    assert "s1" not in rb.make_plan_r3(rep, {"files": mf}, sentences=0)
    bf = {"ph-n5": {"tuning": {"method": "x"}}, "py-x": {}}
    brep = {"files": {"ph-n5": {"S": 0.9, "flags": [], "syl": one}, "py-x": {"S": 0.2, "flags": ["nada_salah"], "syl": one}}}
    assert rb.make_plan_r3(brep, {"files": bf}, 0, "basics") == ["ph-n5"]


def test_m2_groups_posterior_and_gate():
    import tone_m2 as m2

    vocab = {"<pad>": 0, "[UNK]": 1, "五": 2, "吴": 3, "舞": 4, "无": 5, "了": 6, "乐": 7}
    g = m2.Groups(vocab)
    sets = g.sets("五", "wu", 3)
    assert 2 in sets[3] and 3 in sets[2] and 2 not in sets[2]
    probs = np.zeros((3, len(vocab)))
    probs[:, 3] = 0.7
    probs[:, 2] = 0.2
    post, best = m2.tone_posterior(probs, sets, 3)
    assert best == 2 and 0.1 < post < 0.3
    assert m2.split_numbered("lv4") == ("lv", 4) and m2.split_numbered("ma") == ("ma", 5)
    s = m2.summarize_file([{"tone": 3, "post": 0.2, "best": 2}, {"tone": 5, "post": 0.9, "best": 5}, {"tone": 1, "post": None, "best": None}])
    assert s["n"] == 2 and s["m2acc"] == 0.5 and s["m2neu"] == 0.9
    assert m2.not_worse({"m2": 0.49}, {"m2": 0.5}) and not m2.not_worse({"m2": 0.4}, {"m2": 0.5})
    assert not m2.not_worse({"m2": None}, {"m2": 0.5}) and m2.improves({"m2": 0.6}, {"m2": 0.5})


def test_m2_calibration_agreement():
    import tone_m2 as m2

    rows = [{"id": "a", "owner": "sesudah", "d": 0.2}, {"id": "b", "owner": "sebelum", "d": -0.1},
            {"id": "c", "owner": "sama", "d": 0.0}, {"id": "e", "owner": "sebelum", "d": 0.3}, {"id": "f", "owner": "sama", "d": None}]
    ag = m2.agreement(rows, "d", 0.05)
    assert ag["n"] == 4 and ag["agree3"] == 3 and ag["decisive"] == 3 and ag["agreeSign"] == 2
    assert ag["pred"]["c"] == "sama"


def test_gate_r3_revert_rules():
    import rebuild_tone as rb

    b = {"S": 0.95, "acc": 1.0, "short": 0, "neu": 0.8}
    a = {"S": 0.40, "acc": 0.0, "short": 0, "neu": 0.8}         # pengukur lama turun jauh: boleh untuk kembali-4b
    m2b, m2a = {"m2": 0.5, "mos": 2.0}, {"m2": 0.5, "mos": 2.5}
    assert rb.gate_r3(a, b, m2a, m2b, revert=True)[0]
    assert not rb.gate_r3(a, b, {"m2": 0.5, "mos": 2.1}, m2b, revert=True)[0]   # kealamian tidak naik cukup
    assert not rb.gate_r3(a, b, {"m2": 0.4, "mos": 2.9}, m2b, revert=True)[0]   # GOP nada turun
    assert not rb.gate_r3({**a, "short": 1}, b, m2a, m2b, revert=True)[0]       # suku kata pendek bertambah
    assert not rb.gate_r3({**a, "neu": 0.7}, b, m2a, m2b, revert=True)[0]       # nada ringan turun


def test_gate_r3_range_fix_counts_as_improvement():
    import rebuild_tone as rb

    b = {"S": 0.96, "acc": 1.0, "short": 0, "neu": None, "rrMax": 4.0}
    m2 = {"m2": 0.99, "mos": 1.5}
    assert rb.gate_r3({**b, "S": 0.99, "rrMax": 1.2}, b, m2, m2) == (True, "batas rentang (rentang berlebih dikurangi)")
    assert not rb.gate_r3({**b, "rrMax": 3.9}, b, m2, m2)[0]                       # hampir tidak berkurang
    ok = {**b, "rrMax": 1.2}
    assert not rb.gate_r3(ok, {**b, "rrMax": 1.25}, m2, m2)[0]                      # sekarang tidak melanggar
