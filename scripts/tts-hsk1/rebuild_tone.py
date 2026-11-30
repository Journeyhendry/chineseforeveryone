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

def target_track(st, times, syl, tpl, med, strength, mode, cls="word"):
    """Jalur F0 baru (semitone absolut) untuk bingkai bersuara tiap suku kata bernada 1-4. Bingkai lain tetap."""
    new = np.array(st, dtype=float)
    tones = [s["tone"] for s in syl]
    nx = ta.next_tones(tones)
    for i, s in enumerate(syl):
        t = s["tone"]
        if t not in (1, 2, 3, 4) or s["c"] is None:
            continue
        tm = ts.get_template(tpl, t, nx[i])
        if not tm:
            continue
        idx = np.where((times >= s["t0"] - 1e-9) & (times < s["t1"] - 1e-9) & ~np.isnan(st))[0]
        if len(idx) < ta.MIN_VOICED_FRAMES:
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
        tpl_rng = float(stat["range"]["p50"]) if stat and stat["range"].get("p50") else float(tm.max() - tm.min())
        got = float(out.max() - out.min())
        if got > 1e-6 and got < 0.95 * tpl_rng:
            g = min(WIDEN_MAX, 1 + strength * (tpl_rng / got - 1))
            out = m + g * (out - m)
        out = cur + np.clip(out - cur, -SHIFT_CAP, SHIFT_CAP)
        new[idx] = out
    return new


def stretch_factors(syl, tpl, cls):
    """Faktor pemanjangan per suku kata (1.0 = tetap): target = p10 rujukan (p5 x faktor untuk kalimat)."""
    out = []
    for s in syl:
        t = s["tone"]
        st = ts.get_stat(tpl, cls, t)
        f = 1.0
        if st and "p10" in st["dur"] and s["d"] > 0:
            tgt = st["dur"]["p10"] if cls != "sent" else st["dur"]["p5"] * ts.SENT_SHORT_FACTOR * SENT_SHORT_TARGET
            if s["d"] < tgt:
                f = min(STRETCH_MAX, tgt / s["d"])
        out.append(round(f, 3))
    return out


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
    if any(f > 1.0 + 1e-6 for f in factors):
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


class Env:
    """collection = "hsk1" (public/audio/hsk1) atau "basics" (Tahap 0, public/audio/basics). Pengukur = pengukur ronde 2
    (tone_score.Judge: GBM konteks + verifikasi, batas suku kata dari penyelarasan paksa bila TONE_ALIGN=1), sama dengan
    laporan "sebelum"/"sesudah" (tone-score.yml)."""

    def __init__(self, work: Path, collection: str = "hsk1", judge: bool = True):
        self.collection = collection
        self.tpl = load_json(DATA / "tone-templates.json")
        if collection == "basics":
            self.report = load_json(BASICS_DATA / "audio-tone-report.json")
            self.manifest = load_json(BASICS_AUDIO / "manifest.json")
            self.audio = BASICS_AUDIO
            self.items = {}
        else:
            self.report = load_json(DATA / "audio-tone-report.json")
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
    second = load_second() if (ctx is not None and a.collection == "hsk1" and os.environ.get("SECOND_RECOGNIZER", "1") == "1") else None
    results, t0 = [], time.time()
    budget = float(os.environ.get("SHARD_BUDGET_MIN", "100")) * 60
    for n, key in enumerate(plan, 1):
        if time.time() - t0 > budget:
            log(f"[shard] batas waktu; sisa {len(plan) - n + 1} file")
            break
        try:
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
            e["tuning"] = {"method": "psola-tone-4c", "strength": r["strength"], "mode": r["mode"], "stretch": r["stretch"],
                           "before": r["before"], "after": r["after"], "sha": hashlib.sha1(dst.read_bytes()).hexdigest()[:10],
                           "bytesBefore": before_size}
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
    (BASICS_DATA / "tone-fix-log.json").write_text(json.dumps(
        {"version": 1, "replaced": manifest["tuning"]["replaced"],
         "results": [{k: v for k, v in r.items() if k in LOG_KEYS} for r in rows]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    log(f"[merge basics] diganti {replaced}; Whisper {passed}/{len(files)}; manifest versi {manifest.get('version')}")


LOG_KEYS = ("key", "kind", "control", "decision", "strength", "mode", "stretch", "al", "before", "after", "whisper", "whisper2",
            "candidates", "tech")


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
            e["tuning"] = {"method": "psola-tone-4c", "strength": r["strength"], "mode": r["mode"], "stretch": r["stretch"],
                           "before": r["before"], "after": r["after"], "sha": hashlib.sha1(dst.read_bytes()).hexdigest()[:10],
                           "bytesBefore": before_size}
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
    (DATA / "tone-fix-log.json").write_text(json.dumps(
        {"version": 1, "replaced": sum(1 for e in files.values() if e.get("tuning")),
         "results": [{k: v for k, v in r.items() if k in LOG_KEYS} for r in log_rows]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    log(f"[merge] diganti {replaced}, tetap {kept}; manifest versi {manifest['version']}; Whisper {wh['passed']}/{wh['total']}; masalah {n_issues}")


def cmd_local(a):
    env = Env(Path(a.work), a.collection, judge=not a.no_judge)
    for key in a.keys:
        r = process(env, key, Path(a.work) / "out", None)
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
