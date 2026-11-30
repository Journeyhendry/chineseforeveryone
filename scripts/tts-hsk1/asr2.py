#!/usr/bin/env python3
"""Task 4c · standar 1a, pengenal kedua ("murid" otomatis kedua): Whisper medium (faster-whisper, CPU int8).

Whisper large-v3 sudah dipakai saat membuat audio (angka di manifest). Pengenal kedua ini model BERBEDA, dipakai hanya untuk
mengukur: apakah huruf yang benar tetap terbaca. Aturan lolos sama dengan cek 4b (scripts/tts-hsk1/check.py: persis / erhua /
homofon; suku kata tunggal: homofon bernada sama, atau bunyi sama + nada F0 benar), tanpa kalimat pembawa (pembawa butuh
Kokoro); klip pendek yang gagal dicoba sekali lagi diulang 3x (sama dengan 4b). CER = jarak edit huruf / panjang teks
(transkrip polos, setelah normalisasi check.Checker.norm).

  asr2.py run --set hsk1|basics [--shard I --shards N] --out part.json
  asr2.py merge --inputs part*.json --out data/hsk1/asr2-report[-after].json
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

MODEL_REPO = "Systran/faster-whisper-medium"
SETS = {"hsk1": ROOT / "public" / "audio" / "hsk1", "basics": ROOT / "public" / "audio" / "basics"}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def edit_distance(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def items_of(set_name: str) -> list[dict]:
    """[{key, path, text, pinyin, kind}] untuk satu kumpulan audio."""
    d = SETS[set_name]
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    out = []
    if set_name == "hsk1":
        items = {i["key"]: i for i in json.loads((ROOT / "data" / "hsk1" / "audio-items.json").read_text(encoding="utf-8"))["items"]}
        for k, e in man["files"].items():
            it = items.get(k, {})
            out.append({"key": k, "path": str(d / e["path"]), "text": e.get("text") or it.get("text"), "pinyin": it.get("pinyin"),
                        "kind": e["kind"]})
    else:
        for k, e in man["files"].items():
            out.append({"key": k, "path": str(d / e["path"]), "text": e["hanzi"], "pinyin": e["pinyin"], "kind": k.split("-")[0]})
    return out


def shard_of(key: str, shards: int) -> int:
    import hashlib

    return int(hashlib.sha1(key.encode()).hexdigest()[:8], 16) % max(1, shards)


def cmd_run(a):
    import check
    import tone
    from faster_whisper import WhisperModel
    from huggingface_hub import snapshot_download

    path = snapshot_download(MODEL_REPO)
    rev = Path(path).name
    log(f"[asr2] {MODEL_REPO}@{rev}")
    model = WhisperModel(path, device="cpu", compute_type="int8")
    ck = check.Checker()
    todo = [x for x in items_of(a.set) if a.shards <= 1 or shard_of(x["key"], a.shards) == a.shard]
    log(f"[asr2] {a.set}: {len(todo)} file")
    res = {}
    tmp = Path(tempfile.mkdtemp())

    def tr(p):
        segs, _ = model.transcribe(str(p), language="zh", beam_size=5, vad_filter=False, condition_on_previous_text=False,
                                   temperature=0.0, initial_prompt=check.INITIAL_PROMPT)
        return "".join(s.text for s in segs).strip()

    for n, it in enumerate(todo, 1):
        mp3 = Path(it["path"])
        try:
            hz_c: list = []

            def hz():
                if not hz_c:
                    hz_c.append(tone.f0_contour(mp3, tmp / "f0.wav"))
                return hz_c[0]

            pinyin = it["pinyin"]
            plain = tr(mp3)
            r = ck.evaluate(it["text"], pinyin, [plain], hz)
            via = "plain"
            if not r["ok"] and ck.is_short(it["text"]):
                clip = tmp / "x3.wav"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-filter_complex",
                                "[0:a]apad=pad_dur=0.6,asplit=3[a][b][c];[a][b][c]concat=n=3:v=0:a=1", str(clip)], check=True)
                x3 = tr(clip)
                r3 = ck.evaluate_x3(it["text"], pinyin, x3, hz)
                if r3["ok"]:
                    r, via = r3, "x3"
            ref, hyp = ck.norm(it["text"]), ck.norm(plain)
            res[it["key"]] = {"ok": bool(r["ok"]), "how": r["how"], "via": via, "plain": plain, "cerEdits": edit_distance(ref, hyp),
                              "chars": len(ref), "kind": it["kind"]}
        except Exception as e:  # noqa: BLE001
            res[it["key"]] = {"ok": False, "how": f"galat {type(e).__name__}", "via": None, "plain": "", "cerEdits": None,
                              "chars": 0, "kind": it["kind"]}
        if n % 50 == 0:
            log(f"[asr2] {n}/{len(todo)}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"set": a.set, "model": f"{MODEL_REPO}@{rev}", "files": res}, ensure_ascii=False), encoding="utf-8")


def summarize(files: dict) -> dict:
    def grp(sel):
        n = len(sel)
        edits = sum(v["cerEdits"] for v in sel if v["cerEdits"] is not None)
        chars = sum(v["chars"] for v in sel if v["cerEdits"] is not None)
        return {"files": n, "passed": sum(1 for v in sel if v["ok"]), "passRate": round(sum(1 for v in sel if v["ok"]) / max(1, n), 4),
                "cer": round(edits / max(1, chars), 4)}

    kinds = sorted({v["kind"] for v in files.values()})
    return {"all": grp(list(files.values())), "byKind": {k: grp([v for v in files.values() if v["kind"] == k]) for k in kinds}}


def cmd_merge(a):
    by_set: dict = {}
    model = None
    for p in a.inputs:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        by_set.setdefault(d["set"], {}).update(d["files"])
        model = d["model"]
    out = {"version": 1, "model": model, "rules": "scripts/tts-hsk1/check.py (tanpa kalimat pembawa); CER dari transkrip polos",
           "sets": {s: {"summary": summarize(f), "files": f} for s, f in sorted(by_set.items())}}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for s, v in out["sets"].items():
        log(f"[asr2] {s}: {v['summary']['all']}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--set", choices=list(SETS), required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--shards", type=int, default=1)
    r.add_argument("--out", required=True)
    r.set_defaults(fn=cmd_run)
    m = sub.add_parser("merge")
    m.add_argument("--inputs", nargs="+")
    m.add_argument("--out", required=True)
    m.set_defaults(fn=cmd_merge)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
