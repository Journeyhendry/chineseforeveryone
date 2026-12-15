"""Task 0c stage B2: alat penyunting sinyal untuk memperbaiki suara Tahap 0 yang angkanya SALAH (measure_b2.py).

Semua operasi bekerja pada suara P3 yang sudah ada / baru disintesis (tidak ada suara asli di sini):
  remove_extra   buang bunyi bersuara tambahan / dengung sebelum konsonan awal (terdengar 2 suku kata)
  donor_noise    ganti hembusan/desis awal dengan derau suku kata P3 lain (letak artikulasi sama), panjang diatur
  pitch_shape    pasang kontur nada pada bagian bersuara (PSOLA), per rentang waktu (untuk kata: per suku kata)
Dipakai make_b2 di basics.py; tes sintetis di test_b2.py.
"""
from __future__ import annotations

import numpy as np

import measure_b2 as mb
import round2 as r2
import round3 as r3
import shape as sh

SR = sh.SR
# Tinggi total sasaran contoh kata (dtk) per nada: keputusan pemilik 2026-12-09 (nada 1 ~0,45, 2 ~0,52, 3 ~0,60, 4 ~0,40)
TOTAL_TARGET = {1: 0.46, 2: 0.53, 3: 0.58, 4: 0.40}
# Sasaran hembusan/desis (ms) bila file baru perlu diatur; tengah rentang PRD (mb.FRIC_TARGET)
FRIC_GOAL = {k: (lo + hi) / 2 for k, (lo, hi) in mb.FRIC_TARGET.items()}
# Letak artikulasi: derau donor harus dari awalan P3 yang sama tempatnya (id file bunyi huruf yang sudah ada)
DONORS = {
    "j": ["py-r-q", "py-r-x"], "q": ["py-r-q", "py-r-x"], "x": ["py-r-x", "py-r-q"],
    "zh": ["py-r-ch", "py-r-sh"], "ch": ["py-r-ch", "py-r-sh"], "sh": ["py-r-sh", "py-r-ch"],
    "z": ["py-r3-z", "py-r3-c", "py-r-s"], "c": ["py-r3-c", "py-r3-z"], "s": ["py-r-s", "py-r3-c"],
    "t": ["py-r-t", "py-r-k"], "p": ["py-r-p", "py-r-t"], "k": ["py-r-k", "py-r-t"],
}


def consonant_onset(x: np.ndarray, extra_end: float, sr: int = SR) -> float:
    """Awal letupan/desis konsonan sebenarnya (detik) di sekitar akhir bunyi tambahan: lonjakan tercepat energi > 2 kHz
    (selisih 8 ms, resolusi 1 ms) di antara 60 ms sebelum dan 40 ms setelah lembah."""
    hp = sh.highpass(np.asarray(x, dtype=float), sr, 50.0)
    hf = sh.frame_db(sh.highpass(hp, sr, 2000.0), sr, hop=0.001, win=0.004)
    v = int(extra_end * 1000)
    lo, hi = max(5, v - 60), min(len(hf) - 6, v + 40)
    if hi <= lo:
        return extra_end
    d = [hf[t + 4] - hf[t - 4] for t in range(lo, hi)]
    return (lo + int(np.argmax(d))) / 1000.0


def remove_extra(x: np.ndarray, sr: int = SR, lead: float = 0.004, fade: float = 0.003) -> tuple[np.ndarray, dict]:
    """Bunyi bersuara tambahan (mb.find_extra) dibuang: semua sebelum konsonan sebenarnya jadi senyap, konsonan dimasukkan
    dengan pudar `fade`. Tanpa bunyi tambahan: tidak berubah."""
    ex = mb.find_extra(x, sr)
    if ex is None:
        return np.asarray(x, dtype=float), {"extraRemoved": 0}
    t = consonant_onset(x, ex[1], sr)
    y = np.array(x, dtype=float)
    c, f = max(1, int((t - lead) * sr)), int(fade * sr)
    y[:c] = 0.0
    y[c:c + f] *= np.linspace(0.0, 1.0, f)
    return y, {"extraRemoved": round((ex[1] - ex[0]) * 1000), "consonantAt": round(t, 3)}


