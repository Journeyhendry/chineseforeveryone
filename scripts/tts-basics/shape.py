"""Task 0b: bunyi huruf awal (`py-r-*`) dan contoh nada mengajar (`tn2-*`) untuk Tahap 0.

Dipakai oleh basics.py (jalur suara yang sama, suara tetap P3). Isi modul ini murni numpy + Praat
(praat-parselmouth) supaya bisa dites dengan bunyi sintetis tanpa model (test_shape.py).

1. Bunyi huruf awal (task 0b bagian A)
   - Target panjang bagian bersuara per huruf = angka guru (docs/tasks/task-0b-rujukan.md), dibatasi
     0,50-0,85 s; toleransi +-0,06 s.
   - Masukan TTS: fonem misaki (bopomofo) suku kata bernada 1 langsung ("ㄈㄛ1"), karena beberapa suku
     kata (fō dē tē nē lē rī) tidak punya huruf umum bernada 1; huruf bernada 1 bila ada (玻 坡 ...).
   - Diperpanjang HANYA vokalnya: PSOLA (Praat Manipulation) dengan "duration tier": faktor 1 sampai
     awal getaran suara + `protect` (konsonan: letupan/hembusan/desis, plus transisi awal vokal; untuk
     m n l r juga bunyi sengau/sampingnya), lalu faktor k di vokal, kembali 1 setelah vokal. Tinggi nada
     tidak diubah (pitch tier asli), kecuali bila nada 1 harus didatarkan (metode A).
   - Ukur hembusan (VOT): awal letupan/desis (energi frekuensi tinggi naik) -> awal getaran suara
     (periodisitas). Getaran sebelum letupan (pre-voicing) dideteksi terpisah.
   - Satu suku kata: satu bagian bersuara utama dan satu puncak kenyaringan (tanpa lembah >= 6 dB).
2. Contoh nada mengajar (bagian B): kontur target yang diperjelas (nada 1 datar; nada 2 rendah lalu naik
   >= 8 st; nada 3 turun >= 6 st, tertahan rendah, naik lagi; nada 4 mulai paling tinggi, turun >= 8 st),
   dipasang dengan PSOLA pada file tn-* P3 yang sudah lolos; panjang tidak diubah.
"""
from __future__ import annotations

import subprocess
import unicodedata
from pathlib import Path

import numpy as np

SR = 24000

# --------------------------------------------------------------------------
# Data bunyi huruf (docs/tasks/task-0b-rujukan.md)
# --------------------------------------------------------------------------

# huruf awal -> (pinyin bacaan, target panjang bagian bersuara dalam detik)
READINGS: dict[str, tuple[str, float]] = {
    "b": ("bō", 0.64), "p": ("pō", 0.50), "m": ("mō", 0.73), "f": ("fō", 0.50),
    "d": ("dē", 0.64), "t": ("tē", 0.61), "n": ("nē", 0.65), "l": ("lē", 0.66),
    "g": ("gē", 0.56), "k": ("kē", 0.84), "h": ("hē", 0.83),
    "j": ("jī", 0.73), "q": ("qī", 0.69), "x": ("xī", 0.58),
    "zh": ("zhī", 0.65), "ch": ("chī", 0.50), "sh": ("shī", 0.74), "r": ("rī", 0.65),
    "z": ("zī", 0.76), "c": ("cī", 0.50), "s": ("sī", 0.77),
    "y": ("yī", 0.52), "w": ("wū", 0.58),
}
TARGET_MIN, TARGET_MAX, TARGET_TOL = 0.50, 0.85, 0.06
ASPIRATED = {"p", "t", "k", "q", "c", "ch"}
UNASPIRATED = {"b", "d", "g", "j", "z", "zh"}
VOT_LIMIT = 0.030
SONORANT = {"m", "n", "l", "r"}
GLIDE = {"y", "w"}

# Bagian awal bersuara yang tidak diregang (detik setelah awal getaran suara): transisi konsonan-vokal.
PROTECT = {"sonorant": 0.07, "glide": 0.03, "obstruent": 0.03}
RAMP = 0.015  # peralihan faktor 1 -> k (dan k -> 1) di duration tier


def target_sec(initial: str) -> float:
    return min(TARGET_MAX, max(TARGET_MIN, READINGS[initial][1]))


def initial_class(initial: str) -> str:
    if initial in SONORANT:
        return "sonorant"
    if initial in GLIDE:
        return "glide"
    return "obstruent"


# Fonem misaki ZHFrontend (misaki 0.9.4, zh_frontend.ZH_MAP) untuk masukan fonem langsung.
_ZH_INITIAL = {"b": "ㄅ", "p": "ㄆ", "m": "ㄇ", "f": "ㄈ", "d": "ㄉ", "t": "ㄊ", "n": "ㄋ", "l": "ㄌ",
               "g": "ㄍ", "k": "ㄎ", "h": "ㄏ", "j": "ㄐ", "q": "ㄑ", "x": "ㄒ", "zh": "ㄓ", "ch": "ㄔ",
               "sh": "ㄕ", "r": "ㄖ", "z": "ㄗ", "c": "ㄘ", "s": "ㄙ"}
_ZH_FINAL = {"a": "ㄚ", "o": "ㄛ", "e": "ㄜ", "i": "ㄧ", "u": "ㄨ", "ii": "ㄭ", "iii": "十"}
_TONES = {"̄": 1, "́": 2, "̌": 3, "̀": 4}


def split_pinyin(py: str) -> tuple[str, str, int]:
    """'zhī' -> ('zh', 'i', 1); 'yī' -> ('', 'i', 1); 'wū' -> ('', 'u', 1)."""
    tone, letters = 5, []
    for c in unicodedata.normalize("NFD", py.strip().lower()):
        if c in _TONES:
            tone = _TONES[c]
        elif c.isalpha():
            letters.append(c)
    s = "".join(letters)
    if s.startswith(("y", "w")):
        s = s[1:] if s[1:] else s
        return "", s, tone
    for ini in sorted(_ZH_INITIAL, key=len, reverse=True):
        if s.startswith(ini):
            return ini, s[len(ini):], tone
    return "", s, tone


