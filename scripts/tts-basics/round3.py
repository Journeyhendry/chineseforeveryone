"""Task 0c stage B (ronde 4 uji dengar): suara P3 mengikuti angka rujukan ChineseFor.Us.

Hanya ANGKA rujukan (data/reference/chinesefor-us.json: panjang, bagian bersuara, hembusan/desis, kontur F0) yang
dipakai; suara/video aslinya tidak ada di repo. Suara akhir tetap P3 (Kokoro) lewat jalur basics.py + basics-audio.yml.

Isi modul:
  - rujukan: ringkasan per awalan / akhiran / suku kata / nada dari JSON, dan aturan "beda nyata":
      panjang selisih > 25 %  ATAU  hembusan p t k q c ch di luar median rujukan +-30 %  ATAU  kontur nada salah arah.
  - alat sinyal: perpanjang/pendekkan bunyi desis/hembusan (derau diperpanjang dengan cermin berulang, tanpa getaran
    berkala) + panjang vokal (PSOLA lewat shape.stretch_vowel), lalu ukur ulang.
  - gerbang file baru: satu suku kata, tanpa klik, batas rentang nada <= 1,3x, -16 LUFS +-1 (Whisper ada di basics.py).

Murni numpy + Praat (praat-parselmouth) supaya bisa dites dengan bunyi sintetis (test_round3.py).
"""
from __future__ import annotations

import contextlib
import json
import statistics as st
from pathlib import Path

import numpy as np

import round2 as r2
import shape as sh

SR = sh.SR
ROOT = Path(__file__).resolve().parent.parent.parent
REF_PATH = ROOT / "data" / "reference" / "chinesefor-us.json"

DUR_TOL = 0.25         # selisih panjang total > 25 % = beda nyata
VOT_TOL = 0.30         # hembusan di luar median rujukan +-30 % = beda nyata (hanya p t k q c ch)
RANGE_CAP = 1.3        # batas rentang nada file baru: <= 1,3x rentang rujukan
RANGE_FLOOR_ST = 1.5   # rujukan nada 1 hampir datar (median 0,5-1 st): batas rentang dihitung dari lantai ini (1,3 x 1,5 = 1,95 st)
LUFS_TARGET, LUFS_TOL = -16.0, 1.0
MIN_REF_DUR = 0.4      # potongan rujukan lebih pendek dari ini tidak dipakai (terpotong)
ASPIRATED = sh.ASPIRATED  # p t k q c ch
NOISE_EDGE = (0.012, 0.012)  # detik di awal / akhir derau yang tidak ikut diulang (letupan, peralihan ke vokal)

# Pemetaan nama bunyi akhir di basics.json -> label rujukan.
FINAL_LABEL = {"v": "ü", "ve": "üe", "vn": "ün", "van": "üan", "ui": "uei"}


# --------------------------------------------------------------------------
# Rujukan
# --------------------------------------------------------------------------

def load_ref(path: Path = REF_PATH) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _med(vals):
    v = [x for x in vals if x is not None]
    return float(st.median(v)) if v else None


def summarize(entries: list[dict]) -> dict | None:
    """Median panjang total (detik), bersuara (detik), hembusan/desis (detik), rentang kontur (st) + jumlah contoh."""
    if not entries:
        return None
    rng = []
    for e in entries:
        c = e.get("f0_contour") or []
        c = c[2:] if len(c) > 6 else c  # dua titik awal sering melonjak (awal bunyi)
        if len(c) >= 4:
            rng.append(float(np.percentile(c, 95) - np.percentile(c, 5)))
    vm, vt = _med([e.get("voiced_ms") for e in entries]), _med([e.get("vot_ms") for e in entries])
    vals = [e["dur"] for e in entries if e.get("dur")]
    vots = [e["vot_ms"] for e in entries if e.get("vot_ms") is not None]
    return {
        "n": len(entries),
        "dur": float(st.median(vals)) if vals else None,
        "dur_min": min(vals) if vals else None, "dur_max": max(vals) if vals else None,
        "voiced": vm / 1000 if vm is not None else None,
        "vot": vt / 1000 if vt is not None else None,
        "vot_min": min(vots, default=None), "vot_max": max(vots, default=None),
        "range_st": _med(rng),
        "f0": _med([e.get("f0_median_hz") for e in entries]),
        "videos": sorted({e["video"] for e in entries}),
    }