def noise_span(x: np.ndarray, sr: int = SR) -> tuple[float, float] | None:
    """(awal letupan/desis, awal getaran suara) detik menurut shape.measure; None bila tidak ada."""
    m = sh.measure(x, sr)
    if not m.get("voicedSec"):
        return None
    return m["burst"], m["voicedStart"]


def donor_noise(x: np.ndarray, donor: np.ndarray, target_ms: float, sr: int = SR, fade: float = 0.006,
                gain_db: float = 0.0) -> tuple[np.ndarray, dict]:
    """Konsonan awal x (awal bunyi -> awal getaran suara) diganti derau donor (donor: awal bunyi -> awal getaran suara),
    derau donor diatur ke `target_ms` (round3.retime_noise: tepi tetap, tengah diisi/dipotong), disambung ke vokal x
    (shape.splice_cv, silang `fade`). Tinggi vokal tidak berubah."""
    md, mx = sh.measure(donor, sr), sh.measure(x, sr)
    if not md.get("voicedSec") or not mx.get("voicedSec"):
        raise RuntimeError("tidak ada bagian bersuara")
    d = np.asarray(donor, dtype=float)
    t0, t1 = md["burst"], md["voicedStart"]
    if t1 - t0 < 0.02:
        raise ValueError("derau donor < 20 ms")
    d = r3.retime_noise(d, t0, t1, target_ms / 1000.0, sr, edge=(0.012, 0.010)) if abs((t1 - t0) * 1000 - target_ms) > 3 else d
    md2 = sh.measure(d, sr)
    cons = d[:int(md2["voicedStart"] * sr)].copy()
    if gain_db:
        cons *= 10 ** (gain_db / 20)
    vowel = np.asarray(x, dtype=float)
    onset = int(mx["voicedStart"] * sr)
    f = int(fade * sr)
    if len(cons) < 2 * f or len(vowel) - onset < 2 * f:
        raise ValueError("bagian terlalu pendek")
    head, tail = cons, vowel[onset:]
    w = np.linspace(0.0, 1.0, f)
    y = np.concatenate([head[:-f], head[-f:] * (1 - w) + tail[:f] * w, tail[f:]])
    return y, {"donorNoiseMs": round(1000 * (md2["voicedStart"] - md2["burst"])), "noiseTargetMs": round(target_ms)}


def set_noise(x: np.ndarray, target_ms: float, sr: int = SR) -> tuple[np.ndarray, dict]:
    """Derau awal file sendiri diatur ke `target_ms` (tepi 4/6 ms supaya derau pendek 20-40 ms bisa diisi ulang)."""
    sp = noise_span(x, sr)
    if sp is None:
        raise RuntimeError("tidak ada bagian bersuara")
    t0, t1 = sp
    if t1 - t0 < 0.018:
        raise ValueError(f"derau {1000 * (t1 - t0):.0f} ms terlalu pendek untuk diisi ulang")
    y = r3.retime_noise(np.asarray(x, dtype=float), t0, t1, target_ms / 1000.0, sr, edge=(0.006, 0.008))
    return y, {"noiseBeforeMs": round(1000 * (t1 - t0)), "noiseTargetMs": round(target_ms)}


# --------------------------------------------------------------------------
# Kontur nada
# --------------------------------------------------------------------------

def f0_semitones(x: np.ndarray, sr: int = SR, floor: float = 75.0, ceil: float = 600.0):
    """(waktu, semiton F0 yang sudah dilipat oktafnya, bersuara?) tiap 10 ms."""
    import quality as qa

    xs, f0 = qa.f0_frames(x, sr, floor, ceil)
    v = f0 > 0
    st = np.zeros(len(f0))
    st[v] = 12 * np.log2(f0[v])
    return xs, st, v


