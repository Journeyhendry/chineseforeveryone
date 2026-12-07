"""Task 0c stage B: tabel perbandingan file Tahap 0 (committed) vs angka rujukan ChineseFor.Us.

  python3 scripts/tts-basics/report_0c.py            -> cetak tabel markdown + tulis data/basics/task-0c-compare.json
Murni baca: mp3 di public/audio/basics, manifest, data/reference/chinesefor-us.json. Tidak membuat audio.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import round3 as r3  # noqa: E402
import shape as sh  # noqa: E402

ROOT = HERE.parent.parent
AUDIO = ROOT / "public" / "audio" / "basics"
OUT_JSON = ROOT / "data" / "basics" / "task-0c-compare.json"

# Contoh nada yang dipakai situs sekarang (tn3 ma/ba/yi, tn2 tang) -> suku kata rujukan nada 1.
TONE_SETS = {"ma": "tn3", "ba": "tn3", "yi": "tn3", "tang": "tn2"}
HANZI_TONE = {"ma": "妈麻马骂", "ba": "八拔把爸", "yi": "衣姨椅意", "tang": "汤糖躺烫"}


def load(aid: str, files: dict):
    return sh.load_mono(AUDIO / files[aid]["path"])


def row(kind: str, aid: str, label: str, files: dict, ref: dict | None, initial: str | None = None,
        tone: int | None = None) -> dict:
    x = load(aid, files)
    m = r3.measure3(x)
    d = r3.real_difference(m, ref, initial, tone, m.get("contourSt") if tone else None)
    return {"kind": kind, "id": aid, "label": label, "ours": {k: m.get(k) for k in (
        "total", "voicedSec", "vot", "f0Hz", "rangeSt", "peaks", "click")}, "contourSt": m.get("contourSt"),
        "ref": None if ref is None else {k: ref.get(k) for k in (
            "n", "dur", "dur_min", "dur_max", "voiced", "vot", "vot_min", "vot_max", "range_st")}, "diff": d}


def build() -> list[dict]:
    files = json.loads((AUDIO / "manifest.json").read_text(encoding="utf-8"))["files"]
    ref = r3.load_ref()
    rows = []
    # Bunyi huruf (awalan): file yang dipakai situs = py-r-* (z: py-r2-z sebagai ronde 2).
    for aid in sorted(files):
        if aid.startswith("py-r-") or aid == "py-r2-z":
            ini = aid.split("-", 2)[2] if aid.startswith("py-r-") else "z"
            rows.append(row("huruf", aid, ini, files, r3.ref_initial(ref, ini), ini))
    # Bunyi akhir
    for aid in sorted(files):
        if aid.startswith("py-f-"):
            fin = aid[len("py-f-"):]
            tone = sh.split_pinyin(files[aid]["pinyin"])[2]
            rows.append(row("akhiran", aid, f"{fin} ({files[aid]['hanzi']} {files[aid]['pinyin']})", files, r3.ref_final_tone(ref, fin, tone)))
    # Contoh nada
    for syl, pre in TONE_SETS.items():
        for tone in (1, 2, 3, 4):
            aid = f"{pre}-{syl}{tone}"
            rf = r3.ref_syllable(ref, syl, 1) if tone == 1 else r3.ref_tone(ref, tone)
            rows.append(row("nada", aid, f"{HANZI_TONE[syl][tone - 1]} {syl}{tone}", files, rf, None, tone))
    # Suku kata bandel: 五 wǔ (py-f-u dipakai sebagai bunyi akhir; ph-n5 = angka lima), 椅 yǐ, 机/鸡 jī
    for aid, syl, tone in (("ph-n5", "wu", 3), ("rd-yi3-6905", "yi", 3), ("tn-yi3", "yi", 3), ("rd-ji1-673a", "ji", 1),
                           ("py-i-j", "ji", 1)):
        if aid in files:
            rf = r3.ref_syllable(ref, syl, 1 if tone == 1 else None)
            rows.append(row("bandel", aid, f"{files[aid]['hanzi']} {files[aid]['pinyin']}", files, rf, None, tone))
    return rows


def fmt(v, nd=2):
    return "-" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))


def table(rows: list[dict]) -> str:
    out = ["| Jenis | File | Bunyi | Total kita (s) | Total rujukan (s) | Selisih % | Bersuara kita / rujukan (s) | Hembusan kita / rujukan (ms) | Arah nada | n | Beda nyata |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        o, rf, d = r["ours"], r["ref"] or {}, r["diff"]
        why = [n for n, k in (("panjang", "dur"), ("hembusan", "vot"), ("arah nada", "dir")) if d.get(k)]
        vot_ref = "-" if not rf.get("vot") else f"{rf['vot'] * 1000:.0f} ({rf['vot_min']}-{rf['vot_max']})"
        out.append(f"| {r['kind']} | `{r['id']}` | {r['label']} | {fmt(o['total'])} | {fmt(rf.get('dur'))} | {fmt(d.get('durPct'), 0)} | "
                   f"{fmt(o['voicedSec'])} / {fmt(rf.get('voiced'))} | {fmt(None if o['vot'] is None else o['vot'] * 1000, 0)} / {vot_ref} | "
                   f"{'-' if d.get('dir') is None else ('salah' if d['dir'] else 'benar')} | {rf.get('n', 0)} | "
                   f"{'**YA: ' + ', '.join(why) + '**' if d['real'] else ('tanpa rujukan' if d['noRef'] else 'tidak')} |")
    return "\n".join(out)


def review_items(rows: list[dict], data: dict) -> list[dict]:
    """Daftar file baru (hanya yang beda nyata + z) untuk review.round3 di basics.json (halaman uji dengar bagian 7)."""
    initials = {i["sound"]: i for i in data["pinyin"]["initials"]}
    finals = {f["audioId"]: f for f in data["pinyin"]["finals"]}
    tones = {it["audioId"]: it for st in data["tones"]["sets"] for it in st["items"]}
    out = []
    for r in rows:
        aid = r["id"]
        if not (r["diff"]["real"] or aid == "py-r2-z"):
            continue
        if r["kind"] == "huruf":
            if aid == "py-r-z":
                continue  # z: satu file baru dari py-r2-z
            ini = r["label"]
            rd = initials[ini]["reading"]
            out.append({"audioId": f"py-r3-{ini}", "hanzi": rd["hanzi"] if ini != "z" else "资", "pinyin": rd["pinyin"],
                        "replaces": "py-r2-z" if ini == "z" else aid, "kind": "huruf"})
        elif r["kind"] == "akhiran":
            f = finals[aid]
            out.append({"audioId": f"py-r3-f-{aid[len('py-f-'):]}", "hanzi": f["hanzi"], "pinyin": f["pinyin"], "replaces": aid,
                        "kind": "akhiran"})
        elif r["kind"] == "nada":
            syl_tone = aid.split("-", 1)[1]
            base_id = "tn-" + syl_tone
            it = tones[base_id]
            out.append({"audioId": f"tn4-{syl_tone}", "hanzi": it["hanzi"], "pinyin": it["pinyin"], "replaces": aid, "kind": "nada"})
        elif r["kind"] == "bandel":
            for nid, (hz, py, _s, bases) in r3.BANDEL.items():
                if aid == bases[0]:
                    out.append({"audioId": nid, "hanzi": hz, "pinyin": py, "replaces": aid, "kind": "bandel"})
    return out


def write_review(rows: list[dict]) -> None:
    path = ROOT / "data" / "basics" / "basics.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    items = review_items(rows, data)
    seen, uniq = set(), []
    for it in items:
        if it["audioId"] not in seen:
            seen.add(it["audioId"])
            uniq.append(it)
    data["review"]["round3"] = uniq
    note = data["review"]["note"]
    if " round3 = " not in note["id"]:
        data["review"]["note"] = {
        "id": data["review"]["note"]["id"] + " round3 = file baru task 0c stage B (samples-tone.html bagian 7 'Ronde 4 (ChineseFor.Us)'): mengikuti angka rujukan ChineseFor.Us, hanya untuk uji dengar sampai pemilik mendengar; jangan dipasang di situs.",
        "en": data["review"]["note"]["en"] + " round3 = new files of task 0c stage B (samples-tone.html section 7): they follow the ChineseFor.Us reference numbers and are for the listening test only until the owner has listened; do not wire them into the site.",
        }
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"review.round3: {len(uniq)} file baru", file=sys.stderr)


def new_rows(files: dict, items: list[dict]) -> list[dict]:
    out = []
    for it in items:
        f = files.get(it["audioId"])
        r3d = (f or {}).get("round3") or {}
        old = files.get(it["replaces"]) or {}
        out.append({"item": it, "file": f, "r3": r3d, "old": old})
    return out


def hasil_md(rows: list[dict], nrows: list[dict], files: dict, runs: str) -> str:
    n_real = sum(r["diff"]["real"] for r in rows)
    by_kind: dict[str, list[dict]] = {}
    for r in rows:
        by_kind.setdefault(r["kind"], []).append(r)
    L = ["# Task 0c stage B · hasil: suara P3 mengikuti angka ChineseFor.Us", "",
         "Dibuat oleh `scripts/tts-basics/report_0c.py --hasil` dari mp3 yang di-commit, `public/audio/basics/manifest.json` dan "
         "`data/reference/chinesefor-us.json` (hanya angka; tidak ada suara/video ChineseFor.Us di repo). Claude tidak bisa mendengar: "
         "semua angka dari alat ukur, telinga pemilik yang memutuskan (halaman `samples-tone.html` bagian 7 \"Ronde 4 (ChineseFor.Us)\").", "",
         "Suara tetap P3 (Kokoro, jalur `scripts/tts-basics` + `basics-audio.yml`). File yang sudah disetujui telinga pemilik "
         "(`py-i-*`, `py-r-*`, `py-r2-*`, `tn-*`, `tn2-*`, `tn3-*`) tidak diubah dan situs tidak diganti; file baru: `py-r3-*` (bunyi huruf), "
         "`py-r3-f-*` (bunyi akhir), `tn4-*` (contoh nada, 五, 机).", "",
         "Istilah: **total** = dari awal bunyi sampai akhir bagian bersuara; **bersuara** = bagian bergetar (vokal); **hembusan/desis** = waktu dari "
         "letupan/desis sampai getaran mulai (VOT); **st** = semiton; **LUFS** = kerasnya suara (target -16 ±1).", "",
         "## 1. Tabel perbandingan file Tahap 0 yang dipakai situs vs rujukan", "",
         "Aturan \"beda nyata\" (dari rencana 0c): panjang total selisih > 25 % ATAU hembusan p/t/k/q/c/ch di luar median rujukan ±30 % ATAU kontur nada salah arah. "
         "Potongan rujukan yang terpotong (< 0,4 dtk atau tanpa bagian bersuara, mis. h dan w di daftar urut) tidak dipakai. Rujukan nada 2/3/4 hanya 3 contoh per nada "
         "(video ChineseFor.Us hampir semuanya nada 1), jadi nada 2/3/4 dinilai tipis; rujukan nada 1 = median suku kata yang sama (ma, ba, yi, tang).", "",
         f"**Kesimpulan: {n_real} dari {len(rows)} file beda nyata.** Menurut jenis: " +
         ", ".join(f"{k} {sum(r['diff']['real'] for r in v)}/{len(v)}" for k, v in by_kind.items()) + ". "
         "Yang TIDAK beda nyata (dibiarkan): " + ", ".join(f"`{r['id']}`" for r in rows if not r["diff"]["real"] and not r["diff"]["noRef"]) + ". "
         "Tanpa rujukan: " + (", ".join(f"`{r['id']}`" for r in rows if r["diff"]["noRef"]) or "-") + ". "
         "`py-r2-z` tidak lolos aturan di atas (selisih +16 %) tetapi tetap dibuat ulang karena prioritas pertama rencana (pemilik: z masih aneh) dan desisnya hanya 47 ms "
         "(rujukan 74-117 ms).", "",
         table(rows), "",
         "## 2. File baru: sebelum → sesudah", "",
         "Sebelum = file yang dipakai situs. Sesudah = file baru. Rujukan = median angka ChineseFor.Us. Semua gerbang: 1 suku kata, tanpa klik, rentang nada ≤ 1,3× rujukan "
         "(rujukan datar: lantai 1 st), −16 LUFS ±1, panjang bersuara ±0,07 dtk dari sasaran, tidak beda nyata lagi, Whisper (bunyi huruf/akhiran: bunyinya benar + nada 1; "
         "contoh nada: bunyi + nada benar).", "",
         "| File baru | Ganti | Total sebelum → sesudah (rujukan) | Bersuara sebelum → sesudah (rujukan) | Hembusan ms sebelum → sesudah (rujukan) | Rentang F0 st sebelum → sesudah | LUFS | Whisper | Lolos gerbang |",
         "|---|---|---|---|---|---|---|---|---|"]
    n_ok = n_fail = n_none = 0
    fails = []
    for nr in nrows:
        it, f, r3d, old = nr["item"], nr["file"], nr["r3"], nr["old"]
        if not f:
            n_none += 1
            L.append(f"| `{it['audioId']}` | `{it['replaces']}` | belum ada | | | | | | tidak |")
            fails.append((it["audioId"], "file tidak dibuat"))
            continue
        a, b, rf = r3d.get("after") or {}, r3d.get("before") or {}, r3d.get("ref") or {}
        ok = bool(f.get("ok"))
        n_ok += ok
        n_fail += not ok
        failed = [k for k, v in (r3d.get("checks") or {}).items() if not v]
        if not ok:
            fails.append((it["audioId"], ", ".join(failed) or "cek gagal"))
        wh = (f.get("transcript") or "").replace("|", "/")[:70]
        L.append(f"| `{it['audioId']}` | `{it['replaces']}` | {fmt(b.get('total'))} → {fmt(a.get('total'))} ({fmt(rf.get('dur'))}) | "
                 f"{fmt(b.get('voicedSec'))} → {fmt(a.get('voicedSec'))} ({fmt(rf.get('voiced'))}) | "
                 f"{fmt(None if b.get('vot') is None else b['vot'] * 1000, 0)} → {fmt(None if a.get('vot') is None else a['vot'] * 1000, 0)} "
                 f"({fmt(None if rf.get('vot') is None else rf['vot'] * 1000, 0)}) | {fmt(b.get('rangeSt'), 1)} → {fmt(a.get('rangeSt'), 1)} | "
                 f"{fmt(r3d.get('lufs'), 1)} | {wh} | {'ya' if ok else 'TIDAK: ' + ', '.join(failed)} |")
    L += ["", f"**Ringkas: {n_ok} lolos semua gerbang, {n_fail} gagal, {n_none} tidak dibuat (dari {len(nrows)}).**", ""]
    if fails:
        L += ["### Yang gagal gerbang", ""] + [f"- `{a}`: {w}" for a, w in fails] + [""]
    L += ["## 3. Run Actions yang dipakai", "", runs, ""]
    return "\n".join(L) + "\n"


def write_hasil(runs: str) -> None:
    rows = json.loads(OUT_JSON.read_text(encoding="utf-8"))["rows"]
    man = json.loads((AUDIO / "manifest.json").read_text(encoding="utf-8"))
    data = json.loads((ROOT / "data" / "basics" / "basics.json").read_text(encoding="utf-8"))
    nrows = new_rows(man["files"], data["review"]["round3"])
    (ROOT / "docs" / "tasks" / "task-0c-hasil.md").write_text(hasil_md(rows, nrows, man["files"], runs), encoding="utf-8")
    print("docs/tasks/task-0c-hasil.md ditulis", file=sys.stderr)


def main() -> int:
    if "--hasil" in sys.argv:  # laporan dari task-0c-compare.json (tabel sebelum) + manifest (file baru)
        i = sys.argv.index("--hasil")
        write_hasil(sys.argv[i + 1] if len(sys.argv) > i + 1 else "-")
        return 0
    rows = build()
    if "--write-review" in sys.argv:
        write_review(rows)
    OUT_JSON.write_text(json.dumps({"note": "Dibuat oleh scripts/tts-basics/report_0c.py (task 0c stage B): ukuran file Tahap 0 yang ada vs angka rujukan ChineseFor.Us.",
                                    "rows": rows}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(table(rows))
    n = sum(r["diff"]["real"] for r in rows)
    print(f"\n{n} dari {len(rows)} beda nyata", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
