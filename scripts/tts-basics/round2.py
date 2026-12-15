"""Task 0b ronde 2: perbaikan 12 contoh nada (妈麻马骂, 八拔把爸, 衣姨椅意 -> `tn3-*`) dan bunyi huruf z (`py-r2-z`).

Dasar perbaikan = diagnosa ronde 2 (docs/tasks/task-0b2-hasil.md, scripts/tts-basics/report_0b2.py):
  - 八: P3 mengucapkan b dengan dengung keras (getaran bibir tertutup, F1 ~300 Hz, tanpa energi > 2 kHz) 60-120 ms
    SEBELUM letupan, selevel vokal, lalu lembah 10-16 dB -> dua puncak kenyaringan ("嗯吧 / 嘣吧").
    Perbaikan: buang semua getaran sebelum letupan (file mulai dari letupan b, seperti rekaman asli audio-cmn).
  - 麻/骂 (dan 妈 马): bunyi m 100-120 ms selevel vokal (rekaman asli 60-80 ms, naik pelan) dan ekor vokal yang
    berubah warna (a -> ə/i, F1 turun, F2 naik) + ekor serak/desah; kontur ronde 1 menaruh puncak nada 2 / dasar
    nada 4 tepat di ekor itu -> terdengar suku kata kedua ("妈妈", "Mario").
    Perbaikan: m dipendekkan ke <= 70 ms dengan awal yang naik pelan, ekor yang berubah warna dipotong (fade 40 ms).
  - 衣: vokal i P3 lebih terbuka (F1 ~430-480 Hz, asli ~300) dan di 20-30 % akhir bergeser ke e (F1 naik,
    F2 turun ~600 Hz) -> "ye / 耶". Perbaikan: ekor yang bergeser dipotong; dasar P3 dengan i paling stabil dipilih.
  - Kontur nada: ronde 1 memakai garis patah dengan rentang 10-11,5 st di seluruh bagian bersuara (termasuk
    m / dengung / ekor). Ronde 2: kurva halus (PCHIP, tanpa sudut) mengikuti bentuk rekaman asli audio-cmn dan guru,
    rentang ~9 st, dipasang hanya di vokal (bunyi m / letupan memegang nada awal); kekuatan lebih ringan dicoba bila
    suara jadi kasar (HNR turun / jitter naik dibanding dasar P3 tanpa setelan).
  - z (zī): dasar P3 punya getaran ~"i/e" sebelum desis ts, dan ronde 1 meregang vokal dari awal getaran itu sehingga
    bagian depan itu jadi ~380 ms; desis ts praktis hilang (VOT terukur 8 ms; rekaman asli: desis 104 ms).
    Perbaikan: buang getaran sebelum desis, syaratkan desis ts 25-110 ms, regang HANYA vokal setelah desis.

Murni numpy + Praat (praat-parselmouth) supaya bisa dites dengan bunyi sintetis (test_round2.py).
"""
from __future__ import annotations

import numpy as np

import quality as q
import shape as sh

SR = sh.SR
HOP = 0.01

# Kontur mengajar ronde 2: titik (posisi 0..1 bagian VOKAL, semiton relatif tengah rentang P3), diinterpolasi PCHIP
# (halus, tidak melewati titik). Bentuk = rekaman asli audio-cmn (ma/ba/yi/tang, diukur di report_0b2) + guru:
# nada 2 rendah datar lalu naik di separuh akhir; nada 3 turun, tertahan rendah, naik sedikit; nada 4 sedikit
# tertahan di atas lalu jatuh makin cepat. Rentang ~9 st (ronde 1: 10-11,5 st; asli 6-9 st; guru 10-15 st).
TEACH2_SHAPES: dict[int, list[tuple[float, float]]] = {
    1: [(0.0, 2.2), (1.0, 2.2)],
    2: [(0.0, -2.2), (0.3, -2.6), (0.5, -1.6), (0.8, 3.6), (1.0, 7.0)],
    3: [(0.0, 1.0), (0.2, -0.8), (0.5, -5.8), (0.72, -6.0), (1.0, -1.8)],
    4: [(0.0, 5.0), (0.15, 4.8), (0.55, 1.0), (1.0, -4.6)],
}
N_CONTOUR = 41
STRENGTHS = (1.0, 0.9, 0.8)