def pitch_shape(x: np.ndarray, spans: list[tuple[float, float, list[tuple[float, float]]]], sr: int = SR) -> np.ndarray:
    """Pasang kontur nada baru pada rentang waktu tertentu (PSOLA Praat, durasi tetap). `spans` = [(t0, t1, titik)],
    titik = [(posisi 0..1, semiton absolut)]. Bingkai bersuara di luar rentang tetap memakai nada aslinya."""
    import parselmouth
    from parselmouth.praat import call

    x = np.asarray(x, dtype=float)
    xs, st, v = f0_semitones(x, sr)
    new = st.copy()
    for t0, t1, pts in spans:
        sel = (xs >= t0) & (xs <= t1) & v
        if sel.sum() < 3:
            continue
        px, pv = zip(*pts)
        pos = (xs[sel] - t0) / max(1e-6, (t1 - t0))
        new[sel] = r2.pchip(px, pv, np.clip(pos, px[0], px[-1])) if len(px) > 2 else np.interp(pos, px, pv)
    snd = parselmouth.Sound(x, sampling_frequency=sr)
    manip = call(snd, "To Manipulation", 0.01, 75, 600)
    tier = call(manip, "Extract pitch tier")
    call(tier, "Remove points between", snd.xmin, snd.xmax)
    for t, s_, ok in zip(xs, new, v):
        if ok:
            call(tier, "Add point", float(t), float(2 ** (s_ / 12)))
    call([tier, manip], "Replace pitch tier")
    out = call(manip, "Get resynthesis (overlap-add)")
    y = np.asarray(out.values[0], dtype=float)
    # bagian tak bersuara (letupan, desis) diambil persis dari aslinya
    n = min(len(x), len(y))
    keep = np.ones(n, dtype=bool)
    for t, ok in zip(xs, v):
        if ok:
            keep[max(0, int((t - 0.006) * sr)):min(n, int((t + 0.006) * sr))] = False
    z = np.array(y[:n])
    z[keep] = x[:n][keep]
    # silang pendek di tepi bagian bersuara supaya tidak ada klik
    fade = int(0.003 * sr)
    edges = np.where(np.diff(keep.astype(int)) != 0)[0]
    for e in edges:
        a, b = max(0, e - fade), min(n, e + fade)
        w = np.linspace(0, 1, b - a)
        z[a:b] = x[:n][a:b] * (1 - w) + y[:n][a:b] * w if keep[e] else y[:n][a:b] * (1 - w) + x[:n][a:b] * w
    return z


def tone_points(tone: int, mid: float, span: float = 1.0) -> list[tuple[float, float]]:
    """Kontur nada contoh kata (semiton absolut di sekitar `mid`), diperkecil/diperbesar `span` (1 = penutur asli ±6-8 st).
    1 datar; 2 turun sedikit lalu naik; 3 turun lalu naik sedikit; 4 jatuh."""
    if tone == 1:
        return [(0.0, mid + 0.8), (1.0, mid + 0.8)]
    if tone == 2:
        return [(0.0, mid - 2.0 * span), (0.25, mid - 2.4 * span), (0.55, mid - 1.0 * span), (0.8, mid + 2.6 * span), (1.0, mid + 4.5 * span)]
    if tone == 3:
        return [(0.0, mid + 0.4 * span), (0.2, mid - 1.2 * span), (0.5, mid - 4.6 * span), (0.75, mid - 4.4 * span), (1.0, mid - 1.0 * span)]
    return [(0.0, mid + 3.4 * span), (0.1, mid + 3.2 * span), (0.5, mid - 0.6 * span), (1.0, mid - 5.0 * span)]


def voiced_span(x: np.ndarray, sr: int = SR) -> tuple[float, float] | None:
    s = sh.measure(x, sr)
    if not s.get("voicedSec"):
        return None
    return s["voicedStart"], s["voicedEnd"]


