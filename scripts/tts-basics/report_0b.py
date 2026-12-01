#!/usr/bin/env python3
"""Task 0b: ukur ulang file sebelum/sesudah dan tulis laporan.

    python3 scripts/tts-basics/report_0b.py

Masukan: public/audio/basics/manifest.json (hasil basics-audio.yml) + file mp3 di repo.
Keluaran:
  - data/basics/task-0b-measure.json  (angka per huruf dan per contoh nada; dipakai juga oleh halaman uji dengar)
  - docs/tasks/task-0b-hasil.md       (laporan bahasa Indonesia)
Angka "sesudah" diukur ulang di sini dari mp3 yang di-commit (bukan disalin dari log), dengan pengukur yang sama
untuk file lama dan baru (scripts/tts-basics/shape.py). Whisper dan pengecek nada F0 berasal dari manifest
(dijalankan di GitHub Actions; model tidak bisa diunduh di sesi kerja).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import shape as sh  # noqa: E402

AUDIO = ROOT / "public" / "audio" / "basics"
DATA = ROOT / "data" / "basics" / "basics.json"
OUT_JSON = ROOT / "data" / "basics" / "task-0b-measure.json"
OUT_MD = ROOT / "docs" / "tasks" / "task-0b-hasil.md"
REF = ROOT / "docs" / "tasks" / "task-0b-rujukan.md"

# Catatan tangan (diisi setelah hasil Actions dilihat); tampil di bagian akhir laporan.
NOTES: list[str] = []


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def teacher_secs() -> dict[str, float]:
    """Kolom 'Guru' dari tabel rujukan (angka asli sebelum dibatasi 0,50-0,85)."""
    out = {}
    for line in REF.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and cells[0] in sh.READINGS:
            out[cells[0]] = float(cells[3].replace(",", "."))
    return out


def m_file(path: Path) -> dict:
    x = sh.load_mono(path)
    m = sh.measure(x)
    m["click"] = sh.clicks(x)
    return m


def tone_metrics(path: Path) -> dict:
    return sh.shape_metrics(sh.contour_st(sh.load_mono(path)))


def collect() -> dict:
    data = load(DATA)
    man = load(AUDIO / "manifest.json")["files"]
    teacher = teacher_secs()
    initials = []
    for it in data["pinyin"]["initials"]:
        ini = it["sound"]
        old = man.get(it["audioId"], {})
        r = it.get("reading") or {}
        new = man.get(r.get("audioId", ""), None)
        mb = m_file(AUDIO / old["path"]) if old.get("path") else {}
        row = {
            "initial": ini, "teacherSec": teacher.get(ini), "targetSec": sh.target_sec(ini),
            "before": {"audioId": it["audioId"], "hanzi": it["hanzi"], "pinyin": it["pinyin"],
                       "transcript": old.get("transcript"), "ok": old.get("ok"), "toneDetected": old.get("toneDetected"),
                       "toneTarget": old.get("toneTarget"), "voicedSec": mb.get("voicedSec"), "vot": mb.get("vot"),
                       "prevoiced": mb.get("prevoiced"), "voicedRuns": mb.get("voicedRuns"), "peaks": mb.get("peaks"),
                       "rangeSt": mb.get("rangeSt"), "single": sh.single_syllable(mb) if mb else None},
            "after": None,
        }
        if new and (AUDIO / new["path"]).exists():
            ma = m_file(AUDIO / new["path"])
            rd = new.get("reading") or {}
            checks = {
                "whisper": bool(new.get("sound")), "tone1": new.get("toneDetected") == 1,
                "duration": sh.duration_ok(ini, ma["voicedSec"]), "single": sh.single_syllable(ma),
                "noClick": not ma["click"], "vot": sh.vot_ok(ini, ma),
            }
            row["after"] = {
                "audioId": r["audioId"], "pinyin": r["pinyin"], "inputHanzi": r["hanzi"], "variant": new.get("variant"),
                "transcript": new.get("transcript"), "check": new.get("check"), "ok": new.get("ok"),
                "toneDetected": new.get("toneDetected"), "voicedSec": ma["voicedSec"], "vot": ma["vot"], "prevoiced": ma["prevoiced"], "voicedRuns": ma["voicedRuns"],
                "peaks": ma["peaks"], "rangeSt": ma["rangeSt"], "click": ma["click"], "stretch": rd.get("stretch"),
                "baseVoicedSec": rd.get("baseVoicedSec"), "pitchSource": new.get("pitchSource"), "checks": checks,
                "reason": new.get("reason"),
            }
        initials.append(row)
    tones = []
    for st in data["tones"]["sets"]:
        for it in st["items"]:
            old = man.get(it["audioId"], {})
            t = it.get("teach") or {}
            new = man.get(t.get("audioId", ""), None)
            tone = sh.split_pinyin(it["pinyin"])[2]
            mb = tone_metrics(AUDIO / old["path"]) if old.get("path") else None
            row = {"set": st["id"], "hanzi": it["hanzi"], "pinyin": it["pinyin"], "tone": tone,
                   "before": {"audioId": it["audioId"], "metrics": mb, "shapeOk": sh.shape_ok(tone, mb)[0] if mb else None,
                              "durationSec": old.get("durationSec"), "transcript": old.get("transcript")},
                   "after": None}
            if new and (AUDIO / new["path"]).exists():
                ma = tone_metrics(AUDIO / new["path"])
                ok, why = sh.shape_ok(tone, ma)
                row["after"] = {"audioId": t["audioId"], "metrics": ma, "shapeOk": ok, "why": why,
                                "durationSec": new.get("durationSec"), "transcript": new.get("transcript"),
                                "check": new.get("check"),
                                "ok": new.get("ok"), "toneDetected": new.get("toneDetected"),
                                "click": sh.clicks(sh.load_mono(AUDIO / new["path"]))}
            tones.append(row)
    return {"version": 1, "initials": initials, "tones": tones}


def f2(x, nd=2):
    return "-" if x is None else f"{x:.{nd}f}".replace(".", ",")


def ms(x):
    return "-" if x is None else f"{round(x * 1000)}"


def tr(t) -> str:
    """Transkrip Whisper lengkap untuk tabel Markdown ('|' antar-percobaan jadi ' / ')."""
    return (t or "").replace(" || ", " / ").replace(" | ", " / ").replace("|", "/").strip() or "(kosong)"


def yn(b):
    return "-" if b is None else ("ya" if b else "**tidak**")


TONE_RULE = {1: "datar (rentang <= 1,5 st)", 2: "mulai rendah, turun awal <= 1,5 st, naik >= 8 st",
             3: "turun >= 6 st, tertahan rendah, naik lagi >= 2 st", 4: "puncak di awal, turun >= 8 st"}


def tone_num(tone: int, m: dict | None) -> str:
    if not m:
        return "-"
    if tone == 1:
        return f"rentang {f2(m['span'], 1)}"
    if tone == 2:
        return f"turun awal {f2(m['dipFirstHalf'], 1)}, naik {f2(m['rise'], 1)}"
    if tone == 3:
        return f"turun {f2(m['fall'], 1)}, naik lagi {f2(m['rise'], 1)}"
    return f"turun {f2(m['dropToEnd'], 1)} (puncak di {round(100 * m['posMax'])} %)"


def write_md(d: dict):
    ini = d["initials"]
    done = [r for r in ini if r["after"]]
    cnt = {k: sum(1 for r in done if r["after"]["checks"][k]) for k in ("whisper", "tone1", "duration", "single", "noClick")}
    vot_rows = [r for r in done if r["after"]["checks"]["vot"] is not None]
    vot_ok = sum(1 for r in vot_rows if r["after"]["checks"]["vot"])
    all_ok = sum(1 for r in done if r["after"].get("ok"))
    tn = d["tones"]
    tdone = [r for r in tn if r["after"]]
    shape_before = sum(1 for r in tn if r["before"]["shapeOk"])
    shape_after = sum(1 for r in tdone if r["after"]["shapeOk"])
    whisper_t = sum(1 for r in tdone if r["after"]["ok"])
    L = []
    L.append("# Task 0b · hasil: bunyi huruf awal + contoh nada Tahap 0")
    L.append("")
    L.append("Dibuat oleh `scripts/tts-basics/report_0b.py` dari file mp3 yang sudah di-commit dan manifest "
             "`public/audio/basics/manifest.json`. Claude tidak bisa mendengar: angka di sini dari alat ukur. "
             "Penentu akhir tetap telinga pemilik (halaman `samples-tone.html`, bagian **5. Tahap 0b**).")
    L.append("")
    L.append("Suara tetap P3. File lama (`py-i-*`, `tn-*`) tidak diubah; semua file baru memakai nama baru "
             "(`py-r-*` untuk bunyi huruf, `tn2-*` untuk contoh nada).")
    L.append("")
    L.append("## Ringkasan")
    L.append("")
    L.append(f"Bunyi huruf awal: {len(done)}/23 file dibuat, **{all_ok}/23 lolos semua cek** (dipakai situs).")
    L.append("")
    L.append("| Cek | Lolos |")
    L.append("|---|---|")
    L.append(f"| Whisper mendengar suku kata yang benar | {cnt['whisper']}/23 |")
    L.append(f"| Pengecek nada: nada 1 datar | {cnt['tone1']}/23 |")
    L.append(f"| Panjang bagian bersuara dalam target ±0,06 s | {cnt['duration']}/23 |")
    L.append(f"| Satu suku kata saja | {cnt['single']}/23 |")
    L.append(f"| Tanpa klik | {cnt['noClick']}/23 |")
    L.append(f"| Hembusan (VOT): p t k q c ch > 30 ms; b d g j z zh <= 30 ms tanpa getaran sebelum letupan | "
             f"{vot_ok}/{len(vot_rows)} (11 huruf lain tidak punya aturan ini) |")
    L.append("")
    L.append(f"Contoh nada: {len(tdone)}/16 file dibuat; bentuk nada lolos **{shape_after}/16** "
             f"(file lama: {shape_before}/16); Whisper + pengecek nada lolos {whisper_t}/16.")
    L.append("")
    L.append("## Cara ukur (singkat)")
    L.append("")
    L.append("- **Panjang bagian bersuara** = dari mulai getaran suara (pita suara bergetar) sampai akhir; sama dengan "
             "angka di `task-0b-rujukan.md` (P3 lama b 0,35 s di sana, 0,36 s di sini).")
    L.append("- **Hembusan (VOT)** = jarak dari letupan/desis (bunyi keras pertama yang punya desis di atas 2 kHz) "
             "sampai getaran suara mulai. Getaran sebelum letupan dicek terpisah.")
    L.append("- **Diperlambat**: hanya vokal yang diregang (PSOLA Praat). Bagian konsonan disalin persis dari suara P3, "
             "tinggi nada tidak diubah. Bila nada 1 P3 tidak datar, nadanya didatarkan (metode A, suara tetap P3).")
    L.append("- **Contoh nada**: file lama yang sudah lolos diberi bentuk nada yang lebih jelas; panjangnya tidak diubah.")
    L.append("- st = semiton (satuan naik-turun nada; 12 st = satu oktaf).")
    L.append("")
    L.append("## Bunyi huruf awal: sebelum dan sesudah")
    L.append("")
    L.append("Sebelum = file `py-i-*` (contoh kata). Sesudah = file `py-r-*` (bunyi huruf seperti guru). "
             "Panjang = bagian bersuara (detik). VOT dalam milidetik.")
    L.append("")
    L.append("| Huruf | Sebelum | Panjang sebelum | VOT sebelum | Sesudah | Target (guru) | Panjang sesudah | Diregang | VOT sesudah | Getaran sebelum letupan | Nada (deteksi) | Rentang nada (st) | Whisper sesudah | Lolos semua |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in ini:
        b, a = r["before"], r["after"]
        before = f"{b['hanzi']} {b['pinyin']}" + ("" if b.get("single") else " (2 bagian)")
        tgt = f"{f2(r['targetSec'])} ({f2(r['teacherSec'])})"
        if not a:
            L.append(f"| {r['initial']} | {before} | {f2(b['voicedSec'])} | {ms(b['vot'])} | (belum ada) | {tgt} | - | - | - | - | - | - | - | - |")
            continue
        vot = ms(a["vot"])
        prev = "**ya**" if a["prevoiced"] else "tidak"
        tone = f"{a['toneDetected']}" + ("" if a["checks"]["tone1"] else " **(bukan 1)**")
        L.append(f"| {r['initial']} | {before} | {f2(b['voicedSec'])} | {ms(b['vot'])} | {a['pinyin']} | {tgt} | "
                 f"{f2(a['voicedSec'])}{'' if a['checks']['duration'] else ' **(di luar)**'} | x{f2(a['stretch'])} | "
                 f"{vot}{'' if a['checks']['vot'] is not False else ' **(gagal)**'} | {prev} | {tone} | {f2(a['rangeSt'])} | "
                 f"{tr(a['transcript'])} ({a.get('check') or '-'}) | {yn(a['ok'])} |")
    L.append("")
    L.append("Masukan suara P3 yang dipakai per huruf (fonem = suku kata bernada 1 dikirim langsung ke P3; "
             "'metode A' = nada didatarkan):")
    L.append("")
    for r in done:
        a = r["after"]
        L.append(f"- {r['initial']} → {a['pinyin']}: {a['variant']}")
    L.append("")
    L.append("## Contoh nada: sebelum dan sesudah")
    L.append("")
    L.append("Syarat bentuk: " + "; ".join(f"nada {k}: {v}" for k, v in TONE_RULE.items()) + ".")
    L.append("")
    L.append("| Huruf | Nada | Sebelum (`tn-*`) | Bentuk lolos | Sesudah (`tn2-*`) | Bentuk lolos | Panjang sebelum → sesudah (s) | Whisper + nada | Transkrip Whisper sesudah |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in tn:
        b, a = r["before"], r["after"]
        if not a:
            L.append(f"| {r['hanzi']} {r['pinyin']} | {r['tone']} | {tone_num(r['tone'], b['metrics'])} st | {yn(b['shapeOk'])} | (belum ada) | - | - | - | - |")
            continue
        L.append(f"| {r['hanzi']} {r['pinyin']} | {r['tone']} | {tone_num(r['tone'], b['metrics'])} st | {yn(b['shapeOk'])} | "
                 f"{tone_num(r['tone'], a['metrics'])} st | {yn(a['shapeOk'])} | {f2(b['durationSec'])} → {f2(a['durationSec'])} | "
                 f"{yn(a['ok'])} | {tr(a['transcript'])} ({a.get('check') or '-'}) |")
    L.append("")
    L.append("Kolom Whisper: semua percobaan dipisah ' / ' (x3 = file diulang tiga kali; 'prompt 0b' = dengan kalimat awal "
             "latihan pinyin; 'tanpa prompt' = tanpa kalimat awal). Dalam kurung = cara lolos (`exact` = huruf Han bernada "
             "persis; `sound` = bunyi suku kata benar dan nada dicek dari F0; `none` = tidak lolos). Whisper large-v3 sering "
             "mengarang teks pada suku kata tunggal (mis. 录音, 音乐, 字幕由 Amara.org), jadi transkrip aneh pada file yang lolos "
             "berarti lolos lewat percobaan lain.")
    L.append("")
    L.append("## Yang gagal atau lemah")
    L.append("")
    bad = []
    for r in ini:
        a = r["after"]
        if not a:
            bad.append(f"- {r['initial']}: file `py-r-{r['initial']}` belum ada.")
        elif not a.get("ok"):
            failed = [k for k, v in a["checks"].items() if v is False]
            if failed == ["whisper"]:
                bad.append(f"- {r['initial']} ({a['pinyin']}): **Whisper gagal, ukuran lain lolos — perlu telinga pemilik** "
                           f"(panjang {f2(a['voicedSec'])} s, rentang nada {f2(a['rangeSt'])} st, VOT {ms(a['vot'])} ms, "
                           f"tanpa getaran sebelum letupan, satu suku kata). Whisper mendengar: {tr(a.get('transcript'))}. "
                           "Sampai pemilik setuju, situs memakai contoh kata saja untuk huruf ini.")
            else:
                bad.append(f"- {r['initial']} ({a['pinyin']}): tidak lolos {', '.join(failed) or '(cek manifest)'}; "
                           f"{a.get('reason') or ''} → situs memakai contoh kata saja untuk huruf ini.")
    for r in tn:
        a = r["after"]
        if not a:
            bad.append(f"- {r['hanzi']} {r['pinyin']}: file tn2 belum ada.")
        elif a["shapeOk"] and not a["ok"] and not a["click"]:
            bad.append(f"- {r['hanzi']} {r['pinyin']}: **Whisper gagal, ukuran lain lolos — perlu telinga pemilik** "
                       f"(bentuk nada lolos: {a['why']}; nada terdeteksi {a.get('toneDetected')}). Whisper mendengar: "
                       f"{tr(a.get('transcript'))}. Sampai pemilik setuju, situs memakai file lama.")
        elif not (a["shapeOk"] and a["ok"]):
            bad.append(f"- {r['hanzi']} {r['pinyin']}: bentuk {'lolos' if a['shapeOk'] else 'tidak lolos'} ({a['why']}), "
                       f"Whisper + nada {'lolos' if a['ok'] else 'tidak lolos'} → situs memakai file lama.")
    L += bad or ["Tidak ada yang gagal menurut alat ukur."]
    L.append("")
    if NOTES:
        L.append("## Catatan")
        L.append("")
        L += NOTES
        L.append("")
    L.append("## Butuh pemilik")
    L.append("")
    L.append("Dengarkan `samples-tone.html` bagian **5. Tahap 0b**: bunyi lama vs baru per huruf dan contoh nada lama vs "
             "baru, pilih yang lebih baik, lalu salin hasilnya ke Claude.")
    L.append("")
    OUT_MD.write_text("\n".join(L), encoding="utf-8")


def main():
    d = collect()
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    write_md(d)
    print(f"[0b] {OUT_JSON.relative_to(ROOT)}, {OUT_MD.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