MURMUR_MAX = 0.07     # bunyi m paling lama (detik) setelah dipendekkan
PREVOICE_MAX_MS = 15  # getaran sebelum letupan b / desis z yang masih boleh
TARGET_VOICED = 0.40  # panjang bagian bersuara contoh nada (guru ~0,42 s); vokal diregang paling banyak x1,5
MAX_STRETCH = 1.5
OFFGLIDE_BARK = 1.2   # vokal di ekor yang bergeser > 1,2 Bark dari tengah vokal = ekor berubah warna
Z_FRIC = (0.025, 0.110)  # desis ts untuk z (detik): ada, tetapi pendek (tanpa hembusan); asli audio-cmn 0,104 s


def bark(f):
    f = np.asarray(f, dtype=float)
    return 13 * np.arctan(0.00076 * f) + 3.5 * np.arctan((f / 7500) ** 2)


def vowel_of(pinyin: str) -> str:
    """'má' -> 'a', 'yī' -> 'i', 'zī' -> 'ii' (vokal apikal)."""
    ini, fin, _ = sh.split_pinyin(pinyin)
    if fin == "i" and ini in ("z", "c", "s", "zh", "ch", "sh", "r"):
        return "ii"
    return fin


def tracks(x: np.ndarray, vowel: str, sr: int = SR) -> dict:
    """Bingkai 10 ms: waktu, kenyaringan (dB rel. puncak), energi > 2 kHz dan < 600 Hz (dB rel. puncak), F0, F1, F2."""
    import parselmouth
    from parselmouth.praat import call

    x = np.asarray(x, dtype=float)
    env = sh.frame_db(x, sr, hop=HOP, win=0.02)
    hf = sh.frame_db(sh.highpass(x, sr, 2000.0), sr, hop=HOP, win=0.02)
    lf = sh.frame_db(sh.lowpass(x, sr, 600.0), sr, hop=HOP, win=0.02)
    n = min(len(env), len(hf), len(lf))
    pk = env.max()
    t = np.arange(n) * HOP + 0.01  # tengah jendela 20 ms
    xs, f0 = q.f0_frames(x, sr)
    f0i = np.interp(t, xs, f0, left=0, right=0) if len(xs) else np.zeros(n)
    near = np.array([np.min(np.abs(xs - tt)) if len(xs) else 1 for tt in t])
    f0i[near > 0.006] = 0
    # F0 yang diinterpolasi di tepi bersuara bisa setengah: pakai nilai bingkai terdekat
    if len(xs):
        idx = np.clip(np.searchsorted(xs, t), 0, len(xs) - 1)
        f0i = np.where(near <= 0.006, f0[idx], 0.0)
    nf, ceil = q.formant_settings(vowel)
    snd = parselmouth.Sound(x, sampling_frequency=sr)
    fm = call(snd, "To Formant (burg)", 0.005, nf, ceil, 0.025, 50)
    f1 = np.array([call(fm, "Get value at time", 1, tt, "hertz", "Linear") for tt in t])
    f2 = np.array([call(fm, "Get value at time", 2, tt, "hertz", "Linear") for tt in t])
    return {"t": t, "env": env[:n] - pk, "hf": hf[:n] - pk, "lf": lf[:n] - pk, "f0": f0i, "f1": f1, "f2": f2}


def _med3(a):
    a = np.asarray(a, dtype=float)
    out = np.full(len(a), np.nan)
    for i in range(len(a)):
        w = a[max(0, i - 1):i + 2]
        w = w[np.isfinite(w)]
        if len(w):
            out[i] = np.median(w)
    return out