def reshape_syllable(x: np.ndarray, tone: int, ref: tuple[float, float], span: float = 1.0, sr: int = SR) -> np.ndarray:
    """Nada satu suku kata dipasang pada seluruh bagian bersuara utama (bagian sampai akhir bersuara, tanpa hold datar)."""
    vs = voiced_span(x, sr)
    if vs is None:
        raise RuntimeError("tidak ada bagian bersuara")
    mid = (ref[0] + ref[1]) / 2
    return pitch_shape(x, [(vs[0], vs[1], tone_points(tone, mid, span))], sr)


# --------------------------------------------------------------------------
# Kata (2-3 suku kata): durasi per suku kata + nada per suku kata
# --------------------------------------------------------------------------

def stretch_spans(x: np.ndarray, spans: list[tuple[float, float, float]], sr: int = SR, ramp: float = 0.012) -> np.ndarray:
    """Panjang per rentang diubah faktor k (>1 = lebih panjang) dengan duration tier PSOLA; di luar rentang tetap."""
    pts: list[tuple[float, float]] = [(0.0, 1.0)]
    for t0, t1, k in sorted(spans):
        pts += [(max(pts[-1][0] + 1e-4, t0 - ramp), 1.0), (t0, k), (t1, k), (t1 + ramp, 1.0)]
    pts.append((max(pts[-1][0] + 1e-3, len(x) / sr), 1.0))
    return sh.manipulate(np.asarray(x, dtype=float), sr, pts)


def low_points(mid: float, a: float, b: float) -> list[tuple[float, float]]:
    """Kontur sederhana dari mid+a ke mid+b (nada ringan / nada 3 setengah)."""
    return [(0.0, mid + a), (1.0, mid + b)]


# Suntingan kata: per suku kata (tone: 'rise' 'fall' 'half3' 'full3' 'neutral' 'keep') + panjang sasaran bersuara (dtk) atau None
WORD_EDITS: dict[str, list[dict]] = {
    "nimenhao": [{"tone": "half3"}, {"tone": "neutral", "max": 0.12}, {"tone": "full3", "min": 0.16}],
    "zaoshanghao": [{"tone": "half3"}, {"tone": "neutral", "max": 0.14}, {"tone": "full3"}],
    "haoma": [{"tone": "half3"}, {"tone": "neutral", "max": 0.12}],
    "buyao": [{"tone": "rise"}, {"tone": "fall"}],
    "yinian": [{"tone": "keep"}, {"tone": "rise"}],
}


def word_tone_points(kind: str, mid: float, span: float = 1.0) -> list[tuple[float, float]]:
    if kind == "rise":
        return [(0.0, mid - 2.2 * span), (0.3, mid - 2.0 * span), (0.75, mid + 1.8 * span), (1.0, mid + 3.0 * span)]
    if kind == "fall":
        return [(0.0, mid + 3.0 * span), (1.0, mid - 3.5 * span)]
    if kind == "half3":
        return [(0.0, mid + 0.0), (0.4, mid - 2.6 * span), (1.0, mid - 4.0 * span)]
    if kind == "full3":
        return [(0.0, mid - 1.0 * span), (0.35, mid - 4.4 * span), (0.7, mid - 4.6 * span), (1.0, mid - 1.8 * span)]
    return [(0.0, mid - 3.6 * span), (1.0, mid - 4.2 * span)]  # neutral


