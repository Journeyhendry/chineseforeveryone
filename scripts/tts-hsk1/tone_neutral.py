#!/usr/bin/env python3
"""Task 4c ronde 3 · modul nada ringan (nada 5 / 轻声), diukur TERPISAH dari nada 1-4.

Temuan uji A/B pemilik (docs/tasks/task-4c-ab-pemilik.md): butir bernada ringan hanya 2/7 "sesudah". Pengukur ronde 2
mengabaikan suku kata nada ringan (akurasi hanya nada 1-4), jadi kerusakannya tidak terlihat. Modul ini menilai suku kata
nada ringan dengan ciri yang dikenal dalam fonetik Mandarin, dibandingkan dengan rekaman orang asli (tone-refs.json):

  durasi  rasio durasi suku kata ringan / suku kata sebelumnya (orang asli: median 0,6-0,8)
  energi  puncak intensitas ringan - puncak suku kata sebelumnya (dB; orang asli: -3 s.d. -12 dB)
  nada    kontur 10 titik RELATIF titik akhir suku kata sebelumnya; templat per nada suku kata sebelumnya (1-4):
          sesudah nada 1/2 turun rendah, sesudah nada 3 naik/tinggi, sesudah nada 4 rendah datar.

Skor per suku kata (0..1, 1 = seperti orang asli):
  durasi/energi: satu sisi (hanya TERLALU panjang / TERLALU keras dihukum); z = (x - median) / skala rujukan,
                 komponen = 1 bila z <= 1, selain itu exp(-0.5 (z-1)^2)
  nada         : tinggi rata-rata dan kemiringan (akhir - awal) kontur relatif akhir suku kata sebelumnya, dua sisi:
                 1 di dalam [p10, p90] rujukan per nada sebelumnya, di luar turun halus (exp(-z^2/2), skala rujukan);
                 komponen nada = rata-rata keduanya (jarak DTW ke templat hanya dilaporkan)
  skor = rata-rata komponen yang tersedia.
Bendera file `ringan_janggal` bila skor suku kata ringan terendah < persentil-10 skor rujukan asli.

Penyetel (rebuild_tone.py) memakai neutral_target() untuk menggeser suku kata ringan ke templat NADA RINGAN relatif suku kata
sebelumnya (tidak pernah ke templat nada 1-4), dan neutral_duration_factor() hanya MEMENDEKKAN (tidak pernah meregangkan).

  python3 scripts/tts-hsk1/tone_neutral.py build   -> menambah kunci "neutral" ke data/hsk1/tone-templates.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import tone_analysis as ta  # noqa: E402

DATA = ROOT / "data" / "hsk1"
PREV_TONES = (1, 2, 3, 4)
MIN_N = 20
DUR_SHORTEN_MIN = 0.7   # penyetel: suku kata ringan paling banyak dipendekkan menjadi 0,7x
GAIN_MIN_DB = -6.0      # penyetel: suku kata ringan paling banyak dilemahkan 6 dB


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# --------------------------------------------------------------------------
# Fitur (murni): satu suku kata ringan + suku kata sebelumnya
# --------------------------------------------------------------------------

def peak(inn) -> float | None:
    return float(max(inn)) if inn else None


def features(prev: dict, cur: dict) -> dict | None:
    """prev/cur: {tone, d, c (kontur st, absolut atau relatif penutur - sama-sama), inn (5 titik dB relatif puncak berkas)}.
    Hasil: {prevTone, ldr (log rasio durasi), de (dB), c (kontur relatif akhir suku kata sebelumnya) | None}."""
    if prev is None or cur is None or not prev.get("d") or not cur.get("d"):
        return None
    out = {"prevTone": int(prev["tone"]), "ldr": math.log(max(cur["d"], 1e-3) / max(prev["d"], 1e-3)), "de": None, "c": None}
    pp, pc = peak(prev.get("inn")), peak(cur.get("inn"))
    if pp is not None and pc is not None:
        out["de"] = pc - pp
    if prev.get("c") and cur.get("c"):
        end = float(prev["c"][-1])
        out["c"] = [float(x) - end for x in cur["c"]]
    return out


def pairs(syl: list[dict]) -> list[tuple[int, dict]]:
    """(indeks, fitur) tiap suku kata nada ringan (0) yang punya suku kata sebelumnya bernada 1-4."""
    out = []
    for i, s in enumerate(syl):
        if s.get("tone") != 0 or i == 0:
            continue
        p = syl[i - 1]
        if p.get("tone") not in PREV_TONES:
            continue
        f = features(p, s)
        if f is not None:
            out.append((i, f))
    return out


# --------------------------------------------------------------------------
# Templat (dari rujukan asli)
# --------------------------------------------------------------------------

def _scale(xs: np.ndarray) -> float:
    """Skala kokoh: (p90 - p10) / 2.56 (= simpangan baku untuk sebaran normal), minimal 0.05."""
    return max(0.05, float(np.percentile(xs, 90) - np.percentile(xs, 10)) / 2.56)


def build(feats: list[dict]) -> dict:
    """feats: daftar keluaran features() dari rujukan asli. Hasil: templat per nada sebelumnya + 'all'."""
    out: dict = {"byPrev": {}, "note": "nada ringan, relatif suku kata sebelumnya (rujukan asli)"}
    groups = {str(t): [f for f in feats if f["prevTone"] == t] for t in PREV_TONES}
    groups["all"] = list(feats)
    for g, fs in groups.items():
        if len(fs) < MIN_N:
            continue
        ldr = np.array([f["ldr"] for f in fs])
        de = np.array([f["de"] for f in fs if f["de"] is not None])
        cs = np.array([f["c"] for f in fs if f["c"] is not None])
        ent = {"n": len(fs), "ldr": {"p50": round(float(np.median(ldr)), 3), "scale": round(_scale(ldr), 3),
                                     "p10": round(float(np.percentile(ldr, 10)), 3), "p90": round(float(np.percentile(ldr, 90)), 3)}}
        if len(de) >= MIN_N:
            ent["de"] = {"p50": round(float(np.median(de)), 2), "scale": round(_scale(de), 2),
                         "p10": round(float(np.percentile(de, 10)), 2), "p90": round(float(np.percentile(de, 90)), 2)}
        if len(cs) >= MIN_N:
            mean = cs.mean(0)
            ent["c"] = {"n": int(len(cs)), "mean": [round(float(x), 2) for x in mean], "sd": [round(float(x), 2) for x in cs.std(0)]}
            ds = np.array([ta.dtw(c, mean) for c in cs])
            ent["dist"] = {"p50": round(float(np.median(ds)), 3), "p90": round(float(np.percentile(ds, 90)), 3)}
            ent["level"] = _band(cs.mean(1))
            ent["slope"] = _band(cs[:, -1] - cs[:, 0])
        out["byPrev"][g] = ent
    scores = [syllable_score(f, out)["n"] for f in feats]
    scores = [s for s in scores if s is not None]
    if scores:
        out["native"] = {"n": len(scores), "mean": round(float(np.mean(scores)), 4),
                         "p10": round(float(np.percentile(scores, 10)), 4), "p50": round(float(np.median(scores)), 4)}
        out["threshold"] = out["native"]["p10"]
    return out


def _band(xs: np.ndarray) -> dict:
    return {"p10": round(float(np.percentile(xs, 10)), 2), "p50": round(float(np.median(xs)), 2),
            "p90": round(float(np.percentile(xs, 90)), 2), "scale": round(_scale(xs), 2)}


def template_for(tpl_n: dict, prev_tone: int) -> dict | None:
    if not tpl_n:
        return None
    by = tpl_n.get("byPrev", {})
    base = dict(by.get("all") or {})
    ent = by.get(str(prev_tone))
    if ent:
        base.update(ent)
    return base or None


# --------------------------------------------------------------------------
# Skor (murni)
# --------------------------------------------------------------------------

def one_sided(x: float, p50: float, scale: float) -> float:
    z = (x - p50) / max(scale, 1e-6)
    return 1.0 if z <= 1 else float(math.exp(-0.5 * (z - 1) ** 2))


def two_sided(x: float, band: dict) -> float:
    """1 di dalam [p10, p90] rujukan; di luar turun halus dengan skala rujukan."""
    lo, hi, sc = band["p10"], band["p90"], max(band["scale"], 1e-6)
    z = (lo - x) / sc if x < lo else ((x - hi) / sc if x > hi else 0.0)
    return float(math.exp(-0.5 * z ** 2))


def syllable_score(f: dict, tpl_n: dict) -> dict:
    """Skor satu suku kata ringan: {n (0..1 | None), dur, en, pitch (komponen), dist (DTW)}."""
    ent = template_for(tpl_n, f["prevTone"])
    out = {"n": None, "dur": None, "en": None, "pitch": None, "dist": None}
    if not ent:
        return out
    comps = []
    if "ldr" in ent:
        out["dur"] = round(one_sided(f["ldr"], ent["ldr"]["p50"], ent["ldr"]["scale"]), 3)
        comps.append(out["dur"])
    if f.get("de") is not None and "de" in ent:
        out["en"] = round(one_sided(f["de"], ent["de"]["p50"], ent["de"]["scale"]), 3)
        comps.append(out["en"])
    if f.get("c") is not None and "c" in ent:
        c = np.asarray(f["c"], dtype=float)
        out["dist"] = round(ta.dtw(c, ent["c"]["mean"]), 2)
        if "level" in ent:  # tinggi rata-rata dan arah (naik/turun) relatif akhir suku kata sebelumnya
            out["pitch"] = round(0.5 * two_sided(float(c.mean()), ent["level"]) + 0.5 * two_sided(float(c[-1] - c[0]), ent["slope"]), 3)
        else:
            p50, p90 = ent["dist"]["p50"], ent["dist"]["p90"]
            d = out["dist"]
            out["pitch"] = round(1.0 if d <= p50 else float(math.exp(-0.5 * ((d - p50) / max(p90 - p50, 1e-3)) ** 2)), 3)
        comps.append(out["pitch"])
    if comps:
        out["n"] = round(float(np.mean(comps)), 3)
    return out


def score_syllables(syl: list[dict], tpl_n: dict) -> dict[int, dict]:
    """{indeks suku kata ringan: skor}. syl: suku kata terukur (tone, d, c, inn)."""
    return {i: {**syllable_score(f, tpl_n), "prev": f["prevTone"]} for i, f in pairs(syl)}


def file_neutral(scores: dict[int, dict], thr: float | None) -> dict:
    """Ringkasan file: jumlah suku kata ringan terukur, skor rata-rata/terendah, bendera."""
    ns = [s["n"] for s in scores.values() if s["n"] is not None]
    if not ns:
        return {"nNeu": 0, "neu": None, "neuMin": None, "neuFlag": False}
    mn = float(min(ns))
    return {"nNeu": len(ns), "neu": round(float(np.mean(ns)), 3), "neuMin": round(mn, 3),
            "neuFlag": bool(thr is not None and mn < thr)}


# --------------------------------------------------------------------------
# Target untuk penyetel (murni)
# --------------------------------------------------------------------------

def neutral_target(prev_end_st: float, cur: np.ndarray, prev_tone: int, tpl_n: dict, strength: float) -> np.ndarray | None:
    """Kontur baru suku kata ringan (st absolut): templat nada ringan (per nada sebelumnya) ditempatkan relatif titik akhir
    suku kata SEBELUMNYA (yang mungkin sudah digeser penyetel), digabung dengan kontur sekarang sebesar strength.
    None bila templat tidak ada (suku kata tidak disentuh)."""
    ent = template_for(tpl_n, prev_tone)
    if not ent or "c" not in ent or len(cur) == 0:
        return None
    m = np.asarray(ent["c"]["mean"], dtype=float)
    u = np.linspace(0, 1, len(cur))
    tgt = prev_end_st + np.interp(u, np.linspace(0, 1, len(m)), m)
    return np.asarray(cur, dtype=float) + strength * (tgt - np.asarray(cur, dtype=float))


def neutral_duration_factor(prev_d: float, cur_d: float, prev_tone: int, tpl_n: dict) -> float:
    """Faktor durasi suku kata ringan: <= 1 (hanya memendekkan) bila rasio durasi di atas p90 rujukan; target = p50."""
    ent = template_for(tpl_n, prev_tone)
    if not ent or not prev_d or not cur_d:
        return 1.0
    ldr = math.log(cur_d / prev_d)
    if ldr <= ent["ldr"]["p90"]:
        return 1.0
    f = math.exp(ent["ldr"]["p50"] - ldr)
    return round(max(DUR_SHORTEN_MIN, min(1.0, f)), 3)


def neutral_gain_db(de: float | None, prev_tone: int, tpl_n: dict) -> float:
    """Pelemahan (dB, <= 0) suku kata ringan bila lebih keras dari p90 rujukan (relatif suku kata sebelumnya); target p50."""
    ent = template_for(tpl_n, prev_tone)
    if de is None or not ent or "de" not in ent or de <= ent["de"]["p90"]:
        return 0.0
    return round(max(GAIN_MIN_DB, ent["de"]["p50"] - de), 2)


# --------------------------------------------------------------------------
# Rujukan -> fitur
# --------------------------------------------------------------------------

def ref_features(rows: list[dict]) -> list[dict]:
    """rows: keluaran tone_templates.rows_from_refs (c_rel relatif penutur, inn, d, pos, rid)."""
    by = defaultdict(list)
    for r in rows:
        by[r["rid"]].append(r)
    out = []
    for rs in by.values():
        rs.sort(key=lambda r: r["pos"])
        syl = [{"tone": r["tone"], "d": r["d"], "c": r["c_rel"], "inn": r.get("inn")} for r in rs]
        out += [f for _, f in pairs(syl)]
    return out


def cmd_build(a):
    import tone_templates as tt

    doc = json.loads(Path(a.refs).read_text(encoding="utf-8"))
    rows, _ = tt.rows_from_refs(doc)
    feats = ref_features(rows)
    tpl_n = build(feats)
    p = Path(a.templates)
    tpl = json.loads(p.read_text(encoding="utf-8"))
    tpl["neutral"] = tpl_n
    p.write_text(json.dumps(tpl, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    log(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "c"} for k, v in tpl_n["byPrev"].items()}, ensure_ascii=False))
    log(f"[neutral] {len(feats)} suku kata ringan rujukan; native {tpl_n.get('native')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build"])
    ap.add_argument("--refs", default=str(DATA / "tone-refs.json"))
    ap.add_argument("--templates", default=str(DATA / "tone-templates.json"))
    a = ap.parse_args()
    cmd_build(a)


if __name__ == "__main__":
    main()