def segment(x: np.ndarray, initial: str, vowel: str, sr: int = SR) -> dict:
    """Bagian suku kata (detik): awal bunyi, awal getaran, letupan/desis, awal vokal, akhir vokal sebelum ekor yang
    berubah warna atau melemah, panjang bunyi m, getaran sebelum letupan, pergeseran vokal di ekor (Bark)."""
    tr = tracks(x, vowel, sr)
    t, env, hf, lf, f0 = tr["t"], tr["env"], tr["hf"], tr["lf"], tr["f0"]
    f1, f2 = _med3(tr["f1"]), _med3(tr["f2"])
    loud = np.where(env > -30)[0]
    if not len(loud):
        raise RuntimeError("sunyi")
    i_sound = int(loud[0])
    voiced = np.where((f0 > 0) & (env > -25))[0]
    if not len(voiced):
        raise RuntimeError("tidak ada bagian bersuara")
    i_von = int(voiced[0])
    i_voff = int(voiced[-1])
    # awal vokal
    i_vow = i_von
    if vowel == "a":
        cand = np.where((np.arange(len(t)) >= i_von) & (f1 >= 550) & (env > -12) & (f0 > 0))[0]
        if len(cand):
            i_vow = int(cand[0])
    elif vowel == "ii" or initial in sh.UNASPIRATED | sh.ASPIRATED:
        pass
    # letupan b / desis z: kenaikan energi > 2 kHz terbesar sebelum (atau di) awal vokal
    i_burst = i_sound
    fric = 0.0
    if initial in ("b", "p", "d", "t", "g", "k"):
        lo = max(i_sound, i_vow - 8)
        seg = hf[lo:i_vow + 2]
        if len(seg) > 1:
            d = np.diff(seg)
            i_burst = lo + 1 + int(np.argmax(d))
    elif initial in ("z", "c", "s", "zh", "ch", "sh", "j", "q", "x"):
        # desis = bingkai keras dengan energi > 2 kHz dekat kenyaringan total (pusat spektrum tinggi) tanpa F0
        noisy = (hf > env - 6) & (env > -35)
        # bagian desis terakhir sebelum vokal apikal (getaran sebelumnya = dengung, bukan vokal)
        idx = np.where(noisy[:i_voff])[0]
        if len(idx):
            # kelompok bingkai desis yang berurutan; pilih kelompok terakhir yang diikuti getaran
            groups, s = [], idx[0]
            for a, b in zip(idx[:-1], idx[1:]):
                if b - a > 2:
                    groups.append((s, a))
                    s = b
            groups.append((s, idx[-1]))
            g = max(groups, key=lambda ab: (ab[1] - ab[0], ab[0]))
            i_burst = int(g[0])
            after = np.where((np.arange(len(t)) > g[1]) & (f0 > 0) & (env > -20))[0]
            if len(after):
                i_vow = int(after[0])
            fric = (i_vow - i_burst) * HOP
    # getaran sebelum letupan/desis
    pre = np.where((np.arange(len(t)) >= i_sound) & (np.arange(len(t)) < i_burst - 1) & (lf > -35) & (env > -35))[0]
    prevoice = len(pre) * HOP
    # bunyi m: dari awal getaran sampai awal vokal
    murmur = (i_vow - i_von) * HOP if initial in ("m", "n", "l") else 0.0
    # akhir vokal: dari 60 % vokal, ekor yang bergeser > OFFGLIDE_BARK dari tengah vokal (2 bingkai) atau < -15 dB
    i_end = i_voff
    lo, hi = i_vow + int(0.3 * (i_voff - i_vow)), i_vow + int(0.6 * (i_voff - i_vow))
    ok = np.isfinite(f1[lo:hi + 1]) & np.isfinite(f2[lo:hi + 1])
    off_shift = 0.0
    if ok.sum() >= 2:
        r1, r2 = np.median(f1[lo:hi + 1][ok]), np.median(f2[lo:hi + 1][ok])
        dist = np.hypot(bark(f1) - bark(r1), bark(f2) - bark(r2))
        dist = np.where(np.isfinite(dist), dist, 0.0)
        tail = range(hi, i_voff + 1)
        for i in tail:
            if (dist[i] > OFFGLIDE_BARK and i + 1 <= i_voff and dist[i + 1] > OFFGLIDE_BARK) or env[i] < -15:
                i_end = i
                break
        # pergeseran ekor: median Bark bingkai 80-100 % bagian bersuara yang masih keras (> -12 dB) vs tengah vokal
        k0 = i_vow + int(0.8 * (i_voff - i_vow))
        sel = [i for i in range(k0, i_voff + 1) if env[i] > -12]
        off_shift = float(np.median(dist[sel])) if sel else 0.0
    return {
        "soundStart": round(float(t[i_sound] - 0.01), 3), "voiceOn": round(float(t[i_von] - 0.005), 3),
        "burst": round(float(t[i_burst] - 0.01), 3), "vowelOn": round(float(t[i_vow] - 0.005), 3),
        "voiceOff": round(float(t[i_voff] + 0.005), 3), "vowelEnd": round(float(t[i_end]), 3),
        "murmurSec": round(murmur, 3), "prevoiceMs": round(prevoice * 1000), "fricSec": round(fric, 3),
        "offglideBark": round(off_shift, 2),
    }