def misaki_phonemes(py: str, tone: int | None = None) -> str:
    """Pinyin satu suku kata -> fonem misaki (mis. 'fō' -> 'ㄈㄛ1', 'zhī' -> 'ㄓ十1', 'sī' -> 'ㄙㄭ1')."""
    ini, fin, t = split_pinyin(py)
    if fin == "i" and ini in ("zh", "ch", "sh", "r"):
        fin = "iii"
    elif fin == "i" and ini in ("z", "c", "s"):
        fin = "ii"
    if fin not in _ZH_FINAL:
        raise ValueError(f"final tidak dikenal untuk fonem langsung: {py}")
    return _ZH_INITIAL.get(ini, "") + _ZH_FINAL[fin] + str(tone or t)


# --------------------------------------------------------------------------
# Baca audio
# --------------------------------------------------------------------------

def load_mono(path: Path, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(float)


def write_wav(path: Path, x: np.ndarray, sr: int = SR):
    import soundfile as sf

    sf.write(str(path), np.asarray(x, dtype=np.float32), sr)


# --------------------------------------------------------------------------
# Ukur: bagian bersuara, awal getaran, hembusan (VOT), suku kata
# --------------------------------------------------------------------------

STEP = 0.002


def f0_track(x: np.ndarray, sr: int = SR, floor: float = 120.0, ceil: float = 600.0):
    """(waktu tengah bingkai, F0 Hz; 0 = tak bersuara) tiap 2 ms dengan Praat (autokorelasi)."""
    import parselmouth

    snd = parselmouth.Sound(np.asarray(x, dtype=float), sampling_frequency=sr)
    p = snd.to_pitch_ac(time_step=STEP, pitch_floor=floor, pitch_ceiling=ceil)
    return np.asarray(p.xs(), dtype=float), np.asarray(p.selected_array["frequency"], dtype=float)


def main_run(f0, gap: int = 6) -> tuple[int, int] | None:
    """Indeks [a, b) potongan bersuara terpanjang (celah <= gap bingkai disambung)."""
    f0 = np.asarray(f0, dtype=float)
    runs, i, n = [], 0, len(f0)
    while i < n:
        if f0[i] <= 0:
            i += 1
            continue
        j, g, last = i, 0, i
        while j < n and g <= gap:
            if f0[j] > 0:
                last, g = j, 0
            else:
                g += 1
            j += 1
        runs.append((i, last + 1))
        i = last + 1
    if not runs:
        return None
    return max(runs, key=lambda r: r[1] - r[0])


def voiced_runs(f0, min_frames: int = 15, gap: int = 6) -> list[tuple[int, int]]:
    """Semua potongan bersuara (indeks) yang panjangnya >= min_frames bingkai."""
    f0 = np.asarray(f0, dtype=float)
    out, i, n = [], 0, len(f0)
    while i < n:
        if f0[i] <= 0:
            i += 1
            continue
        j, g, last = i, 0, i
        while j < n and g <= gap:
            if f0[j] > 0:
                last, g = j, 0
            else:
                g += 1
            j += 1
        if last + 1 - i >= min_frames:
            out.append((i, last + 1))
        i = last + 1
    return out


def frame_db(x: np.ndarray, sr: int = SR, hop: float = 0.001, win: float = 0.004) -> np.ndarray:
    """Energi (dB) jendela `win` tiap `hop` detik; indeks k = waktu k*hop (awal jendela)."""
    h, w = int(hop * sr), int(win * sr)
    n = max(1, (len(x) - w) // h + 1)
    e = np.array([np.mean(x[k * h:k * h + w] ** 2) for k in range(n)])
    return 10 * np.log10(e + 1e-12)


def highpass(x: np.ndarray, sr: int = SR, cutoff: float = 2000.0) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    X[f < cutoff] = 0
    return np.fft.irfft(X, len(x))


def lowpass(x: np.ndarray, sr: int = SR, cutoff: float = 600.0) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    X[f > cutoff] = 0
    return np.fft.irfft(X, len(x))


def refine_voice_onset(x: np.ndarray, t_guess: float, f0_hz: float, sr: int = SR, thr: float = 0.6) -> float:
    """Awal getaran suara (detik) lebih teliti dari bingkai Praat: langkah 1 ms dari t_guess - 30 ms,
    titik pertama yang dua periode berturutan mirip (korelasi ternormal >= thr) pada sinyal lolos-rendah
    (< 1,5 kHz) dan cukup keras, bertahan 10 ms."""
    T = int(round(sr / max(80.0, f0_hz)))
    y = lowpass(x, sr, 1500.0)
    lvl = np.sqrt(np.mean(y ** 2)) + 1e-12
    peak = np.max(np.abs(y)) + 1e-12

    def periodic(i: int) -> bool:
        a, b = y[i:i + T], y[i + T:i + 2 * T]
        if len(b) < T:
            return False
        na, nb = np.linalg.norm(a), np.linalg.norm(b)
        if na < 1e-9 or nb < 1e-9 or max(np.abs(a).max(), np.abs(b).max()) < 0.05 * peak:
            return False
        if np.sqrt(np.mean(a ** 2)) < 0.1 * lvl:
            return False
        # cari lag terbaik di sekitar T (+-15 %)
        best = 0.0
        for lag in range(int(T * 0.85), int(T * 1.15) + 1):
            c = y[i + lag:i + lag + T]
            if len(c) < T:
                break
            best = max(best, float(np.dot(a, c) / (na * np.linalg.norm(c) + 1e-12)))
        return best >= thr

    step = int(0.001 * sr)
    start = max(0, int((t_guess - 0.03) * sr))
    stop = min(len(x) - 3 * T, int((t_guess + 0.03) * sr))
    for i in range(start, stop, step):
        if all(periodic(i + k * step) for k in (0, 5, 10)):
            return i / sr
    return t_guess


def measure(x: np.ndarray, sr: int = SR) -> dict:
    """Ukuran satu suku kata: bagian bersuara (awal/akhir/panjang), awal bunyi, awal letupan/desis
    (energi > 2 kHz), VOT, getaran sebelum letupan, jumlah bagian bersuara dan puncak kenyaringan,
    F0 (Hz) median, rentang (st) inti."""
    x = highpass(np.asarray(x, dtype=float), sr, 50.0)  # buang DC/dengung sangat rendah (bukan getaran suara)
    xs, f0 = f0_track(x, sr)
    r = main_run(f0)
    out: dict = {"voicedSec": 0.0}
    if r is None:
        return out
    a, b = r
    t_on_frame = float(xs[a]) - STEP / 2
    t_off = float(xs[b - 1]) + STEP / 2
    voiced = f0[a:b][f0[a:b] > 0]
    f0_med = float(np.median(voiced))
    t_on = refine_voice_onset(x, t_on_frame, float(np.median(f0[a:a + 10][f0[a:a + 10] > 0])), sr)
    # awal bunyi apa pun (energi lebar-pita) dan awal letupan/desis (energi > 2 kHz)
    db = frame_db(x, sr)
    peak = db.max()
    above = np.where(db > peak - 40)[0]
    t_sound = float(above[0]) * 0.001 if len(above) else t_on
    # letupan/desis = bingkai pertama yang keras (> puncak - 30 dB) DAN punya energi > 2 kHz
    # (> puncak frekuensi tinggi - 30 dB); bunyi lemah sebelumnya (desah/dengung < -30 dB) tidak dihitung.
    hf = frame_db(highpass(x, sr, 2000.0), sr)
    hf_peak = hf.max()
    lim = min(len(db), len(hf), int(t_on * 1000) + 5)
    hit = np.where((db[:lim] > peak - 30) & (hf[:lim] > hf_peak - 30))[0]
    t_burst = float(hit[0]) * 0.001 if len(hit) else t_on
    t_burst = max(t_burst, t_sound)
    # getaran sebelum letupan: energi lolos-rendah (< 600 Hz) bersuara sebelum letupan
    lf = frame_db(lowpass(x, sr, 600.0), sr)
    i0, i1 = max(0, int(t_sound * 1000)), max(0, int(t_burst * 1000) - 3)
    pre = lf[i0:i1]
    pre_f0 = f0[(xs >= t_sound) & (xs < t_burst - 0.003)]
    prevoiced = bool(len(pre) >= 8 and np.median(pre) > lf.max() - 35
                     and (t_burst - t_on > 0.010 or np.sum(pre_f0 > 0) >= 4))
    # suku kata: bagian bersuara panjang + puncak kenyaringan (10 ms, dihaluskan) dengan lembah >= 6 dB
    # Bagian bersuara dihitung bila cukup keras (>= puncak - 15 dB): sedikit getaran di dalam desis q/x bukan
    # suku kata. Puncak kenyaringan hanya dihitung di dalam bagian bersuara itu (desah di ekor bukan suku kata).
    env = frame_db(x, sr, hop=0.01, win=0.02)
    env = np.convolve(np.pad(env, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    runs = []
    for ra, rb in voiced_runs(f0):
        i0, i1 = int(xs[ra] / 0.01), int(xs[rb - 1] / 0.01) + 1
        if len(env[i0:i1]) and env[i0:i1].max() >= env.max() - 15:
            runs.append((ra, rb))
    if runs:
        i0 = max(0, int((xs[runs[0][0]] - 0.03) / 0.01))
        i1 = int((xs[runs[-1][1] - 1] + 0.03) / 0.01) + 1
        peaks = count_peaks(env[i0:i1], floor=env.max() - 25, dip=6.0)
    else:
        peaks = count_peaks(env, floor=env.max() - 25, dip=6.0)
    st = 12 * np.log2(voiced)
    n = len(st)
    core = st[int(n * 0.15):max(int(n * 0.9), int(n * 0.15) + 1)]
    out.update({
        "voicedStart": round(t_on, 4), "voicedEnd": round(t_off, 4), "voicedSec": round(t_off - t_on, 3),
        "soundStart": round(t_sound, 4), "burst": round(t_burst, 4), "vot": round(t_on - t_burst, 4),
        "prevoiced": prevoiced, "voicedRuns": len(runs), "peaks": peaks, "f0Hz": round(f0_med, 1),
        "rangeSt": round(float(np.percentile(core, 95) - np.percentile(core, 5)), 2) if len(core) else None,
        "fileSec": round(len(x) / sr, 3),
    })
    return out


def count_peaks(env: np.ndarray, floor: float, dip: float) -> int:
    """Jumlah puncak di atas floor yang dipisahkan lembah minimal `dip` dB dari kedua puncak tetangga."""
    peaks = []
    lo_since = None  # titik terendah sejak puncak terakhir
    cur_max = None
    for v in env:
        if v < floor:
            if cur_max is not None:
                peaks.append(cur_max)
                cur_max, lo_since = None, None
            continue
        if cur_max is None:
            cur_max, lo_since = v, v
            continue
        if v > cur_max and lo_since is not None and cur_max - lo_since < dip:
            cur_max = v
            lo_since = v
        elif lo_since is not None and v < lo_since:
            lo_since = v
        elif lo_since is not None and v - lo_since >= dip and cur_max - lo_since >= dip:
            peaks.append(cur_max)
            cur_max, lo_since = v, v
        elif v > cur_max:
            cur_max = v
            lo_since = v
    if cur_max is not None:
        peaks.append(cur_max)
    return len(peaks)


def single_syllable(m: dict) -> bool:
    """Satu suku kata = satu puncak kenyaringan di daerah bersuara yang keras (dua suku kata selalu dipisah
    lembah >= 6 dB). Getaran pendek di dalam desis (q x) tanpa lembah bukan suku kata kedua."""
    return m.get("voicedRuns", 0) >= 1 and m.get("peaks", 0) == 1


def vot_ok(initial: str, m: dict) -> bool | None:
    """Hembusan (Li 2025): p t k q c ch > 30 ms; b d g j z zh <= 30 ms tanpa getaran sebelum letupan.
    None = huruf tanpa aturan VOT."""
    if initial in ASPIRATED:
        return bool(m.get("vot", 0) > VOT_LIMIT)
    if initial in UNASPIRATED:
        return bool(-0.005 <= m.get("vot", 1) <= VOT_LIMIT and not m.get("prevoiced"))
    return None


def duration_ok(initial: str, voiced_sec: float) -> bool:
    return abs(voiced_sec - target_sec(initial)) <= TARGET_TOL


def clicks(x: np.ndarray, sr: int = SR, limit: float = 0.5) -> bool:
    """Klik: lompatan antar-sampel > limit (skala -1..1), sama dengan tone_score.technical (4c)."""
    mid = x[int(0.01 * sr):-int(0.01 * sr)]
    return bool(len(mid) > 1 and np.abs(np.diff(mid)).max() > limit)


# --------------------------------------------------------------------------
# Regang vokal saja
# --------------------------------------------------------------------------

def stretch_factor(voiced_sec: float, protect: float, target: float, ramp: float = RAMP) -> float:
    """Faktor k untuk bagian vokal [t_on + protect, t_off] supaya panjang bersuara = target.
    Dua peralihan linear (ramp) masing-masing menambah ramp*(k-1)/2."""
    vowel = voiced_sec - protect
    if vowel <= 2 * ramp:
        raise ValueError("bagian vokal terlalu pendek untuk diregang")
    # protect + (vowel - 2*ramp)*k + 2*ramp*(1+k)/2 = target
    k = (target - protect - ramp) / (vowel - ramp)
    return max(0.5, k)


def duration_points(t_on: float, t_off: float, protect: float, k: float, ramp: float = RAMP,
                    end: float | None = None) -> list[tuple[float, float]]:
    """Titik duration tier Praat: 1 sampai t_on+protect, k di vokal, 1 lagi setelah t_off."""
    a = t_on + protect
    pts = [(0.0, 1.0), (a, 1.0), (a + ramp, k), (t_off - ramp, k), (t_off, 1.0)]
    if end is not None:
        pts.append((max(end, t_off + 0.001), 1.0))
    return pts


def stretched_length(points: list[tuple[float, float]], t0: float, t1: float, n: int = 4000) -> float:
    """Panjang baru selang [t0, t1] menurut duration tier (interpolasi linear, seperti Praat)."""
    px, pk = zip(*points)
    ts = np.linspace(t0, t1, n)
    return float(np.trapezoid(np.interp(ts, px, pk), ts)) if hasattr(np, "trapezoid") else \
        float(np.trapz(np.interp(ts, px, pk), ts))


def manipulate(x: np.ndarray, sr: int, points: list[tuple[float, float]] | None = None,
               contour: tuple[float, float, np.ndarray] | None = None) -> np.ndarray:
    """PSOLA Praat: duration tier dari `points` (bila ada) dan/atau pitch tier baru
    contour = (t0, t1, semiton berjarak sama pada [t0, t1]). Tanpa contour, pitch asli dipakai."""
    import parselmouth
    from parselmouth.praat import call

    snd = parselmouth.Sound(np.asarray(x, dtype=float), sampling_frequency=sr)
    manip = call(snd, "To Manipulation", 0.01, 75, 600)
    if contour is not None:
        t0, t1, st = contour
        tier = call(manip, "Extract pitch tier")
        call(tier, "Remove points between", snd.xmin, snd.xmax)
        for p, v in zip(np.linspace(0, 1, len(st)), st):
            call(tier, "Add point", t0 + float(p) * (t1 - t0), float(2 ** (v / 12)))
        call([tier, manip], "Replace pitch tier")
    if points is not None:
        dur = call(manip, "Extract duration tier")
        call(dur, "Remove points between", snd.xmin, snd.xmax)
        for t, k in points:
            call(dur, "Add point", float(t), float(k))
        call([dur, manip], "Replace duration tier")
    out = call(manip, "Get resynthesis (overlap-add)")
    return np.asarray(out.values[0], dtype=float)


def splice(orig: np.ndarray, new: np.ndarray, cut: float, sr: int = SR, fade: float = 0.004) -> np.ndarray:
    """orig[:cut] lalu new[cut:], silang `fade` detik (waktu sebelum cut sama di keduanya)."""
    c = int(cut * sr)
    f = int(fade * sr)
    c = max(f, min(c, len(orig) - 1, len(new) - 1))
    w = np.linspace(0, 1, f)
    head = orig[:c - f]
    mix = orig[c - f:c] * (1 - w) + new[c - f:c] * w
    return np.concatenate([head, mix, new[c:]])


def fill_dips(x: np.ndarray, sr: int, start: float, end: float, max_gain_db: float = 15.0) -> tuple[np.ndarray, float]:
    """Ratakan lembah kenyaringan di vokal yang diregang [start, end] (detik): PSOLA bisa memperdalam lembah kecil
    sehingga vokal panjang terdengar seperti dua ketukan. Target = selubung atas (min dari maksimum berjalan
    kiri dan kanan, jendela 20 ms); penguatan maksimal `max_gain_db`, dihaluskan 15 ms. Hanya kenyaringan
    yang berubah (bukan tinggi nada / warna suara); di luar [start, end] tidak berubah.
    Hasil: (sinyal, penguatan terbesar dB)."""
    hop = int(0.005 * sr)
    w = int(0.02 * sr)
    a, b = int(start * sr), int(end * sr)
    if b - a < 4 * w:
        return x, 0.0
    seg = x[a:b]
    n = (len(seg) - w) // hop + 1
    env = np.array([10 * np.log10(np.mean(seg[k * hop:k * hop + w] ** 2) + 1e-12) for k in range(n)])
    hull = np.minimum(np.maximum.accumulate(env), np.maximum.accumulate(env[::-1])[::-1])
    gain = np.clip(hull - env, 0.0, max_gain_db)
    k = max(1, int(0.0075 * sr / hop))
    gain = np.convolve(np.pad(gain, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    centers = np.arange(n) * hop + w / 2
    g = 10 ** (np.interp(np.arange(len(seg)), centers, gain) / 20)
    y = x.copy()
    y[a:b] = seg * g
    return y, float(gain.max())


SQUEEZE = 0.1  # faktor duration tier di bagian vokal yang berdesis/melembah (versi 4): hampir dibuang


def noisy_spans(x: np.ndarray, sr: int, start: float, end: float, hop: float = 0.005, win: float = 0.02,
                centroid_hz: float = 3000.0, dip_db: float = 6.0, pad: float = 0.01) -> list[tuple[float, float]]:
    """Bagian di tengah vokal [start, end] yang berdesis (pusat spektrum > centroid_hz) atau melembah
    (>= dip_db di bawah selubung atas). P3 kadang mengucapkan jī / zī dengan desis di tengah vokal
    ("ji-(s)i"); setelah diregang terdengar dua suku kata. Hasil: daftar (awal, akhir) detik."""
    a, b = int(start * sr), int(end * sr)
    w, h = int(win * sr), int(hop * sr)
    if b - a < 2 * w:
        return []
    f = np.fft.rfftfreq(w, 1 / sr)
    han = np.hanning(w)
    ts, es, cs = [], [], []
    for i in range(a, b - w, h):
        s = x[i:i + w]
        spec = np.abs(np.fft.rfft(s * han))
        ts.append((i + w / 2) / sr)
        es.append(10 * np.log10(np.mean(s ** 2) + 1e-12))
        cs.append(float((spec * f).sum() / (spec.sum() + 1e-12)))
    es, cs = np.array(es), np.array(cs)
    hull = np.minimum(np.maximum.accumulate(es), np.maximum.accumulate(es[::-1])[::-1])
    bad = (cs > centroid_hz) | (hull - es >= dip_db)
    spans, i = [], 0
    while i < len(bad):
        if not bad[i]:
            i += 1
            continue
        j = i
        while j < len(bad) and bad[j]:
            j += 1
        spans.append((max(start, ts[i] - pad), min(end, ts[j - 1] + pad)))
        i = j
    return spans


def squeeze_points(t_on: float, t_off: float, protect: float, k: float, spans: list[tuple[float, float]],
                   q: float = SQUEEZE, ramp: float = RAMP, end: float | None = None) -> list[tuple[float, float]]:
    """Seperti duration_points, tetapi bagian `spans` dimampatkan ke faktor q (bagian lain vokal faktor k)."""
    a = t_on + protect
    pts = [(0.0, 1.0), (a, 1.0), (a + ramp, k)]
    for s0, s1 in spans:
        pts += [(s0 - ramp, k), (s0, q), (s1, q), (s1 + ramp, k)]
    pts += [(t_off - ramp, k), (t_off, 1.0)]
    if end is not None:
        pts.append((max(end, t_off + 0.001), 1.0))
    return pts


def vowel_spans(x: np.ndarray, sr: int, initial: str) -> list[tuple[float, float]]:
    """Bagian berdesis/melembah di vokal dasar (lihat noisy_spans), di antara protect dan 40 ms sebelum akhir."""
    m0 = measure(x, sr)
    if not m0.get("voicedSec"):
        return []
    protect = PROTECT[initial_class(initial)]
    return noisy_spans(x, sr, m0["voicedStart"] + protect + RAMP, m0["voicedEnd"] - 0.04)


def stretch_vowel(x: np.ndarray, sr: int, initial: str, target: float | None = None,
                  flat_st: float | None = None, squeeze: bool = False, hold: float = 0.0) -> tuple[np.ndarray, dict]:
    """Regang hanya vokal sampai panjang bersuara = target (2 putaran: hitung lalu koreksi dengan ukur).
    flat_st: bila diisi, nada didatarkan di tinggi ini (semiton, 12*log2 Hz) -> metode A nada 1.
    squeeze: bagian vokal yang berdesis/melembah (noisy_spans) dimampatkan, sisanya diregang lebih.
    hold: `hold` detik terakhir bagian bersuara tidak diregang (faktor 1): ekor vokal / bunyi sengau akhir tetap
    sepanjang aslinya, yang diregang hanya bagian tengah vokal (stage C: ekor yang diregang terdengar seperti
    bunyi luncur, mis. ba -> bai)."""
    target = target_sec(initial) if target is None else target
    protect = PROTECT[initial_class(initial)]
    m0 = measure(x, sr)
    if not m0.get("voicedSec"):
        raise RuntimeError("tidak ada bagian bersuara")
    t_on, t_off = m0["voicedStart"], m0["voicedEnd"]
    spans = noisy_spans(x, sr, t_on + protect + RAMP, t_off - 0.04) if squeeze else []
    want = target
    y, k, pts = x, 1.0, None
    for _ in range(3):
        if spans:
            lo, hi = 0.3, 10.0  # k supaya panjang baru [t_on, t_off] = want (bisection)
            for _ in range(40):
                k = (lo + hi) / 2
                if stretched_length(squeeze_points(t_on, t_off, protect, k, spans), t_on, t_off) < want:
                    lo = k
                else:
                    hi = k
            pts = squeeze_points(t_on, t_off, protect, k, spans, end=len(x) / sr)
        else:
            h = max(0.0, min(hold, (t_off - t_on - protect) / 2))
            k = stretch_factor(t_off - t_on - h, protect, want - h)
            pts = duration_points(t_on, t_off - h, protect, k, end=len(x) / sr)
        contour = None
        if flat_st is not None:
            contour = (t_on, t_off, np.full(8, flat_st))
        y = manipulate(x, sr, pts, contour)
        # Bagian konsonan diambil persis dari aslinya (PSOLA overlap-add bisa menggandakan letupan):
        # sambung di awal getaran suara (bila nada didatarkan) atau setelah `protect`, silang 4 ms.
        cut = t_on if flat_st is not None else t_on + protect
        if flat_st is not None and initial_class(initial) != "obstruent":
            cut = m0["soundStart"]
        y = splice(x, y, cut, sr)
        # lembah kenyaringan di vokal yang diregang diratakan (sampai 60 ms sebelum akhir bersuara: ekor tetap turun)
        new_off = (t_on + stretched_length(pts, t_on, t_off)) if spans else (t_on + protect + (t_off - h - t_on - protect) * k + h)
        filled, dip_gain = fill_dips(y, sr, t_on + protect, new_off - 0.06)
        if clicks(filled * (0.75 / max(1e-9, np.abs(filled).max()))):
            dip_gain = 0.0  # perataan menimbulkan klik: biarkan apa adanya
        else:
            y = filled
        got = measure(y, sr)["voicedSec"]
        if abs(got - target) <= 0.015:
            break
        want = want + (target - got)
    info = {"protectSec": protect, "factor": round(k, 3), "voicedBefore": m0["voicedSec"], "dipFillDb": round(dip_gain, 1),
            "consonantSec": round(max(0.0, t_on - m0["burst"]), 4),
            "squeezedSec": round(sum(b - a for a, b in spans), 3), "holdSec": round(hold, 3)}
    return y, info


# --------------------------------------------------------------------------
# Stage C (task 0c): variasi kandidat suku kata yang gagal Whisper karena warna vokal / konsonan lemah
# --------------------------------------------------------------------------

def trim_tail(x: np.ndarray, sr: int, keep: float, fade: float = 0.05) -> np.ndarray:
    """Potong ekor bagian bersuara: simpan `keep` (0..1) bagian bersuara pertama, ekor dipudarkan (cosinus, `fade` detik)
    lalu senyap; panjang file tetap. Untuk vokal akhir tunggal (a, o, e, u, ...) yang di ujungnya meluncur ke bunyi lain
    (mis. a -> ai, u -> uo)."""
    m = measure(x, sr)
    if not m.get("voicedSec"):
        raise RuntimeError("tidak ada bagian bersuara")
    t_on, t_off = m["voicedStart"], m["voicedEnd"]
    cut = t_on + max(0.0, min(1.0, keep)) * (t_off - t_on)
    if cut - t_on < fade + 0.05:
        raise ValueError("bagian bersuara terlalu pendek untuk dipotong")
    c, f = int(cut * sr), int(fade * sr)
    y = np.asarray(x, dtype=float).copy()
    y[c - f:c] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, f)))
    y[c:] = 0.0
    return y


def drift_keep(x: np.ndarray, sr: int, min_keep: float = 0.5, max_keep: float = 0.92, f2_hz: float = 250.0,
               f1_hz: float = 150.0) -> float | None:
    """Bagian bersuara yang warna vokalnya masih tetap: formant F1/F2 (Praat Burg, 10 ms) dibandingkan median bagian
    25-55 %; titik pertama setelah separuh bagian bersuara yang menyimpang > f2_hz (F2) atau > f1_hz (F1) selama
    >= 3 bingkai berturut-turut = awal luncuran. Hasil: fraksi bagian bersuara yang disimpan (untuk trim_tail), atau
    None bila tidak ada luncuran."""
    import parselmouth

    m = measure(x, sr)
    if not m.get("voicedSec"):
        return None
    t_on, t_off = m["voicedStart"], m["voicedEnd"]
    snd = parselmouth.Sound(np.asarray(x, dtype=float), sampling_frequency=sr)
    fm = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5500)
    ts = np.arange(t_on + 0.02, t_off - 0.01, 0.01)
    if len(ts) < 12:
        return None
    f1 = np.array([fm.get_value_at_time(1, t) for t in ts])
    f2 = np.array([fm.get_value_at_time(2, t) for t in ts])
    pos = (ts - t_on) / (t_off - t_on)
    mid = (pos >= 0.25) & (pos <= 0.55)
    r1, r2 = np.nanmedian(f1[mid]), np.nanmedian(f2[mid])
    if not (np.isfinite(r1) and np.isfinite(r2)):
        return None
    off = (np.abs(f2 - r2) > f2_hz) | (np.abs(f1 - r1) > f1_hz)
    off &= pos > 0.5
    run = 0
    for i, bad in enumerate(off):
        run = run + 1 if bad else 0
        if run >= 3:
            return float(min(max_keep, max(min_keep, pos[i - 2] - 0.02)))
    return None


def boost_consonant(x: np.ndarray, sr: int, db: float = 6.0, ramp: float = 0.01) -> np.ndarray:
    """Konsonan awal (awal bunyi sampai awal getaran suara: letupan/hembusan/desis) dikeraskan `db` dB, tepi `ramp`
    detik; vokal tidak berubah. Untuk c ch q s sh x yang terdengar lemah (mis. cong -> song, she -> re)."""
    m = measure(x, sr)
    if not m.get("voicedSec"):
        raise RuntimeError("tidak ada bagian bersuara")
    a, b = m["soundStart"], m["voicedStart"]
    if b - a < 0.02:
        raise ValueError("konsonan terlalu pendek")
    t = np.arange(len(x)) / sr
    g_db = np.interp(t, [0, max(0.0, a - ramp), a, max(a, b - ramp), b, t[-1] + 1], [0, 0, db, db, 0, 0])
    return np.asarray(x, dtype=float) * 10 ** (g_db / 20)


# --------------------------------------------------------------------------
# Contoh nada mengajar (tn2-*)
# --------------------------------------------------------------------------

# Titik (posisi 0..1, semiton relatif tengah rentang P3). Rentang P3 (persentil 5-95) ~ 5,3 st.
TEACH_SHAPES: dict[int, list[tuple[float, float]]] = {
    1: [(0.0, 2.6), (1.0, 2.6)],
    2: [(0.0, -2.6), (0.2, -3.0), (0.4, -2.4), (0.75, 4.5), (1.0, 8.0)],
    3: [(0.0, 0.5), (0.15, -0.5), (0.45, -8.0), (0.75, -8.2), (1.0, -3.0)],
    4: [(0.0, 5.2), (0.08, 5.0), (1.0, -5.6)],
}
N_POINTS = 24


def teach_contour(tone: int, ref: tuple[float, float], n_points: int = N_POINTS, strength: float = 1.0) -> np.ndarray:
    """Kontur target (semiton absolut) untuk contoh nada `tone`, di sekitar tengah rentang P3 `ref`;
    strength < 1 memperkecil simpangan dari tengah (cadangan bila Whisper tidak mengenali bentuk penuh)."""
    mid = (ref[0] + ref[1]) / 2
    px, pv = zip(*TEACH_SHAPES[tone])
    xs = np.linspace(0, 1, n_points)
    return mid + strength * np.interp(xs, px, pv)


def shape_metrics(st) -> dict:
    """Ukuran bentuk kontur (semiton) bagian bersuara, tanpa 5 % awal/akhir."""
    st = np.asarray(st, dtype=float)
    n = len(st)
    c = st[int(n * 0.05):max(int(n * 0.95), int(n * 0.05) + 2)]
    m = len(c)
    k = max(1, m // 10)
    s, e = float(np.median(c[:k])), float(np.median(c[-k:]))
    imn, imx = int(np.argmin(c)), int(np.argmax(c))
    mn, mx = float(c.min()), float(c.max())
    first = c[:max(2, m // 2)]
    low = np.sum(c <= mn + 1.5) / m
    return {"start": round(s, 2), "end": round(e, 2), "min": round(mn, 2), "max": round(mx, 2),
            "posMin": round(imn / max(1, m - 1), 2), "posMax": round(imx / max(1, m - 1), 2),
            "span": round(mx - mn, 2), "rise": round(e - mn, 2), "fall": round(s - mn, 2),
            "dropToEnd": round(mx - e, 2), "dipFirstHalf": round(s - float(first.min()), 2),
            "lowShare": round(float(low), 2)}


def shape_ok(tone: int, m: dict) -> tuple[bool, str]:
    """Syarat bentuk contoh nada (task 0b bagian B)."""
    if tone == 1:
        return m["span"] <= 1.5, f"datar: rentang {m['span']} st (<= 1,5)"
    if tone == 2:
        ok = m["rise"] >= 8 and m["dipFirstHalf"] <= 1.5 and m["posMin"] <= 0.6
        return ok, f"naik {m['rise']} st (>= 8), turun awal {m['dipFirstHalf']} st (<= 1,5)"
    if tone == 3:
        ok = m["fall"] >= 6 and 0.25 <= m["posMin"] <= 0.9 and m["rise"] >= 2 and m["lowShare"] >= 0.2
        return ok, (f"turun {m['fall']} st (>= 6), tertahan rendah {m['lowShare']:.0%}, naik lagi {m['rise']} st (>= 2)")
    ok = m["dropToEnd"] >= 8 and m["posMax"] <= 0.15
    return ok, f"turun {m['dropToEnd']} st (>= 8), puncak di {m['posMax']:.0%} awal (<= 15 %)"


def contour_st(x: np.ndarray, sr: int = SR, floor: float = 75.0) -> np.ndarray:
    """Kontur semiton bagian bersuara utama (lipat loncatan oktaf, median 5 bingkai)."""
    xs, f0 = f0_track(x, sr, floor=floor)
    r = main_run(f0)
    if r is None:
        return np.array([])
    seg = f0[r[0]:r[1]]
    st = 12 * np.log2(seg[seg > 0])
    st = fold_octaves(st)
    return np.array([np.median(st[max(0, i - 2):i + 3]) for i in range(len(st))])


def fold_octaves(st) -> np.ndarray:
    """Perbaiki loncatan oktaf antar-bingkai (> 7 st dari bingkai sebelumnya = salah oktaf), tanpa
    memotong kontur lebar yang memang naik/turun 10 st secara bertahap."""
    st = np.array(st, dtype=float)
    for i in range(1, len(st)):
        while st[i] - st[i - 1] > 7:
            st[i] -= 12
        while st[i - 1] - st[i] > 7:
            st[i] += 12
    return st


def reshape_tone(x: np.ndarray, sr: int, tone: int, ref: tuple[float, float],
                 strength: float = 1.0) -> tuple[np.ndarray, dict]:
    """Pasang kontur mengajar nada `tone` pada bagian bersuara utama; durasi tetap."""
    xs, f0 = f0_track(x, sr, floor=75.0)
    r = main_run(f0)
    if r is None:
        raise RuntimeError("tidak ada bagian bersuara")
    t0, t1 = float(xs[r[0]]), float(xs[r[1] - 1])
    target = teach_contour(tone, ref, strength=strength)
    y = manipulate(x, sr, None, (t0, t1, target))
    return y, {"voicedStart": round(t0, 3), "voicedEnd": round(t1, 3),
               "targetSt": [round(float(v), 2) for v in target[::4]]}


def splice_cv(cons_src: np.ndarray, vowel_src: np.ndarray, sr: int = SR, fade: float = 0.004) -> np.ndarray:
    """Gabung bagian konsonan `cons_src` (awal file sampai awal getaran suara: senyap, letupan, hembusan/desis) dengan
    bagian bersuara `vowel_src` (dari awal getaran suara sampai akhir file), silang `fade` detik. Keduanya suara P3
    yang sama (mis. konsonan dari suku kata lain yang lolos Whisper dengan awalan sama)."""
    mc, mv = measure(cons_src, sr), measure(vowel_src, sr)
    if not mc.get("voicedSec") or not mv.get("voicedSec"):
        raise RuntimeError("tidak ada bagian bersuara")
    c, v, f = int(mc["voicedStart"] * sr), int(mv["voicedStart"] * sr), int(fade * sr)
    if c < 2 * f or len(vowel_src) - v < 2 * f:
        raise ValueError("bagian terlalu pendek untuk digabung")
    head, tail = np.asarray(cons_src[:c], dtype=float), np.asarray(vowel_src[v:], dtype=float)
    w = np.linspace(0.0, 1.0, f)
    return np.concatenate([head[:-f], head[-f:] * (1 - w) + tail[:f] * w, tail[f:]])


def trim_head(x: np.ndarray, sr: int, cut: float = 0.04, fade: float = 0.015) -> np.ndarray:
    """Buang `cut` detik pertama bagian bersuara (awal tanpa konsonan yang terdengar seperti luncuran w/l/y), awal baru
    dipudar-masukkan `fade` detik; senyap di depan tetap. Untuk suku kata tanpa awalan (a, o, e, en, ...)."""
    m = measure(x, sr)
    if not m.get("voicedSec") or m["voicedSec"] < cut + 0.15:
        raise ValueError("bagian bersuara terlalu pendek")
    a, b, f = int(m["voicedStart"] * sr), int((m["voicedStart"] + cut) * sr), int(fade * sr)
    x = np.asarray(x, dtype=float)
    tail = x[b:].copy()
    tail[:f] *= 0.5 * (1 - np.cos(np.linspace(0, np.pi, f)))
    return np.concatenate([np.zeros(a), tail])


def sonorant_boundary(x: np.ndarray, sr: int = SR, span: float = 0.16) -> float:
    """Batas bunyi sengau/samping/r awal (m n l r) -> vokal: kenaikan tercepat perbandingan energi 500-3000 Hz terhadap
    < 500 Hz (bingkai 10 ms, langkah 5 ms; vokal punya F1/F2 di pita atas, bunyi sengau tidak) di antara 20 ms dan `span`
    detik setelah awal bersuara; bila kenaikan < 3 dB: awal bersuara + 60 ms."""
    m = measure(x, sr)
    if not m.get("voicedSec"):
        raise RuntimeError("tidak ada bagian bersuara")
    t_on = m["voicedStart"]
    x = np.asarray(x, dtype=float)
    hi, lo = lowpass(highpass(x, sr, 500.0), sr, 3000.0), lowpass(x, sr, 500.0)
    hop, win = int(0.005 * sr), int(0.01 * sr)
    ts = np.arange(t_on + 0.02, min(m["voicedEnd"] - 0.05, t_on + span), hop / sr)
    if len(ts) < 6:
        return t_on + 0.06
    r = np.array([10 * np.log10((np.mean(hi[int(t * sr):int(t * sr) + win] ** 2) + 1e-12)
                                / (np.mean(lo[int(t * sr):int(t * sr) + win] ** 2) + 1e-12)) for t in ts])
    rise = r[3:] - r[:-3]
    k = int(np.argmax(rise))
    if rise[k] < 3.0:
        return t_on + 0.06
    return float(ts[k] + 1.5 * hop / sr + win / (2 * sr))


def splice_at(cons_src: np.ndarray, t_cons: float, vowel_src: np.ndarray, t_vowel: float, sr: int = SR,
              fade: float = 0.01) -> np.ndarray:
    """cons_src sampai t_cons (detik) lalu vowel_src mulai t_vowel, silang `fade` detik (untuk awalan bersuara m n l r)."""
    c, v, f = int(t_cons * sr), int(t_vowel * sr), int(fade * sr)
    if c < 2 * f or len(vowel_src) - v < 2 * f:
        raise ValueError("bagian terlalu pendek untuk digabung")
    head, tail = np.asarray(cons_src[:c], dtype=float), np.asarray(vowel_src[v:], dtype=float)
    w = np.linspace(0.0, 1.0, f)
    return np.concatenate([head[:-f], head[-f:] * (1 - w) + tail[:f] * w, tail[f:]])


def cut_word(x: np.ndarray, sr: int, pos: int, fade_out: float = 0.025, fade_in: float = 0.004) -> np.ndarray:
    """Ambil suku kata ke-`pos` (0 = pertama, 1 = kedua) dari kata dua suku kata yang batasnya celah tak bersuara
    (suku kata kedua berawalan letupan/desis tak bersuara): pos 0 = sampai akhir bagian bersuara pertama + 15 ms
    (dipudarkan), pos 1 = mulai 10 ms setelah akhir bagian bersuara pertama (konsonan suku kata kedua ikut)."""
    x = np.asarray(x, dtype=float)
    xs, f0 = f0_track(x, sr)
    runs = voiced_runs(f0, min_frames=20, gap=4)
    if len(runs) < 2:
        raise ValueError(f"kata tidak terbagi dua bagian bersuara ({len(runs)})")
    end0 = float(xs[runs[0][1] - 1]) + STEP / 2
    if pos == 0:
        c, f = int((end0 + 0.015) * sr), int(fade_out * sr)
        y = x[:c].copy()
        y[-f:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, f)))
        return np.concatenate([y, np.zeros(int(0.1 * sr))])
    start1 = float(xs[runs[1][0]])
    a = int(min(end0 + 0.01, start1 - 0.005) * sr)
    y = x[a:].copy()
    f = int(fade_in * sr)
    y[:f] *= np.linspace(0, 1, f)
    return np.concatenate([np.zeros(int(0.1 * sr)), y])