def edit_word(x: np.ndarray, word: str, ref: tuple[float, float], span: float = 1.0, lengths: bool = True,
              sr: int = SR) -> tuple[np.ndarray, dict]:
    """Kata: panjang suku kata ringan dipendekkan / suku kata nada 3 akhir dipanjangkan (bila diminta), lalu nada tiap suku
    kata dipasang (WORD_EDITS). Batas suku kata = perkiraan dari lembah kenyaringan (measure_b2.syllable_spans)."""
    plan = WORD_EDITS[word]
    mid = (ref[0] + ref[1]) / 2
    y = np.asarray(x, dtype=float)
    info: dict = {"spansBefore": []}
    spans = mb.syllable_spans(y, len(plan), sr)
    if len(spans) != len(plan):
        raise RuntimeError("batas suku kata tidak ditemukan")
    info["spansBefore"] = [[round(a, 3), round(b, 3)] for a, b in spans]
    if lengths:
        ks = []
        for (a, b), p in zip(spans, plan):
            d = b - a
            k = 1.0
            if p.get("max") and d > p["max"]:
                k = max(0.5, p["max"] / d)
            if p.get("min") and d < p["min"]:
                k = min(2.2, p["min"] / d)
            if abs(k - 1) > 0.05:
                ks.append((a, b, k))
        if ks:
            y = stretch_spans(y, ks, sr)
            spans = mb.syllable_spans(y, len(plan), sr)
            info["stretch"] = [[round(a, 3), round(b, 3), round(k, 2)] for a, b, k in ks]
    sp = [(a, b, word_tone_points(p["tone"], mid, span)) for (a, b), p in zip(spans, plan) if p["tone"] != "keep"]
    y = pitch_shape(y, sp, sr)
    return y, info


# --------------------------------------------------------------------------
# Daftar butir stage B2 (PRD docs/tasks/task-0c.md "Stage B2 · rencana kerja")
# --------------------------------------------------------------------------

B2_PREFIX = "b2-"
GROUP_INSTALL, GROUP_R6 = "install", "ronde6"
# desis/hembusan sasaran (ms) bila tidak ada di mb.FRIC_TARGET (ch s sh x: tengah antara 1/2 dan 1x nilai asli)
FRIC_GOAL_EXTRA = {"ch": 120.0, "s": 130.0, "sh": 150.0, "x": 150.0}


def fric_goal(ini: str) -> float | None:
    return FRIC_GOAL.get(ini) or FRIC_GOAL_EXTRA.get(ini)


def _s(old, group, bases=None, role="example", tone_fix=False, word=None, goal=None, note=""):
    return {"old": old, "group": group, "bases": bases or [old], "role": role, "tone_fix": tone_fix, "word": word,
            "goal": goal, "note": note}


