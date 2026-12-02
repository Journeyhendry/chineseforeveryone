"""Task 0b ronde 2: ukuran "kealamian" satu suku kata (diagnosa + cek file baru).

Dipakai oleh basics.py (cek tn3-* / py-r2-*) dan report_0b2.py (diagnosa sebelum/sesudah). Murni numpy + Praat
(praat-parselmouth), jadi bisa dites dengan bunyi sintetis tanpa model (test_quality.py).

Ukuran per file:
  - kontur F0 tiap 10 ms pada bagian bersuara utama (semiton) + 11 titik (0 %, 10 %, ... 100 %);
  - kehalusan kontur: lompatan terbesar antar bingkai 10 ms (st), jumlah lompatan > 1 st, kekasaran (RMS selisih
    kedua, st), jumlah putus suara di tengah bagian bersuara (retak);
  - jitter (local, %), shimmer (local, %), HNR (dB) bagian tengah vokal: tanda suara "mesin"/kasar;
  - formant F1/F2 (Hz) di 25 %, 50 %, 80 % bagian bersuara: vokal i yang bergeser ke "ie/ye" terlihat dari F1 yang
    naik dan F2 yang turun di akhir;
  - getaran sebelum letupan (ms): energi lolos-rendah bersuara sebelum letupan b/z (dengung "mb", "nz");
  - jumlah suku kata (shape.measure: bagian bersuara + puncak kenyaringan).
"""
from __future__ import annotations

import numpy as np

import shape as sh

STEP = 0.01


def f0_frames(x: np.ndarray, sr: int = sh.SR, floor: float = 75.0, ceil: float = 600.0):
    """(waktu, F0 Hz; 0 = tak bersuara) tiap 10 ms (Praat autokorelasi)."""
    import parselmouth

    snd = parselmouth.Sound(np.asarray(x, dtype=float), sampling_frequency=sr)
    p = snd.to_pitch_ac(time_step=STEP, pitch_floor=floor, pitch_ceiling=ceil)
    return np.asarray(p.xs(), dtype=float), np.asarray(p.selected_array["frequency"], dtype=float)


def main_span(x: np.ndarray, sr: int = sh.SR) -> tuple[float, float, np.ndarray, np.ndarray] | None:
    """(awal, akhir, waktu bingkai, F0) bagian bersuara utama (celah <= 3 bingkai disambung)."""
    xs, f0 = f0_frames(x, sr)
    r = sh.main_run(f0, gap=3)
    if r is None:
        return None
    a, b = r
    return float(xs[a]), float(xs[b - 1]), xs[a:b], f0[a:b]


def contour(x: np.ndarray, sr: int = sh.SR) -> dict:
    """Kontur semiton (relatif median) + ukuran kehalusan. Bingkai tak bersuara di tengah dihitung sebagai retak."""
    s = main_span(x, sr)
    if s is None:
        return {"ok": False}
    t0, t1, ts, f0 = s
    voiced = f0 > 0
    # potongan bersuara berurutan; potongan < 3 bingkai (blip di dalam desis/letupan) diabaikan
    runs, i = [], 0
    while i < len(voiced):
        if not voiced[i]:
            i += 1
            continue
        j = i
        while j < len(voiced) and voiced[j]:
            j += 1
        if j - i >= 3:
            runs.append((i, j))
        i = j
    if not runs:
        return {"ok": False}
    breaks = len(runs) - 1
    keep = np.zeros(len(voiced), dtype=bool)
    for a, b in runs:
        keep[a:b] = True
    st = sh.fold_octaves(12 * np.log2(f0[keep]))
    tv = ts[keep]
    t0, t1 = float(ts[runs[0][0]]), float(ts[runs[-1][1] - 1])
    med = float(np.median(st))
    # lompatan hanya antar bingkai yang bersebelahan di dalam satu potongan
    seg_id = np.concatenate([np.full(b - a, k) for k, (a, b) in enumerate(runs)])
    d1 = np.diff(st)[np.diff(seg_id) == 0]
    d2 = np.diff(st, 2) if len(st) > 2 else np.array([0.0])
    pos = np.linspace(0, 1, 11)
    rel = (tv - tv[0]) / max(1e-9, tv[-1] - tv[0])
    pts = np.interp(pos, rel, st - med)
    return {
        "ok": True, "start": round(t0, 3), "end": round(t1, 3), "voicedSec": round(t1 - t0 + STEP, 3),
        "medianHz": round(float(2 ** (med / 12)), 1),
        "points": [round(float(v), 2) for v in pts],
        "span": round(float(st.max() - st.min()), 2),
        "maxJump": round(float(np.abs(d1).max()) if len(d1) else 0.0, 2),
        "jumps1": int(np.sum(np.abs(d1) > 1.0)),
        "rough": round(float(np.sqrt(np.mean(d2 ** 2))), 3),
        "breaks": breaks,
    }