def front_part_sec(x: np.ndarray, sr: int = SR) -> float:
    """z: panjang bagian bersuara di AWAL yang ber-F2 tinggi (> 2400 Hz, mirip i/e) sebelum vokal apikal ɿ (F2 ~1500-1900 Hz)
    mulai (3 bingkai berturut F2 < 2100 Hz). Rekaman asli zi1 = 0; py-r-z ronde 1 ~0,4 s (bagian "i/e" sebelum z)."""
    tr = tracks(x, "i", sr)
    f2 = _med3(tr["f2"])
    v = np.where((tr["f0"] > 0) & (tr["env"] > -20))[0]
    if not len(v):
        return 0.0
    i0 = int(v[0])
    for i in range(i0, len(f2) - 2):
        if all(np.isfinite(f2[i + k]) and f2[i + k] < 2100 for k in range(3)):
            return round((i - i0) * HOP, 3)
    return round((int(v[-1]) - i0) * HOP, 3)


def fade(y: np.ndarray, sr: int, start: float | None = None, end: float | None = None,
         fin: float = 0.0, fout: float = 0.0) -> np.ndarray:
    """Potong [start, end] (detik) dengan fade-in/out linear `fin`/`fout` detik."""
    a = 0 if start is None else max(0, int(start * sr))
    b = len(y) if end is None else min(len(y), int(end * sr))
    z = np.array(y[a:b], dtype=float)
    ni, no = int(fin * sr), int(fout * sr)
    if ni:
        z[:ni] *= np.linspace(0, 1, ni) ** 1.5
    if no:
        z[-no:] *= np.linspace(1, 0, no)
    return z


def clean(x: np.ndarray, initial: str, vowel: str, sr: int = SR) -> tuple[np.ndarray, dict]:
    """Bersihkan dasar P3: buang getaran sebelum letupan b / desis z, pendekkan m ke <= MURMUR_MAX (awal naik pelan),
    potong ekor vokal yang berubah warna. Diberi sunyi 0,15 s di depan/belakang (seperti normalisasi 4c).
    Hasil: (sinyal, info dengan segmen sebelum dan sesudah)."""
    s0 = segment(x, initial, vowel, sr)
    start, fin = s0["soundStart"] - 0.005, 0.005
    if initial in ("b", "z", "d", "g", "j", "zh") and s0["prevoiceMs"] > PREVOICE_MAX_MS:
        start, fin = s0["burst"] - 0.003, 0.002
    if initial in ("m", "n", "l") and s0["murmurSec"] > MURMUR_MAX:
        start, fin = s0["vowelOn"] - MURMUR_MAX, 0.03
    end = max(s0["vowelEnd"] + 0.02, s0["vowelOn"] + 0.12)
    end = min(end, len(x) / sr)
    y = fade(x, sr, start, end, fin=fin, fout=0.04)
    pad = np.zeros(int(0.15 * sr))
    y = np.concatenate([pad, y, pad])
    info = {"before": s0, "cutStart": round(start, 3), "cutEnd": round(end, 3),
            "trimmedHeadSec": round(max(0.0, start - s0["soundStart"]), 3),
            "trimmedTailSec": round(max(0.0, s0["voiceOff"] - end), 3)}
    return y, info