# id baru -> keterangan. role: example (contoh kata), reading (cara baca huruf, tempo guru), word (kata 2-3 suku kata)
SPECS: dict[str, dict] = {
    # --- dipasang bila lolos gerbang + status alat ukur LOLOS (butir 4) ---
    "b2-py-i-j": _s("py-i-j", GROUP_INSTALL, ["py-i-j", "rd-ji1-673a"], note="bunyi tambahan + desis j"),
    "b2-py-i-x": _s("py-i-x", GROUP_INSTALL, note="bunyi tambahan"),
    "b2-py-i-sh": _s("py-i-sh", GROUP_INSTALL, note="bunyi tambahan"),
    "b2-py-f-en": _s("py-f-en", GROUP_INSTALL, tone_fix=True, note="bunyi tambahan + nada 3 lemah"),
    "b2-py-f-in": _s("py-f-in", GROUP_INSTALL, note="bunyi tambahan"),
    "b2-rd-chi1-5403": _s("rd-chi1-5403", GROUP_INSTALL, tone_fix=True, note="bunyi tambahan + nada 1"),
    "b2-rd-cha2-8336": _s("rd-cha2-8336", GROUP_INSTALL, tone_fix=True, note="bunyi tambahan + hembusan ch"),
    "b2-rd-han4-6c49": _s("rd-han4-6c49", GROUP_INSTALL, tone_fix=True, note="bunyi tambahan + naik dulu"),
    "b2-rd-jie3-59d0": _s("rd-jie3-59d0", GROUP_INSTALL, tone_fix=True, note="bunyi tambahan + desis j + nada 3"),
    "b2-rd-zen3-600e": _s("rd-zen3-600e", GROUP_INSTALL, tone_fix=True, note="bunyi tambahan + desis z + nada 3"),
    "b2-ph-nimenhao": _s("ph-nimenhao", GROUP_INSTALL, role="word", word="nimenhao", note="们 ringan-pendek, 好 tidak terpotong"),
    "b2-py-i-b": _s("py-i-b", GROUP_INSTALL, ["py-i-b", "ph-n8"], note="dengung sebelum b (juga ph-n8)"),
    "b2-rd-dao4-9053": _s("rd-dao4-9053", GROUP_INSTALL, note="dengung sebelum d"),
    "b2-py-i-z": _s("py-i-z", GROUP_INSTALL, ["py-i-z", "py-r3-z"], note="desis z"),
    "b2-py-i-zh": _s("py-i-zh", GROUP_INSTALL, note="desis zh"),
    "b2-rd-zhao3-627e": _s("rd-zhao3-627e", GROUP_INSTALL, tone_fix=True, note="bunyi tambahan + desis zh + nada 3"),
    "b2-py-i-q": _s("py-i-q", GROUP_INSTALL, note="hembusan q + panjang"),
    "b2-py-i-m": _s("py-i-m", GROUP_INSTALL, note="panjang"),
    "b2-tn-ma4": _s("tn-ma4", GROUP_INSTALL, ["tn-ma4", "tn3-ma4"], tone_fix=True, note="nada 4 turun >= 7 st"),
    "b2-cp-nan2": _s("cp-nan2", GROUP_INSTALL, tone_fix=True, note="nada 2 naik >= 4,5 st"),
    "b2-cp-guo2": _s("cp-guo2", GROUP_INSTALL, tone_fix=True, note="nada 2 naik >= 4,5 st"),
    "b2-tn-tang3": _s("tn-tang3", GROUP_INSTALL, ["tn-tang3", "tn2-tang3"], tone_fix=True, note="hembusan t, nada 3 tetap"),
    # --- hanya didengar pemilik (Ronde 6; tidak dipasang) ---
    "b2-py-r-j": _s("py-r-j", GROUP_R6, role="reading", note="desis j"),
    "b2-py-r-zh": _s("py-r-zh", GROUP_R6, role="reading", note="desis zh"),
    "b2-tn2-tang3": _s("tn2-tang3", GROUP_R6, tone_fix=True, note="contoh ajar 躺: hembusan t (versi ketiga)"),
    "b2-rd-ji1-673a": _s("rd-ji1-673a", GROUP_R6, goal=72.0, note="机: tanpa bunyi tambahan, desis j (versi ketiga)"),
    "b2-ph-n1": _s("ph-n1", GROUP_R6, ["ph-n1", "sd-yi", "tn-yi1"], tone_fix=True, note="一/衣 datar"),
    "b2-ph-zaoshanghao": _s("ph-zaoshanghao", GROUP_R6, role="word", word="zaoshanghao", note="早 rendah"),
    "b2-tn-n-haoma": _s("tn-n-haoma", GROUP_R6, role="word", word="haoma", note="吗 ringan"),
    "b2-sd-buyao": _s("sd-buyao", GROUP_R6, role="word", word="buyao", note="不 naik"),
    "b2-sd-yinian": _s("sd-yinian", GROUP_R6, role="word", word="yinian", note="年 naik"),
    "b2-py-f-ve": _s("py-f-ve", GROUP_R6, tone_fix=True, note="月: tanpa naik dulu"),
    "b2-rd-xie4-8c22": _s("rd-xie4-8c22", GROUP_R6, tone_fix=True, note="谢: tanpa naik dulu"),
    "b2-rd-zhu4-4f4f": _s("rd-zhu4-4f4f", GROUP_R6, tone_fix=True, note="住: tanpa naik dulu"),
    "b2-py-i-s": _s("py-i-s", GROUP_R6, note="思 contoh: desis s"),
    "b2-py-r-s": _s("py-r-s", GROUP_R6, role="reading", note="思 cara baca: desis s"),
    "b2-py-r-sh": _s("py-r-sh", GROUP_R6, role="reading", note="诗 cara baca: desis sh"),
    "b2-ph-n4": _s("ph-n4", GROUP_R6, note="四: desis s"),
    "b2-rd-shuo1-8bf4": _s("rd-shuo1-8bf4", GROUP_R6, note="说: desis sh"),
}
# Pasangan yang memakai file yang SUDAH ADA (tanpa audio baru): id lama -> id file pengganti
SWAPS = {"ph-nihao": "sd-nihao", "tn-ba1": "tn4-ba1", "tn-ba3": "tn4-ba3", "tn-ba4": "tn3-ba4"}
# Kotak Ronde 6 dengan file kandidat yang sudah ada: (id lama = Sekarang, id kandidat = Baru)
R6_EXISTING = {"tn-yi3": "tn3-yi3", "tn-ba2": "tn4-ba2", "rd-mang2-5fd9": "py-r3-f-ang"}