def reliable(e: dict) -> bool:
    """Potongan rujukan yang terukur utuh: ada bagian bersuara dan panjang >= 0,4 dtk (potongan 0,22-0,39 dtk tanpa
    bagian bersuara = terpotong/derau, mis. h dan w di daftar urut)."""
    return e.get("voiced_ms") is not None and (e.get("dur") or 0) >= MIN_REF_DUR


def ref_initial(ref: list[dict], ini: str) -> dict | None:
    return summarize([e for e in ref if e["jenis"] == "awalan" and e["label_pinyin"] == ini and reliable(e)])


def ref_final(ref: list[dict], fin: str) -> dict | None:
    fin = FINAL_LABEL.get(fin, fin)
    return summarize([e for e in ref if e["jenis"] == "akhiran" and e["label_pinyin"] == fin and reliable(e)])


def ref_syllable(ref: list[dict], syl: str, tone: int | None = None) -> dict | None:
    return summarize([e for e in ref if e["jenis"] == "suku_kata" and e["label_pinyin"] == syl and reliable(e)
                      and (tone is None or e.get("tone") == tone)])


def ref_tone(ref: list[dict], tone: int) -> dict | None:
    """Contoh nada 2/3/4 hanya 12 (tone_dari = tulisan-layar): angka tipis, dipakai apa adanya dan jumlahnya dilaporkan."""
    return summarize([e for e in ref if e.get("tone_dari") == "tulisan-layar" and e.get("tone") == tone])


def tone_ratio(ref: list[dict], tone: int) -> float:
    """Nada 2/3/4 pada dasarnya lebih pendek dari nada 1 (contoh bertanda di rujukan: median nada 2 0,53 s, 3 0,75 s, 4 0,39 s,
    nada 1 0,75 s). Bunyi akhir di rujukan semuanya nada 1; kata contoh kita yang bernada lain (菜 cài, 我 wǒ) dibandingkan dengan
    panjang rujukan x rasio ini. Tanpa rujukan -> 1."""
    if tone == 1:
        return 1.0
    a, b = ref_tone(ref, tone), ref_tone(ref, 1)
    return float(a["dur"] / b["dur"]) if a and b and a.get("dur") and b.get("dur") else 1.0


def ref_final_tone(ref: list[dict], fin: str, tone: int) -> dict | None:
    """ref_final, panjang (dur, voiced) disesuaikan dengan nada contoh (tone_ratio)."""
    s = ref_final(ref, fin)
    r = tone_ratio(ref, tone)
    if s and r != 1.0:
        s = {**s, "dur": s["dur"] * r, "voiced": s["voiced"] * r, "dur_min": None, "dur_max": None, "ratio": round(r, 3)}
    return s


