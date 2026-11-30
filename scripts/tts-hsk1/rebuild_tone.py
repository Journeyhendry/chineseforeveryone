#!/usr/bin/env python3
"""Task 4c · D. Perbaiki nada/durasi file P3/L3 yang berbendera; ganti hanya bila skor membaik dan Whisper tetap lolos.

Suara tidak diganti (P3 zf_001 / L3 zm_010). Hanya file yang SUDAH ada diolah ulang dengan Praat Manipulation (PSOLA):
  nada   : kontur F0 tiap suku kata digeser ke templat penutur asli (tone-templates.json) sebesar `strength`
           (0..1), lalu rentang nada dilebarkan <= WIDEN_MAX; mode "level" (kata, 1-4 suku kata: tinggi templat
           relatif median suara) atau "shape" (kalimat: hanya bentuk, tinggi tetap di tinggi lokal);
  durasi : suku kata yang lebih pendek dari target (p10 rujukan; 1.0 x p5 untuk kalimat) dipanjangkan lewat DurationTier,
           maksimum STRETCH_MAX x.
Kandidat: strength 0.5 / 0.75 / 1.0; dipilih yang SKOR-nya (tone_score.combined_score) tertinggi, tetapi kekuatan terkecil
yang skornya >= terbaik - TIE. Hasil dienkode ulang (loudnorm -16 LUFS, mono 64 kbps, 24 kHz) lalu DIUKUR ULANG dari mp3.

  rebuild_tone.py plan [--sentences N] [--control N]        cetak daftar shard (JSON, untuk matrix)
  rebuild_tone.py shard --shard I --shards N --work DIR     buat + ukur + cek Whisper; tulis DIR/out
  rebuild_tone.py merge --inputs DIR...                     pasang pemenang di public/audio/hsk1, perbarui manifest
  rebuild_tone.py local --keys K...                         uji lokal tanpa Whisper (tulis ke --work, tidak mengubah repo)

PERHATIAN: menjalankan ulang build-audio.yml dengan retry_failed/recheck dapat membuat ulang file dan menimpa hasil
penyetelan ini (hash item tidak berubah, jadi file yang LOLOS tidak disentuh; hanya yang gagal Whisper bisa diganti).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import sys
import time
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts" / "tts"))

import tone_analysis as ta  # noqa: E402
import tone_score as ts  # noqa: E402

DATA = ROOT / "data" / "hsk1"
AUDIO = ROOT / "public" / "audio" / "hsk1"
STRENGTHS = (0.5, 0.75, 1.0)
TIE = 0.01
WIDEN_MAX = 1.5          # rentang nada paling besar 1.5x (batas aman, tidak seperti robot)
SHIFT_CAP = 7.0          # geseran F0 per bingkai paling besar (semitone)
STRETCH_MAX = 1.5        # pemanjangan suku kata paling besar
SENT_SHORT_TARGET = 1.0  # kalimat: target = p5 kelas "word" x SENT_SHORT_FACTOR x ini (sama dengan batas bendera)
MIN_GAIN = 0.02
SENT_MIN_GAIN = 0.10  # kalimat: hanya diganti bila skor naik jelas (>= 0.10); tanpa telinga, metode ini belum terbukti aman di kalimat
SAMPLE_RATE = 24000
PRIORITY = {"word": 0, "word-slow": 1, "casual": 2, "casual-slow": 3, "dialog": 4, "scene": 5, "sentence": 6}
# Jenis kelas kalimat: dibatasi --sentences (FIX_SENTENCES) dan butuh kenaikan skor SENT_MIN_GAIN. Baris adegan (task 6c)
# diurutkan sebelum kalimat Tatoeba (PRIORITY), jadi kalimat lama yang sudah dicoba tidak menghabiskan jatahnya.
SENTENCE_KINDS = {"sentence", "scene"}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# Kontur target dan faktor durasi (murni)
# --------------------------------------------------------------------------

RANGE_CAP = 1.3          # ronde 3: rentang nada hasil koreksi <= 1,3 x median rentang rujukan asli (kelas+nada)
RANGE_CAP_TARGET = 1.1   # batas yang dipakai saat MENYETEL (cadangan untuk galat PSOLA/pelacak F0); gerbang memakai RANGE_CAP


def cap_range(out: np.ndarray, ref_range: float | None, cap: float = RANGE_CAP) -> np.ndarray:
    """Ronde 3: rentang (maks - min) kontur hasil koreksi tidak boleh melebihi cap x median rentang rujukan; bila lebih,
    simpangan terhadap rata-rata dipersempit (bentuk tetap)."""
    if not ref_range or len(out) < 2:
        return out
    got = float(out.max() - out.min())
    lim = cap * float(ref_range)
    if got <= lim or got < 1e-6:
        return out
    m = float(out.mean())
    return m + (lim / got) * (out - m)


def target_track(st, times, syl, tpl, med, strength, mode, cls="word", neutral_mode=None, cap=True):
    """Jalur F0 baru (semitone absolut). Nada 1-4: bingkai bersuara digeser ke templat nada; rentang dilebarkan <= WIDEN_MAX
    tetapi (ronde 3, cap=True) tidak melebihi RANGE_CAP x median rentang rujukan.
    Nada ringan (0) TIDAK PERNAH memakai templat nada 1-4:
      neutral_mode=None  : tidak disentuh (perilaku ronde 1-2)
      neutral_mode="rel" : digeser sebesar geseran titik akhir suku kata sebelumnya (hubungan asli dengan suku kata
                           sebelumnya dipertahankan)
      neutral_mode="tpl" : seperti "rel", lalu didekatkan ke templat NADA RINGAN per nada sebelumnya (tone_neutral) relatif
                           titik akhir baru suku kata sebelumnya, sebesar strength."""
    import tone_neutral as tn5

    new = np.array(st, dtype=float)
    tones = [s["tone"] for s in syl]
    nx = ta.next_tones(tones)
    last_shift, last_end = None, None  # geseran dan nilai baru titik bersuara terakhir suku kata sebelumnya
    for i, s in enumerate(syl):
        t = s["tone"]
        idx = np.where((times >= s["t0"] - 1e-9) & (times < s["t1"] - 1e-9) & ~np.isnan(st))[0]
        if t == 0:
            if neutral_mode and len(idx) >= ta.MIN_VOICED_FRAMES and last_shift is not None and i > 0 and tones[i - 1] in (1, 2, 3, 4):
                cur = st[idx] + last_shift
                if neutral_mode == "tpl":
                    tg = tn5.neutral_target(last_end, cur, tones[i - 1], tpl.get("neutral") or {}, strength)
                    if tg is not None:
                        cur = tg
                new[idx] = st[idx] + np.clip(cur - st[idx], -SHIFT_CAP, SHIFT_CAP)
            last_shift, last_end = None, None
            continue
        if t not in (1, 2, 3, 4) or s["c"] is None or len(idx) < ta.MIN_VOICED_FRAMES:
            last_shift, last_end = (0.0, float(st[idx[-1]])) if len(idx) else (None, None)
            continue
        tm = ts.get_template(tpl, t, nx[i])
        if not tm:
            last_shift, last_end = 0.0, float(st[idx[-1]])
            continue
        v0, v1 = times[idx[0]], times[idx[-1]]
        u = (times[idx] - v0) / max(v1 - v0, 1e-6)
        cur = st[idx]
        tm = np.asarray(tm, dtype=float)
        shape = np.interp(u, np.linspace(0, 1, len(tm)), tm)
        if mode == "level":
            tgt = shape + med
        else:  # shape: bentuk templat di tinggi lokal
            tgt = shape - shape.mean() + cur.mean()
        out = cur + strength * (tgt - cur)
        m = out.mean()
        # pelebaran rentang ke median rentang rujukan (kelas+nada); sudah >= 95 % -> tidak diperlebar
        stat = ts.get_stat(tpl, cls, t)
        ref_rng = float(stat["range"]["p50"]) if stat and stat["range"].get("p50") else None
        tpl_rng = ref_rng if ref_rng else float(tm.max() - tm.min())
        got = float(out.max() - out.min())
        if got > 1e-6 and got < 0.95 * tpl_rng:
            g = min(WIDEN_MAX, 1 + strength * (tpl_rng / got - 1))
            out = m + g * (out - m)
        if cap:
            out = cap_range(out, ref_rng, RANGE_CAP_TARGET)
        out = cur + np.clip(out - cur, -SHIFT_CAP, SHIFT_CAP)
        new[idx] = out
        last_shift, last_end = float(out[-1] - cur[-1]), float(out[-1])
    return new


def stretch_factors(syl, tpl, cls):
    """Faktor durasi per suku kata (1.0 = tetap). Nada 1-4: dipanjangkan ke p10 rujukan (p5 x faktor untuk kalimat).
    Nada ringan (ronde 3): TIDAK PERNAH dipanjangkan; hanya dipendekkan bila rasio durasinya terhadap suku kata sebelumnya
    di atas p90 rujukan (tone_neutral.neutral_duration_factor)."""
    import tone_neutral as tn5

    out = []
    for i, s in enumerate(syl):
        t = s["tone"]
        if t == 0:
            f = 1.0
            if i > 0 and syl[i - 1]["tone"] in (1, 2, 3, 4) and tpl.get("neutral"):
                f = tn5.neutral_duration_factor(syl[i - 1]["d"], s["d"], syl[i - 1]["tone"], tpl["neutral"])
            out.append(round(f, 3))
            continue
        st = ts.get_stat(tpl, cls, t)
        f = 1.0
        if st and "p10" in st["dur"] and s["d"] > 0:
            tgt = st["dur"]["p10"] if cls != "sent" else st["dur"]["p5"] * ts.SENT_SHORT_FACTOR * SENT_SHORT_TARGET
            if s["d"] < tgt:
                f = min(STRETCH_MAX, tgt / s["d"])
        out.append(round(f, 3))
    return out


def neutral_gains(syl, tpl) -> list[tuple[float, float, float]]:
    """[(t0, t1, dB)] pelemahan suku kata ringan yang lebih keras dari p90 rujukan (relatif suku kata sebelumnya)."""
    import tone_neutral as tn5

    out = []
    for i, f in tn5.pairs(syl):
        db = tn5.neutral_gain_db(f["de"], f["prevTone"], tpl.get("neutral") or {})
        if db < 0:
            out.append((syl[i]["t0"], syl[i]["t1"], db))
    return out


def apply_gains(src: Path, dst: Path, gains: list[tuple[float, float, float]], ramp: float = 0.015) -> None:
    """Kalikan sampel pada rentang waktu dengan penguatan (dB), tepi dilandaikan `ramp` detik (tanpa klik)."""
    import soundfile as sf

    x, sr = sf.read(str(src), dtype="float32")
    g = np.ones(len(x), dtype=np.float32)
    t = np.arange(len(x)) / sr
    for a, b, db in gains:
        k = 10 ** (db / 20)
        w = np.clip(np.minimum((t - a) / ramp + 1, (b - t) / ramp + 1), 0, 1)  # 0 di luar, 1 di dalam, landai di tepi
        g = g * (1 - w * (1 - k))
    sf.write(str(dst), (x * g).astype(np.float32), sr)


def smooth(x: np.ndarray, k: int = 2) -> np.ndarray:
    pad = np.pad(x, k, mode="edge")
    return np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")


# --------------------------------------------------------------------------
# Praat
# --------------------------------------------------------------------------

def resynth(src_wav: Path, dst_wav: Path, times, new_st, orig_st, syl, factors, med_hz: float):
    import parselmouth
    from parselmouth.praat import call

    snd = parselmouth.Sound(str(src_wav))
    floor, ceil = max(50.0, med_hz * 0.6), min(700.0, med_hz * 1.9)
    manip = call(snd, "To Manipulation", 0.01, floor, ceil)
    tier = call(manip, "Extract pitch tier")
    call(tier, "Remove points between", snd.xmin, snd.xmax)
    # kontur yang diubah dihaluskan 5 bingkai di bingkai bersuara; bingkai tak berubah tidak disentuh
    idx = np.where(~np.isnan(new_st))[0]
    vals = new_st[idx].copy()
    sm = smooth(vals, 1)
    changed = np.abs(new_st[idx] - orig_st[idx]) > 1e-9
    for j, i in enumerate(idx):
        v = sm[j] if changed[max(0, j - 1): j + 2].any() else vals[j]
        call(tier, "Add point", float(times[i]), float(100.0 * 2 ** (v / 12)))
    call([tier, manip], "Replace pitch tier")
    if any(abs(f - 1.0) > 1e-6 for f in factors):
        dtier = call(manip, "Extract duration tier")
        call(dtier, "Remove points between", snd.xmin, snd.xmax)
        F = np.ones(len(times))
        for s, f in zip(syl, factors):
            F[(times >= s["t0"] - 1e-9) & (times < s["t1"] - 1e-9)] = f
        F = smooth(F, 2)
        for t, f in zip(times, F):
            call(dtier, "Add point", float(t), float(f))
        call([dtier, manip], "Replace duration tier")
    out = call(manip, "Get resynthesis (overlap-add)")
    out.save(str(dst_wav), "WAV")


# --------------------------------------------------------------------------
# Satu file
# --------------------------------------------------------------------------

BASICS_AUDIO = ROOT / "public" / "audio" / "basics"
BASICS_DATA = ROOT / "data" / "basics"


R3 = DATA / "4c-r3"


def fix_round() -> int:
    return int(os.environ.get("FIX_ROUND", "2"))


def report_path(collection: str, round_: int) -> Path:
    """Laporan "sebelum" yang dipakai rencana/penyetel: ronde 3 memakai data/hsk1/4c-r3/ (dengan modul nada ringan)."""
    if round_ >= 3:
        p = R3 / ("basics-report-before.json" if collection == "basics" else "report-before.json")
        if p.exists():
            return p
    return (BASICS_DATA if collection == "basics" else DATA) / "audio-tone-report.json"


class Env:
    """collection = "hsk1" (public/audio/hsk1) atau "basics" (Tahap 0, public/audio/basics). Pengukur = pengukur ronde 2
    (tone_score.Judge: GBM konteks + verifikasi, batas suku kata dari penyelarasan paksa bila TONE_ALIGN=1), sama dengan
    laporan "sebelum"/"sesudah" (tone-score.yml)."""

    def __init__(self, work: Path, collection: str = "hsk1", judge: bool = True, round_: int | None = None):
        self.collection = collection
        self.round = round_ if round_ is not None else fix_round()
        self.tpl = load_json(DATA / "tone-templates.json")
        ts.set_neutral_threshold(self.tpl)
        if collection == "basics":
            self.report = load_json(report_path("basics", self.round))
            self.manifest = load_json(BASICS_AUDIO / "manifest.json")
            self.audio = BASICS_AUDIO
            self.items = {}
        else:
            self.report = load_json(report_path("hsk1", self.round))
            self.manifest = load_json(AUDIO / "manifest.json")
            self.audio = AUDIO
            self.items = {i["key"]: i for i in load_json(DATA / "audio-items.json")["items"]}
        self.words, self.casual = ts.load_lookup()
        self.med = self.report["voiceMedianSt"]
        self.judge = ts.Judge(self.tpl) if judge else None
        self.work = work
        work.mkdir(parents=True, exist_ok=True)

    def target(self, key: str) -> dict:
        """Nada, huruf pinyin (untuk penyelarasan), suara, berkas sumber dan jenis satu file."""
        e = self.manifest["files"][key]
        if self.collection == "basics":
            bt = ts.basics_tones(e["hanzi"], e["pinyin"])
            if not bt:
                raise RuntimeError("nada tak terurai dari pinyin")
            return {"tones": bt[0], "letters": bt[1], "voice": "P3", "src": self.audio / e["path"], "kind": "basics-" + key.split("-")[0]}
        it = self.items[key]
        return {"tones": ts.item_tones(it, self.words, self.casual), "letters": ts.item_letters(it, self.words, self.casual),
                "voice": e["voice"], "src": self.audio / e["path"], "kind": it["kind"]}


def measure_path(env: Env, path: Path, tones, letters):
    """Ukuran mentah satu berkas (jalur sama dengan tone_score.measure_item: analyze_file + penyelarasan)."""
    return ta.analyze_file(path, tones, env.work / "m.wav", letters=letters)


def summarize_meas(env: Env, meas: dict, voice: str) -> dict:
    syl = ts.score_syllables(meas, env.med[voice], env.tpl, env.judge)
    return {**ts.file_summary(syl, env.judge.thr if env.judge else None), "syl": syl}


def score_wav(env: Env, wav: Path, tones, voice: str, letters=None):
    meas = measure_path(env, wav, tones, letters)
    if meas is None:
        return None
    return summarize_meas(env, meas, voice)


def candidates(env: Env, key: str, strengths=STRENGTHS):
    """Hasil: (before, [(strength, wav, summary)], info) -- before = ukuran file asli dengan pengukur yang sama."""
    tg = env.target(key)
    tones, letters, voice = tg["tones"], tg["letters"], tg["voice"]
    if not tones:
        raise RuntimeError("tanpa nada")
    meas = measure_path(env, tg["src"], tones, letters)
    if meas is None:
        raise RuntimeError("tidak terukur")
    before = summarize_meas(env, meas, voice)
    med = env.med[voice]
    w = env.work / "src24.wav"
    snd24 = ta.load_sound(tg["src"], w, sr=24000)
    times, st, _inten = ta.track(snd24)
    cls = ta.length_class(len(tones))
    mode = "shape" if cls == "sent" else "level"
    factors = stretch_factors(meas["syl"], env.tpl, cls)
    med_hz = 100 * 2 ** (med / 12)
    out = []
    for s in strengths:
        new_st = target_track(st, times, meas["syl"], env.tpl, med, s, mode, cls)
        dst = env.work / f"cand-{s}.wav"
        resynth(w, dst, times, new_st, st, meas["syl"], factors, med_hz)
        sm = score_wav(env, dst, tones, voice, letters)
        if sm:
            out.append((s, dst, sm))
    return before, out, {"mode": mode, "stretch": max(factors) if factors else 1.0, "al": meas.get("al", 0)}


def pick(before: dict, cands: list, min_gain: float = MIN_GAIN):
    """Kandidat terbaik: skor tertinggi, lalu kekuatan terkecil dengan skor >= terbaik - TIE; harus lolos ts.better."""
    ranked = ranked_candidates(before, cands, min_gain)
    return ranked[0] if ranked else None


def ranked_candidates(before: dict, cands: list, min_gain: float = MIN_GAIN) -> list:
    """Semua kandidat yang lolos ts.better, urutan percobaan: pilihan utama (lihat pick), lalu sisanya skor menurun."""
    ok = [c for c in cands if ts.better(c[2], before, min_gain)]
    if not ok:
        return []
    top = max(c[2]["S"] for c in ok)
    first = min((c for c in ok if c[2]["S"] >= top - TIE), key=lambda c: c[0])
    return [first] + sorted((c for c in ok if c is not first), key=lambda c: -c[2]["S"])


SECOND_REPO = "Systran/faster-whisper-medium"


def load_second():
    """Pengenal kedua (Whisper medium) hanya untuk informasi: file asli dan hasil dibandingkan dengan pengenal berbeda."""
    try:
        from faster_whisper import WhisperModel
        from huggingface_hub import snapshot_download

        path = snapshot_download(SECOND_REPO)
        log(f"[whisper2] {SECOND_REPO}@{Path(path).name}")
        return WhisperModel(path, device="cpu", compute_type="int8")
    except Exception as e:  # noqa: BLE001
        log(f"[whisper2] tidak dimuat: {type(e).__name__}: {e}")
        return None


def second_ok(model, ctx, it: dict, mp3: Path) -> bool | None:
    """Transkripsi polos Whisper medium lolos aturan check.py? (tanpa kalimat pembawa / x3: lebih keras untuk suku kata tunggal)."""
    if model is None:
        return None
    import check

    try:
        segs, _ = model.transcribe(str(mp3), language="zh", beam_size=5, vad_filter=False, condition_on_previous_text=False,
                                   temperature=0.0, initial_prompt=check.INITIAL_PROMPT)
        text = "".join(x.text for x in segs).strip()
        import tone as tn

        return bool(ctx.checker.evaluate(it["text"], it.get("pinyin"), [text], lambda: tn.f0_contour(mp3, ctx.tmp / "f0b.wav"))["ok"])
    except Exception as e:  # noqa: BLE001
        log(f"[whisper2] {e}")
        return None


def encode(wav: Path, dst: Path, tmp: Path):
    import make_samples as ms

    ms.normalize(wav, dst, tmp)
    return ms.duration(dst)


# --------------------------------------------------------------------------
# plan
# --------------------------------------------------------------------------

def make_plan(report: dict, manifest: dict, sentences: int, control: int, limit: int | None = None) -> list[str]:
    # Laporan nada bisa lebih tua dari manifest (mis. kalimat Tatoeba yang sudah dibuang): entri tanpa file dilewati.
    files = {k: v for k, v in report["files"].items() if k in manifest["files"]}
    flagged = [k for k, v in files.items() if v["flags"] and not manifest["files"][k].get("tuning")]

    def rank(k):
        return (PRIORITY.get(manifest["files"][k]["kind"], 9), files[k]["S"], k)

    chosen = sorted((k for k in flagged if manifest["files"][k]["kind"] not in SENTENCE_KINDS), key=rank)
    sent = sorted((k for k in flagged if manifest["files"][k]["kind"] in SENTENCE_KINDS), key=rank)[:sentences]
    ctrl_pool = [k for k in files if not files[k]["flags"] and manifest["files"][k]["kind"] not in SENTENCE_KINDS
                 and not manifest["files"][k].get("tuning")]
    ctrl = sorted(ctrl_pool, key=lambda k: hashlib.sha1(k.encode()).hexdigest())[:control]
    plan = chosen + sent + ctrl
    limit = int(os.environ.get("FIX_LIMIT", "0")) if limit is None else limit
    if limit:  # uji asap: campuran tiap jenis (berselang-seling), bukan hanya kata
        step = max(1, len(plan) // limit)
        plan = plan[::step][:limit]
    return plan


def make_plan_basics(report: dict, manifest: dict, control: int) -> list[str]:
    """Tahap 0: semua file berbendera atau gagal cek Whisper (8 item 4b/0), terburuk dulu, + kontrol acak tetap (tidak
    berbendera). File yang sudah disetel (tuning) dilewati."""
    files = report["files"]
    mf = manifest["files"]
    todo = [k for k in mf if not mf[k].get("tuning") and k in files and (files[k]["flags"] or not mf[k].get("ok"))]
    todo.sort(key=lambda k: (mf[k].get("ok", True), files[k]["S"], k))
    pool = [k for k in mf if k in files and not files[k]["flags"] and mf[k].get("ok") and not mf[k].get("tuning")]
    ctrl = sorted(pool, key=lambda k: hashlib.sha1(k.encode()).hexdigest())[:control]
    return todo + ctrl


def plan_for(a, env_like: dict | None = None) -> list[str]:
    if fix_round() >= 3:
        man = load_json((BASICS_AUDIO if a.collection == "basics" else AUDIO) / "manifest.json")
        done = processed_r3(a.collection)
        plan = [k for k in make_plan_r3(load_json(report_path(a.collection, 3)), man, a.sentences + len(done), a.collection) if k not in done]
        sent = [k for k in plan if man["files"][k].get("kind") in SENTENCE_KINDS][:a.sentences]
        plan = [k for k in plan if man["files"][k].get("kind") not in SENTENCE_KINDS] + sent
        limit = int(os.environ.get("FIX_LIMIT", "0"))
        return plan[:: max(1, len(plan) // limit)][:limit] if limit else plan
    if a.collection == "basics":
        report, manifest = load_json(BASICS_DATA / "audio-tone-report.json"), load_json(BASICS_AUDIO / "manifest.json")
        plan = make_plan_basics(report, manifest, a.control)
        limit = int(os.environ.get("FIX_LIMIT", "0"))
        return plan[:: max(1, len(plan) // limit)][:limit] if limit else plan
    report, manifest = load_json(DATA / "audio-tone-report.json"), load_json(AUDIO / "manifest.json")
    return make_plan(report, manifest, a.sentences, a.control)


def cmd_plan(a):
    plan = plan_for(a)
    per = a.per_shard
    n = min(a.max_shards, max(1, math.ceil(len(plan) / per))) if plan else 0
    log(f"[plan] {len(plan)} file ({n} shard)")
    print(json.dumps({"count": len(plan), "shards": list(range(n)), "total": n}))


# --------------------------------------------------------------------------
# shard (dengan Whisper)
# --------------------------------------------------------------------------

def control_keys(env: Env, a) -> set[str]:
    """Kunci sampel kontrol (tidak berbendera) dalam rencana: dicatat di log supaya hasilnya bisa dibandingkan."""
    rep = env.report["files"]
    return {k for k in plan_for(a) if k in rep and not rep[k]["flags"] and env.manifest["files"][k].get("ok", True)}


def whisper_check(env: Env, ctx, key: str, mp3: Path) -> dict:
    """Whisper large-v3 dengan aturan cek kumpulan itu (HSK 1: build_audio.evaluate; Tahap 0: basics.Checker.check)."""
    if env.collection == "basics":
        e = env.manifest["files"][key]
        r = ctx.check(mp3, {"hanzi": e["hanzi"], "pinyin": e["pinyin"]}, env.work)
        return {"ok": bool(r["ok"]), "transcript": r["transcript"], "check": r["check"], "via": "basics", "full": r}
    import build_audio as ba

    it = env.items[key]
    cand = ba.evaluate(ctx, it, mp3, it["speed"])
    return {"ok": cand["ok"], "transcript": cand["transcript"], "check": cand["check"], "via": cand["via"], "dur": cand["dur"]}


def tech_not_worse(new: dict, old: dict) -> bool:
    """Standar 1g untuk file pengganti: volume -16 LUFS +-1 dan puncak <= -1.5 dBTP wajib; klik / potong mendadak / klip hanya
    ditolak bila file lama tidak memilikinya (pendeteksi klik sederhana juga menandai sebagian file asli Kokoro)."""
    base = {**new, "click": False, "cutStart": False, "cutEnd": False, "clip": 0}
    if not ts.tech_ok(base):
        return False
    return all(not new.get(k) or bool(old.get(k)) for k in ("click", "cutStart", "cutEnd", "clip"))


def process(env: Env, key: str, out_dir: Path, ctx=None, second=None) -> dict:
    """Satu file: kandidat -> (urut) encode -> ukur ulang -> volume/puncak -> Whisper; kandidat pertama yang lolos semuanya
    dipakai. File yang sebelumnya gagal Whisper hanya diganti bila penggantinya LOLOS."""
    before, cands, info = candidates(env, key)
    tg = env.target(key)
    e = env.manifest["files"][key]
    gain = SENT_MIN_GAIN if tg["kind"] in SENTENCE_KINDS else MIN_GAIN
    ranked = ranked_candidates(before, cands, gain)
    res = {"key": key, "collection": env.collection, "kind": tg["kind"],
           "before": {k: before[k] for k in ("S", "acc", "conf", "rr", "dist", "short", "flags")},
           "candidates": {str(c[0]): {k: c[2][k] for k in ("S", "acc", "conf", "rr", "short")} for c in cands}, **info}
    if not ranked:
        res["decision"] = "tetap (tidak ada kandidat yang lebih baik)"
        return res
    notes = []
    src_tech = ts.technical(tg["src"])
    for s, wav, _ in ranked[:3]:
        mp3 = out_dir / (key + ".mp3")
        mp3.parent.mkdir(parents=True, exist_ok=True)
        dur = encode(wav, mp3, env.work)
        after = score_wav(env, mp3, tg["tones"], tg["voice"], tg["letters"])
        if not after:
            mp3.unlink(missing_ok=True)
            notes.append(f"{s}: mp3 tidak terukur")
            continue
        if not ts.better(after, before, gain):
            mp3.unlink(missing_ok=True)
            notes.append(f"{s}: setelah enkode skor tidak lebih baik")
            continue
        tech = ts.technical(mp3)
        if not tech_not_worse(tech, src_tech):
            mp3.unlink(missing_ok=True)
            notes.append(f"{s}: volume/puncak/klik tidak lolos ({tech})")
            continue
        res["strength"], res["durationSec"], res["tech"] = s, dur, tech
        res["after"] = {k: after[k] for k in ("S", "acc", "conf", "rr", "dist", "short", "flags")}
        if ctx is not None:
            w = whisper_check(env, ctx, key, mp3)
            if not w["ok"]:
                mp3.unlink(missing_ok=True)
                notes.append(f"{s}: Whisper tidak lolos ('{w['transcript']}')")
                continue
            res["whisper"] = {k: v for k, v in w.items() if k != "dur"}
            res["durationSec"] = w.get("dur", dur)
            if second is not None and env.collection == "hsk1":
                res["whisper2"] = {"before": second_ok(second, ctx, env.items[key], tg["src"]), "after": second_ok(second, ctx, env.items[key], mp3)}
        elif not e.get("ok", True):
            mp3.unlink(missing_ok=True)
            notes.append(f"{s}: file lama gagal Whisper; tanpa Whisper tidak bisa dipastikan")
            continue
        res["decision"] = "ganti"
        if notes:
            res["triedBefore"] = notes
        return res
    for k in ("after", "strength", "tech", "durationSec"):
        res.pop(k, None)
    res["decision"] = "tetap (" + "; ".join(notes) + ")"
    return res


def load_natives(env: Env, ctx) -> tuple | None:
    """Kontur rekaman asli audio-cmn (hanya contoh bentuk nada; tidak dipakai sebagai suara) + rentang F0 P3 dari Checker."""
    sys.path.insert(0, str(ROOT / "scripts" / "tts-basics"))
    import pitch as pm

    try:
        cmn = pm.AudioCmn(pm.cache_dir(), log=log)
        natives, ref = pm.native_contours(cmn, sorted(set(STUBBORN.values())), env.work / "audio-cmn", log=log)
    except Exception as e:  # noqa: BLE001
        log(f"[transplant] audio-cmn tidak bisa dipakai: {type(e).__name__}: {e}")
        return None
    p3 = getattr(ctx, "ref", None)
    log(f"[transplant] {sorted(natives)}; rentang asli {ref}; rentang P3 {p3}")
    return (natives, ref, p3)


def cmd_shard(a):
    env = Env(Path(a.work) / "tmp", a.collection)
    plan = plan_for(a)[a.shard::a.shards]
    ctrl = control_keys(env, a)
    out = Path(a.work) / "out"
    shutil.rmtree(out, ignore_errors=True)
    (out / "mp3").mkdir(parents=True)
    log(f"[shard {a.shard}/{a.shards}] {len(plan)} file")
    ctx = None
    if not a.no_whisper and a.collection == "basics":
        sys.path.insert(0, str(ROOT / "scripts" / "tts-basics"))
        import basics as bs

        ctx = bs.Checker()
        refs = [BASICS_AUDIO / e["path"] for e in env.manifest["files"].values()
                if e.get("ok") and not e.get("pitchSource") and len(e["hanzi"]) == 1 and not e.get("tuning")]
        ctx.set_speaker_ref(refs)  # rentang F0 P3 untuk cek nada, sama dengan basics.py (file yang tidak diubah)
    elif not a.no_whisper:
        import build_audio as ba

        ctx = ba.Ctx(Path(a.work))
    r3 = env.round >= 3
    second = None
    if not r3 and ctx is not None and a.collection == "hsk1" and os.environ.get("SECOND_RECOGNIZER", "1") == "1":
        second = load_second()
    m2, natives = None, None
    if r3:
        import tone_m2

        m2 = tone_m2.M2(require_mos=True)
        if a.collection == "basics" and any(k in STUBBORN for k in plan):
            natives = load_natives(env, ctx)
    results, t0 = [], time.time()
    budget = float(os.environ.get("SHARD_BUDGET_MIN", "100")) * 60
    for n, key in enumerate(plan, 1):
        if time.time() - t0 > budget:
            log(f"[shard] batas waktu; sisa {len(plan) - n + 1} file")
            break
        try:
            if r3:
                tp = transplant_contours(env, key, *natives) if natives and key in STUBBORN else None
                r = process_r3(env, key, out / "mp3", ctx, m2, tp)
            else:
                r = process(env, key, out / "mp3", ctx, second)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            r = {"key": key, "decision": f"tetap (galat: {type(e).__name__}: {str(e)[:120]})"}
        r["control"] = key in ctrl
        results.append(r)
        b, af = r.get("before", {}), r.get("after", {})
        log(f"  {n}/{len(plan)} {key}: {r['decision']} S {b.get('S')} -> {af.get('S')} acc {b.get('acc')} -> {af.get('acc')}"
            f" short {b.get('short')} -> {af.get('short')}")
        (out / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    meta = {"whisperRevision": getattr(ctx, "whisper_rev", None)} if ctx else {}
    (out / "meta.json").write_text(json.dumps(meta), encoding="utf-8")


# --------------------------------------------------------------------------
# Ronde 3 (docs/tasks/task-4c.md): nada ringan, batas rentang, gerbang dua pengukur, suku kata bandel
# --------------------------------------------------------------------------

OLD_TOL = 0.02       # pengukur lama "tidak lebih buruk": skor S turun <= 0,02 (derau enkode) dan nada benar tidak turun
NEU_GAIN = 0.05      # modul nada ringan "membaik": skor ringan rata-rata naik >= 0,05
R3_TOP = 4           # kandidat (lolos saringan pengukur lama) yang dienkode + diukur M2
STUBBORN = {"ph-n5": "wu3", "py-f-u": "wu3", "tn-yi3": "yi3", "rd-yi3-6905": "yi3", "rd-ji1-673a": "ji1", "py-i-j": "ji1"}


def git_out(*args) -> bytes | None:
    import subprocess

    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def pretune_bytes(rel: str, bytes_before: int | None, current: bytes) -> tuple[bytes, str] | None:
    """Versi file SEBELUM penyetelan 4c dari riwayat git (semua cabang): versi terbaru dengan ukuran = tuning.bytesBefore
    yang isinya berbeda dari file sekarang. None bila tidak ditemukan (mis. riwayat dangkal)."""
    if not bytes_before:
        return None
    log_ = git_out("log", "--all", "--format=%H", "--", rel)
    for c in (log_ or b"").decode().split():
        sz = git_out("cat-file", "-s", f"{c}:{rel}")
        if sz is None or int(sz.strip() or 0) != int(bytes_before):
            continue
        data = git_out("show", f"{c}:{rel}")
        if data and data != current:
            return data, c[:10]
    return None


def has_neutral(rep_file: dict) -> bool:
    return any(x[0] == 0 for x in rep_file.get("syl", []))


def make_plan_r3(report: dict, manifest: dict, sentences: int, collection: str = "hsk1") -> list[str]:
    """Ronde 3. (a) file bernada ringan: kata/ungkapan semuanya; kalimat/dialog/adegan bila sudah disetel ronde 1-2 atau
    berbendera `ringan_janggal`; (b) file yang disetel dengan rentang suku kata > RANGE_CAP x rujukan; (c) Tahap 0: suku kata
    bandel (STUBBORN). File yang sudah diproses ronde 3 (tuning.round == 3) dilewati. Kalimat dibatasi `sentences`."""
    mf = manifest["files"]
    files = {k: v for k, v in report["files"].items() if k in mf and (mf[k].get("tuning") or {}).get("round") != 3}
    pick = []
    for k, v in files.items():
        tuned = bool(mf[k].get("tuning"))
        kind = mf[k].get("kind", "basics")
        neu = has_neutral(v)
        sentence_like = kind in SENTENCE_KINDS or kind == "dialog"
        if neu and (not sentence_like or tuned or "ringan_janggal" in v["flags"]):
            pick.append(k)
        elif tuned and (v.get("rrMax") or 0) > RANGE_CAP:
            pick.append(k)
        elif collection == "basics" and k in STUBBORN:
            pick.append(k)

    def rank(k):
        kind = mf[k].get("kind", "basics")
        return (0 if k in STUBBORN else 1, PRIORITY.get(kind, 7), 0 if has_neutral(files[k]) else 1, files[k]["S"], k)

    pick.sort(key=rank)
    sent = [k for k in pick if mf[k].get("kind") in SENTENCE_KINDS][:sentences]
    return [k for k in pick if mf[k].get("kind") not in SENTENCE_KINDS] + sent


def readings_for(env: Env, key: str):
    import tone_m2

    if env.collection == "basics":
        return tone_m2.readings_basics(env.manifest["files"][key])
    return tone_m2.readings_hsk1(key, env.items, env.words, env.casual)


def r3_summary(sm: dict | None) -> dict | None:
    if not sm:
        return None
    return {k: sm.get(k) for k in ("S", "acc", "conf", "rr", "rrMax", "dist", "short", "flags", "neu", "neuMin", "nNeu")}


def old_not_worse(after: dict, before: dict) -> bool:
    return (after["S"] >= before["S"] - OLD_TOL and after["acc"] >= before["acc"] - 1e-9 and after["short"] <= before["short"])


def neu_gain(after: dict, before: dict) -> float:
    if after.get("neu") is None or before.get("neu") is None:
        return 0.0
    return float(after["neu"]) - float(before["neu"])


MOS_REVERT = 0.3  # kembali ke versi 4b hanya bila kealamian (UTMOS) naik jelas dan GOP nada M2 tidak turun


RANGE_FIX_MIN = 0.3  # batas rentang "diperbaiki": rentang terlebar turun >= 0,3 x rujukan (file sekarang > RANGE_CAP)


def range_fixed(old_a: dict, old_b: dict) -> bool:
    """File sekarang melanggar batas rentang (rentang suku kata terlebar > RANGE_CAP x rujukan) dan kandidat menurunkannya jelas."""
    b, a = old_b.get("rrMax"), old_a.get("rrMax")
    return b is not None and a is not None and b > RANGE_CAP and a <= b - RANGE_FIX_MIN


def gate_r3(old_a: dict, old_b: dict, m2_a: dict | None, m2_b: dict | None, revert: bool = False) -> tuple[bool, str]:
    """Aturan ronde 3: ganti hanya bila pengukur lama TIDAK lebih buruk, M2 TIDAK lebih buruk, dan (M2 membaik ATAU nada
    ringan membaik). revert=True (kembali ke file 4b sebelum penyetelan, khusus butir bernada ringan yang dirusak penyetelan
    lama): dipilih oleh pengukur BARU saja -- M2 tidak turun, kealamian naik >= MOS_REVERT, nada ringan tidak turun.
    Hasil (lolos?, alasan)."""
    import tone_m2

    if revert:
        if not tone_m2.not_worse(m2_a, m2_b):
            return False, "kembali-4b: M2 turun"
        if (m2_a or {}).get("mos") is None or (m2_b or {}).get("mos") is None or m2_a["mos"] < m2_b["mos"] + MOS_REVERT:
            return False, "kembali-4b: kealamian tidak naik cukup"
        if neu_gain(old_a, old_b) < -1e-9:
            return False, "kembali-4b: nada ringan turun"
        if old_a["short"] > old_b["short"]:
            return False, "kembali-4b: suku kata terlalu pendek bertambah"
        return True, "kembali-4b: M2 tidak turun, kealamian naik"
    if not old_not_worse(old_a, old_b):
        return False, "pengukur lama turun"
    if not tone_m2.not_worse(m2_a, m2_b):
        return False, "M2 turun / tak terukur"
    if tone_m2.improves(m2_a, m2_b):
        return True, "M2 naik"
    if neu_gain(old_a, old_b) >= NEU_GAIN:
        return True, "nada ringan naik"
    if range_fixed(old_a, old_b):
        return True, "batas rentang (rentang berlebih dikurangi)"
    return False, "tidak ada yang membaik (M2 / nada ringan / rentang)"


def transplant_contours(env: Env, key: str, natives: dict, native_ref, p3_ref) -> list[tuple[str, np.ndarray]]:
    """Suku kata bandel: kontur rekaman asli (audio-cmn) dipetakan ke rentang P3 (pitch.map_shape), rentang dibatasi
    RANGE_CAP x median rentang rujukan suku kata nada itu. Hanya bentuk nada yang dipindah; suara tetap P3."""
    sys.path.insert(0, str(ROOT / "scripts" / "tts-basics"))
    import pitch as pm

    syl = STUBBORN.get(key)
    if not syl or syl not in natives or p3_ref is None:
        return []
    c = pm.map_shape(natives[syl], native_ref, p3_ref)
    stat = ts.get_stat(env.tpl, "syl", int(syl[-1])) or ts.get_stat(env.tpl, "single", int(syl[-1]))
    ref_rng = float(stat["range"]["p50"]) if stat and stat["range"].get("p50") else None
    return [("transplant", cap_range(np.asarray(c, dtype=float), ref_rng))]


def candidates_r3(env: Env, key: str, transplant=None) -> tuple[dict, list[dict], dict]:
    """Kandidat ronde 3 dari SUMBER = file sebelum penyetelan 4c (bila file pernah disetel; diambil dari git) atau file sekarang.
    Hasil (ukuran file sekarang, [kandidat {name, path, strength, nmode, sm}], info)."""
    tg = env.target(key)
    tones, letters, voice = tg["tones"], tg["letters"], tg["voice"]
    if not tones:
        raise RuntimeError("tanpa nada")
    e = env.manifest["files"][key]
    cur_meas = measure_path(env, tg["src"], tones, letters)
    if cur_meas is None:
        raise RuntimeError("tidak terukur")
    before = summarize_meas(env, cur_meas, voice)
    info = {"source": "sekarang", "al": cur_meas.get("al", 0), "srcRrMax": before.get("rrMax")}
    src = tg["src"]
    cands: list[dict] = []
    if e.get("tuning"):
        rel = str(src.relative_to(ROOT))
        pt = pretune_bytes(rel, e["tuning"].get("bytesBefore"), src.read_bytes())
        if pt:
            src = env.work / "pretune.mp3"
            src.write_bytes(pt[0])
            info["source"] = f"sebelum penyetelan 4c (git {pt[1]})"
            sm = score_wav(env, src, tones, voice, letters)
            if sm:
                cands.append({"name": "kembali-4b", "path": src, "strength": 0.0, "nmode": None, "sm": sm, "mp3": True})
                info["srcRrMax"] = sm.get("rrMax")
        else:
            info["source"] = "sekarang (versi sebelum penyetelan tidak ditemukan di git)"
    meas = measure_path(env, src, tones, letters) if src != tg["src"] else cur_meas
    if meas is None:
        return before, cands, info
    med = env.med[voice]
    w = env.work / "src24.wav"
    snd24 = ta.load_sound(src, w, sr=24000)
    times, st, _inten = ta.track(snd24)
    cls = ta.length_class(len(tones))
    mode = "shape" if cls == "sent" else "level"
    factors = stretch_factors(meas["syl"], env.tpl, cls)
    gains = neutral_gains(meas["syl"], env.tpl)
    base = w
    if gains:
        base = env.work / "src24g.wav"
        apply_gains(w, base, gains)
    info.update(mode=mode, stretch=max(factors) if factors else 1.0, neutralGainDb=[g[2] for g in gains],
                neutralDur=[f for f, sy in zip(factors, meas["syl"]) if sy["tone"] == 0])
    med_hz = 100 * 2 ** (med / 12)
    nmodes = ["rel", "tpl"] if 0 in tones else [None]
    for s_ in STRENGTHS:
        for nm in nmodes:
            new_st = target_track(st, times, meas["syl"], env.tpl, med, s_, mode, cls, neutral_mode=nm, cap=True)
            dst = env.work / f"cand-{s_}-{nm}.wav"
            resynth(base, dst, times, new_st, st, meas["syl"], factors, med_hz)
            sm = score_wav(env, dst, tones, voice, letters)
            if sm:
                cands.append({"name": f"psola-{s_}" + (f"-{nm}" if nm else ""), "path": dst, "strength": s_, "nmode": nm, "sm": sm})
    if transplant:
        sys.path.insert(0, str(ROOT / "scripts" / "tts-basics"))
        import pitch as pm

        for b_name, b_path in (("sekarang", tg["src"]), ("sumber", src)):
            for name, contour in transplant:
                dst = env.work / f"tp-{b_name}.wav"
                try:
                    pm.apply_contour(b_path, dst, contour, env.work / "tp-t.wav")
                except Exception as ex:  # noqa: BLE001
                    log(f"[transplant] {key} {b_name}: {ex}")
                    continue
                sm = score_wav(env, dst, tones, voice, letters)
                if sm:
                    cands.append({"name": f"{name}-{b_name}", "path": dst, "strength": 1.0, "nmode": None, "sm": sm})
            if src == tg["src"]:
                break
    return before, cands, info


def process_r3(env: Env, key: str, out_dir: Path, ctx=None, m2=None, transplant=None) -> dict:
    """Satu file ronde 3: kandidat -> saringan pengukur lama -> enkode -> ukur ulang (lama + nada ringan) + M2 -> gerbang
    gate_r3 -> volume/puncak -> Whisper. Pembanding = file SEKARANG."""
    before, cands, info = candidates_r3(env, key, transplant)
    tg = env.target(key)
    res = {"key": key, "collection": env.collection, "kind": tg["kind"], "round": 3, "rangeRule": True, **info,
           "before": r3_summary(before), "candidates": {c["name"]: r3_summary(c["sm"]) for c in cands}}
    rd = readings_for(env, key)
    m2_b = m2.score(tg["src"], rd) if m2 is not None else None
    res["m2Before"] = {k: v for k, v in (m2_b or {}).items() if k != "syl"} or None
    ok = [c for c in cands if old_not_worse(c["sm"], before) or (c["name"] == "kembali-4b" and 0 in tg["tones"])]
    if not ok:
        res["decision"] = "tetap (semua kandidat menurunkan pengukur lama)"
        return res
    ok.sort(key=lambda c: (-(neu_gain(c["sm"], before) + c["sm"]["S"]), c["strength"]))
    src_tech = ts.technical(tg["src"])
    passed, notes = [], []
    for c in ok[:R3_TOP]:
        mp3 = env.work / f"enc-{c['name']}.mp3"
        if c.get("mp3"):
            shutil.copy(c["path"], mp3)
        else:
            encode(c["path"], mp3, env.work)
        after = score_wav(env, mp3, tg["tones"], tg["voice"], tg["letters"])
        if not after:
            notes.append(f"{c['name']}: mp3 tak terukur")
            continue
        lim = max(RANGE_CAP, info.get("srcRrMax") or 0.0)
        if (after.get("rrMax") or 0.0) > lim + 1e-9:
            notes.append(f"{c['name']}: rentang {after.get('rrMax')} > {lim:.2f} x rujukan")
            continue
        m2_a = m2.score(mp3, rd) if m2 is not None else None
        good, why = gate_r3(after, before, m2_a, m2_b, revert=c["name"] == "kembali-4b") if m2 is not None else (old_not_worse(after, before) and neu_gain(after, before) >= NEU_GAIN, "tanpa M2 (uji lokal)")
        c.update(after=after, m2=m2_a, mp3p=mp3, why=why)
        if not good:
            notes.append(f"{c['name']}: {why}")
            continue
        tech = ts.technical(mp3)
        if not tech_not_worse(tech, src_tech):
            notes.append(f"{c['name']}: volume/puncak/klik tidak lolos ({tech})")
            continue
        c["tech"] = tech
        passed.append(c)

    def gain(c):
        g = neu_gain(c["after"], before)
        if c.get("m2") and m2_b and c["m2"].get("m2") is not None and m2_b.get("m2") is not None:
            g += c["m2"]["m2"] - m2_b["m2"]
        return g

    passed.sort(key=lambda c: (-gain(c), c["strength"]))
    for c in passed[:2]:
        if ctx is not None:
            w = whisper_check(env, ctx, key, c["mp3p"])
            if not w["ok"]:
                notes.append(f"{c['name']}: Whisper tidak lolos ('{w['transcript']}')")
                continue
            res["whisper"] = {k: v for k, v in w.items() if k != "dur"}
            res["durationSec"] = w.get("dur")
        elif not env.manifest["files"][key].get("ok", True):
            notes.append(f"{c['name']}: file lama gagal Whisper; tanpa Whisper tidak bisa dipastikan")
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        dst = out_dir / (key + ".mp3")
        shutil.copy(c["mp3p"], dst)
        res.update(decision="ganti", choice=c["name"], strength=c["strength"], nmode=c["nmode"], why=c["why"],
                   after=r3_summary(c["after"]), m2After={k: v for k, v in (c["m2"] or {}).items() if k != "syl"} or None,
                   tech=c["tech"], durationSec=res.get("durationSec") or encode_duration(dst))
        if notes:
            res["triedBefore"] = notes
        return res
    res["decision"] = "tetap (" + "; ".join(notes[:6]) + ")"
    return res


def encode_duration(p: Path) -> float:
    import make_samples as ms

    return ms.duration(p)


# --------------------------------------------------------------------------
# merge
# --------------------------------------------------------------------------

def merge_basics(inputs: list[str]) -> None:
    """Tahap 0: pasang pemenang di public/audio/basics, perbarui manifest (hasil cek Whisper basics.Checker) dan
    data/basics/audio-issues.json (item yang kini lolos dikeluarkan), naikkan versi manifest, tulis data/basics/tone-fix-log.json."""
    man_p = BASICS_AUDIO / "manifest.json"
    manifest = load_json(man_p)
    files = manifest["files"]
    replaced, rows = 0, []
    for d in map(Path, inputs):
        rp = d / "results.json"
        if not rp.exists():
            continue
        for r in load_json(rp):
            if r.get("collection") != "basics":
                continue
            k = r["key"]
            rows.append(r)
            mp3 = d / "mp3" / (k + ".mp3")
            if r["decision"] != "ganti" or k not in files or not mp3.exists():
                continue
            e = files[k]
            dst = BASICS_AUDIO / e["path"]
            before_size = dst.stat().st_size
            shutil.copy(mp3, dst)
            e["durationSec"] = round(float(r.get("durationSec") or e["durationSec"]), 2)
            full = (r.get("whisper") or {}).get("full") or {}
            for f in ("ok", "transcript", "check", "sound", "toneTarget", "toneDetected", "f0", "reason"):
                if f in full:
                    e[f] = full[f]
            e["tuning"] = tuning_entry(r, dst, before_size, e.get("tuning"))
            replaced += 1
    passed = sum(1 for e in files.values() if e.get("ok"))
    manifest["whisper"]["passed"] = passed
    manifest["whisper"]["total"] = len(files)
    if replaced:
        manifest["version"] = manifest.get("version", 1) + 1
    manifest["tuning"] = {"task": "4c", "replaced": sum(1 for e in files.values() if e.get("tuning")),
                          "note": "file ber-`tuning` disetel nadanya (PSOLA, pengukur ronde 2) oleh tone-fix.yml (collection=basics)."}
    man_p.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    iss_p = BASICS_DATA / "audio-issues.json"
    iss = load_json(iss_p)
    iss["items"] = [i for i in iss["items"] if not files.get(i["audioId"], {}).get("ok")]
    iss["whisper"] = manifest["whisper"]
    iss_p.write_text(json.dumps(iss, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (fix_log_path("basics")).write_text(json.dumps(
        {"version": 1, "replaced": manifest["tuning"]["replaced"],
         "results": log_results("basics", rows)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    log(f"[merge basics] diganti {replaced}; Whisper {passed}/{len(files)}; manifest versi {manifest.get('version')}")


LOG_KEYS = ("key", "kind", "control", "decision", "strength", "mode", "stretch", "al", "before", "after", "whisper", "whisper2",
            "candidates", "tech", "round", "choice", "nmode", "why", "source", "m2Before", "m2After", "neutralGainDb", "neutralDur",
            "triedBefore", "rangeRule")


def fix_log_path(collection: str) -> Path:
    """Ronde 3 menulis lognya sendiri (data/hsk1/4c-r3/) supaya log ronde 1-2 (dipakai samples-tone.html bagian lama) utuh."""
    if fix_round() >= 3:
        R3.mkdir(parents=True, exist_ok=True)
        return R3 / f"tone-fix-log-{collection}.json"
    return (BASICS_DATA if collection == "basics" else DATA) / "tone-fix-log.json"


def log_results(collection: str, rows: list[dict]) -> list[dict]:
    """Baris log. Ronde 3 bisa dijalankan beberapa kali (jatah kalimat): baris lama di log ronde 3 dipertahankan, baris baru
    untuk kunci yang sama menggantikannya."""
    new = [{k: v for k, v in r.items() if k in LOG_KEYS} for r in rows]
    p = fix_log_path(collection)
    if fix_round() < 3 or not p.exists():
        return new
    keys = {r["key"] for r in new}
    return [r for r in load_json(p)["results"] if r["key"] not in keys] + new


def processed_r3(collection: str) -> set[str]:
    """Kunci yang sudah diproses ronde 3 (diganti atau tidak), dari log ronde 3: tidak direncanakan lagi."""
    p = R3 / f"tone-fix-log-{collection}.json"
    if not p.exists():
        return set()
    # yang ditolak padahal melanggar batas rentang diproses lagi (aturan "batas rentang" ditambahkan setelah putaran pertama)
    return {r["key"] for r in load_json(p)["results"]
            if r.get("decision") == "ganti" or not ((r.get("before") or {}).get("rrMax") or 0) > RANGE_CAP or r.get("rangeRule")}


def tuning_entry(r: dict, dst: Path, before_size: int, prev: dict | None) -> dict:
    """Blok `tuning` manifest. Ronde 3: metode menurut kandidat (PSOLA / kembali ke 4b / pindah kontur), angka kedua
    pengukur, dan bytesBefore = ukuran file SEBELUM penyetelan 4c pertama (supaya versi asli tetap bisa ditemukan di git)."""
    sha = hashlib.sha1(dst.read_bytes()).hexdigest()[:10]
    if r.get("round") != 3:
        return {"method": "psola-tone-4c", "strength": r["strength"], "mode": r["mode"], "stretch": r["stretch"],
                "before": r["before"], "after": r["after"], "sha": sha, "bytesBefore": before_size}
    ch = r.get("choice", "")
    method = "revert-4b-r3" if ch == "kembali-4b" else ("transplant-4c-r3" if ch.startswith("transplant") else "psola-tone-4c-r3")
    return {"method": method, "round": 3, "choice": ch, "strength": r.get("strength"), "neutralMode": r.get("nmode"),
            "mode": r.get("mode"), "stretch": r.get("stretch"), "source": r.get("source"), "why": r.get("why"),
            "before": r["before"], "after": r["after"], "m2Before": r.get("m2Before"), "m2After": r.get("m2After"), "sha": sha,
            "bytesBefore": (prev or {}).get("bytesBefore", before_size), "previousMethod": (prev or {}).get("method")}


def sync_issues(files: dict, issues: list[dict]) -> list[dict]:
    """HSK 1: daftar masalah = tepat file manifest yang gagal Whisper. Catatan lama dipertahankan (urutannya tetap),
    yang kini lolos dibuang, yang gagal tapi belum tercatat ditambah lewat build_audio.issue_entry."""
    import build_audio

    kept = [i for i in issues if i["key"] in files and not files[i["key"]]["ok"]]
    have = {i["key"] for i in kept}
    return kept + [build_audio.issue_entry(k, e) for k, e in files.items() if not e["ok"] and k not in have]


def write_issues(files: dict) -> int:
    p = DATA / "audio-issues.json"
    out = sync_issues(files, load_json(p)["issues"] if p.exists() else [])
    p.write_text(json.dumps({"version": 1, "issues": out}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return len(out)


def cmd_issues(a):
    """Tulis ulang data/hsk1/audio-issues.json dari manifest yang ada (tanpa mengubah audio)."""
    log(f"[issues] {write_issues(load_json(AUDIO / 'manifest.json')['files'])} masalah")


def cmd_merge(a):
    if a.collection == "basics":
        merge_basics(a.inputs)
        return
    import hsk1_items  # noqa: E402
    import make_samples as ms

    manifest = load_json(AUDIO / "manifest.json")
    files = manifest["files"]
    replaced, kept, ctrl_note = 0, 0, {}
    log_rows = []
    for d in a.inputs:
        d = Path(d)
        rp = d / "results.json"
        if not rp.exists():
            continue
        for r in load_json(rp):
            k = r["key"]
            if r.get("collection", "hsk1") != "hsk1":
                continue
            if r["decision"] != "ganti" or k not in files:
                kept += 1
                log_rows.append(r)
                continue
            mp3 = d / "mp3" / (k + ".mp3")
            if not mp3.exists():
                continue
            e = files[k]
            dst = AUDIO / e["path"]
            before_size = dst.stat().st_size
            shutil.copy(mp3, dst)
            e["durationSec"] = r.get("durationSec", ms.duration(dst))
            w = r.get("whisper")
            if w:
                e["transcript"], e["ok"], e["check"], e["via"] = w["transcript"], w["ok"], w["check"], w["via"]
                e.pop("carrierTranscript", None)
                e.pop("x3Transcript", None)
            e["tuning"] = tuning_entry(r, dst, before_size, e.get("tuning"))
            replaced += 1
            log_rows.append(r)
    wh = manifest["whisper"]
    by_kind = {}
    for e in files.values():
        b = by_kind.setdefault(e["kind"], {"passed": 0, "total": 0})
        b["total"] += 1
        b["passed"] += 1 if e["ok"] else 0
    wh["byKind"] = {k: by_kind.get(k, {"passed": 0, "total": 0}) for k in hsk1_items.KINDS}
    wh["passed"] = sum(b["passed"] for b in by_kind.values())
    wh["total"] = sum(b["total"] for b in by_kind.values())
    wh["wordsPassed"], wh["wordsTotal"] = wh["byKind"]["word"]["passed"], wh["byKind"]["word"]["total"]
    manifest["version"] = manifest["version"] + 1 if replaced else manifest["version"]
    manifest["tuning"] = {"task": "4c", "replaced": sum(1 for e in files.values() if e.get("tuning")),
                          "note": "file ber-`tuning` disetel nadanya (PSOLA) oleh tone-fix.yml; build-audio.yml dengan "
                                  "retry_failed/recheck dapat menimpa hanya file yang gagal Whisper."}
    (AUDIO / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    idx_p = AUDIO / "index.json"
    idx = load_json(idx_p)
    idx["v"] = manifest["version"]
    idx_p.write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    n_issues = write_issues(files)
    fix_log_path("hsk1").write_text(json.dumps(
        {"version": 1, "replaced": sum(1 for e in files.values() if e.get("tuning")),
         "results": log_results("hsk1", log_rows)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    log(f"[merge] diganti {replaced}, tetap {kept}; manifest versi {manifest['version']}; Whisper {wh['passed']}/{wh['total']}; masalah {n_issues}")


def cmd_local(a):
    env = Env(Path(a.work), a.collection, judge=not a.no_judge)
    for key in a.keys:
        r = process_r3(env, key, Path(a.work) / "out", None, None) if env.round >= 3 else process(env, key, Path(a.work) / "out", None)
        log(json.dumps({k: v for k, v in r.items() if k != "candidates"}, ensure_ascii=False))
        log("   kandidat:", json.dumps(r.get("candidates", {})))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("plan", cmd_plan), ("shard", cmd_shard), ("merge", cmd_merge), ("local", cmd_local), ("issues", cmd_issues)):
        s = sub.add_parser(name)
        s.add_argument("--sentences", type=int, default=int(os.environ.get("FIX_SENTENCES", "0")))
        s.add_argument("--control", type=int, default=int(os.environ.get("FIX_CONTROL", "80")))
        s.add_argument("--per-shard", type=int, default=40)
        s.add_argument("--max-shards", type=int, default=12)
        s.add_argument("--shard", type=int, default=0)
        s.add_argument("--shards", type=int, default=1)
        s.add_argument("--work", default="/tmp/tone-fix")
        s.add_argument("--no-whisper", action="store_true")
        s.add_argument("--inputs", nargs="*", default=[])
        s.add_argument("--keys", nargs="*", default=[])
        s.add_argument("--collection", choices=["hsk1", "basics"], default=os.environ.get("FIX_COLLECTION", "hsk1"))
        s.add_argument("--no-judge", action="store_true", help="local: pengenal MLP ronde 1 (cepat, tanpa melatih GBM)")
        s.set_defaults(fn=fn)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