def voice_quality(x: np.ndarray, sr: int = sh.SR, t0: float | None = None, t1: float | None = None) -> dict:
    """Jitter local (%), shimmer local (%), HNR (dB) di 20-85 % bagian bersuara utama."""
    import parselmouth
    from parselmouth.praat import call

    if t0 is None or t1 is None:
        s = main_span(x, sr)
        if s is None:
            return {}
        t0, t1 = s[0], s[1]
    a, b = t0 + 0.2 * (t1 - t0), t0 + 0.85 * (t1 - t0)
    snd = parselmouth.Sound(np.asarray(x, dtype=float), sampling_frequency=sr)
    part = snd.extract_part(from_time=a, to_time=b, preserve_times=True)
    pp = call(part, "To PointProcess (periodic, cc)", 75, 600)
    jit = call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
    shim = call([part, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
    harm = call(part, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0)
    hnr = call(harm, "Get mean", 0, 0)
    f = lambda v, k=100: None if v is None or not np.isfinite(v) else round(float(v) * k, 2)  # noqa: E731
    return {"jitter": f(jit), "shimmer": f(shim), "hnr": f(hnr, 1)}


def formant_settings(vowel: str) -> tuple[int, float]:
    """(jumlah formant, plafon Hz) Burg. i perempuan: F2/F3 ~3000-3500 Hz -> 4 formant di bawah 6500 Hz
    (dengan 5/5500 Praat menaruh "F2" palsu di ~1300 Hz); vokal lain 5/5500 (anjuran Praat untuk perempuan)."""
    return (4, 6500.0) if vowel == "i" else (5, 5500.0)


def formants(x: np.ndarray, sr: int = sh.SR, t0: float | None = None, t1: float | None = None,
             vowel: str = "a") -> dict:
    """F1/F2 (Hz, Burg) median di sekitar 25 %, 50 %, 80 % bagian bersuara utama (jendela +-5 %)."""
    import parselmouth
    from parselmouth.praat import call

    if t0 is None or t1 is None:
        s = main_span(x, sr)
        if s is None:
            return {}
        t0, t1 = s[0], s[1]
    snd = parselmouth.Sound(np.asarray(x, dtype=float), sampling_frequency=sr)
    nf, ceil = formant_settings(vowel)
    fm = call(snd, "To Formant (burg)", 0.005, nf, ceil, 0.025, 50)
    out = {}
    for name, p in (("p25", 0.25), ("p50", 0.5), ("p80", 0.8)):
        vals = {1: [], 2: []}
        for q in np.linspace(p - 0.05, p + 0.05, 7):
            t = t0 + q * (t1 - t0)
            for k in (1, 2):
                v = call(fm, "Get value at time", k, t, "hertz", "Linear")
                if v == v:  # bukan NaN
                    vals[k].append(v)
        out[name] = [round(float(np.median(vals[1]))) if vals[1] else None,
                     round(float(np.median(vals[2]))) if vals[2] else None]
    return out


def prevoice_ms(x: np.ndarray, sr: int = sh.SR) -> float:
    """Lama getaran suara (ms) sebelum letupan/desis: bingkai 1 ms lolos-rendah (< 600 Hz) yang keras (> puncak - 35 dB)
    di antara awal bunyi dan letupan (shape.measure). 0 = bersih."""
    m = sh.measure(x, sr)
    if not m.get("voicedSec"):
        return 0.0
    y = sh.highpass(np.asarray(x, dtype=float), sr, 50.0)
    lf = sh.frame_db(sh.lowpass(y, sr, 600.0), sr)
    i0, i1 = int(m["soundStart"] * 1000), int(m["burst"] * 1000) - 2
    if i1 <= i0:
        return 0.0
    return float(np.sum(lf[i0:i1] > lf.max() - 35))


def analyse(x: np.ndarray, sr: int = sh.SR, vowel: str = "a") -> dict:
    """Semua ukuran di atas untuk satu file (`vowel` = vokal inti, untuk setelan formant)."""
    m = sh.measure(x, sr)
    c = contour(x, sr)
    out = {
        "syllables": m.get("peaks"), "voicedRuns": m.get("voicedRuns"), "single": sh.single_syllable(m),
        "fileSec": m.get("fileSec"), "voicedSec": m.get("voicedSec"), "vot": m.get("vot"),
        "prevoiced": m.get("prevoiced"), "prevoiceMs": prevoice_ms(x, sr), "click": sh.clicks(x),
        "contour": c,
    }
    if c.get("ok"):
        out["quality"] = voice_quality(x, sr, c["start"], c["end"])
        out["formants"] = formants(x, sr, c["start"], c["end"], vowel)
    return out


def formant_distance(a: dict, b: dict, key: str = "p50") -> float | None:
    """Jarak vokal (Bark) antara dua hasil formants() di titik `key`: dipakai untuk 'vokal dekat rekaman asli'
    (beda penutur tetap ada, jadi dibandingkan juga dengan file P3 lain yang lolos telinga)."""
    def bark(f):
        return 13 * np.arctan(0.00076 * f) + 3.5 * np.arctan((f / 7500) ** 2)
    pa, pb = (a or {}).get(key), (b or {}).get(key)
    if not pa or not pb or None in pa or None in pb:
        return None
    if max(pa[0], pb[0]) > 1300 or max(pa[1], pb[1]) > 3800:  # pelacak formant kacau (suara serak/lemah): tidak andal
        return None
    return round(float(np.hypot(bark(pa[0]) - bark(pb[0]), bark(pa[1]) - bark(pb[1]))), 2)
