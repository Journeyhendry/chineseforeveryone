#!/usr/bin/env python3
"""Task 4c ronde 3: tulis bagian "Ronde 3" di docs/tasks/task-4c-hasil.md (tabel angka, bukan opini).

Sumber: data/hsk1/4c-r3/{report,basics-report,m2}-{before,after}.json, calibration.json, tone-fix-log-{hsk1,basics}.json,
samples-r3.json, data/hsk1/tone-templates.json (neutral), manifest HSK 1 / Tahap 0. Bagian lain dokumen tidak diubah
(diganti hanya teks di antara penanda).

  python3 scripts/tts-hsk1/tone_report_r3.py [--notes FILE]   (--notes: paragraf tambahan yang ditulis tangan)
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "hsk1"
R3 = DATA / "4c-r3"
OUT = ROOT / "docs" / "tasks" / "task-4c-hasil.md"
START, END = "<!-- ronde3:mulai -->", "<!-- ronde3:selesai -->"
KINDS = ["word", "word-slow", "casual", "casual-slow", "dialog", "scene", "sentence"]
RANGE_CASES = {"dialog-n-u05-05": "它 (dialog)", "word-L1-0119": "歌 (kata)", "word-L1-0199": "课 (kata)"}


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def pc(x):
    return "-" if x is None else f"{100 * x:.1f}%"


def f2(x, n=2):
    return "-" if x is None else f"{x:.{n}f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join("-" if c is None else str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def reason(decision: str) -> str:
    """Alasan tidak diganti: alasan kandidat pertama ('tetap (psola-1.0: ALASAN ({rinci}); ...)' -> 'ALASAN')."""
    m = re.search(r"^tetap \((?:[\w.\-]+: )?(.*)", decision or "")
    if not m:
        return (decision or "-")[:70]
    body = re.sub(r"^(?:[\w.\-]+: )+", "", re.sub(r"\s*\(\{[^}]*\}\)", "", m.group(1))).split("; ")[0]  # buang rincian ({'lufs': ...})
    body = body.strip()
    while body.endswith(")") and body.count(")") > body.count("("):
        body = body[:-1].rstrip()
    return body[:70]


def neutral_metrics(files: dict, keys=None) -> dict:
    """Dari laporan (files[k].syl = [exp, pred, d, r, g, nn|rr]): suku kata ringan terukur, skor rata-rata, porsi >= ambang."""
    tpl = load(DATA / "tone-templates.json")["neutral"]
    thr = tpl["threshold"]
    ns = [s[5] for k, v in files.items() if keys is None or k in keys for s in v["syl"] if s[0] == 0 and len(s) > 5 and s[5] is not None]
    fl = sum(1 for k, v in files.items() if (keys is None or k in keys) and "ringan_janggal" in v["flags"])
    return {"n": len(ns), "mean": float(np.mean(ns)) if ns else None, "pass": (sum(1 for x in ns if x >= thr) / len(ns)) if ns else None,
            "flagged": fl}


def tone_acc(files: dict, keys=None) -> dict:
    syl = [s for k, v in files.items() if keys is None or k in keys for s in v["syl"] if s[0] in (1, 2, 3, 4)]
    t3 = [s for s in syl if s[0] == 3]
    rr = [s[5] for s in syl if len(s) > 5 and s[5] is not None]
    return {"n": len(syl), "acc": (sum(1 for s in syl if s[1] == s[0]) / len(syl)) if syl else None,
            "acc3": (sum(1 for s in t3 if s[1] == 3) / len(t3)) if t3 else None, "over13": sum(1 for x in rr if x > 1.3),
            "rrMed": float(np.median(rr)) if rr else None}


def m2_metrics(files: dict, keys=None) -> dict:
    sel = [v for k, v in files.items() if (keys is None or k in keys)]
    ok = [v for v in sel if v.get("m2") is not None]
    syl = [s for v in ok for s in v.get("syl", []) if s[1] is not None]
    neu = [s for s in syl if s[0] == 5]
    mos = [v["mos"] for v in sel if v.get("mos") is not None]
    return {"files": len(sel), "m2": float(np.mean([v["m2"] for v in ok])) if ok else None,
            "acc": (sum(1 for s in syl if s[2] == s[0]) / len(syl)) if syl else None,
            "neuPost": float(np.mean([s[1] for s in neu])) if neu else None, "neuN": len(neu),
            "mos": float(np.mean(mos)) if mos else None, "mosN": len(mos)}


def build(notes: str | None) -> str:
    L = [START, "", "## Ronde 3 (uji A/B pemilik 60 % → nada ringan, batas rentang, pengukur kedua)", ""]
    L.append("Dibuat oleh `scripts/tts-hsk1/tone_report_r3.py` dari `data/hsk1/4c-r3/`. Claude tidak bisa mendengar; semua angka "
             "dari pengukur otomatis. Penentu akhir tetap telinga pemilik (bagian 4 `public/samples-tone.html`).")
    L.append("")
    if notes:
        L += [notes.strip(), ""]
    tpl = load(DATA / "tone-templates.json")
    rb, ra = load(R3 / "report-before.json"), load(R3 / "report-after.json")
    bb, ba = load(R3 / "basics-report-before.json"), load(R3 / "basics-report-after.json")
    mb, ma = load(R3 / "m2-before.json"), load(R3 / "m2-after.json")
    cal = load(R3 / "calibration.json")
    lh, lbs = load(R3 / "tone-fix-log-hsk1.json"), load(R3 / "tone-fix-log-basics.json")
    man = load(ROOT / "public" / "audio" / "hsk1" / "manifest.json")
    bman = load(ROOT / "public" / "audio" / "basics" / "manifest.json")

    # ---- 1. nada ringan
    nt = tpl["neutral"]
    L += ["### R3.1 Modul nada ringan (`tone_neutral.py`)", "",
          "Nada ringan diukur TERPISAH dari nada 1-4 (tidak masuk akurasi/skor S lama): rasio durasi terhadap suku kata sebelumnya, "
          "selisih puncak energi (dB), tinggi rata-rata dan kemiringan kontur relatif akhir suku kata sebelumnya; templat per nada "
          "suku kata sebelumnya dari rekaman asli. Skor 0-1 per suku kata; ambang = persentil-10 skor rujukan asli "
          f"(**{nt['threshold']:.3f}**; rata-rata rujukan {nt['native']['mean']:.3f}, n = {nt['native']['n']}). "
          "Penyetel tidak lagi meregangkan suku kata ringan (hanya boleh memendekkan) dan tidak memakai templat nada 1-4 untuknya.", ""]
    rows = []
    for g in ("1", "2", "3", "4"):
        e = nt["byPrev"].get(g)
        if not e:
            continue
        rows.append([f"sesudah nada {g}", e["n"], f2(float(np.exp(e["ldr"]["p50"]))), f2(e.get("de", {}).get("p50"), 1),
                     f2(e.get("level", {}).get("p50"), 1), f2(e.get("slope", {}).get("p50"), 1)])
    L += [table(["rujukan asli", "n", "rasio durasi (median)", "energi dB (median)", "tinggi st (median)", "kemiringan st (median)"], rows), ""]
    if rb:
        rows = []
        for name, rep_b, rep_a in (("HSK 1", rb, ra), ("Tahap 0", bb, ba)):
            if not rep_b:
                continue
            nb = neutral_metrics(rep_b["files"])
            na = neutral_metrics(rep_a["files"]) if rep_a else {}
            rows.append([name, nb["n"], f2(nb["mean"], 3), f2(na.get("mean"), 3), pc(nb["pass"]), pc(na.get("pass")), nb["flagged"], na.get("flagged")])
        L += [table(["kumpulan", "suku kata ringan", "skor sebelum r3", "skor sesudah r3", ">= ambang sebelum", ">= ambang sesudah",
                     "file `ringan_janggal` sebelum", "sesudah"], rows), ""]
        if ra:
            rows = []
            for k in KINDS:
                keys = {x for x, e in man["files"].items() if e["kind"] == k}
                nb, na = neutral_metrics(rb["files"], keys), neutral_metrics(ra["files"], keys)
                if nb["n"]:
                    rows.append([k, nb["n"], f2(nb["mean"], 3), f2(na["mean"], 3), pc(nb["pass"]), pc(na["pass"])])
            L += ["Per jenis (HSK 1):", "", table(["jenis", "suku kata ringan", "skor sebelum", "sesudah", ">= ambang sebelum", "sesudah"], rows), ""]

    # ---- 2. batas rentang
    L += ["### R3.2 Batas rentang nada", "",
          "Koreksi tidak boleh melebihi 1,3 × median rentang rujukan asli untuk kelas/nada itu (penyetel memakai 1,1 × sebagai cadangan "
          "galat PSOLA; gerbang menolak hasil > 1,3 × kecuali sumbernya sendiri sudah lebih lebar dan tidak bertambah).", ""]
    if rb:
        rows = []
        for k, name in RANGE_CASES.items():
            fb, fa = rb["files"].get(k, {}), (ra or {}).get("files", {}).get(k, {})
            rows.append([name, f2(fb.get("rrMax")), f2(fa.get("rrMax")), f2(fb.get("dist")), f2(fa.get("dist")), f2(fb.get("S"), 3), f2(fa.get("S"), 3),
                         (man["files"].get(k, {}).get("tuning") or {}).get("method")])
        L += [table(["kasus", "rentang/rujukan sebelum r3", "sesudah", "jarak kontur DTW sebelum", "sesudah", "skor S sebelum", "sesudah", "metode sekarang"], rows), ""]
        tb, ta_ = tone_acc(rb["files"]), (tone_acc(ra["files"]) if ra else {})
        tuned_keys = {k for k, e in man["files"].items() if e.get("tuning")}
        L += [f"Suku kata nada 1-4 dengan rentang > 1,3 × rujukan (HSK 1, semua file): sebelum r3 {tb['over13']}, sesudah {ta_.get('over13', '-')} "
              f"(dari {tb['n']}; termasuk file yang tidak pernah disetel, yaitu rentang bawaan TTS). Di file yang disetel: "
              f"sebelum {tone_acc(rb['files'], tuned_keys)['over13']}, sesudah {tone_acc(ra['files'], tuned_keys)['over13'] if ra else '-'}.", ""]

    # ---- 3. pengukur kedua
    L += ["### R3.3 Pengukur kedua M2 (`tone_m2.py`) dan kesepakatan dengan 25 vonis pemilik", "",
          "M2 tidak memakai kontur F0 atau templat penyetel. Dua bagian, keduanya model terlatih yang diunduh di GitHub Actions:", "",
          "1. **GOP nada dari pengenal huruf**: wav2vec2 XLSR-53 zh-CN (`jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn`, CTC ~3.500 huruf). "
          "Teks diselaraskan paksa; untuk tiap huruf, massa peluang huruf-huruf bersuku kata sama dikelompokkan per nada; skor = porsi nada yang benar.",
          "2. **Kealamian (UTMOS22, `tarepan/SpeechMOS`)**: penduga MOS terlatih. Ditambahkan karena GOP nada saja tidak cocok dengan telinga pemilik (lihat tabel).", ""]
    if cal:
        ag = cal["agreement"]
        rows = [["pengukur lama (skor S, templat penyetel)", f"{ag['old']['agreeSign']}/{ag['old']['decisive']} ({pc(ag['old']['agreeSignRate'])})",
                 f"{ag['old']['agree3']}/{ag['old']['n']} ({pc(ag['old']['agree3Rate'])})"],
                ["M2 GOP nada", f"{ag['m2']['agreeSign']}/{ag['m2']['decisive']} ({pc(ag['m2']['agreeSignRate'])})",
                 f"{ag['m2']['agree3']}/{ag['m2']['n']} ({pc(ag['m2']['agree3Rate'])})"],
                ["M2 kealamian UTMOS", f"{ag['mos']['agreeSign']}/{ag['mos']['decisive']} ({pc(ag['mos']['agreeSignRate'])})",
                 f"{ag['mos']['agree3']}/{ag['mos']['n']} ({pc(ag['mos']['agree3Rate'])})"],
                ["modul nada ringan (7 butir bernada ringan)", f"{ag['neutral']['agreeSign']}/{ag['neutral']['decisive']}",
                 f"{ag['neutral']['agree3']}/{ag['neutral']['n']}"]]
        L += [table(["pengukur (selisih sesudah - sebelum)", "arah benar (butir sebelum/sesudah)", "3 arah (pita 'sama')"], rows), ""]
        g = cal["gate"]
        L += [f"**Gerbang ronde 3 diterapkan pada 25 pasangan pemilik** (pengukur lama tidak turun, M2 tidak turun [GOP nada turun ≤ 0,02 dan UTMOS turun ≤ 0,3], "
              f"dan M2 membaik [GOP nada +0,03 atau UTMOS +0,2] atau nada ringan +0,05): lolos {g['passed']} pasangan, "
              f"{g['ownerAfterAmongPassed']} di antaranya dipilih \"sesudah\" oleh pemilik ({pc(g['ownerAfterAmongPassed'] / max(1, g['passed']))}; "
              f"dasar tanpa gerbang 15/25 = 60 %). Pasangan yang pemilik pilih \"sebelum\": {g['ownerBeforeRejected']} dari {g['ownerBefore']} ditolak gerbang. "
              f"Kesepakatan gerbang (terima = sesudah) dengan vonis pemilik: {g['agree']}/{g['n']} ({pc(g['agreeRate'])}).", ""]
        rows = [[t, v["accepted"], v["ownerAfter"], v["ownerBefore"], v["ownerSame"]] for t, v in cal["grid"].items()]
        L += ["Pilihan toleransi UTMOS (M2 'tidak lebih buruk'):", "", table(["toleransi", "diterima", "pemilik: sesudah", "sebelum", "sama"], rows), "",
              "Catatan jujur: toleransi 0,3 dipilih dari 3 nilai memakai 25 vonis yang sama (hanya 4 vonis \"sebelum\"), jadi angka kesepakatan "
              "di atas optimis untuk butir baru; uji ronde 3 pemilik adalah pemeriksaan sesungguhnya.", ""]
    if mb:
        rows = []
        for s in ("hsk1", "basics"):
            if s not in mb["sets"]:
                continue
            x = m2_metrics(mb["sets"][s]["files"])
            y = m2_metrics(ma["sets"][s]["files"]) if ma and s in ma["sets"] else {}
            rows.append([s, x["files"], f2(x["m2"], 3), f2(y.get("m2"), 3), pc(x["acc"]), pc(y.get("acc")), f2(x["neuPost"], 3), f2(y.get("neuPost"), 3),
                         f"{f2(x['mos'])} (n={x['mosN']})", f"{f2(y.get('mos'))} (n={y.get('mosN', '-')})"])
        L += [table(["kumpulan", "file", "M2 GOP sebelum r3", "sesudah", "nada benar M2 sebelum", "sesudah", "GOP ringan sebelum", "sesudah",
                     "UTMOS sebelum", "sesudah"], rows), ""]

    # ---- 4/5. penyetelan
    def fix_rows(lg, mf):
        res = lg["results"] if lg else []
        rep = [r for r in res if r.get("decision") == "ganti"]
        by_kind = Counter(r.get("kind") for r in res)
        rk = Counter(r.get("kind") for r in rep)
        ch = Counter((r.get("choice") or "").split("-")[0] + ("" if not r.get("nmode") else f"/{r['nmode']}") for r in rep)
        why = Counter(reason(r["decision"]) for r in res if r.get("decision") != "ganti")
        return res, rep, by_kind, rk, ch, why

    L += ["### R3.4 Penyetelan ronde 3 (`tone-fix.yml`, `round=3`)", "",
          "Sumber kandidat = file SEBELUM penyetelan 4c (dari git) bila file pernah disetel. Kandidat: PSOLA kekuatan 0,5/0,75/1,0 × nada ringan "
          "`rel` (ikut geseran akhir suku kata sebelumnya) / `tpl` (templat nada ringan), plus kembali ke file 4b (khusus butir bernada ringan), "
          "plus (Tahap 0, 五/椅/机鸡) pindah kontur rekaman asli audio-cmn ke suara P3. Pembanding gerbang = file SEKARANG.", ""]
    for name, lg, mf in (("HSK 1", lh, man), ("Tahap 0", lbs, bman)):
        if not lg:
            continue
        res, rep, by_kind, rk, ch, why = fix_rows(lg, mf)
        L += [f"**{name}**: {len(rep)} file diganti dari {len(res)} diproses.", ""]
        L += [table(["jenis", "diproses", "diganti"], [[k, n, rk.get(k, 0)] for k, n in sorted(by_kind.items(), key=lambda kv: str(kv[0]))]), ""]
        if ch:
            L += [table(["kandidat terpilih", "jumlah"], [[k, n] for k, n in ch.most_common()]), ""]
        if why:
            L += [table(["alasan tidak diganti (teratas)", "jumlah"], [[k, n] for k, n in why.most_common(8)]), ""]
        if rep:
            def avg(key, side, f):
                xs = [r[side][f] for r in rep if r.get(side) and r[side].get(f) is not None] if key is None else \
                     [r[key][f] for r in rep if r.get(key) and r[key].get(f) is not None]
                return float(np.mean(xs)) if xs else None
            L += [f"Rata-rata file yang diganti: skor S lama {f2(avg(None, 'before', 'S'), 3)} → {f2(avg(None, 'after', 'S'), 3)}; "
                  f"nada ringan {f2(avg(None, 'before', 'neu'), 3)} → {f2(avg(None, 'after', 'neu'), 3)}; "
                  f"M2 GOP {f2(avg('m2Before', None, 'm2'), 3)} → {f2(avg('m2After', None, 'm2'), 3)}; "
                  f"UTMOS {f2(avg('m2Before', None, 'mos'))} → {f2(avg('m2After', None, 'mos'))}.", ""]

    # ---- 4. suku kata bandel
    L += ["### R3.5 Tiga suku kata Tahap 0 yang bandel (五 wǔ, 椅 yǐ, 机/鸡 jī)", ""]
    rows = []
    stub = ["ph-n5", "py-f-u", "tn-yi3", "rd-yi3-6905", "rd-ji1-673a", "py-i-j"]
    res = {r["key"]: r for r in (lbs or {}).get("results", [])}
    for k in stub:
        e = bman["files"].get(k, {})
        r = res.get(k, {})
        bf = (bb or {}).get("files", {}).get(k, {})
        af = (ba or {}).get("files", {}).get(k, {})
        tp = {n: v for n, v in (r.get("candidates") or {}).items() if n.startswith("transplant")}
        tps = "; ".join(f"{n}: S {f2(v['S'], 2)}, nada benar {pc(v['acc'])}" for n, v in tp.items() if v) or "-"
        rows.append([k, f"{e.get('hanzi')} {e.get('pinyin')}", f2(bf.get("S")), pc(bf.get("acc")), tps, r.get("decision", "tidak diproses")[:90],
                     f2(af.get("S")), pc(af.get("acc")), "lolos" if e.get("ok") else "gagal"])
    L += [table(["file", "huruf", "S sebelum r3", "nada benar sebelum", "kandidat pindah kontur (pengukur lama)", "keputusan", "S sesudah", "nada benar sesudah", "Whisper"], rows), ""]

    # ---- 6. standar
    L += ["### R3.6 Standar teknis dan Whisper", ""]
    wh = man["whisper"]
    bw = bman["whisper"]
    rows = [["HSK 1", f"{wh['passed']}/{wh['total']} ({pc(wh['passed'] / wh['total'])})", "≥ 96,3 %", "ya" if wh["passed"] / wh["total"] >= 0.963 else "TIDAK"],
            ["Tahap 0", f"{bw['passed']}/{bw['total']} ({pc(bw['passed'] / bw['total'])})", "≥ 96,3 %", "ya" if bw["passed"] / bw["total"] >= 0.963 else "TIDAK"]]
    L += [table(["Whisper large-v3 (manifest)", "lolos", "syarat", "lolos?"], rows), ""]
    if rb:
        rows = []
        for name, r0, r1 in (("HSK 1", rb, ra), ("Tahap 0", bb, ba)):
            if not r0:
                continue
            a0, a1 = tone_acc(r0["files"]), (tone_acc(r1["files"]) if r1 else {})
            t0 = r0["byClass"]["all"].get("tech", {})
            t1 = (r1 or {}).get("byClass", {}).get("all", {}).get("tech", {})
            rows.append([name, pc(a0["acc"]), pc(a1.get("acc")), pc(a0["acc3"]), pc(a1.get("acc3")),
                         f"{t0.get('lufsOut', '-')}/{t0.get('tpOver', '-')}", f"{t1.get('lufsOut', '-')}/{t1.get('tpOver', '-')}"])
        L += [table(["kumpulan", "nada benar 1-4 (pengukur lama) sebelum r3", "sesudah", "nada 3 sebelum", "sesudah",
                     "file di luar -16±1 LUFS / puncak > -1,5 dBTP sebelum", "sesudah"], rows), ""]
        if ra:
            changed = {k for k, e in man["files"].items() if (e.get("tuning") or {}).get("round") == 3}
            if changed:
                tech = [ra["files"][k]["tech"] for k in changed if k in ra["files"] and ra["files"][k].get("tech")]
                lufs = [t[0] for t in tech if t[0] is not None]
                tp = [t[1] for t in tech if t[1] is not None]
                L += [f"File yang diganti di ronde 3 ({len(changed)}): LUFS {f2(min(lufs), 1)} s.d. {f2(max(lufs), 1)}, puncak tertinggi {f2(max(tp), 1)} dBTP."
                      if lufs and tp else "", ""]

    # ---- 7. uji ulang
    sm = load(R3 / "samples-r3.json")
    if sm:
        L += ["### R3.7 Uji ulang terarah (samples-tone.html bagian 4)", "",
              f"{len(sm['pairs'])} pasangan, kelompok: " + ", ".join(f"{g} {n}" for g, n in sm["groups"].items()) +
              ". Sebelum = file asli sebelum penyetelan 4c; sesudah = file sekarang. Syarat: sesudah ≥ 70 % DAN kelompok nada ringan ≥ 60 %.", ""]
        L += [", ".join(f"`{p['id']}` ({p['g']})" for p in sm["pairs"]), ""]
    L += [END]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes", default=None)
    a = ap.parse_args()
    notes = Path(a.notes).read_text(encoding="utf-8") if a.notes else None
    block = build(notes)
    doc = OUT.read_text(encoding="utf-8")
    if START in doc:
        doc = doc[:doc.index(START)] + block + doc[doc.index(END) + len(END):]
    else:
        doc = doc.rstrip("\n") + "\n\n" + block + "\n"
    OUT.write_text(doc, encoding="utf-8")
    print(f"[r3] {OUT.relative_to(ROOT)} diperbarui")


if __name__ == "__main__":
    main()
