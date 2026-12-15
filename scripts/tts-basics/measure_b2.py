#!/usr/bin/env python3
"""Task 0c stage B2: alat ukur suara Tahap 0 (tanpa Whisper) + status LOLOS / PERLU TELINGA / SALAH.

Batas status = laporan docs/tasks/task-0c-cek-opus-semua.md ("Cara kerja dan batas"). Claude tidak bisa mendengar:
status hanya ukuran mesin. Dipakai (1) sebagai gerbang file baru di basics.py (make_b2), (2) sebagai laporan.

Ukuran satu file mp3/array (24 kHz mono):
  total        awal bunyi -> akhir bagian bersuara (dtk)
  voiced       panjang bagian bersuara utama (dtk)
  fric         hembusan / desis awal (ms): awal letupan/desis -> awal getaran suara (p t k q c ch j z zh s sh x)
  extra        bunyi bersuara sebelum konsonan awal (ms): puncak pertama kenyaringan < 600 Hz yang dipisah lembah dari
               vokal sebenarnya (bunyi tambahan "5G" sebelum j, dengung sebelum b/d); hanya untuk 1 suku kata
               berawalan konsonan letup/desis
  prevoice     getaran sebelum letupan menurut shape.measure / quality.prevoice_ms (ms)
  contour      21 titik semiton (r3.measure3); fall / rise / earlyRise / endRise / range
  lufs         kenyaringan (hanya bila ada file)

Pakai:  python scripts/tts-basics/measure_b2.py FILE.mp3 [...]        (satu baris per file)
        python scripts/tts-basics/measure_b2.py --site                  (semua file yang dipakai situs, tabel Markdown)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts" / "tts"))

import quality as qa  # noqa: E402
import round3 as r3  # noqa: E402
import shape as sh  # noqa: E402

SR = sh.SR
# Nilai tengah penutur asli (ms), Lingua Libre + audio-cmn (cek Opus); p dari PRD.
FRIC_MEDIAN = {"t": 102, "c": 178, "q": 207, "x": 202, "j": 84, "z": 76, "zh": 108, "s": 177, "sh": 219, "p": 90, "ch": 143, "k": 120}
FRIC_STRICT = {"p", "t", "k", "q", "c", "ch", "j", "z", "zh"}   # di luar 1/2 .. 2,2x = SALAH
FRIC_SOFT = {"s", "sh", "x"}                                      # hanya terlalu pendek = PERLU TELINGA
# Sasaran desis/hembusan file BARU (PRD stage B2 butir 4/5, ms)
FRIC_TARGET = {"j": (60, 95), "z": (60, 95), "zh": (70, 120), "q": (150, 220), "t": (80, 120)}
DUR_RANGE = {1: (0.36, 0.62), 2: (0.44, 0.65), 3: (0.42, 0.72), 4: (0.31, 0.51)}  # contoh kata / soal (dtk)
READING_RANGE = (0.5, 0.85)     # cara baca huruf (py-r*): tempo guru
OBSTRUENT = {"b", "p", "d", "t", "g", "k", "j", "q", "x", "zh", "ch", "sh", "z", "c", "s", "f", "h"}
EXTRA_FAIL_MS = 60              # PRD butir 2(b): bagian bersuara >= 60 ms sebelum konsonan = gagal
EXTRA_WARN_MS = 30
PREVOICE_OK_MS = 20            # b d g: <= 20 ms bersuara sebelum letupan (PRD butir 4)
LUFS_TARGET, LUFS_TOL = -16.0, 1.0

LOLOS, TELINGA, SALAH = "LOLOS", "PERLU TELINGA", "SALAH"
_RANK = {LOLOS: 0, TELINGA: 1, SALAH: 2}


# --------------------------------------------------------------------------
# Ukuran sinyal
# --------------------------------------------------------------------------

def _smooth(a: np.ndarray, n: int = 5) -> np.ndarray:
    return np.convolve(np.pad(a, n // 2, mode="edge"), np.ones(n) / n, mode="valid")


def find_extra(x: np.ndarray, sr: int = SR) -> tuple[float, float] | None:
    """Bunyi bersuara tambahan sebelum konsonan awal: kenyaringan < 600 Hz (10 ms) punya >= 2 puncak (>= puncak - 25 dB)
    yang dipisah lembah >= 3 dB (dan lonjakan letupan/desis setelahnya); hasil (awal puncak pertama, lembah) dalam detik, atau None. Puncak pertama di depan
    letupan/desis = "bunyi tambahan" / dengung; getar di dalam vokal (satu puncak) tidak dihitung."""
    hp = sh.highpass(np.asarray(x, dtype=float), sr, 50.0)
    env = _smooth(sh.frame_db(sh.lowpass(hp, sr, 600.0), sr, hop=0.01, win=0.02))
    top = env.max()
    # puncak lokal di atas top - 25 dB
    peaks = [i for i in range(1, len(env) - 1) if env[i] >= env[i - 1] and env[i] >= env[i + 1] and env[i] >= top - 25]
    merged: list[int] = []
    for i in peaks:
        if merged:
            j = merged[-1]
            valley = env[j:i + 1].min()
            if min(env[j], env[i]) - valley < 3.0:  # lembah tidak cukup dalam: puncak yang sama
                if env[i] > env[j]:
                    merged[-1] = i
                continue
        merged.append(i)
    if len(merged) < 2:
        return None
    a, b = merged[0], merged[1]
    v = a + int(np.argmin(env[a:b + 1]))
    # awal bunyi: telusuri mundur dari puncak pertama selama kenyaringan >= puncak - 15 dB
    s = a
    while s > 0 and env[s - 1] >= env[a] - 15:
        s -= 1
    # puncak pertama harus keras (>= puncak utama - 15 dB) dan bersuara (F0 ada di >= 60 % bingkai): desah/letupan
    # konsonan punya sedikit energi < 600 Hz tetapi tanpa getaran suara
    if env[a] < top - 15:
        return None
    xs, f0 = qa.f0_frames(x, sr)
    sel = (xs >= s * 0.01) & (xs <= v * 0.01)
    if sel.sum() == 0 or np.mean(f0[sel] > 0) < 0.6:
        return None
    # Konsonan awal (letupan/desis, energi > 2 kHz) harus MUNCUL SETELAH puncak pertama; lembah di dalam vokal
    # (dip nada) tidak punya lonjakan itu.
    hf = _smooth(sh.frame_db(sh.highpass(hp, sr, 2000.0), sr, hop=0.01, win=0.02))
    during = np.median(hf[s:max(s + 1, v - 1)])
    after = hf[max(0, v - 3):min(len(hf), v + 8)].max()
    if after - during < 10.0 or (v - s) * 0.01 < 0.03:
        return None
    return s * 0.01, (v + 1) * 0.01


def contour_metrics(c) -> dict:
    """Ukuran bentuk kontur 21 titik (semiton, relatif apa saja): rentang, turun (puncak sebelum titik terendah -> titik
    terendah), naik (titik terendah -> akhir), naik dulu (naik di 40 % awal sebelum turun), naik di 25 % terakhir."""
    c = np.asarray(c, dtype=float)
    if len(c) < 6:
        return {}
    n = len(c)
    i_min = int(np.argmin(c))
    i_max = int(np.argmax(c))
    pre = c[:i_min + 1]
    first = c[:max(2, int(n * 0.4))]
    tail = c[int(n * 0.75):]
    return {
        "range": round(float(np.percentile(c, 95) - np.percentile(c, 5)), 2),
        "span": round(float(c.max() - c.min()), 2),
        "fall": round(float(pre.max() - c.min()), 2),
        "rise": round(float(c[-1] - c.min()), 2),
        "dropToEnd": round(float(c.max() - c[-1]), 2),
        "earlyRise": round(float(first.max() - c[0]), 2),
        "endRise": round(float(tail[-1] - tail.min()), 2),
        "posMin": round(i_min / (n - 1), 2), "posMax": round(i_max / (n - 1), 2),
        "start": round(float(c[0]), 2), "end": round(float(c[-1]), 2),
    }


def syllable_spans(x: np.ndarray, n: int, sr: int = SR) -> list[tuple[float, float]]:
    """Perkiraan batas n suku kata: bagian berbunyi (> puncak - 32 dB) dibagi di n-1 lembah terdalam energi 500-3000 Hz
    (vokal punya formant di pita itu; bunyi sengau m n dan desis h tidak), jarak antar lembah >= 80 ms. Bila lembah kurang,
    dibagi rata. Hasil [(awal, akhir)] detik: awal pertama = awal bunyi, akhir terakhir = akhir bunyi."""
    hp = sh.highpass(np.asarray(x, dtype=float), sr, 50.0)
    tot = sh.frame_db(hp, sr, hop=0.01, win=0.02)
    loud = np.where(tot > tot.max() - 32)[0]
    if len(loud) == 0:
        return []
    i0, i1 = int(loud[0]), int(loud[-1]) + 1
    t0, t1 = i0 * 0.01, i1 * 0.01
    if n <= 1:
        return [(t0, t1)]
    mid = _smooth(sh.frame_db(sh.lowpass(sh.highpass(hp, sr, 500.0), sr, 3000.0), sr, hop=0.01, win=0.02))
    cand = [i for i in range(max(1, i0 + 5), min(len(mid) - 1, i1 - 5)) if mid[i] <= mid[i - 1] and mid[i] <= mid[i + 1]]
    cand.sort(key=lambda i: mid[i])
    cuts: list[int] = []
    for i in cand:
        if all(abs(i - j) >= 8 for j in cuts):
            cuts.append(i)
        if len(cuts) == n - 1:
            break
    if len(cuts) < n - 1:
        cuts = [int(i0 + (i1 - i0) * k / n) for k in range(1, n)]
    cuts.sort()
    edges = [t0] + [c * 0.01 for c in cuts] + [t1]
    return [(edges[k], edges[k + 1]) for k in range(n)]


def word_contours(x: np.ndarray, n: int, sr: int = SR) -> list[dict]:
    """Per suku kata (perkiraan): panjang bersuara (dtk), rentang, kontur ringkas (semiton) dan ukuran bentuk."""
    xs, f0 = qa.f0_frames(x, sr)
    out = []
    for a, b in syllable_spans(x, n, sr):
        sel = (xs >= a) & (xs <= b) & (f0 > 0)
        if sel.sum() < 4:
            out.append({"voiced": 0.0})
            continue
        st = sh.fold_octaves(12 * np.log2(f0[sel]))
        st = np.array([np.median(st[max(0, i - 1):i + 2]) for i in range(len(st))])
        c = np.interp(np.linspace(0, len(st) - 1, 11), np.arange(len(st)), st)
        out.append({"t": [round(a, 3), round(b, 3)], "voiced": round(float(sel.sum() * 0.01), 3),
                    "st": [round(float(v), 1) for v in c], "mean": round(float(np.mean(st)), 2), **contour_metrics(c)})
    return out


def measure(x: np.ndarray, spec: dict, sr: int = SR) -> dict:
    """Ukuran satu suara. spec: {"initial": "j" | "", "tone": 1-4 | None, "n": jumlah suku kata (1)}."""
    n = int(spec.get("n", 1))
    m: dict = {}
    if n > 1:
        m["syllables"] = word_contours(x, n, sr)
        base = r3.measure3(x, sr)
        m["total"] = base.get("total")
        return m
    ini = spec.get("initial", "")
    ex = find_extra(x, sr) if ini in OBSTRUENT else None
    x2 = x
    if ex is not None:
        m["extra"] = round((ex[1] - ex[0]) * 1000)
        x2 = np.array(x, dtype=float)
        x2[:max(0, int((ex[1] - 0.005) * sr))] = 0.0  # ukur konsonan + vokal yang sebenarnya
    else:
        m["extra"] = 0
    base = r3.measure3(x2, sr)
    if not base.get("voicedSec"):
        return {**m, "voiced": 0.0}
    m.update({k: base.get(k) for k in ("total", "single", "click")})
    m["voiced"] = base["voicedSec"]
    m["fric"] = round(1000 * (base.get("vot") or 0.0))
    m["prevoice"] = qa.prevoice_ms(x2, sr)
    m["peaks"] = base.get("peaks")
    if base.get("contourSt"):
        m["contour"] = [round(float(v), 1) for v in base["contourSt"]]
        m.update({"c_" + k: v for k, v in contour_metrics(base["contourSt"]).items()})
    m["extraSpan"] = None if ex is None else [round(ex[0], 3), round(ex[1], 3)]
    return m


def measure_file(path: Path, spec: dict, lufs: bool = True) -> dict:
    m = measure(sh.load_mono(path), spec)
    if lufs:
        import make_samples as ms

        try:
            m["lufs"] = round(ms.file_lufs(path), 2)
        except Exception:  # noqa: BLE001
            m["lufs"] = None
    return m


# --------------------------------------------------------------------------
# Status
# --------------------------------------------------------------------------

def _worse(a: str, b: str) -> str:
    return a if _RANK[a] >= _RANK[b] else b


def fric_status(ini: str, ms_val: float) -> tuple[str, str | None]:
    med = FRIC_MEDIAN.get(ini)
    if med is None:
        return LOLOS, None
    if ini in FRIC_STRICT:
        if ms_val < 0.5 * med or ms_val > 2.2 * med:
            return SALAH, f"hembusan/desis {ini} {ms_val:.0f} ms (asli ±{med}; batas {0.5 * med:.0f}-{2.2 * med:.0f})"
        return LOLOS, None
    if ms_val < 0.5 * med:
        return TELINGA, f"desis {ini} pendek {ms_val:.0f} ms (asli ±{med})"
    return LOLOS, None


def tone_status(tone: int, m: dict) -> tuple[str, list[str]]:
    why: list[str] = []
    st = LOLOS
    if tone == 1:
        r = m.get("c_range")
        if r is None:
            return TELINGA, ["kontur tidak terukur"]
        if r > 3.5:
            st, why = SALAH, [f"nada 1 tidak datar ({r} st)"]
        elif r > 2.2:
            st, why = TELINGA, [f"nada 1 kurang datar ({r} st)"]
    elif tone == 2:
        r = m.get("c_rise")
        if r is None:
            return TELINGA, ["kontur tidak terukur"]
        if r < 2.5:
            st, why = SALAH, [f"nada 2 hampir tidak naik ({r} st)"]
        elif r < 4.5:
            st, why = TELINGA, [f"naikan nada 2 lemah ({r} st)"]
    elif tone == 3:
        f = m.get("c_fall")
        if f is None:
            return TELINGA, ["kontur tidak terukur"]
        if f < 2.0:
            st, why = SALAH, [f"nada 3 hampir datar ({f} st)"]
        elif f < 3.5:
            st, why = TELINGA, [f"nada 3 lemah ({f} st)"]
    elif tone == 4:
        d = m.get("c_dropToEnd")
        if d is None:
            return TELINGA, ["kontur tidak terukur"]
        if d < 3.5:
            st, why = SALAH, [f"nada 4 kurang turun ({d} st)"]
        elif d < 5.0:
            st, why = TELINGA, [f"nada 4 turun {d} st"]
        e = m.get("c_earlyRise", 0)
        if e is not None and e >= 3.0:
            st, why = _worse(st, TELINGA), why + [f"naik dulu {e} st sebelum turun"]
    return st, why


def status(m: dict, spec: dict, reading: bool = False) -> tuple[str, list[str]]:
    """(status, alasan). reading=True: cara baca huruf (tempo guru)."""
    if not m.get("voiced") and not m.get("syllables"):
        return SALAH, ["tidak ada bagian bersuara"]
    if spec.get("n", 1) > 1:
        return LOLOS, []  # kata: bentuk per suku kata dinilai di make_b2 (arah) / manual
    ini, tone = spec.get("initial", ""), spec.get("tone")
    st, why = LOLOS, []
    ex = m.get("extra", 0)
    if ex >= EXTRA_FAIL_MS:
        st, why = SALAH, [f"bunyi bersuara {ex} ms sebelum konsonan"]
    elif ex >= EXTRA_WARN_MS:
        st, why = TELINGA, [f"bunyi bersuara {ex} ms sebelum konsonan"]
    if ini in ("b", "d", "g") and m.get("prevoice", 0) > PREVOICE_OK_MS:
        s2 = SALAH if m["prevoice"] > EXTRA_FAIL_MS else TELINGA
        st, why = _worse(st, s2), why + [f"dengung {m['prevoice']:.0f} ms sebelum {ini}"]
    if ini and m.get("fric") is not None:
        s2, w2 = fric_status(ini, m["fric"])
        if w2:
            st, why = _worse(st, s2), why + [w2]
    if tone:
        s2, w2 = tone_status(tone, m)
        st, why = _worse(st, s2), why + w2
    tot = m.get("total")
    if tot:
        lo, hi = READING_RANGE if reading else DUR_RANGE.get(tone or 1, (0.36, 0.62))
        if tot < 0.75 * lo or tot > 1.6 * hi:
            st, why = _worse(st, SALAH), why + [f"panjang {tot:.2f} dtk di luar {lo}-{hi}"]
        elif tot < lo * 0.9 or tot > hi * 1.1:
            st, why = _worse(st, TELINGA), why + [f"panjang {tot:.2f} dtk (batas {lo}-{hi})"]
    return st, why


# --------------------------------------------------------------------------
# Laporan situs
# --------------------------------------------------------------------------

def spec_for(audio_id: str, hanzi: str, pinyin: str) -> dict:
    """Spesifikasi ukur dari id + pinyin: kata = lebih dari satu huruf Han."""
    import re

    n = len(re.findall(r"[㐀-鿿]", hanzi))
    if n != 1:
        return {"n": n, "initial": "", "tone": None}
    ini, fin, tone = sh.split_pinyin(pinyin)
    return {"n": 1, "initial": ini, "final": fin, "tone": tone if tone in (1, 2, 3, 4) else None}


def site_items() -> list[dict]:
    """Semua file yang dipakai situs Tahap 0 (basics.json tanpa `review`), unik per audioId, urut kemunculan."""
    data = json.loads((ROOT / "data" / "basics" / "basics.json").read_text(encoding="utf-8"))
    data.pop("review", None)
    seen: dict[str, dict] = {}

    def walk(n):
        if isinstance(n, dict):
            if "audioId" in n and n["audioId"] not in seen:
                seen[n["audioId"]] = {"audioId": n["audioId"], "hanzi": n.get("hanzi", ""), "pinyin": n.get("pinyin", "")}
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)

    walk(data)
    return list(seen.values())


def main(argv: list[str]) -> int:
    audio = ROOT / "public" / "audio" / "basics"
    if argv and argv[0] == "--site":
        man = json.loads((audio / "manifest.json").read_text(encoding="utf-8"))["files"]
        rows = []
        for it in site_items():
            f = man.get(it["audioId"])
            if not f:
                continue
            spec = spec_for(it["audioId"], it["hanzi"], it["pinyin"])
            p = audio / f["path"]
            m = measure_file(p, spec)
            reading = it["audioId"].startswith("py-r") and not it["audioId"].startswith("py-r3-f")
            st, why = status(m, spec, reading)
            rows.append({"id": it["audioId"], "hanzi": it["hanzi"], "pinyin": it["pinyin"], "spec": spec, "m": m,
                         "status": st, "why": why})
        if len(argv) > 1 and argv[1] == "--json":
            print(json.dumps(rows, ensure_ascii=False, indent=1))
        else:
            for r in rows:
                m = r["m"]
                print(f"| `{r['id']}` | {r['hanzi']} {r['pinyin']} | {r['status']} | extra {m.get('extra')} ms | desis {m.get('fric')} ms | "
                      f"{m.get('total')} dtk | {'; '.join(r['why'])} |")
        return 0
    for a in argv:
        p = Path(a)
        stem = p.stem
        man = json.loads((audio / "manifest.json").read_text(encoding="utf-8"))["files"]
        f = man.get(stem, {})
        spec = spec_for(stem, f.get("hanzi", "x"), f.get("pinyin", "ma"))
        m = measure_file(p, spec)
        st, why = status(m, spec, stem.startswith("py-r"))
        print(stem, st, {k: v for k, v in m.items() if k not in ("contour", "syllables")}, why)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
