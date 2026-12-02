#!/usr/bin/env python3
"""Task 0b ronde 2: diagnosa (sebelum) + angka sesudah per file, lalu laporan.

    python3 scripts/tts-basics/report_0b2.py [--audio-cmn DIR]

Masukan: mp3 yang sudah di-commit di public/audio/basics + manifest (Whisper/pengecek nada dari GitHub Actions) +
rekaman asli audio-cmn suku kata yang sama (HANYA patokan ukur; diunduh ke cache, tidak di-commit). Bila audio-cmn tidak
bisa diunduh, angka audio-cmn diambil dari data/basics/task-0b2-measure.json yang lama.
Keluaran:
  - data/basics/task-0b2-measure.json  (angka per file; dipakai halaman uji dengar bagian 6)
  - docs/tasks/task-0b2-hasil.md       (laporan bahasa Indonesia)
Semua angka diukur ulang di sini dengan pengukur yang sama (quality.py, round2.py, shape.py) untuk file lama, ronde 1,
ronde 2, dan rekaman asli.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import pitch as pm  # noqa: E402
import quality as qa  # noqa: E402
import round2 as r2  # noqa: E402
import shape as sh  # noqa: E402

AUDIO = ROOT / "public" / "audio" / "basics"
DATA = ROOT / "data" / "basics" / "basics.json"
OUT_JSON = ROOT / "data" / "basics" / "task-0b2-measure.json"
OUT_MD = ROOT / "docs" / "tasks" / "task-0b2-hasil.md"

SETS = ["ma", "ba", "yi"]
COMPARE = ["tang"]  # lolos telinga pemilik (ronde 1)
Z_COMPARE = ["py-r-zh", "py-r-c", "py-r-s", "py-r-b", "py-r-y", "py-r-j", "py-r-r"]


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def measure_file(path: Path, pinyin: str, native: bool = False) -> dict:
    ini, _, _ = sh.split_pinyin(pinyin)
    vowel = r2.vowel_of(pinyin)
    x = sh.load_mono(path)
    a = qa.analyse(x, vowel=vowel)
    try:
        a["seg"] = r2.segment(x, ini, vowel)
    except Exception as e:  # noqa: BLE001
        a["seg"] = {"error": str(e)}
    m = sh.measure(x)
    a["vot"] = m.get("vot")
    if ini == "z" and not native:  # pelacak 4/6500 andal untuk bagian "i/e" P3, tidak untuk ɿ rekaman asli
        a["frontSec"] = r2.front_part_sec(x)
    tone = sh.split_pinyin(pinyin)[2]
    if tone in (1, 2, 3, 4):
        ok, why = sh.shape_ok(tone, sh.shape_metrics(sh.contour_st(x)))
        a["shapeOk"], a["shapeWhy"] = ok, why
    return a


def cmn_paths(keys: list[str], cache: str | None) -> dict[str, Path]:
    try:
        c = pm.AudioCmn(Path(cache) if cache else pm.cache_dir(), log=lambda *_: None)
        return c.fetch(keys)
    except Exception as e:  # noqa: BLE001
        print(f"[0b2] audio-cmn tidak bisa diunduh: {e}", file=sys.stderr)
        return {}


def collect(cache: str | None) -> dict:
    man = load(AUDIO / "manifest.json")["files"]
    data = load(DATA)
    old = load(OUT_JSON) or {}
    items = {s["id"]: s["items"] for s in data["tones"]["sets"]}
    keys = [pm.syllable_key(it["pinyin"]) for s in SETS + COMPARE for it in items[s]] + ["zi1"]
    paths = cmn_paths(keys, cache)
    cmn = {}
    for s in SETS + COMPARE:
        for it in items[s]:
            k = pm.syllable_key(it["pinyin"])
            cmn[k] = measure_file(paths[k], it["pinyin"], native=True) if k in paths else (old.get("cmn") or {}).get(k)
    cmn["zi1"] = measure_file(paths["zi1"], "zī", native=True) if "zi1" in paths else (old.get("cmn") or {}).get("zi1")

    def one(aid: str, pinyin: str) -> dict | None:
        f = man.get(aid)
        if not f or not (AUDIO / f["path"]).exists():
            return None
        m = measure_file(AUDIO / f["path"], pinyin)
        m.update({"audioId": aid, "path": f["path"], "ok": f.get("ok"), "transcript": f.get("transcript"),
                  "check": f.get("check"), "variant": f.get("variant"), "ownerApproved": f.get("ownerApproved"),
                  "round2": {k: v for k, v in (f.get("round2") or {}).items() if k in ("base", "strength", "flat", "checks", "why", "clean")} or None})
        return m

    tones = []
    for s in SETS + COMPARE:
        for it in items[s]:
            n = it["audioId"][len("tn-"):]
            k = pm.syllable_key(it["pinyin"])
            tones.append({"set": s, "tone": sh.split_pinyin(it["pinyin"])[2], "hanzi": it["hanzi"], "pinyin": it["pinyin"],
                          "approved": s in COMPARE, "old": one(f"tn-{n}", it["pinyin"]), "r1": one(f"tn2-{n}", it["pinyin"]),
                          "r2": one(f"tn3-{n}", it["pinyin"]) if s in SETS else None, "cmnKey": k})
    z = {"old": one("py-i-z", "zī"), "r1": one("py-r-z", "zī"), "r2": one("py-r2-z", "zī"),
         "compare": [one(a, man[a]["pinyin"]) for a in Z_COMPARE if a in man]}
    return {"version": 1, "generatedBy": "scripts/tts-basics/report_0b2.py", "cmn": cmn, "tones": tones, "z": z}


# --------------------------------------------------------------------------
# Laporan
# --------------------------------------------------------------------------

def n(x, nd=2):
    if x is None:
        return "-"
    if isinstance(x, bool):
        return "ya" if x else "**tidak**"
    if isinstance(x, int):
        return str(x)
    return f"{x:.{nd}f}".replace(".", ",")


def pts(m):
    c = (m or {}).get("contour") or {}
    p = c.get("points")
    return " ".join(f"{v:+.1f}".replace(".", ",") for v in p[::2]) if p else "-"


def fm(m, key):
    f = ((m or {}).get("formants") or {}).get(key)
    return f"{f[0]}/{f[1]}" if f and None not in f else "-"


def q(m, k):
    return ((m or {}).get("quality") or {}).get(k)


def seg(m, k):
    return ((m or {}).get("seg") or {}).get(k)


def tr(m) -> str:
    t = ((m or {}).get("transcript") or "").replace("|", "/").replace("\n", " ")
    return t[:90] + ("…" if len(t) > 90 else "")


def cmn_bark(m, c):
    return qa.formant_distance((m or {}).get("formants"), (c or {}).get("formants"))


def write_md(d: dict) -> str:
    L: list[str] = []
    A = L.append
    A("# Task 0b ronde 2 · diagnosa dan hasil: contoh nada 妈麻马骂 八拔把爸 衣姨椅意 + bunyi huruf z")
    A("")
    A("Dibuat oleh `scripts/tts-basics/report_0b2.py` dari mp3 yang di-commit, manifest `public/audio/basics/manifest.json` "
      "dan rekaman asli audio-cmn (hanya patokan ukur, tidak di-commit). Claude tidak bisa mendengar: semua angka dari alat "
      "ukur; telinga pemilik yang memutuskan (halaman `samples-tone.html`, bagian **6. Tahap 0b ronde 2**).")
    A("")
    A("Suara tetap P3. File lama (`py-i-*`, `tn-*`) dan ronde 1 (`py-r-*`, `tn2-*`) tidak diubah. File baru: `tn3-*` (12 contoh "
      "nada) dan `py-r2-z`. Video guru tidak tersedia di lingkungan kerja; patokan guru = angka di `task-0b-rujukan.md`.")
    A("")
    A("Istilah: **st** = semiton (12 st = satu oktaf). **Dengung** = getaran pita suara sebelum letupan b / desis z. "
      "**HNR** = perbandingan suara jernih vs desah/serak (dB, makin tinggi makin jernih). **Jitter/shimmer** = goyangan "
      "tinggi/keras suara antar getaran (%, makin kecil makin halus). **F1/F2** = dua resonansi mulut yang menentukan bunyi "
      "vokal (Hz). **Bark** = jarak bunyi vokal seperti didengar telinga (di bawah ~1 hampir sama). **Ekor** = 20 % akhir "
      "vokal.")
    A("")
    tones = d["tones"]
    cmn = d["cmn"]
    # ---------------- ringkasan diagnosa
    A("## 1. Diagnosa (sebelum membuat ulang)")
    A("")

    def rows(s):
        return [t for t in tones if t["set"] == s]

    def rng(vals, nd=0, unit=""):
        v = [x for x in vals if x is not None]
        if not v:
            return "-"
        lo, hi = min(v), max(v)
        return (n(lo, nd) if lo == hi else f"{n(lo, nd)}–{n(hi, nd)}") + unit

    ba, ma, yi, ta = rows("ba"), rows("ma"), rows("yi"), rows("tang")
    A("### Ringkasan per seri")
    A("")
    A(f"- **八 拔 把 爸** (Whisper ronde 1: 嘣吧 / 嗯吧 / Bub): dugaan **terbukti**. P3 mengucapkan b dengan **dengung keras "
      f"sebelum letupan**: getaran bibir tertutup {rng([seg(t['old'], 'prevoiceMs') for t in ba], 0, ' ms')} (energi < 600 Hz, "
      "tanpa energi > 2 kHz), hampir sekeras vokalnya, lalu lembah 10–16 dB dan baru letupan. Akibatnya pengukur suku kata "
      f"menghitung **{rng([(t['old'] or {}).get('syllables') for t in ba])} puncak** di file lama dan "
      f"**{rng([(t['r1'] or {}).get('syllables') for t in ba])}** di ronde 1 (seharusnya 1). Ronde 1 tidak punya cek satu suku "
      "kata untuk contoh nada, dan cek dengung lama tidak menangkapnya karena letupan dideteksi di awal dengung. "
      f"Rekaman asli ba1–4: dengung {rng([seg(cmn.get(t['cmnKey']), 'prevoiceMs') for t in ba], 0, ' ms')}, 1 puncak. "
      f"`py-r-b` (lolos telinga): dengung lemah (−13 sampai −17 dB).")
    A(f"- **妈 麻 马 骂** (Whisper: 麻 → 妈妈, 骂 → Mario / 玛丽): dua penyebab terukur. (1) **Bunyi m terlalu panjang dan "
      f"keras**: {rng([seg(t['old'], 'murmurSec') for t in ma], 2, ' s')} selevel vokal (asli audio-cmn "
      f"{rng([seg(cmn.get(t['cmnKey']), 'murmurSec') for t in ma], 2, ' s')}, naik pelan dari −13 dB). (2) **Ekor vokal berubah "
      f"warna** (a → ə/i: F1 turun ke ~350 Hz, F2 naik) dan pada 骂 ditambah ekor serak/desah ~100 ms: pergeseran ekor "
      f"{rng([seg(t['old'], 'offglideBark') for t in ma], 1, ' Bark')} dan ekor itu masih keras (−5 dB); pada rekaman asli "
      "ekor melemah/serak sehingga angka formant ekornya tidak andal (tidak dipakai sebagai pembanding). "
      "Kontur ronde 1 dipasang di seluruh bagian bersuara, jadi puncak nada 2 (+8 st) dan dasar nada 4 (−5,8 st) jatuh tepat "
      "di ekor yang berubah warna itu → terdengar seperti suku kata kedua. Suku kata tetap 1 puncak (bukan dua suku kata "
      "sungguhan); kontur ronde 1 tidak patah (lompatan antar 10 ms "
      f"{rng([((t['r1'] or {}).get('contour') or {}).get('maxJump') for t in ma], 2, ' st')}), tetapi rentangnya "
      f"{rng([((t['r1'] or {}).get('contour') or {}).get('span') for t in ma if t['tone'] != 1], 1, ' st')} (asli "
      f"{rng([((cmn.get(t['cmnKey']) or {}).get('contour') or {}).get('span') for t in ma if t['tone'] != 1], 1, ' st')}).")
    A(f"- **衣 姨 椅 意** (Whisper: 耶 yē): dugaan **terbukti sebagian**. Vokal i P3 lebih terbuka dari i asli (F1 di tengah "
      f"{rng([(((t['old'] or {}).get('formants') or {}).get('p50') or [None])[0] for t in yi], 0, ' Hz')}, asli "
      f"{rng([f for f in [(((cmn.get(t['cmnKey']) or {}).get('formants') or {}).get('p50') or [None])[0] for t in yi] if f and f < 1000], 0, ' Hz')}) dan di "
      f"ekor **bergeser ke e**: F2 di 80 % turun ke {rng([(((t['old'] or {}).get('formants') or {}).get('p80') or [None, None])[1] for t in yi], 0, ' Hz')} "
      f"(asli tetap {rng([f for f in [(((cmn.get(t['cmnKey']) or {}).get('formants') or {}).get('p80') or [None, None])[1] for t in yi] if f and f < 3800], 0, ' Hz')}), "
      f"pergeseran ekor {rng([seg(t['old'], 'offglideBark') for t in yi], 1, ' Bark')} → \"i-e\" = 耶. Penyetelan besar ronde 1 "
      "juga menurunkan kejernihan: HNR " + ", ".join(
          f"{t['hanzi']} {n(q(t['old'], 'hnr'), 1)}→{n(q(t['r1'], 'hnr'), 1)}" for t in yi) + " dB.")
    A(f"- **汤 糖 躺 烫** (lolos telinga, pembanding): t tanpa dengung, akhiran ng — bagian akhir yang berubah adalah bunyi ng "
      "itu sendiri (wajar). HNR ronde 1 tidak turun (" + ", ".join(
          f"{n(q(t['old'], 'hnr'), 1)}→{n(q(t['r1'], 'hnr'), 1)}" for t in ta) + " dB). Metode ronde 1 sama persis untuk 汤; "
      "jadi yang membuat 汤 lolos adalah dasar P3-nya (tanpa dengung, tanpa ekor vokal yang terbuka), bukan setelannya.")
    z = d["z"]
    r1z, oldz, cz = z["r1"] or {}, z["old"] or {}, cmn.get("zi1") or {}
    A(f"- **z (zī)** (Whisper: 叮咚 / 音乐 / 变多): dasar P3 punya **getaran mirip \"i/e\" sebelum desis ts**, dan ronde 1 meregang "
      f"vokal mulai dari awal getaran itu, sehingga bagian depan ber-F2 tinggi (mirip i/e) jadi {n(r1z.get('frontSec'))} s "
      f"sebelum vokal z yang sebenarnya (`py-i-z` lama {n(oldz.get('frontSec'))} s; rekaman asli: vokal ɿ langsung setelah desis, F2 ±1600 Hz dari awal). Desis ts praktis hilang: hembusan/desis terukur {n((r1z.get('vot') or 0) * 1000, 0)} ms "
      f"(asli audio-cmn {n((cz.get('vot') or 0) * 1000, 0)} ms, `py-i-z` lama {n((oldz.get('vot') or 0) * 1000, 0)} ms). Aturan "
      "ronde 1 \"z ≤ 30 ms\" justru meloloskan file tanpa desis (untuk afrikat, angka ini = panjang desis, bukan hembusan). "
      "Ronde 2: desis z disyaratkan 25–110 ms (ada tetapi pendek).")
    A("")
    A("### Angka per file (sebelum)")
    A("")
    A("Lama = `tn-*` (P3 tanpa setelan bentuk), R1 = `tn2-*` (ronde 1), asli = audio-cmn suku kata yang sama. Kontur = 6 titik "
      "(0 %, 20 % … 100 %) dalam st relatif median. Dengung = getaran sebelum letupan (ms). m = panjang bunyi m (s). "
      "Lompatan = lompatan F0 terbesar antar 10 ms (st). Retak = putus suara di tengah.")
    A("")
    A("| Huruf | Versi | Suku kata | Bersuara (s) | Dengung (ms) | m (s) | Kontur (st) | Rentang | Lompatan | Retak | Jitter % | Shimmer % | HNR dB | F1/F2 tengah | F1/F2 ekor 80 % | Ekor (Bark) | Jarak ke asli (Bark) | Whisper |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in tones:
        c = cmn.get(t["cmnKey"])
        for label, m in (("lama", t["old"]), ("R1", t["r1"]), ("asli", c)):
            if not m:
                continue
            ct = m.get("contour") or {}
            A(f"| {t['hanzi']} {t['pinyin']}{' (lolos)' if t['approved'] else ''} | {label} | {m.get('syllables')} | {n(m.get('voicedSec'))} | "
              f"{seg(m, 'prevoiceMs')} | {n(seg(m, 'murmurSec'))} | {pts(m)} | {n(ct.get('span'), 1)} | {n(ct.get('maxJump'))} | "
              f"{ct.get('breaks', '-')} | {n(q(m, 'jitter'))} | {n(q(m, 'shimmer'))} | {n(q(m, 'hnr'), 1)} | {fm(m, 'p50')} | {fm(m, 'p80')} | "
              f"{n(seg(m, 'offglideBark'), 1)} | {n(cmn_bark(m, c)) if label != 'asli' else '-'} | {tr(m) if label != 'asli' else '-'} |")
    A("")
    A("z dan pembanding (bunyi huruf yang lolos telinga):")
    A("")
    A("| File | Suku kata | Bersuara (s) | Desis/hembusan (ms) | Bagian \"i/e\" sebelum z (s) | Jitter % | HNR dB | F1/F2 tengah | Whisper |")
    A("|---|---|---|---|---|---|---|---|---|")
    for label, m in [("`py-i-z` (lama)", z["old"]), ("`py-r-z` (R1)", z["r1"]), ("audio-cmn zi1", cz)] + \
            [(f"`{m['audioId']}`", m) for m in z["compare"] if m]:
        if not m:
            continue
        A(f"| {label} | {m.get('syllables')} | {n(m.get('voicedSec'))} | {n((m.get('vot') or 0) * 1000, 0)} | {n(m.get('frontSec'))} | "
          f"{n(q(m, 'jitter'))} | {n(q(m, 'hnr'), 1)} | {fm(m, 'p50')} | {tr(m) if 'audio-cmn' not in label else '-'} |")
    A("")
    # ---------------- perbaikan
    A("## 2. Yang diubah di jalur suara (berdasar diagnosa)")
    A("")
    A("Jalur sama (`scripts/tts-basics/basics.py` + `basics-audio.yml`), modul baru `round2.py` (perbaikan) dan `quality.py` (ukur):")
    A("")
    A("1. **Dasar P3 dibersihkan dulu** (`round2.clean`): b → semua getaran sebelum letupan dibuang (file mulai dari letupan, "
      "seperti rekaman asli); m → bunyi m dipendekkan ke ≤ 0,07 s dengan awal yang naik pelan; ekor vokal yang berubah warna "
      "(> 1,2 Bark dari tengah vokal) atau melemah (< −15 dB) dipotong dengan fade 40 ms. Vokal lalu diregang sedikit "
      "(paling banyak ×1,5) supaya bagian bersuara mendekati 0,40 s (guru ±0,42 s).")
    A("2. **Kontur nada halus** (`round2.teach2_contour`): kurva PCHIP tanpa sudut mengikuti bentuk rekaman asli + guru, rentang "
      "±9 st (ronde 1: 10–11,5 st), dipasang hanya di vokal (m / letupan memegang nada awal), gerak nada selesai 30 ms sebelum "
      "akhir supaya tidak hilang di fade. Kekuatan 1,0 / 0,9 / 0,8 / 1,1 dicoba; yang lebih ringan dipakai bila suara jadi kasar.")
    A("3. **Banyak dasar P3**: file lama yang lolos + sintesis baru (huruf, bingkai \"X，X。\", fonem misaki bernada speed 1,0 / 0,9, "
      "bingkai tengah, teks + \"。\" speed 0,85). Semua kandidat diukur objektif dulu (urutan: jumlah cek lolos, lalu vokal paling dekat rekaman asli — untuk i: F1 paling "
      "rendah = i paling sempit —, lalu setelan paling ringan, lalu HNR); Whisper hanya untuk 12 terbaik.")
    A("4. **z**: getaran sebelum desis dibuang, desis ts disyaratkan 25–110 ms, lalu hanya vokal setelah desis yang diregang ke "
      "0,76 s (target guru), nada 1 didatarkan bila perlu.")
    A("5. **Cek baru per file** (semua harus lolos): Whisper (+ nada F0), bentuk nada (syarat ronde 1), satu suku kata, tanpa "
      "klik, HNR tidak turun > 1,5 dB dan jitter tidak naik > 0,5 poin dibanding dasar P3 tanpa setelan, kontur halus "
      "(lompatan ≤ 1,5 st per 10 ms, tanpa retak), ekor vokal ≤ 1,2 Bark, tanpa dengung (b, z), vokal tidak lebih jauh dari "
      "rekaman asli dibanding dasar P3 (+0,3 Bark); contoh nada: bagian bersuara 0,28–0,55 s (versi pertama ronde 2 "
      "tanpa cek ini sempat memilih 八 0,17 s, 爸 0,19 s, 骂 0,22 s — terlalu terpotong); z: panjang ±0,06 s dari target dan desis 25–110 ms.")
    A("6. Persetujuan pemilik: `py-r-j` dan `py-r-r` diberi `ownerApproved: 2026-12-02` di manifest (cek mesin tetap tercatat "
      "gagal); situs memutar file yang lolos cek ATAU disetujui pemilik. z di situs tetap contoh kata saja. 12 contoh nada di "
      "situs tidak berubah (汤 tetap `tn2-*`).")
    A("")
    # ---------------- sesudah
    A("## 3. Hasil sesudah (file baru)")
    A("")
    new = [t for t in tones if t.get("r2")] + ([{"set": "z", "hanzi": "z", "pinyin": "zī", "r2": z["r2"], "r1": z["r1"], "old": z["old"], "cmnKey": "zi1", "tone": 1}] if z["r2"] else [])
    if not new:
        A("Belum ada file ronde 2 di manifest (workflow belum selesai).")
    else:
        keys = []
        for t in new:
            for k in ((t["r2"].get("round2") or {}).get("checks") or {}):
                if k not in keys:
                    keys.append(k)
        names = {"whisper": "Whisper", "shape": "Bentuk nada", "single": "1 suku kata", "noClick": "Tanpa klik",
                 "hnr": "HNR", "jitter": "Jitter", "smooth": "Kontur halus", "offglide": "Ekor vokal", "noPrevoice": "Tanpa dengung",
                 "vowel": "Vokal ~ asli", "duration": "Panjang", "affricate": "Desis z", "tone1": "Nada 1"}
        A("| File | " + " | ".join(names.get(k, k) for k in keys) + " | Lolos semua |")
        A("|---|" + "---|" * (len(keys) + 1))
        for t in new:
            ch = (t["r2"].get("round2") or {}).get("checks") or {}
            A(f"| `{t['r2']['audioId']}` {t['hanzi']} | " + " | ".join(n(ch.get(k)) if k in ch else "-" for k in keys)
              + f" | {n(bool(t['r2'].get('ok')))} |")
        A("")
        A("Angka sebelum → sesudah (lama `tn-*`/`py-i-z` → ronde 1 → ronde 2):")
        A("")
        A("| File | Dasar + setelan | Suku kata | Dengung (ms) | m (s) | Bersuara (s) | Kontur R2 (st) | Rentang | Lompatan | Jitter % | HNR dB | Ekor (Bark) | Jarak ke asli (Bark) | Bentuk | Whisper R2 |")
        A("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for t in new:
            o, a, b = t["old"] or {}, t["r1"] or {}, t["r2"]
            c = cmn.get(t["cmnKey"])
            r2i = b.get("round2") or {}
            setel = f"{r2i.get('base')}, " + (f"x{r2i.get('strength')}" if r2i.get("strength") else ("datar" if r2i.get("flat") else "nada asli"))
            arrow = lambda f, nd=2: " → ".join(n(f(m), nd) for m in (o, a, b))  # noqa: E731
            A(f"| `{b['audioId']}` {t['hanzi']} {t['pinyin']} | {setel} | {arrow(lambda m: m.get('syllables'), 0)} | "
              f"{arrow(lambda m: seg(m, 'prevoiceMs'), 0)} | {arrow(lambda m: seg(m, 'murmurSec'))} | {arrow(lambda m: m.get('voicedSec'))} | "
              f"{pts(b)} | {arrow(lambda m: (m.get('contour') or {}).get('span'), 1)} | {n((b.get('contour') or {}).get('maxJump'))} | "
              f"{arrow(lambda m: q(m, 'jitter'))} | {arrow(lambda m: q(m, 'hnr'), 1)} | {arrow(lambda m: seg(m, 'offglideBark'), 1)} | "
              f"{' → '.join(n(cmn_bark(m, c)) for m in (o, a, b))} | {b.get('shapeWhy') or ('desis ' + n((b.get('vot') or 0) * 1000, 0) + ' ms')} | {tr(b)} |")
        A("")
        bad = [t for t in new if not t["r2"].get("ok")]
        A("## 4. Yang gagal atau diragukan mesin")
        A("")
        if not bad:
            A("Semua file ronde 2 lolos semua cek mesin. Telinga pemilik tetap penentu.")
        weak = [t for t in new if t["r2"].get("ok") and any(w in (t["r2"].get("check") or "") for w in ("x3", "prompt"))]
        if weak:
            A("- Lolos Whisper tetapi **lemah** (suku kata baru terdengar benar setelah diulang 3×, dengan kalimat petunjuk, atau "
              "tanpa petunjuk saja; transkrip pertama salah). `sound+f0` = huruf yang ditulis Whisper beda (mis. 吧/嘛) tetapi "
              "suku katanya benar dan nadanya dicek dari F0 — itu tidak dihitung lemah: " + "; ".join(
                  f"`{t['r2']['audioId']}` {t['hanzi']} ({t['r2'].get('check')}: {tr(t['r2'])})" for t in weak) + ".")
        yi_r2 = [t for t in new if t["set"] == "yi"]
        if yi_r2:
            f1 = [(((t["r2"] or {}).get("formants") or {}).get("p50") or [None])[0] for t in yi_r2]
            f1c = [f for f in [(((cmn.get(t["cmnKey"]) or {}).get("formants") or {}).get("p50") or [None])[0] for t in yi_r2] if f and f < 1000]
            A(f"- Vokal i (衣 姨 椅 意): F1 tengah ronde 2 {rng(f1, 0, ' Hz')} (lama {rng([(((t['old'] or {}).get('formants') or {}).get('p50') or [None])[0] for t in yi_r2], 0, ' Hz')}, "
              f"asli {rng(f1c, 0, ' Hz')}). Ekor tidak lagi bergeser ke e (ekor {rng([seg(t['r2'], 'offglideBark') for t in yi_r2], 1, ' Bark')}, lama "
              f"{rng([seg(t['old'], 'offglideBark') for t in yi_r2], 1, ' Bark')}), tetapi i P3 tetap lebih terbuka dari i asli: tidak ada dasar P3 "
              "dengan i sesempit rekaman asli; yang paling sempit di antara kandidat yang lolos dipilih.")
        for t in bad:
            ch = (t["r2"].get("round2") or {}).get("checks") or {}
            failed = [names.get(k, k) for k, v in ch.items() if not v]
            A(f"- `{t['r2']['audioId']}` {t['hanzi']} {t['pinyin']}: gagal **{', '.join(failed) or '-'}**. Whisper: {tr(t['r2'])}. "
              "Tetap ditampilkan di halaman uji dengar dengan tanda \"mesin pengecek ragu\".")
        A("")
    A("## Butuh pemilik")
    A("")
    A("Dengarkan `samples-tone.html` bagian **6. Tahap 0b ronde 2**: per butir tiga versi (lama, ronde 1, ronde 2), pilih "
      "\"Ronde 2 lebih baik / Ronde 1 / Lama / Masih aneh\", lalu salin hasilnya ke Claude. Sampai itu situs tidak berubah "
      "(kecuali bunyi huruf j dan r yang sudah disetujui).")
    A("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio-cmn", help="folder cache audio-cmn (bawaan: cache pitch.py)")
    a = ap.parse_args()
    d = collect(a.audio_cmn)
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)) + "\n",
                        encoding="utf-8")
    OUT_MD.write_text(write_md(d), encoding="utf-8")
    print(f"[0b2] {OUT_JSON.relative_to(ROOT)}, {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