def tone_direction_ok(tone: int, st_contour) -> bool:
    """Arah kontur nada (semiton, 6+ titik): 1 datar (rentang < 3 st); 2 akhir >= awal + 3; 3 titik terendah di
    tengah, lebih rendah >= 1,5 st dari awal dan >= 3 st dari akhir; 4 akhir <= awal - 5."""
    c = np.asarray([v for v in st_contour if v is not None and np.isfinite(v)], dtype=float)
    if len(c) < 6:
        return False
    n = len(c)
    a, b = np.median(c[:max(2, n // 6)]), np.median(c[-max(2, n // 6):])
    if tone == 1:
        return bool(c.max() - c.min() < 3.0)
    if tone == 2:
        return bool(b - a >= 3.0)
    if tone == 3:
        low = int(np.argmin(c))
        return bool(0.1 * n <= low <= 0.9 * n and a - c.min() >= 1.5 and b - c.min() >= 3.0)
    if tone == 4:
        return bool(a - b >= 5.0)
    return False


def pct(a, b):
    return None if not a or not b else (a - b) / b


def real_difference(ours: dict, ref: dict | None, initial: str | None = None, tone: int | None = None,
                    contour_st=None) -> dict:
    """Aturan "beda nyata" (docs/tasks/task-0c.md): hasil per alasan + `real` (salah satu benar).
    ours: {total, voiced, vot}; ref: summarize(). Tanpa rujukan -> tidak bisa dinilai (real False, noRef True)."""
    out = {"dur": None, "vot": None, "dir": None, "real": False, "noRef": ref is None}
    if ref is None:
        return out
    d = pct(ours.get("total"), ref.get("dur"))
    out["durPct"] = None if d is None else round(100 * d, 1)
    out["dur"] = bool(d is not None and abs(d) > DUR_TOL)
    if initial in ASPIRATED and ref.get("vot"):
        lo, hi = ref["vot"] * (1 - VOT_TOL), ref["vot"] * (1 + VOT_TOL)
        v = ours.get("vot") or 0.0
        out["votRange"] = [round(lo, 3), round(hi, 3)]
        out["vot"] = bool(not lo <= v <= hi)
    if tone and contour_st is not None:
        out["dir"] = not tone_direction_ok(tone, contour_st)
    out["real"] = bool(out["dur"] or out["vot"] or out["dir"])
    return out


# --------------------------------------------------------------------------
# Ukuran
# --------------------------------------------------------------------------

def measure3(x: np.ndarray, sr: int = SR) -> dict:
    """Ukuran satu file (yang sudah ber-sunyi di tepi): bersuara, hembusan/desis, panjang total (awal bunyi ->
    akhir bersuara), F0, rentang nada (st, persentil 5-95), satu suku kata, klik."""
    m = sh.measure(x, sr)
    if not m.get("voicedSec"):
        return {"voicedSec": 0.0}
    # Awal bunyi untuk panjang total: bingkai pertama > puncak - 35 dB (desah/derau lemah sebelum letupan tidak ikut).
    db = sh.frame_db(x, sr)
    loud = np.where(db > db.max() - 35)[0]
    t0 = float(loud[0]) * 0.001 if len(loud) else m["soundStart"]
    t0 = min(max(t0, m["soundStart"]), m["voicedStart"])
    st_c = sh.contour_st(x, sr)
    out = {**m, "total": round(m["voicedEnd"] - t0, 3),
           "single": sh.single_syllable(m), "click": sh.clicks(x, sr)}
    if len(st_c):
        out["rangeSt"] = round(float(np.percentile(st_c, 95) - np.percentile(st_c, 5)), 2)
        out["contourSt"] = [round(float(v), 2) for v in st_c[np.linspace(0, len(st_c) - 1, 21).astype(int)]]
    return out


def range_ok(new_range_st: float | None, ref_range_st: float | None) -> bool:
    """Rentang nada file baru <= 1,3x rentang rujukan (rujukan datar < 1 st: dihitung dari lantai 1 st)."""
    if new_range_st is None:
        return False
    base = max(ref_range_st or 0.0, RANGE_FLOOR_ST)
    return bool(new_range_st <= RANGE_CAP * base)


def lufs_ok(lufs: float | None) -> bool:
    return lufs is not None and abs(lufs - LUFS_TARGET) <= LUFS_TOL


# --------------------------------------------------------------------------
# Alat sinyal
# --------------------------------------------------------------------------

def _xfade(a: np.ndarray, b: np.ndarray, n: int) -> np.ndarray:
    """Sambung a + b dengan silang daya-sama n sampel."""
    n = max(0, min(n, len(a), len(b)))
    if n == 0:
        return np.concatenate([a, b])
    w = np.linspace(0, np.pi / 2, n)
    mix = a[-n:] * np.cos(w) + b[:n] * np.sin(w)
    return np.concatenate([a[:-n], mix, b[n:]])


def mirror_fill(noise: np.ndarray, length: int, fade: int = 48) -> np.ndarray:
    """Derau sepanjang `length` sampel dari `noise`: potongan asli, cermin, asli, cermin ... Titik sambung kontinu
    (cermin dimulai dari sampel terakhir) + silang pendek; tidak ada pola berkala sebesar potongan PSOLA (tidak
    berdengung). Mulai dari awal derau, berakhir tepat `length`."""
    noise = np.asarray(noise, dtype=float)
    if length <= 0:
        return np.zeros(0)
    if length <= len(noise):
        return noise[:length].copy()
    out = noise.copy()
    flip = True
    while len(out) < length + fade:
        piece = noise[::-1] if flip else noise
        out = _xfade(out, piece, fade)
        flip = not flip
    return out[:length]


def retime_noise(y: np.ndarray, t_start: float, t_end: float, target_sec: float, sr: int = SR,
                 edge: tuple[float, float] = NOISE_EDGE) -> np.ndarray:
    """Ubah panjang bagian derau [t_start, t_end] (letupan/hembusan/desis, tanpa getaran) menjadi `target_sec`:
    tepi awal (letupan) dan tepi akhir (peralihan ke vokal) tetap, bagian tengahnya diisi ulang (diperpanjang
    dengan cermin, atau dipotong). Bagian setelah t_end ikut bergeser. Derau terlalu pendek tidak diubah."""
    a, b = int(t_start * sr), int(t_end * sr)
    ea, eb = int(edge[0] * sr), int(edge[1] * sr)
    mid = y[a + ea:b - eb]
    if len(mid) < int(0.010 * sr):
        return y
    want_mid = max(int(0.010 * sr), int(round(target_sec * sr)) - ea - eb)
    if abs(want_mid - len(mid)) < int(0.002 * sr):
        return y
    new_mid = mid[:want_mid].copy() if want_mid < len(mid) else mirror_fill(mid, want_mid)
    fade = min(48, len(new_mid) // 4)
    return _xfade(_xfade(y[:a + ea], new_mid, fade), y[b - eb:], fade)


def retime_syllable(y: np.ndarray, initial: str, vowel: str, target_voiced: float | None,
                    target_noise: float | None, flat_st: float | None = None, sr: int = SR,
                    squeeze: bool = False) -> tuple[np.ndarray, dict]:
    """Vokal -> `target_voiced` (PSOLA, hanya vokal; shape.stretch_vowel) lalu derau (hembusan/desis) -> `target_noise`.
    target None = bagian itu tidak diubah. Nada tidak diubah kecuali flat_st (nada 1 didatarkan)."""
    info: dict = {}
    z = y
    if target_voiced:
        z, vinfo = sh.stretch_vowel(z, sr, initial, target_voiced, flat_st, squeeze=squeeze)
        info["vowel"] = vinfo
    if target_noise:
        # derau = awal letupan/desis -> awal getaran suara (ukuran yang sama dengan hembusan/VOT di gerbang)
        m = sh.measure(z, sr)
        t0, t1 = m["burst"], m["voicedStart"]
        info["noiseBefore"] = round(t1 - t0, 3)
        if t1 - t0 > 0.02:
            z = retime_noise(z, t0, t1, target_noise, sr)
            info["noiseTarget"] = round(target_noise, 3)
        else:
            info["noiseSkipped"] = "derau < 20 ms"
    return z, info


# --------------------------------------------------------------------------
# Rencana per file baru (id -> dasar, sasaran)
# --------------------------------------------------------------------------

LETTER_PREFIX, FINAL_PREFIX, TONE_PREFIX = "py-r3-", "py-r3-f-", "tn4-"
R3_PREFIXES = (LETTER_PREFIX, TONE_PREFIX)  # py-r3-f-* ikut awalan py-r3-
NOISE_TARGET_INITIALS = ASPIRATED | {"z", "x"}  # derau (hembusan/desis) diatur ke median rujukan
# Contoh nada yang dipakai situs sekarang -> file dasar. tn4-<suku kata><nada>.
TONE_BASE = {"ma": "tn3", "ba": "tn3", "yi": "tn3", "tang": "tn2"}
BANDEL = {  # id baru -> (hanzi, pinyin, suku kata rujukan, file dasar berurutan)
    "tn4-wu3": ("五", "wǔ", "wu", ["ph-n5", "py-f-u"]),
    "tn4-ji1": ("机", "jī", "ji", ["rd-ji1-673a", "py-i-j", "py-r-j"]),
}
Z_BAND = (0.074, 0.117)  # desis z (detik): rentang rujukan video 3dc24305 + 82df46eb


def kind_of(aid: str) -> str:
    if aid.startswith(FINAL_PREFIX):
        return "final"
    if aid.startswith(LETTER_PREFIX):
        return "letter"
    if aid.startswith(TONE_PREFIX):
        return "tone"
    raise ValueError(aid)


def shape_points(ref: list[dict], tone: int, n: int = 11) -> list[tuple[float, float]] | None:
    """Bentuk kontur nada dari contoh nada rujukan (tulisan-layar): tiap kontur 20 titik diinterpolasi ke n titik,
    median per titik (semiton relatif median). None bila tidak ada contoh."""
    cs = []
    for e in ref:
        if e.get("tone_dari") == "tulisan-layar" and e.get("tone") == tone and e.get("f0_contour"):
            c = np.asarray(e["f0_contour"], dtype=float)
            cs.append(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(c)), c))
    if not cs:
        return None
    m = np.median(np.vstack(cs), axis=0)
    return [(round(i / (n - 1), 3), round(float(v), 2)) for i, v in enumerate(m)]


def plan_item(aid: str, hanzi: str, pinyin: str, ref: list[dict], files: dict) -> dict:
    """Dasar dan sasaran file baru `aid`. files = manifest files (untuk memastikan dasar ada)."""
    k = kind_of(aid)
    ini, fin, tone = sh.split_pinyin(pinyin)
    if k == "letter":
        key = aid[len(LETTER_PREFIX):]
        summ = ref_initial(ref, key)
        bases = ["py-r2-z", "py-r-z"] if key == "z" else [f"py-r-{key}"]
        out = {"kind": k, "initial": key, "tone": 1, "ref": summ, "bases": bases, "rangeRef": None,
               "targetVoiced": summ["voiced"] if summ else None,
               "targetNoise": (summ["vot"] if summ and key in NOISE_TARGET_INITIALS else None)}
        if key == "z":  # z: sasaran angka dari video pelajaran 6 (rencana 0c) dan tabel sorot
            out["targetNoise"] = summ["vot"]
        return out
    if k == "final":
        key = aid[len(FINAL_PREFIX):]
        summ = ref_final_tone(ref, key, tone)
        rr = (ref_tone(ref, tone) or {}).get("range_st") if tone != 1 else None
        return {"kind": k, "initial": "", "tone": tone, "ref": summ, "bases": [f"py-f-{key}"], "rangeRef": rr,
                "targetVoiced": summ["voiced"] if summ else None, "targetNoise": None}
    # contoh nada / suku kata bandel
    range_ref = (ref_tone(ref, tone) or {}).get("range_st") if tone != 1 else None
    if aid in BANDEL:
        _, _, syl, bases = BANDEL[aid]
        summ = ref_syllable(ref, syl, 1 if tone == 1 else None)
    else:
        syl, t = aid[len(TONE_PREFIX):-1], int(aid[-1])
        bases = [f"{TONE_BASE[syl]}-{syl}{t}"] + ([f"tn-{syl}{t}"] if t == 3 and syl == "yi" else [])
        summ = ref_syllable(ref, syl, 1) if t == 1 else ref_tone(ref, t)
        if syl == "yi" and t == 3:
            bases = ["tn-yi3", "tn3-yi3"]  # 椅: P3 asli lolos Whisper, tn3 tidak (bandel)
    bandel = aid in BANDEL or aid == "tn4-yi3"
    return {"kind": "tone", "initial": ini, "tone": tone, "ref": summ, "bases": bases,
            "targetVoiced": summ["voiced"] if summ else None, "targetNoise": None,
            "rangeRef": range_ref, "bandel": bandel, "squeeze": aid == "tn4-ji1",
            "shape": shape_points(ref, tone) if tone == 3 and bandel else None}


@contextlib.contextmanager
def shape_override(tone: int, points: list[tuple[float, float]]):
    """Pakai bentuk kontur rujukan (shape_points) untuk `tone` di round2.teach2_contour selama blok ini."""
    old = r2.TEACH2_SHAPES[tone]
    r2.TEACH2_SHAPES[tone] = [(float(p), float(v)) for p, v in points]
    try:
        yield
    finally:
        r2.TEACH2_SHAPES[tone] = old


def decay_noise(y: np.ndarray, db: float, sr: int = SR) -> np.ndarray:
    """Desis/hembusan (letupan -> awal getaran) dilemahkan berangsur sebesar `db` dB dari awal ke akhir, seperti afrikat
    sungguhan (ts: letupan keras lalu desis surut). Tanpa ini desis yang diperpanjang datar dan terdengar seperti s."""
    m = sh.measure(y, sr)
    a, b = int((m["burst"] + NOISE_EDGE[0]) * sr), int((m["voicedStart"] - 0.010) * sr)
    if db <= 0 or b - a < int(0.03 * sr):
        return y
    z = np.array(y, dtype=float)
    z[a:b] *= 10 ** (-db * np.linspace(0, 1, b - a) / 20)
    return z