# --------------------------------------------------------------------------
# Kandidat satu suku kata
# --------------------------------------------------------------------------

def total_target(tone: int | None, role: str) -> float | None:
    """Panjang total sasaran (dtk): contoh kata mengikuti nada; cara baca huruf (tempo guru) tidak diubah."""
    if role == "reading":
        return None
    return TOTAL_TARGET.get(tone or 1, 0.46)


def mono_variants(x: np.ndarray, ini: str, tone: int | None, role: str, tone_fix: bool, donors: dict[str, np.ndarray],
                  ref: tuple[float, float], goal: float | None = None, sr: int = SR):
    """Kandidat satu suku kata dari dasar x: (keterangan, sinyal, info). Urutan operasi: buang bunyi tambahan -> desis/
    hembusan (milik sendiri atau derau donor, ke sasaran) -> panjang bersuara (shape.stretch_vowel) -> nada (PSOLA).
    Hanya kandidat yang operasinya berhasil yang dihasilkan."""
    y0, i0 = remove_extra(x, sr)
    g = goal if goal is not None else fric_goal(ini)
    noises: list[tuple[str, np.ndarray | None, dict]] = [("tanpa ubah desis", y0, {})]
    if g is not None:
        for scale in (1.0, 0.85):
            tgt = g * scale
            try:
                y, i = set_noise(y0, tgt, sr)
                noises.append((f"desis sendiri {tgt:.0f}ms", y, i))
            except Exception:  # noqa: BLE001
                pass
            for did, dx in donors.items():
                try:
                    y, i = donor_noise(y0, dx, tgt, sr)
                    noises.append((f"derau {did} {tgt:.0f}ms", y, i))
                except Exception:  # noqa: BLE001
                    pass
    tt = total_target(tone, role)
    for nlabel, yn, ninfo in noises:
        stretches: list[tuple[str, np.ndarray, dict]] = [("panjang tetap", yn, {})]
        if tt is not None:
            for f in (1.0, 1.12):
                try:
                    m = sh.measure(yn, sr)
                    fric = max(0.0, m["voicedStart"] - m["soundStart"])
                    want = max(m["voicedSec"], tt * f - fric)
                    if want > m["voicedSec"] * 1.04:
                        y, i = sh.stretch_vowel(yn, sr, ini, want)
                        stretches.append((f"bersuara {want:.2f}s", y, {"stretch": i["factor"]}))
                except Exception:  # noqa: BLE001
                    pass
        for slabel, ys, sinfo in stretches:
            tones: list[tuple[str, np.ndarray, dict]] = [("nada tetap", ys, {})]
            if tone_fix and tone in (1, 2, 3, 4):
                for span in (1.0, 0.8, 1.2):
                    try:
                        tones.append((f"nada x{span}", reshape_syllable(ys, tone, ref, span, sr), {"toneSpan": span}))
                    except Exception:  # noqa: BLE001
                        pass
            for tlabel, yt, tinfo in tones:
                yield f"{nlabel} / {slabel} / {tlabel}", yt, {**i0, **ninfo, **sinfo, **tinfo}