def pchip(px, py, xs) -> np.ndarray:
    """Interpolasi kubik monoton (Fritsch-Carlson): halus, tanpa sudut, tidak melampaui titik."""
    px, py = np.asarray(px, dtype=float), np.asarray(py, dtype=float)
    if len(px) == 2:
        # dua titik: kurva S halus (kosinus)
        u = np.clip((np.asarray(xs) - px[0]) / (px[1] - px[0]), 0, 1)
        return py[0] + (py[1] - py[0]) * (1 - np.cos(np.pi * u)) / 2
    h = np.diff(px)
    d = np.diff(py) / h
    m = np.zeros(len(px))
    for k in range(1, len(px) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    m[0], m[-1] = d[0], d[-1]
    for k in (0, len(px) - 1):  # ujung: jangan berlawanan arah
        j = 0 if k == 0 else len(d) - 1
        if m[k] * d[j] <= 0:
            m[k] = 0.0
    xs = np.asarray(xs, dtype=float)
    out = np.empty_like(xs)
    for i, xv in enumerate(xs):
        k = int(np.clip(np.searchsorted(px, xv) - 1, 0, len(px) - 2))
        tt = (xv - px[k]) / h[k]
        h00, h10 = 2 * tt ** 3 - 3 * tt ** 2 + 1, tt ** 3 - 2 * tt ** 2 + tt
        h01, h11 = -2 * tt ** 3 + 3 * tt ** 2, tt ** 3 - tt ** 2
        out[i] = h00 * py[k] + h10 * h[k] * m[k] + h01 * py[k + 1] + h11 * h[k] * m[k + 1]
    return out


def teach2_contour(tone: int, ref: tuple[float, float], strength: float = 1.0, n: int = N_CONTOUR) -> np.ndarray:
    """Kontur (semiton absolut) bagian vokal, di sekitar tengah rentang P3 `ref`; strength < 1 = setelan lebih ringan."""
    mid = (ref[0] + ref[1]) / 2
    px, pv = zip(*TEACH2_SHAPES[tone])
    return mid + strength * pchip(px, pv, np.linspace(0, 1, n))


def voiced_end(s: dict, tone: int) -> float:
    """Akhir bagian yang diberi kontur nada. Nada 1/3/4: sampai `vowelEnd` + 20 ms (seperti ronde 2). Nada 2 (task 0c stage
    B2a): sampai akhir bagian bersuara (`voiceOff`): bila vokal diregang, `vowelEnd` bisa 60-80 ms sebelum bagian bersuara
    berakhir dan nada tertahan datar di puncak (+5,6 st) di ekor, padahal nada 2 harus naik sampai akhir."""
    if tone == 2:
        return max(s["vowelOn"] + 0.08, s["voiceOff"] - 0.005)
    return min(s["voiceOff"], s["vowelEnd"] + 0.02)


def retune(y: np.ndarray, initial: str, vowel: str, tone: int, ref: tuple[float, float], strength: float = 1.0,
           target_voiced: float = TARGET_VOICED, sr: int = SR) -> tuple[np.ndarray, dict]:
    """Pasang kontur ronde 2 di vokal (bunyi m / dengung memegang nada awal) + regang vokal sampai bagian bersuara
    ~target_voiced (paling banyak x MAX_STRETCH; tidak dipendekkan). Bagian sebelum awal vokal disalin persis."""
    s = segment(y, initial, vowel, sr)
    v0, v1 = s["vowelOn"], voiced_end(s, tone)
    on = s["voiceOn"] if initial not in ("z", "c", "s") else s["vowelOn"]
    cur = v1 - on
    k = 1.0
    pts = None
    if cur < target_voiced - 0.01:
        vowel_len = v1 - v0
        # bagian vokal tengah [v0+0,03, v1-0,04] diregang faktor k (peralihan 15 ms)
        protect = 0.03
        k = min(MAX_STRETCH, max(1.0, sh.stretch_factor(vowel_len, protect, vowel_len + target_voiced - cur)))
        a = v0 + protect
        b = max(a + 0.05, v1 - 0.04)
        pts = [(0.0, 1.0), (a, 1.0), (a + sh.RAMP, k), (b - sh.RAMP, k), (b, 1.0), (len(y) / sr, 1.0)]
    target = teach2_contour(tone, ref, strength)
    # pitch tier: tahan nada awal dari awal getaran sampai awal vokal, kontur di vokal, gerak nada selesai 30 ms
    # sebelum akhir (bagian fade) lalu ditahan -- supaya naik/turun terakhir terdengar, tidak hilang di fade.
    v_end = max(v0 + 0.08, v1 - 0.03)
    pre_n = max(0, int(round((v0 - on) / HOP)))
    n_vow = max(8, int(round((v_end - v0) / HOP)))
    post_n = max(0, int(round((v1 - v_end) / HOP)))
    st = np.concatenate([np.full(pre_n, target[0]), np.interp(np.linspace(0, 1, n_vow), np.linspace(0, 1, len(target)),
                                                              target), np.full(post_n, target[-1])])
    z = sh.manipulate(y, sr, pts, (on, v1, st))
    cut = on if initial in sh.SONORANT | sh.GLIDE or initial == "" else v0
    z = sh.splice(y, z, max(0.0, cut - 0.002), sr)
    return z, {"stretch": round(k, 3), "contourOn": round(on, 3), "contourOff": round(v1, 3),
               "targetSt": [round(float(v - (ref[0] + ref[1]) / 2), 2) for v in target[::5]]}


def tone_shape_ok(tone: int, st) -> tuple[bool, str, dict]:
    """Syarat bentuk ronde 1 (shape.shape_ok) pada kontur terukur."""
    m = sh.shape_metrics(st)
    ok, why = sh.shape_ok(tone, m)
    return ok, why, m


TONE_VOICED = (0.28, 0.55)  # panjang bagian bersuara contoh nada (detik): guru ~0,42, asli audio-cmn 0,22-0,42, ronde 1 0,31-0,43


def tone_duration_ok(voiced_sec) -> bool:
    """Contoh nada tidak boleh terpotong pendek (versi 1 sempat memilih 八 0,17 s karena ekor vokal ikut terbuang)."""
    return voiced_sec is not None and TONE_VOICED[0] <= voiced_sec <= TONE_VOICED[1]


def vowel_rank(vowel: str, cand: dict, cmn: dict | None = None) -> float:
    """Skor kedekatan vokal (makin besar makin baik), untuk mengurutkan kandidat yang sama-sama lolos ukuran objektif.
    i: F1 tengah paling rendah (i sempit seperti rekaman asli ~300 Hz, bukan i terbuka 450-570 Hz yang terdengar "ie/ye"),
    dibulatkan per 30 Hz supaya beda kecil tidak mengalahkan setelan yang lebih ringan. Vokal lain: jarak Bark ke rekaman
    asli (dibulatkan 0,25) bila ada; tanpa angka -> 0."""
    f = ((cand or {}).get("formants") or {}).get("p50")
    if vowel == "i":
        if not f or f[0] is None:
            return -99.0
        return -float(round(f[0] / 30.0))
    d = None
    if cmn and cmn.get("formants") and (cand or {}).get("formants"):
        d = q.formant_distance(cand["formants"], cmn["formants"])
    return 0.0 if d is None else -round(d * 4) / 4


def natural_checks(cand: dict, base: dict, initial: str) -> dict:
    """Cek kealamian file baru vs dasar P3 tanpa setelan (hasil quality.analyse): satu suku kata, tanpa klik,
    HNR tidak turun > 1,5 dB, jitter tidak naik > 0,5 poin, kontur halus (lompatan antar 10 ms <= 1,5 st, tanpa
    retak), tanpa getaran sebelum letupan (b/z), vokal ekor tidak bergeser > OFFGLIDE_BARK."""
    qc, qb = cand.get("quality") or {}, base.get("quality") or {}
    c = cand.get("contour") or {}
    out = {
        "single": bool(cand.get("single")),
        "noClick": not cand.get("click"),
        "hnr": (qc.get("hnr") is not None and qb.get("hnr") is not None and qc["hnr"] >= qb["hnr"] - 1.5),
        "jitter": (qc.get("jitter") is not None and qb.get("jitter") is not None and qc["jitter"] <= qb["jitter"] + 0.5),
        "smooth": bool(c.get("ok") and c.get("maxJump", 9) <= 1.5 and c.get("breaks", 9) == 0),
        "offglide": cand.get("seg", {}).get("offglideBark", 9) <= OFFGLIDE_BARK,
    }
    if initial in ("b", "z"):
        out["noPrevoice"] = cand.get("seg", {}).get("prevoiceMs", 99) <= PREVOICE_MAX_MS
    return out
