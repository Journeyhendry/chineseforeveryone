#!/usr/bin/env python3
"""Task 4c ronde 3 · pengukur KEDUA yang berbeda dari templat penyetel ("M2").

Pengukur lama (tone_score: GBM + templat kontur dari rekaman asli) dipakai juga oleh penyetel untuk menentukan arah koreksi,
jadi angkanya terlalu optimis (uji A/B pemilik: pengukur 100 % naik, telinga 60 %). M2 tidak memakai kontur F0, templat,
atau fitur buatan kita sama sekali: ia memakai pengenal ucapan terlatih lain.

Model: wav2vec2 XLSR-53 yang dilatih-lanjut pada Common Voice zh-CN untuk mengenali HURUF Han (CTC, ~3.500 huruf;
`jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn`, Apache-2.0). Hanya dipakai untuk MENGUKUR di GitHub Actions; hasil
yang disimpan hanya angka.

Cara (GOP-gaya per suku kata, khusus NADA):
  1. Emisi CTC (peluang tiap huruf per bingkai 20 ms) dari audio 16 kHz.
  2. Teks target (huruf Han) diselaraskan paksa ke emisi (torchaudio forced_align) -> bingkai tiap huruf.
  3. Untuk huruf ke-i dengan bacaan (suku kata tanpa nada b, nada t): semua huruf kosakata model dikelompokkan menurut
     bacaan (pypinyin, semua bacaan). Massa peluang tiap kelompok NADA dari suku kata b yang sama (b1..b5) dirata-rata
     pada bingkai huruf itu. post = massa kelompok nada yang diharapkan / jumlah massa semua nada suku kata b.
     Artinya: "pengenal mendengar huruf bersuku kata sama dengan nada yang benar, bukan nada lain?"
  4. Skor file m2 = rata-rata post (0..1); m2acc = porsi suku kata yang kelompok nada benarnya terbesar;
     m2neu = rata-rata post suku kata nada ringan (bacaan nada 5) saja.
Nada yang diharapkan = bacaan leksikal huruf (pypinyin / pinyinNumbered data), sebab pengenal huruf belajar huruf, bukan
nada permukaan (你 di 你好 tetap 你 walau diucapkan ní).

  tone_m2.py run --set hsk1|basics|pairs [--shard I --shards N] [--keys K ...] --out part.json
  tone_m2.py merge --inputs part*.json --out data/hsk1/4c-r3/m2-<label>.json
  tone_m2.py calib --m2 m2-pairs.json --old pairs-old.json --out data/hsk1/4c-r3/calibration.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

MODEL_REPO = "jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn"
DATA = ROOT / "data" / "hsk1"
R3 = DATA / "4c-r3"
AUDIO = ROOT / "public" / "audio"
EPS = 1e-6
# Gerbang penggantian (rebuild_tone): M2 "tidak lebih buruk" = turun <= M2_TOL; "membaik" = naik >= M2_GAIN.
M2_TOL = 0.02
M2_GAIN = 0.03
MOS_REV = "v1.2.0"
# Kealamian (UTMOS, skala MOS 1-5): "tidak lebih buruk" = turun <= MOS_TOL; "membaik" = naik >= MOS_GAIN.
# MOS_TOL dipilih dari {0,3; 0,5; 0,7} pada 25 vonis pemilik (calibration.json; contoh kecil, dicatat jujur di task-4c-hasil.md).
MOS_TOL = 0.3
MOS_GAIN = 0.2


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def is_han(ch: str) -> bool:
    return "㐀" <= ch <= "鿿" or "豈" <= ch <= "﫿"


# --------------------------------------------------------------------------
# Bacaan (murni)
# --------------------------------------------------------------------------

def split_numbered(tok: str) -> tuple[str, int]:
    """'le5' -> ('le', 5); 'lv4' -> ('lu', 4); tanpa angka -> nada 5."""
    m = re.match(r"^([a-zü:v]+?)([1-5])?$", tok.lower())
    if not m:
        return tok.lower(), 5
    base = m.group(1).replace("ü", "v").replace("u:", "v")
    return base, int(m.group(2) or 5)


def char_readings(ch: str) -> list[tuple[str, int]]:
    from pypinyin import Style, pinyin

    out = []
    for r in pinyin(ch, style=Style.TONE3, heteronym=True, neutral_tone_with_five=True)[0]:
        b, t = split_numbered(r)
        if b and b.isalpha() and (b, t) not in out:
            out.append((b, t))
    return out


def text_readings(text: str, numbered: str | None = None) -> list[tuple[str, str, int]]:
    """[(huruf, suku kata tanpa nada, nada 1-5)] untuk tiap huruf Han teks. numbered (pinyinNumbered data, mis. 'ge1 ge5')
    dipakai bila jumlah tokennya = jumlah huruf Han (erhua: token r5 untuk 儿); selain itu pypinyin dalam konteks."""
    from pypinyin import Style, lazy_pinyin

    han = [ch for ch in text if is_han(ch)]
    if not han:
        return []
    toks = numbered.split() if numbered else []
    if toks and len(toks) == len(han):
        rd = [split_numbered(t) for t in toks]
    else:
        rd = [split_numbered(p) for p in lazy_pinyin("".join(han), style=Style.TONE3, neutral_tone_with_five=True)]
    return [(c, b, t) for c, (b, t) in zip(han, rd)]


class Groups:
    """Kosakata model -> kelompok (suku kata, nada) -> id token."""

    def __init__(self, vocab: dict[str, int]):
        self.vocab = vocab
        self.by: dict[tuple[str, int], set[int]] = {}
        self.tones_of: dict[str, set[int]] = {}
        for tok, i in vocab.items():
            if len(tok) != 1 or not is_han(tok):
                continue
            for b, t in char_readings(tok):
                self.by.setdefault((b, t), set()).add(i)
                self.tones_of.setdefault(b, set()).add(t)

    def sets(self, ch: str, base: str, tone: int) -> dict[int, list[int]] | None:
        """{nada: [id]} untuk suku kata base; huruf target hanya masuk kelompok nada yang diharapkan."""
        cid = self.vocab.get(ch)
        tones = set(self.tones_of.get(base, set())) | {tone}
        out = {}
        for t in sorted(tones):
            ids = set(self.by.get((base, t), set()))
            if cid is not None:
                ids.discard(cid)
                if t == tone:
                    ids.add(cid)
            out[t] = sorted(ids)
        return out if any(out.values()) else None


def tone_posterior(probs: np.ndarray, sets: dict[int, list[int]], tone: int) -> tuple[float, int]:
    """probs: (bingkai, kosakata) peluang. Hasil (post nada diharapkan, nada dengan massa terbesar)."""
    mass = {t: float(probs[:, ids].sum(1).mean()) if ids else 0.0 for t, ids in sets.items()}
    tot = sum(mass.values()) + EPS
    best = max(mass, key=lambda t: mass[t])
    return mass.get(tone, 0.0) / tot, best


def summarize_file(syl: list[dict]) -> dict:
    sc = [s for s in syl if s.get("post") is not None]
    if not sc:
        return {"m2": None, "m2acc": None, "m2neu": None, "n": 0}
    neu = [s["post"] for s in sc if s["tone"] == 5]
    return {"m2": round(float(np.mean([s["post"] for s in sc])), 4),
            "m2acc": round(sum(1 for s in sc if s["best"] == s["tone"]) / len(sc), 4),
            "m2neu": round(float(np.mean(neu)), 4) if neu else None, "n": len(sc), "nNeu": len(neu)}


def not_worse(after: dict | None, before: dict | None, tol: float = M2_TOL, mos_tol: float = MOS_TOL) -> bool:
    """Gerbang M2 "tidak lebih buruk": GOP nada tidak turun > tol (keseluruhan dan suku kata ringan) DAN kealamian UTMOS
    tidak turun > mos_tol (bila terukur). GOP nada tak terukur (huruf di luar kosakata) -> tidak lolos."""
    if not after or not before or after.get("m2") is None or before.get("m2") is None:
        return False
    if after["m2"] < before["m2"] - tol:
        return False
    if before.get("m2neu") is not None and after.get("m2neu") is not None and after["m2neu"] < before["m2neu"] - tol:
        return False
    if before.get("mos") is not None and after.get("mos") is not None and after["mos"] < before["mos"] - mos_tol:
        return False
    return True


def improves(after: dict | None, before: dict | None, gain: float = M2_GAIN, mos_gain: float = MOS_GAIN) -> bool:
    """M2 "membaik": GOP nada naik >= gain ATAU kealamian UTMOS naik >= mos_gain."""
    if not after or not before or after.get("m2") is None or before.get("m2") is None:
        return False
    if after["m2"] >= before["m2"] + gain:
        return True
    return before.get("mos") is not None and after.get("mos") is not None and after["mos"] >= before["mos"] + mos_gain


# --------------------------------------------------------------------------
# Model
# --------------------------------------------------------------------------

class M2:
    def __init__(self, repo: str = MODEL_REPO, require_mos: bool = False):
        import torch
        import torchaudio
        from huggingface_hub import snapshot_download
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

        torch.set_num_threads(int(os.environ.get("M2_THREADS", "4")))
        path = snapshot_download(repo)
        self.rev = f"{repo}@{Path(path).name}"
        self.torch, self.torchaudio = torch, torchaudio
        self.proc = Wav2Vec2Processor.from_pretrained(path)
        self.model = Wav2Vec2ForCTC.from_pretrained(path).eval()
        vocab = self.proc.tokenizer.get_vocab()
        self.blank = self.proc.tokenizer.pad_token_id
        self.unk = self.proc.tokenizer.unk_token_id
        self.groups = Groups(vocab)
        self.vocab = vocab
        log(f"[m2] {self.rev}; kosakata {len(vocab)}, kelompok bacaan {len(self.groups.by)}")
        self.dump: dict | None = None
        self.mos = None
        if os.environ.get("M2_MOS", "1") == "1":
            import time

            for attempt in range(4):
                try:  # UTMOS22 (SpeechMOS, MIT): penduga kealamian suara terlatih, juga bukan templat penyetel
                    # skip_validation: tanpa panggilan API GitHub (batas laju 403 bila banyak shard memuat bersamaan)
                    self.mos = torch.hub.load(f"tarepan/SpeechMOS:{MOS_REV}", "utmos22_strong", trust_repo=True,
                                              skip_validation=True).eval()
                    log(f"[m2] UTMOS tarepan/SpeechMOS:{MOS_REV} dimuat")
                    break
                except Exception as e:  # noqa: BLE001
                    log(f"[m2] UTMOS tidak dimuat (percobaan {attempt + 1}): {type(e).__name__}: {e}")
                    time.sleep(20 * (attempt + 1))
            if self.mos is None and require_mos:
                raise RuntimeError("UTMOS wajib untuk gerbang ronde 3 tetapi tidak bisa dimuat")

    def substitute(self, base: str, tone: int) -> str | None:
        ids = sorted(self.groups.by.get((base, tone), set()))
        inv = {i: t for t, i in self.vocab.items()}
        return inv[ids[0]] if ids else None

    def naturalness(self, x: np.ndarray) -> float | None:
        if self.mos is None:
            return None
        with self.torch.inference_mode():
            return round(float(self.mos(self.torch.from_numpy(x)[None], 16000).item()), 3)

    def load(self, path: Path) -> np.ndarray:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, dtype=np.float32).copy()
        return np.pad(x, (1600, 1600))  # 0,1 s hening di kedua sisi: klip sangat pendek tetap punya cukup bingkai

    def score(self, path: Path, readings: list[tuple[str, str, int]]) -> dict:
        torch, F = self.torch, self.torchaudio.functional
        if not readings:
            return {"m2": None, "err": "tanpa huruf"}
        x = self.load(path)
        inp = self.proc(x, sampling_rate=16000, return_tensors="pt").input_values
        with torch.inference_mode():
            logits = self.model(inp).logits[0]
        logp = torch.log_softmax(logits.float(), dim=-1)
        # huruf di luar kosakata model (mis. 椅): diganti huruf lain dengan bacaan SAMA (suku kata + nada) untuk penyelarasan;
        # yang diukur adalah massa per nada suku kata itu, jadi pengganti berbacaan sama tidak mengubah ukuran
        readings = [(c if c in self.vocab else self.substitute(b, t) or c, b, t) for c, b, t in readings]
        ids = [self.vocab.get(c, self.unk) for c, _, _ in readings]
        if any(i is None for i in ids) or logp.shape[0] < len(ids):
            return {"m2": None, "err": "huruf di luar kosakata / klip terlalu pendek"}
        try:
            ali, sc = F.forced_align(logp[None], torch.tensor([ids], dtype=torch.int32), blank=self.blank)
            spans = F.merge_tokens(ali[0], sc[0].exp())
        except Exception as e:  # noqa: BLE001
            return {"m2": None, "err": f"penyelarasan: {type(e).__name__}"}
        if len(spans) != len(ids):
            return {"m2": None, "err": "jumlah token tidak cocok"}
        probs = logp.exp().numpy()
        if self.dump is not None:  # untuk analisis varian (kalibrasi): 32 peluang teratas per bingkai + batas token
            top = np.argsort(-probs, axis=1)[:, :32]
            self.dump[str(path)] = {"ids": [[int(v) for v in r] for r in top], "p": [[round(float(probs[i, j]), 5) for j in r] for i, r in enumerate(top)],
                                    "spans": [[int(sp.start), int(sp.end)] for sp in spans], "target": ids,
                                    "readings": [[c, b, t] for c, b, t in readings]}
        syl = []
        for (c, b, t), sp, cid in zip(readings, spans, ids):
            rec = {"ch": c, "tone": t, "post": None, "best": None}
            sets = self.groups.sets(c, b, t) if cid != self.unk else None
            if sets and len([k for k, v in sets.items() if v]) >= 2:  # hanya bila ada pesaing bernada lain
                post, best = tone_posterior(probs[sp.start:sp.end], sets, t)
                rec["post"], rec["best"] = round(post, 4), best
            syl.append(rec)
        return {**summarize_file(syl), "mos": self.naturalness(x), "syl": [[s["tone"], s["post"], s["best"]] for s in syl]}


# --------------------------------------------------------------------------
# Daftar file
# --------------------------------------------------------------------------

def owner_pairs() -> list[dict]:
    return json.loads((R3 / "owner-ab-r2.json").read_text(encoding="utf-8"))["pairs"]


def readings_hsk1(key: str, items: dict, words: dict, casual: dict) -> list:
    it = items[key]
    num = None
    if it["kind"] in ("word", "word-slow") and it["sourceId"] in words:
        num = words[it["sourceId"]]["pinyinNumbered"]
    elif it["kind"] in ("casual", "casual-slow") and it["sourceId"] in casual:
        num = casual[it["sourceId"]]["pinyinNumbered"]
    return text_readings(it["text"], num)


def readings_basics(e: dict) -> list:
    """Tahap 0: pinyin bertanda (sandhi tertulis: 'bú shì'); bacaan leksikal huruf dari pypinyin dalam konteks."""
    return text_readings(e["hanzi"])


def jobs_for(set_name: str) -> list[tuple[str, Path, list]]:
    import tone_score as ts

    out = []
    if set_name in ("hsk1", "pairs"):
        man = json.loads((AUDIO / "hsk1" / "manifest.json").read_text(encoding="utf-8"))
        items = {i["key"]: i for i in json.loads((DATA / "audio-items.json").read_text(encoding="utf-8"))["items"]}
        words, casual = ts.load_lookup()
    if set_name in ("basics", "pairs"):
        bman = json.loads((AUDIO / "basics" / "manifest.json").read_text(encoding="utf-8"))
    if set_name == "hsk1":
        for k, e in man["files"].items():
            if k in items:
                out.append((k, AUDIO / "hsk1" / e["path"], readings_hsk1(k, items, words, casual)))
    elif set_name == "basics":
        for k, e in bman["files"].items():
            out.append((k, AUDIO / "basics" / e["path"], readings_basics(e)))
    else:
        for p in owner_pairs():
            k = p["id"]
            if p["coll"] == "basics":
                e = bman["files"][k]
                rd, after = readings_basics(e), AUDIO / "basics" / e["path"]
            else:
                rd, after = readings_hsk1(k, items, words, casual), AUDIO / "hsk1" / man["files"][k]["path"]
            out.append(("before:" + k, ROOT / p["before"], rd))
            out.append(("after:" + k, after, rd))
    return out


def shard_of(key: str, shards: int) -> int:
    import hashlib

    return int(hashlib.sha1(key.encode()).hexdigest()[:8], 16) % max(1, shards)


def cmd_run(a):
    jobs = [j for j in jobs_for(a.set) if (a.shards <= 1 or shard_of(j[0], a.shards) == a.shard) and (not a.keys or j[0] in a.keys)]
    m = M2()
    if a.dump:
        m.dump = {}
    log(f"[m2] {a.set}: {len(jobs)} file")
    res = {}
    for n, (k, path, rd) in enumerate(jobs, 1):
        try:
            res[k] = m.score(path, rd)
        except Exception as e:  # noqa: BLE001
            res[k] = {"m2": None, "err": f"{type(e).__name__}: {str(e)[:100]}"}
        if n % 100 == 0:
            log(f"[m2] {n}/{len(jobs)}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"set": a.set, "model": m.rev, "files": res}, ensure_ascii=False), encoding="utf-8")
    if a.dump:
        Path(a.dump).write_text(json.dumps({"vocab": m.vocab, "blank": m.blank, "files": m.dump}, ensure_ascii=False), encoding="utf-8")


def group_summary(files: dict) -> dict:
    ok = [v for v in files.values() if v.get("m2") is not None]
    syl = [s for v in ok for s in v.get("syl", []) if s[1] is not None]
    neu = [s for s in syl if s[0] == 5]
    t14 = [s for s in syl if s[0] in (1, 2, 3, 4)]
    mos = [v["mos"] for v in files.values() if v.get("mos") is not None]
    return {"files": len(files), "scored": len(ok), "m2": round(float(np.mean([v["m2"] for v in ok])), 4) if ok else None,
            "mos": round(float(np.mean(mos)), 3) if mos else None,
            "sylAcc": round(sum(1 for s in syl if s[2] == s[0]) / len(syl), 4) if syl else None,
            "acc14": round(sum(1 for s in t14 if s[2] == s[0]) / len(t14), 4) if t14 else None,
            "neuSyl": len(neu), "neuPost": round(float(np.mean([s[1] for s in neu])), 4) if neu else None,
            "neuAcc": round(sum(1 for s in neu if s[2] == 5) / len(neu), 4) if neu else None}


def cmd_merge(a):
    by: dict = {}
    model = None
    for p in a.inputs:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        by.setdefault(d["set"], {}).update(d["files"])
        model = d["model"]
    out = {"version": 1, "model": model, "method": "tone_m2.py (GOP nada dari pengenal huruf CTC; bukan templat penyetel)",
           "sets": {s: {"summary": group_summary(f), "files": f} for s, f in sorted(by.items())}}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for s, v in out["sets"].items():
        log(f"[m2] {s}: {v['summary']}")


# --------------------------------------------------------------------------
# Kalibrasi terhadap 25 vonis pemilik (murni + CLI)
# --------------------------------------------------------------------------

def verdict_of(delta: float | None, band: float) -> str | None:
    if delta is None:
        return None
    return "sesudah" if delta > band else ("sebelum" if delta < -band else "sama")


def agreement(rows: list[dict], key: str, band: float) -> dict:
    """rows: [{id, owner, <key>: delta}]. Kesepakatan 3 arah (sesudah/sebelum/sama) dan arah saja (butir pemilik tidak 'sama')."""
    have = [r for r in rows if r.get(key) is not None]
    pred = {r["id"]: verdict_of(r[key], band) for r in have}
    three = sum(1 for r in have if pred[r["id"]] == r["owner"])
    dec = [r for r in have if r["owner"] != "sama"]
    sign = sum(1 for r in dec if (r[key] > 0) == (r["owner"] == "sesudah") and r[key] != 0)
    return {"n": len(have), "band": band, "agree3": three, "agree3Rate": round(three / max(1, len(have)), 3),
            "decisive": len(dec), "agreeSign": sign, "agreeSignRate": round(sign / max(1, len(dec)), 3),
            "pred": pred}


def cmd_calib(a):
    m2 = json.loads(Path(a.m2).read_text(encoding="utf-8"))["sets"]["pairs"]["files"]
    old = json.loads(Path(a.old).read_text(encoding="utf-8"))["files"] if a.old and Path(a.old).exists() else {}
    rows = []
    for p in owner_pairs():
        k = p["id"]
        b, af = m2.get("before:" + k, {}), m2.get("after:" + k, {})
        ob, oa = old.get("before:" + k, {}), old.get("after:" + k, {})
        d = lambda x, y, f: (round(y[f] - x[f], 4) if x.get(f) is not None and y.get(f) is not None else None)  # noqa: E731
        rows.append({"id": k, "owner": p["owner"], "neutral": p["neutral"], "coll": p["coll"],
                     "m2Before": b.get("m2"), "m2After": af.get("m2"), "dM2": d(b, af, "m2"), "dM2neu": d(b, af, "m2neu"),
                     "mosBefore": b.get("mos"), "mosAfter": af.get("mos"), "dMos": d(b, af, "mos"),
                     "dS": d(ob, oa, "S"), "dAcc": d(ob, oa, "acc"), "dNeu": d(ob, oa, "neu"),
                     "sBefore": ob.get("S"), "sAfter": oa.get("S"), "neuBefore": ob.get("neu"), "neuAfter": oa.get("neu")})
    out = {"version": 1, "owner": "docs/tasks/task-4c-ab-pemilik.md (25 pasangan, 2026-11-30)", "rows": rows,
           "agreement": {"m2": agreement(rows, "dM2", M2_TOL), "m2_band0": agreement(rows, "dM2", 0.0),
                         "mos": agreement(rows, "dMos", 0.05), "mos_band0": agreement(rows, "dMos", 0.0),
                         "old": agreement(rows, "dS", 0.02), "old_band0": agreement(rows, "dS", 0.0),
                         "neutral": agreement([r for r in rows if r["neutral"]], "dNeu", 0.02)},
           "note": "agree3 = vonis 3 arah sama dengan pemilik (pita 'sama' = |delta| <= band); agreeSign = arah benar pada butir "
                   "yang pemilik pilih sebelum/sesudah. Butir sedikit (25): selang kepercayaan lebar (+-19 poin)."}
    # gerbang gabungan (aturan ronde 3) diterapkan pada pasangan pemilik: "ganti" bila S lama tidak turun, M2 tidak turun,
    # dan (M2 naik atau nada ringan naik)
    gate = []
    for r in rows:
        k = r["id"]
        b, af = m2.get("before:" + k, {}), m2.get("after:" + k, {})
        if r["dS"] is None:
            continue
        ok = (r["dS"] >= -0.02 and not_worse(af, b) and (improves(af, b) or (r["dNeu"] or 0) >= 0.05))
        gate.append({"id": k, "owner": r["owner"], "gate": "sesudah" if ok else "tolak",
                     "m2NotWorse": not_worse(af, b), "m2Improves": improves(af, b)})
    out["grid"] = {}
    for tol in (0.3, 0.5, 0.7):  # pilihan MOS_TOL: berapa butir "sesudah"/"sebelum" pemilik yang diterima gerbang M2
        acc = [r for r in rows if not_worse(m2.get("after:" + r["id"]), m2.get("before:" + r["id"]), mos_tol=tol)]
        out["grid"][str(tol)] = {"accepted": len(acc), "ownerAfter": sum(1 for r in acc if r["owner"] == "sesudah"),
                                 "ownerBefore": sum(1 for r in acc if r["owner"] == "sebelum"), "ownerSame": sum(1 for r in acc if r["owner"] == "sama")}
    mos_only = [r for r in rows if r["dMos"] is not None and r["dMos"] >= -MOS_TOL]
    out["mosGuard"] = {"tol": MOS_TOL, "accepted": len(mos_only), "ownerAfter": sum(1 for r in mos_only if r["owner"] == "sesudah"),
                       "ownerBeforeRejected": sum(1 for r in rows if r["owner"] == "sebelum" and r not in mos_only)}
    acc = sum(1 for g in gate if (g["gate"] == "sesudah") == (g["owner"] == "sesudah"))
    rej_bad = sum(1 for g in gate if g["gate"] == "tolak" and g["owner"] == "sebelum")
    out["gate"] = {"rows": gate, "n": len(gate), "agree": acc, "agreeRate": round(acc / max(1, len(gate)), 3),
                   "passed": sum(1 for g in gate if g["gate"] == "sesudah"),
                   "ownerAfterAmongPassed": sum(1 for g in gate if g["gate"] == "sesudah" and g["owner"] == "sesudah"),
                   "ownerBeforeRejected": rej_bad, "ownerBefore": sum(1 for g in gate if g["owner"] == "sebelum")}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k, v in out["agreement"].items():
        log(f"[calib] {k}: 3-arah {v['agree3']}/{v['n']}, arah {v['agreeSign']}/{v['decisive']}")
    log(f"[calib] gerbang: {out['gate']}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--set", choices=["hsk1", "basics", "pairs"], required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--shards", type=int, default=1)
    r.add_argument("--keys", nargs="*", default=[])
    r.add_argument("--out", required=True)
    r.add_argument("--dump", default=None, help="simpan emisi ringkas (analisis kalibrasi)")
    r.set_defaults(fn=cmd_run)
    m = sub.add_parser("merge")
    m.add_argument("--inputs", nargs="+")
    m.add_argument("--out", required=True)
    m.set_defaults(fn=cmd_merge)
    c = sub.add_parser("calib")
    c.add_argument("--m2", required=True)
    c.add_argument("--old", default=None)
    c.add_argument("--out", default=str(R3 / "calibration.json"))
    c.set_defaults(fn=cmd_calib)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
