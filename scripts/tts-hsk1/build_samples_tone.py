#!/usr/bin/env python3
"""Task 4c · E. public/samples-tone.html: telinga pemilik (Lapis 3 docs/STANDAR-UKUR-SUARA.md).

  python3 scripts/tts-hsk1/build_samples_tone.py --before-ref <commit sebelum penyetelan>
  python3 scripts/tts-hsk1/build_samples_tone.py --round3     (bagian 4 saja)
  python3 scripts/tts-hsk1/build_samples_tone.py --task0b     (bagian 5 Tahap 0b saja; butuh data/basics/task-0b-measure.json
                                                               dari scripts/tts-basics/report_0b.py)
  python3 scripts/tts-hsk1/build_samples_tone.py --task0b2    (bagian 6 Tahap 0b ronde 2 saja; butuh
                                                               data/basics/task-0b2-measure.json dari scripts/tts-basics/report_0b2.py)

Isi halaman (mandiri: CSS/SVG/JS inline, hanya memuat file situs sendiri, tanpa jaringan luar):
  1. Sebelum vs sesudah (~30 baris, Tahap 0 DULU): dua tombol putar + grafik kontur (sebelum, sesudah, rata-rata penutur asli)
     + angka pengukur ronde 2 dari tone-fix-log (bukan dihitung ulang di sini).
  2. Uji A/B buta: pasangan sebelum/sesudah yang sama hurufnya, urutan dan sisi A/B diacak di peramban, tanpa label;
     hasil dihitung di layar + ringkasan yang bisa disalin.
  3. Uji tebak nada: 40 butir suara kita (10 per nada, campur suku kata tunggal dan kata 2 suku kata) + 10 rekaman penutur
     asli tersembunyi sebagai jangkar (Lingua Libre, lisensi per rekaman, atribusi di bawah uji). Hasil per nada + ringkasan.

"Sebelum" = file di <before-ref> (git show), disalin ke public/audio/tone-samples/before/ hanya untuk file yang berubah.
Grafik kontur memakai pemotongan DP lokal (tanpa penyelarasan paksa; hanya gambar).
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import tone_analysis as ta  # noqa: E402
import tone_score as ts  # noqa: E402

DATA = ROOT / "data" / "hsk1"
BDATA = ROOT / "data" / "basics"
PUB = ROOT / "public"
AUDIO = PUB / "audio"
OUT = PUB / "samples-tone.html"
BEFORE_DIR = AUDIO / "tone-samples" / "before"
N_BASICS = 14
N_HSK = 16
TONE_NAME = {0: "ringan", 1: "1", 2: "2", 3: "3", 4: "4"}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def load(p: Path, default=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def git_show(ref: str, path: str) -> bytes | None:
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def h(x) -> str:
    return html.escape(str(x), quote=True)


def stable(key: str) -> str:
    return hashlib.sha1(key.encode()).hexdigest()


def measure(path: Path, tones, tmp: Path):
    try:
        snd = ta.load_sound(path, tmp / "m.wav", sr=16000)
        times, st, inten = ta.track(snd)
        return ta.measure(times, st, inten, tones)
    except Exception as e:  # noqa: BLE001
        log(f"[ukur] {path.name}: {e}")
        return None


# --------------------------------------------------------------------------
# Baris sebelum/sesudah
# --------------------------------------------------------------------------

def log_rows(p: Path) -> dict:
    d = load(p, {"results": []})
    return {r["key"]: r for r in d["results"]}


def basics_rows(ref: str) -> list[dict]:
    """Tahap 0: (a) 8 item gagal 4b/0 (4 diganti hurufnya -> sebelum = huruf lama), (b) file yang disetel, nada beragam."""
    man = load(AUDIO / "basics" / "manifest.json")
    old = json.loads(git_show(ref, "public/audio/basics/manifest.json") or b"{}") or {"files": {}}
    fix = log_rows(BDATA / "tone-fix-log.json")
    repl = {i.get("replaces", i["audioId"]): i for i in load(BDATA / "example-replacements.json", {"items": []})["items"]}
    rows, seen = [], set()
    for k in sorted(ts.KNOWN_BAD):
        new_id = repl[k]["audioId"] if k in repl else k
        e, o = man["files"].get(new_id), old["files"].get(k)
        if not e:
            continue
        r = fix.get(new_id, {})
        cp = e.get("copiedFrom")
        changed = (k in repl) or bool(e.get("tuning")) or bool(cp)
        note = (f"huruf contoh diganti: {o['hanzi']} {o['pinyin']} → {e['hanzi']} {e['pinyin']}" if k in repl and o
                else (f"memakai file {cp['hanzi']} {cp['pinyin']} yang bunyinya sama dan lolos cek" if cp
                      else ("disetel nadanya" if e.get("tuning") else "belum berhasil diperbaiki (tetap suara lama)")))
        rows.append({"id": new_id, "coll": "basics", "label": "Tahap 0 · item yang dulu gagal cek", "text": e["hanzi"], "pinyin": e["pinyin"],
                     "after": f"audio/basics/{e['path']}", "beforeSrc": (f"public/audio/basics/{o['path']}" if o and changed else None),
                     "beforeText": (o["hanzi"] + " " + o["pinyin"]) if (k in repl and o) else None, "note": note, "fix": r,
                     "okBefore": bool(o and o.get("ok")), "okAfter": bool(e.get("ok")), "sameText": k not in repl})
        seen.add(new_id)
    tuned = [(k, e) for k, e in man["files"].items() if e.get("tuning") and k not in seen]
    tuned.sort(key=lambda kv: (-(kv[1]["tuning"]["after"]["S"] - kv[1]["tuning"]["before"]["S"]), kv[0]))
    per_tone: dict = {}
    for k, e in tuned:
        bt = ts.basics_tones(e["hanzi"], e["pinyin"])
        key = tuple(bt[0]) if bt else ()
        sig = key[0] if len(key) == 1 else "multi"
        if per_tone.get(sig, 0) >= (2 if sig != "multi" else 3):
            continue
        per_tone[sig] = per_tone.get(sig, 0) + 1
        o = old["files"].get(k)
        rows.append({"id": k, "coll": "basics", "label": "Tahap 0 · disetel", "text": e["hanzi"], "pinyin": e["pinyin"],
                     "after": f"audio/basics/{e['path']}", "beforeSrc": f"public/audio/basics/{o['path']}" if o else None,
                     "note": "disetel nadanya", "fix": fix.get(k, {}), "okBefore": bool(o and o.get("ok")), "okAfter": bool(e.get("ok")),
                     "sameText": True})
        if len(rows) >= N_BASICS:
            break
    return rows


HSK_SLOTS = [
    ("Nada 1, satu suku kata", "word", lambda t: t == [1]), ("Nada 2, satu suku kata", "word", lambda t: t == [2]),
    ("Nada 3, satu suku kata", "word", lambda t: t == [3]), ("Nada 4, satu suku kata", "word", lambda t: t == [4]),
    ("Dua suku kata", "word", lambda t: len(t) == 2), ("Dua suku kata", "word", lambda t: len(t) == 2),
    ("Dua suku kata", "word", lambda t: len(t) == 2), ("Kata, versi pelan", "word-slow", lambda t: True),
    ("Kata, versi pelan", "word-slow", lambda t: True), ("Ungkapan santai", "casual", lambda t: True),
    ("Ungkapan santai, pelan", "casual-slow", lambda t: True), ("Baris dialog", "dialog", lambda t: True),
    ("Baris dialog", "dialog", lambda t: True), ("Kalimat", "sentence", lambda t: True), ("Kalimat", "sentence", lambda t: True),
]


def hsk_rows(ref: str) -> list[dict]:
    man = load(AUDIO / "hsk1" / "manifest.json")
    items = {i["key"]: i for i in load(DATA / "audio-items.json")["items"]}
    words, casual = ts.load_lookup()
    fix = log_rows(DATA / "tone-fix-log.json")
    tuned = sorted(((k, e) for k, e in man["files"].items() if e.get("tuning")),
                   key=lambda kv: (-(kv[1]["tuning"]["after"]["S"] - kv[1]["tuning"]["before"]["S"]), kv[0]))
    rows, seen = [], set()
    for label, kind, pred in HSK_SLOTS:
        for k, e in tuned:
            if k in seen or e["kind"] != kind or k not in items:
                continue
            t = ts.item_tones(items[k], words, casual) or []
            if not pred(t):
                continue
            seen.add(k)
            rows.append({"id": k, "coll": "hsk1", "label": f"HSK 1 · {label}", "text": e["text"], "pinyin": items[k].get("pinyin") or "",
                         "after": f"audio/hsk1/{e['path']}", "beforeSrc": f"public/audio/hsk1/{e['path']}", "note": "disetel nadanya",
                         "fix": fix.get(k, {}), "okBefore": True, "okAfter": bool(e.get("ok")), "sameText": True, "tones": t})
            break
    # kontrol: file tidak berbendera yang diproses dan dibiarkan (atau tidak diproses) -> tampil satu tombol
    ctrl = [r for r in fix.values() if r.get("control") and r["decision"] != "ganti" and r["key"] in man["files"]]
    for r in sorted(ctrl, key=lambda r: stable(r["key"]))[:2]:
        e = man["files"][r["key"]]
        rows.append({"id": r["key"], "coll": "hsk1", "label": "HSK 1 · kontrol (tidak diubah)", "text": e["text"],
                     "pinyin": items.get(r["key"], {}).get("pinyin") or "", "after": f"audio/hsk1/{e['path']}", "beforeSrc": None,
                     "note": "sampel kontrol: diproses tetapi tidak ada versi yang lebih baik, jadi tidak diubah", "fix": r,
                     "okBefore": True, "okAfter": bool(e.get("ok")), "sameText": True})
    return rows[:N_HSK]


# --------------------------------------------------------------------------
# SVG kontur
# --------------------------------------------------------------------------

W, H, PADL, PADR, PADT, PADB = 320, 120, 26, 6, 6, 16
YMIN, YMAX = -12.0, 12.0


def xy(t, st, tmax):
    return (PADL + (W - PADL - PADR) * (t / tmax), PADT + (H - PADT - PADB) * (1 - (st - YMIN) / (YMAX - YMIN)))


def lines(meas, med, tmax):
    out = []
    for s in meas["syl"]:
        if not s.get("c") or "v0" not in s:
            continue
        c = np.asarray(s["c"]) - med
        tt = np.linspace(s["v0"], s["v0"] + s["vd"], len(c))
        out.append(" ".join("%.1f,%.1f" % xy(t, float(np.clip(v, YMIN, YMAX)), tmax) for t, v in zip(tt, c)))
    return out


def tpl_lines(meas, med, tpl, tmax):
    tones = [s["tone"] for s in meas["syl"]]
    nx = ta.next_tones(tones)
    out = []
    for i, s in enumerate(meas["syl"]):
        tm = ts.get_template(tpl, s["tone"], nx[i]) if s["tone"] in (1, 2, 3, 4) else None
        if not tm or not s.get("c") or "v0" not in s:
            continue
        tt = np.linspace(s["v0"], s["v0"] + s["vd"], len(tm))
        out.append(" ".join("%.1f,%.1f" % xy(t, float(np.clip(v, YMIN, YMAX)), tmax) for t, v in zip(tt, tm)))
    return out


def chart(mb, ma, tpl, med) -> str:
    ms = [m for m in (mb, ma) if m]
    if not ms:
        return ""
    tmax = max(m["syl"][-1]["t1"] for m in ms) + 0.05
    g = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Grafik tinggi-rendah suara terhadap waktu">']
    for v in (-12, -6, 0, 6, 12):
        x0, y = xy(0, v, tmax)
        x1, _ = xy(tmax, v, tmax)
        g.append(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" class="grid{" mid" if v == 0 else ""}"/>')
        g.append(f'<text x="{PADL - 3}" y="{y + 3:.1f}" class="ax" text-anchor="end">{v:+d}</text>')
    g.append(f'<text x="{W - PADR}" y="{H - 3}" class="ax" text-anchor="end">{tmax:.1f} detik</text>')
    for pts in tpl_lines(ma or mb, med, tpl, tmax):
        g.append(f'<polyline points="{pts}" class="tpl"/>')
    if mb:
        for pts in lines(mb, med, tmax):
            g.append(f'<polyline points="{pts}" class="lb"/>')
    if ma:
        for pts in lines(ma, med, tmax):
            g.append(f'<polyline points="{pts}" class="la"/>')
    g.append("</svg>")
    return "".join(g)


def nums(fix: dict) -> str:
    b, a = fix.get("before"), fix.get("after")
    if not b:
        return ""
    if not a:
        return f'<p class="small">Pengukur: nada benar {round(100 * b["acc"])}% · skor {b["S"]:.2f} (tidak diubah)</p>'
    return (f'<p class="small">Pengukur (bukan telinga): nada benar {round(100 * b["acc"])}% → {round(100 * a["acc"])}% · '
            f'skor {b["S"]:.2f} → {a["S"]:.2f} · lebar naik-turun {b["rr"]:.2f} → {a["rr"]:.2f} dari penutur asli</p>')


def card(r: dict, idx: int, before_rel: str | None, mb, ma, tpl, med) -> str:
    btn = ""
    if before_rel:
        lab = "Sebelum" + (f" ({h(r['beforeText'])})" if r.get("beforeText") else "")
        btn += f'<button type="button" class="play" data-src="{h(before_rel)}">▶ {lab}</button>'
    btn += f'<button type="button" class="play after" data-src="{h(r["after"])}">▶ {"Sesudah" if before_rel else "Suara sekarang"}</button>'
    ok = "" if r["okAfter"] else '<span class="tag bad">belum lolos cek Whisper</span>'
    return (f'<article class="card" id="b{idx}"><div class="title"><span class="hz" lang="zh-CN">{h(r["text"])}</span>'
            f'<span>{h(r["pinyin"])}</span><span class="tag">{h(r["label"])}</span>{ok}</div>'
            f'<p class="small">{h(r["note"])}</p><div class="btns">{btn}</div>{chart(mb, ma, tpl, med)}{nums(r["fix"])}</article>')


# --------------------------------------------------------------------------
# Uji tebak nada
# --------------------------------------------------------------------------

def guess_items() -> tuple[list[dict], list[dict], list[dict]]:
    """(40 butir suara kita, 10 jangkar asli, atribusi jangkar). Pilihan deterministik (sha1 kunci)."""
    man = load(AUDIO / "hsk1" / "manifest.json")
    bman = load(AUDIO / "basics" / "manifest.json")
    items = {i["key"]: i for i in load(DATA / "audio-items.json")["items"]}
    words = {w["id"]: w for w in load(DATA / "words.json")}
    single: dict = {t: [] for t in (1, 2, 3, 4)}
    first: dict = {t: [] for t in (1, 2, 3, 4)}
    for k, e in man["files"].items():
        it = items.get(k)
        if e["kind"] != "word" or not e.get("ok") or not it or it["sourceId"] not in words:
            continue
        w = words[it["sourceId"]]
        surf = ta.expected_tones_from_numbered(w["pinyinNumbered"])
        written = w.get("tones") or []
        if "不" in w["hanzi"] or "一" in w["hanzi"] or surf != written:
            continue
        if len(surf) == 1 and surf[0] in single:
            single[surf[0]].append({"src": f"audio/hsk1/{e['path']}", "tone": surf[0], "q": "Nada suku kata ini?", "k": k})
        elif len(surf) == 2 and surf[0] in first and surf[1] in (1, 2, 3, 4):
            first[surf[0]].append({"src": f"audio/hsk1/{e['path']}", "tone": surf[0], "q": "Kata 2 suku kata: nada suku kata PERTAMA?", "k": k})
    for k, e in bman["files"].items():
        bt = ts.basics_tones(e["hanzi"], e["pinyin"])
        if e.get("ok") and bt and len(bt[0]) == 1 and bt[0][0] in single:
            single[bt[0][0]].append({"src": f"audio/basics/{e['path']}", "tone": bt[0][0], "q": "Nada suku kata ini?", "k": "b-" + k})
    ours = []
    for t in (1, 2, 3, 4):
        s = sorted(single[t], key=lambda x: stable(x["k"]))[:6]
        f = sorted(first[t], key=lambda x: stable(x["k"]))[:10 - len(s)]
        ours += s + f
    nat_idx = load(AUDIO / "native" / "index.json", {})
    nat_meta = load(DATA / "native-audio.json", {})
    pool: dict = {t: [] for t in (1, 2, 3, 4)}
    used_words = {x["k"].split("word-")[-1] for x in ours}
    for wid, recs in nat_meta.items():
        w = words.get(wid)
        if not w or wid in used_words or wid not in nat_idx:
            continue
        surf = ta.expected_tones_from_numbered(w["pinyinNumbered"])
        if len(surf) != 1 or surf[0] not in pool or surf != (w.get("tones") or []):
            continue
        rec = recs[0]
        pool[surf[0]].append({"src": f"audio/{rec['path']}", "tone": surf[0], "q": "Nada suku kata ini?", "k": "n-" + wid,
                              "credit": {"hanzi": w["hanzi"], "author": rec["author"], "license": rec["license"], "url": rec["sourceUrl"]}})
    anchors = []
    for t, n in ((1, 3), (2, 2), (3, 2), (4, 3)):
        anchors += sorted(pool[t], key=lambda x: stable(x["k"]))[:n]
    credits = [a.pop("credit") for a in anchors]
    return ours, anchors, credits


# --------------------------------------------------------------------------
# HTML
# --------------------------------------------------------------------------

CSS = """
:root{--bg:#FFF7E8;--ink:#231942;--purple:#6741D9;--yellow:#FFD43B;--green:#2F9E44;--orange:#C2410C;--muted:#5C5470;--card:#fff;--grid:#ddd6ea;--t1:#C92A2A}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#1b1630;--ink:#f3eefc;--card:#262041;--muted:#c9c1dd;--grid:#463d66;--purple:#9b80ff;--yellow:#5c4d00;--orange:#ff9a5c;--green:#6fd08a}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;font-size:17px;line-height:1.5;overflow-wrap:anywhere}
.wrap{max-width:980px;margin:0 auto;padding:20px 16px 64px}
h1{font-size:clamp(1.6rem,6vw,2.4rem);line-height:1.15;margin:0 0 8px}h2{font-size:1.35rem;margin:36px 0 8px}
.box{background:var(--card);border:3px solid var(--ink);border-radius:18px;padding:14px 16px;margin-top:14px}
.howto{background:var(--yellow)}.howto p{margin:0 0 8px}
nav a{display:inline-block;margin:6px 10px 0 0;color:var(--ink);font-weight:700}
.grid2{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr));gap:16px;margin-top:12px}
.card{background:var(--card);border:3px solid var(--ink);border-radius:18px;padding:12px 14px;min-width:0}
.title{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}.hz{font-size:1.7rem;font-weight:700}
.tag{font-size:.8rem;font-weight:700;border:2px solid var(--ink);border-radius:999px;padding:0 8px}.tag.bad{border-color:var(--t1);color:var(--t1)}
.small{font-size:.88rem;color:var(--muted);margin:6px 0}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
button{font:inherit;color:var(--ink);cursor:pointer;background:var(--bg);border:3px solid var(--ink);border-radius:12px;padding:6px 12px;font-weight:700;min-height:44px}
button.after,button.primary{background:var(--purple);color:#fff;border-color:var(--ink)}button[aria-pressed="true"]{outline:3px solid var(--green)}
button:focus-visible{outline:3px solid var(--orange);outline-offset:2px}button:disabled{opacity:.5;cursor:default}
svg{display:block;width:100%;height:auto;border:2px solid var(--ink);border-radius:10px;background:var(--card)}
svg .grid{stroke:var(--grid);stroke-width:1}svg .mid{stroke:var(--muted)}svg .ax{font-size:9px;fill:var(--muted)}
svg polyline{fill:none;stroke-linejoin:round;stroke-linecap:round}svg .lb{stroke:var(--orange);stroke-width:2.5}svg .la{stroke:var(--purple);stroke-width:3}svg .tpl{stroke:var(--green);stroke-width:2;stroke-dasharray:5 4}
.legend span{display:inline-block;margin-right:14px;font-size:.85rem}.legend i{display:inline-block;width:22px;border-top:3px solid;vertical-align:middle;margin-right:4px}
.test{min-height:150px}.prog{font-weight:700}.choices{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.choices button{flex:1 1 120px}
textarea{width:100%;min-height:110px;font:inherit;font-size:.85rem;background:var(--bg);color:var(--ink);border:2px solid var(--ink);border-radius:10px;padding:8px}
.res{font-weight:700}details{margin-top:10px}ul{padding-left:20px}
"""

JS = r"""
(function(){
var cur=null;function play(src){if(cur){cur.pause();}cur=new Audio(src);cur.play().catch(function(){});}
document.addEventListener('click',function(ev){var b=ev.target.closest('button.play');if(b){play(b.getAttribute('data-src'));}});
function shuffle(a){for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t;}return a;}
function copyBtn(btn,ta){btn.addEventListener('click',function(){ta.select();try{navigator.clipboard.writeText(ta.value);}catch(e){document.execCommand('copy');}btn.textContent='Tersalin';});}
// ---- Uji A/B buta
var AB=JSON.parse(document.getElementById('ab-data').textContent);
var ab={el:document.getElementById('ab'),i:0,list:[],res:[]};
function abStart(){ab.list=shuffle(AB.map(function(p){return {id:p.id,after:p.after,before:p.before,afterIsA:Math.random()<0.5};}));ab.i=0;ab.res=[];abShow();}
function abShow(){var e=ab.el;if(ab.i>=ab.list.length){abDone();return;}var p=ab.list[ab.i];var a=p.afterIsA?p.after:p.before,b=p.afterIsA?p.before:p.after;
e.innerHTML='<p class="prog">Pasangan '+(ab.i+1)+' dari '+ab.list.length+'</p><div class="btns"><button type="button" class="play" data-src="'+a+'">▶ Suara A</button><button type="button" class="play" data-src="'+b+'">▶ Suara B</button></div>'+
'<p>Mana yang <strong>nadanya lebih jelas</strong>?</p><div class="choices"><button type="button" data-c="A">A lebih jelas</button><button type="button" data-c="B">B lebih jelas</button><button type="button" data-c="=">Sama saja</button></div>';
e.querySelectorAll('button[data-c]').forEach(function(btn){btn.addEventListener('click',function(){var c=btn.getAttribute('data-c');var pick=c==='='?'sama':((c==='A')===p.afterIsA?'sesudah':'sebelum');ab.res.push({id:p.id,pick:pick});ab.i++;abShow();});});}
function abDone(){var n=ab.res.length,s=0,b=0,q=0;ab.res.forEach(function(r){if(r.pick==='sesudah')s++;else if(r.pick==='sebelum')b++;else q++;});
var pct=n?Math.round(100*s/n):0;var txt='Uji A/B nada (samples-tone.html), '+new Date().toISOString().slice(0,10)+'\n'+n+' pasangan: sesudah dipilih '+s+' ('+pct+'%), sebelum '+b+', sama '+q+'. Lolos bila sesudah >= 70%: '+(pct>=70?'YA':'TIDAK')+'\nRinci: '+ab.res.map(function(r){return r.id+'='+r.pick;}).join(', ');
ab.el.innerHTML='<p class="res">Selesai. Versi baru (sesudah) dipilih '+s+' dari '+n+' kali ('+pct+'%). Versi lama dipilih '+b+' kali, sama saja '+q+' kali.</p><p>Salin teks ini dan kirim ke Claude:</p><textarea readonly>'+txt+'</textarea><div class="btns"><button type="button" class="primary" id="ab-copy">Salin</button><button type="button" id="ab-again">Ulangi uji</button></div>';
copyBtn(document.getElementById('ab-copy'),ab.el.querySelector('textarea'));document.getElementById('ab-again').addEventListener('click',abStart);}
var abGo=document.getElementById('ab-start');if(abGo){abGo.addEventListener('click',abStart);}
// ---- Uji tebak nada
var G=JSON.parse(document.getElementById('guess-data').textContent);
var g={el:document.getElementById('guess'),i:0,list:[],res:[]};
function gStart(){g.list=shuffle(G.ours.map(function(x){return Object.assign({anchor:false},x);}).concat(G.anchors.map(function(x){return Object.assign({anchor:true},x);})));g.i=0;g.res=[];gShow();}
function gShow(){if(g.i>=g.list.length){gDone();return;}var x=g.list[g.i];
g.el.innerHTML='<p class="prog">Butir '+(g.i+1)+' dari '+g.list.length+'</p><p>'+x.q+'</p><div class="btns"><button type="button" class="play primary" data-src="'+x.src+'">▶ Putar (boleh berulang)</button></div><div class="choices">'+
[1,2,3,4].map(function(t){return '<button type="button" data-t="'+t+'">Nada '+t+'</button>';}).join('')+'</div>';
play(x.src);g.el.querySelectorAll('button[data-t]').forEach(function(btn){btn.addEventListener('click',function(){g.res.push({k:x.k,anchor:x.anchor,tone:x.tone,got:+btn.getAttribute('data-t')});g.i++;gShow();});});}
function gDone(){function acc(f){var r=g.res.filter(f);var ok=r.filter(function(x){return x.got===x.tone;}).length;return {n:r.length,ok:ok,p:r.length?Math.round(100*ok/r.length):0};}
var o=acc(function(x){return !x.anchor;}),a=acc(function(x){return x.anchor;});var per=[1,2,3,4].map(function(t){var r=acc(function(x){return !x.anchor&&x.tone===t;});return 'nada '+t+': '+r.ok+'/'+r.n;}).join(', ');
var pass=o.p>=90&&o.p>=a.p-5;var txt='Uji tebak nada (samples-tone.html), '+new Date().toISOString().slice(0,10)+'\nSuara kita: '+o.ok+'/'+o.n+' ('+o.p+'%); '+per+'\nRekaman asli (jangkar): '+a.ok+'/'+a.n+' ('+a.p+'%)\nLolos (>= 90% dan tidak lebih dari 5 poin di bawah jangkar): '+(pass?'YA':'TIDAK')+'\nRinci: '+g.res.map(function(x){return x.k+':'+x.tone+'>'+x.got;}).join(', ');
g.el.innerHTML='<p class="res">Selesai. Suara kita: benar '+o.ok+' dari '+o.n+' ('+o.p+'%). Rekaman orang asli: benar '+a.ok+' dari '+a.n+' ('+a.p+'%).</p><p class="small">'+per+'</p><p>Salin teks ini dan kirim ke Claude:</p><textarea readonly>'+txt+'</textarea><div class="btns"><button type="button" class="primary" id="g-copy">Salin</button><button type="button" id="g-again">Ulangi uji</button></div>';
copyBtn(document.getElementById('g-copy'),g.el.querySelector('textarea'));document.getElementById('g-again').addEventListener('click',gStart);}
document.getElementById('guess-start').addEventListener('click',gStart);
})();
"""


def build(args):
    tpl = load(DATA / "tone-templates.json")
    med_h = (load(DATA / "audio-tone-report.json") or {}).get("voiceMedianSt", {"P3": 0.0, "L3": 0.0})
    med_b = (load(BDATA / "audio-tone-report.json") or {}).get("voiceMedianSt", {"P3": med_h.get("P3", 0.0)})
    man_h = load(AUDIO / "hsk1" / "manifest.json")
    items = {i["key"]: i for i in load(DATA / "audio-items.json")["items"]}
    words, casual = ts.load_lookup()
    BEFORE_DIR.mkdir(parents=True, exist_ok=True)
    for old in BEFORE_DIR.glob("*.mp3"):
        old.unlink()
    tmp = Path(tempfile.mkdtemp())
    rows = basics_rows(args.before_ref) + hsk_rows(args.before_ref)
    cards, ab = [], []
    for idx, r in enumerate(rows, 1):
        if r["coll"] == "basics":
            bman = load(AUDIO / "basics" / "manifest.json")["files"][r["id"]]
            bt = ts.basics_tones(bman["hanzi"], bman["pinyin"])
            tones, med = (bt[0] if bt else [0]), med_b["P3"]
        else:
            tones = r.get("tones") or ts.item_tones(items[r["id"]], words, casual) or [0]
            med = med_h[man_h["files"][r["id"]]["voice"]]
        before_rel, mb = None, None
        if r["beforeSrc"]:
            data = git_show(args.before_ref, r["beforeSrc"])
            cur = ROOT / r["beforeSrc"]
            same = cur.exists() and not r.get("beforeText") and data == cur.read_bytes()
            if data and not same:
                bp = BEFORE_DIR / f"{r['id']}.mp3"
                bp.write_bytes(data)
                before_rel = f"audio/tone-samples/before/{r['id']}.mp3"
                btones = tones
                if r.get("beforeText"):
                    old = r["beforeText"].split()
                    bb = ts.basics_tones(old[0], old[1]) if len(old) == 2 else None
                    btones = bb[0] if bb else tones
                mb = measure(bp, btones, tmp) if btones == tones or len(btones) == len(tones) else None
                if r["sameText"]:
                    ab.append({"id": r["id"], "before": before_rel, "after": r["after"]})
        ma = measure(PUB / r["after"], tones, tmp)
        cards.append(card(r, idx, before_rel, mb, ma, tpl, med))
    ours, anchors, credits = guess_items()
    nb = sum(1 for r in rows if r["coll"] == "basics")
    changed = sum(1 for c in cards if "▶ Sebelum" in c)
    credit_html = "".join(f'<li><span lang="zh-CN">{h(c["hanzi"])}</span>: {h(c["author"])}, {h(c["license"])}, <a href="{h(c["url"])}">sumber</a></li>'
                          for c in credits)
    ev = tpl["classifier"]["eval"]
    doc = f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Uji Dengar Nada</title><meta name="robots" content="noindex"><link rel="icon" href="favicon.svg" type="image/svg+xml">
<style>{CSS}</style></head><body><main class="wrap">
<h1>Uji dengar nada suara</h1>
<div class="box howto"><p><strong>Untuk pemilik.</strong> Claude tidak bisa mendengar. Angka di halaman ini dari pengukur otomatis; telinga Anda yang memutuskan.</p>
<p>Ada tiga bagian. Kerjakan berurutan, pakai headphone bila ada:</p>
<p>1. <strong>Sebelum dan sesudah</strong>: dengarkan dua tombol di tiap kotak. Tahap 0 ada di atas.<br>
2. <strong>Uji A/B</strong>: {len(ab)} pasangan, urutan diacak, tanpa label. Pilih yang nadanya lebih jelas. Di akhir, salin hasilnya dan kirim ke Claude.<br>
3. <strong>Uji tebak nada</strong>: {len(ours) + len(anchors)} suara, pilih nada 1, 2, 3 atau 4. Di akhir, salin hasilnya dan kirim ke Claude.</p>
<p class="small">Suara tetap P3 (perempuan) dan L3 (laki-laki). Yang diubah hanya tinggi-rendah nada dan panjang suku kata. "Pengukur" = program yang dilatih dengan rekaman orang asli; pada rekaman orang asli ia benar {round(100 * ev["acc"])}% (jadi ia juga bisa salah).</p>
<nav><a href="#sebelum">1. Sebelum dan sesudah</a><a href="#ujiab">2. Uji A/B</a><a href="#tebak">3. Tebak nada</a></nav></div>

<h2 id="sebelum">1. Sebelum dan sesudah</h2>
<p class="small">{len(rows)} kotak: {nb} dari Tahap 0, {len(rows) - nb} dari HSK 1; {changed} punya versi lama untuk dibandingkan.</p>
<div class="legend"><span><i style="border-color:var(--orange)"></i>sebelum</span><span><i style="border-color:var(--purple)"></i>sesudah / sekarang</span><span><i style="border-top-style:dashed;border-color:var(--green)"></i>rata-rata orang asli</span></div>
<p class="small">Grafik: garis naik-turun = tinggi-rendah suara (0 = tinggi biasa suara itu). Garis hijau putus-putus = bentuk nada rata-rata orang asli.</p>
<div class="grid2">{''.join(cards)}</div>

<h2 id="ujiab">2. Uji A/B: mana yang nadanya lebih jelas?</h2>
<div class="box test" id="ab"><p>Tiap pasangan berisi kata yang sama: satu versi lama, satu versi baru, acak. Anda tidak diberi tahu yang mana. Dengarkan A dan B, lalu pilih.</p>
<div class="btns"><button type="button" class="primary" id="ab-start"{' disabled' if not ab else ''}>Mulai uji A/B</button></div></div>

<h2 id="tebak">3. Uji tebak nada</h2>
<div class="box test" id="guess"><p>Setiap suara langsung diputar. Pilih nadanya: 1 (datar tinggi), 2 (naik), 3 (turun lalu naik / rendah), 4 (turun tajam).
Untuk kata 2 suku kata, tebak nada suku kata <strong>pertama</strong>. Di antara butir ada {len(anchors)} rekaman orang asli sebagai pembanding (tidak ditandai).</p>
<div class="btns"><button type="button" class="primary" id="guess-start">Mulai tebak nada</button></div></div>
<details><summary>Rekaman orang asli yang dipakai sebagai pembanding (Lingua Libre / Wikimedia Commons)</summary><ul>{credit_html}</ul></details>
<p class="small" style="margin-top:28px">Rujukan pengukur: hugolpz/audio-cmn (CC BY-SA), Lingua Libre / Wikimedia Commons (CC0 / CC BY / CC BY-SA). Lihat halaman Sumber di situs.</p>
</main>
<script type="application/json" id="ab-data">{json.dumps(ab, ensure_ascii=False)}</script>
<script type="application/json" id="guess-data">{json.dumps({"ours": ours, "anchors": anchors}, ensure_ascii=False)}</script>
<script>{JS}</script></body></html>
"""
    OUT.write_text(doc, encoding="utf-8")
    sz = sum(p.stat().st_size for p in BEFORE_DIR.glob("*.mp3"))
    log(f"[samples] {len(rows)} kotak ({nb} Tahap 0, {changed} dengan versi lama), A/B {len(ab)}, tebak {len(ours)}+{len(anchors)}"
        f" -> {OUT.relative_to(ROOT)}; sebelum: {len(list(BEFORE_DIR.glob('*.mp3')))} file, {sz / 1e3:.0f} KB")


# --------------------------------------------------------------------------
# Ronde 3: uji ulang terarah (bagian baru; bagian lama halaman tidak dibangun ulang)
# --------------------------------------------------------------------------

R3_DIR = AUDIO / "tone-samples" / "r3-before"
R3_QUOTA = (("ringan", 14), ("nada3", 8), ("rentang", 3), ("kontrol", 5))
R3_GROUP_NAME = {"ringan": "nada ringan (了 吗 呢 们 子 ...)", "nada3": "nada 3", "rentang": "rentang dibatasi (它 歌 课)",
                 "kontrol": "kontrol (sudah lolos, bukan nada ringan)"}
RANGE_CASES = {"dialog-n-u05-05", "word-L1-0119", "word-L1-0199"}
M_START, M_END = "<!-- ronde3:mulai -->", "<!-- ronde3:selesai -->"


def r3_candidates() -> list[dict]:
    """Semua file yang sekarang BERBEDA dari versi sebelum penyetelan 4c (versi asli dari git / tone-samples/before)."""
    import rebuild_tone as rb

    man = load(AUDIO / "hsk1" / "manifest.json")["files"]
    bman = load(AUDIO / "basics" / "manifest.json")["files"]
    items = {i["key"]: i for i in load(DATA / "audio-items.json")["items"]}
    words, casual = ts.load_lookup()
    owner = {p["id"]: p for p in load(DATA / "4c-r3" / "owner-ab-r2.json")["pairs"]}
    out = []
    for coll, mf in (("hsk1", man), ("basics", bman)):
        for k, e in mf.items():
            tu = e.get("tuning")
            if not tu or tu.get("method") == "revert-4b-r3":
                continue
            if coll == "hsk1":
                if k not in items:
                    continue
                tones = ts.item_tones(items[k], words, casual) or []
                text, py, rel = e["text"], items[k].get("pinyin") or "", f"public/audio/hsk1/{e['path']}"
            else:
                bt = ts.basics_tones(e["hanzi"], e["pinyin"])
                tones, text, py, rel = (bt[0] if bt else []), e["hanzi"], e["pinyin"], f"public/audio/basics/{e['path']}"
            if 0 in tones:
                g = "ringan"
            elif k in RANGE_CASES:
                g = "rentang"
            elif 3 in tones or (len(tones) >= 2 and tones[0] == 2 and tones[1] == 3):
                g = "nada3"
            else:
                g = "kontrol"
            r3 = tu.get("round") == 3
            if g == "kontrol" and (r3 or owner.get(k, {}).get("owner") != "sesudah"):
                continue  # kontrol = butir bukan nada ringan yang pemilik sudah pilih "sesudah" di ronde 2 dan tidak diubah lagi
            if g in ("ringan", "nada3", "rentang") and not r3 and g != "nada3":
                continue
            out.append({"id": k, "coll": coll, "g": g, "text": text, "pinyin": py, "rel": rel, "kind": e.get("kind", "basics"),
                        "tuning": tu, "r3": r3, "ownerR2": owner.get(k, {}).get("owner"), "bytesBefore": tu.get("bytesBefore")})
    return out


def r3_select(cands: list[dict]) -> list[dict]:
    """Kuota per kelompok; butir yang pemilik nilai di ronde 2 dan diubah ronde 3 dulu, lalu berselang-seling per jenis (kata, pelan,
    ungkapan, kalimat, dialog, adegan, Tahap 0), butir ronde 3 dulu, urutan tetap (sha1 kunci)."""
    out = []
    for g, n in R3_QUOTA:
        pool = sorted([c for c in cands if c["g"] == g], key=lambda c: (not c["r3"], stable(c["id"])))
        took = [c for c in pool if c["ownerR2"] and c["r3"]][:n]  # butir yang pemilik nilai di ronde 2 dan diubah ronde 3: dulu
        pool = [c for c in pool if c not in took]
        by_kind: dict = {}
        for c in pool:
            by_kind.setdefault(c["kind"], []).append(c)
        kinds = sorted(by_kind, key=lambda k: (not by_kind[k][0]["r3"], k))
        while len(took) < n and any(by_kind.values()):
            for k in kinds:
                if by_kind[k] and len(took) < n:
                    took.append(by_kind[k].pop(0))
        out += took
    return out


def r3_before_bytes(c: dict) -> bytes | None:
    import rebuild_tone as rb

    p = BEFORE_DIR / f"{c['id']}.mp3"
    if p.exists():
        return p.read_bytes()
    cur = (ROOT / c["rel"]).read_bytes()
    got = rb.pretune_bytes(c["rel"], c["bytesBefore"], cur)
    return got[0] if got else None


def r3_nums(tu: dict) -> str:
    b, a = tu.get("before") or {}, tu.get("after") or {}
    if tu.get("round") != 3:
        return f"Ronde 2 (tidak diubah di ronde 3) · pengukur lama: skor {b.get('S', 0):.2f} → {a.get('S', 0):.2f}"
    bits = [f"pengukur lama: skor {b.get('S', 0):.2f} → {a.get('S', 0):.2f}"]
    if a.get("neu") is not None:
        bits.append(f"nada ringan {b.get('neu') or 0:.2f} → {a['neu']:.2f}")
    mb, ma = tu.get("m2Before") or {}, tu.get("m2After") or {}
    if ma.get("m2") is not None and mb.get("m2") is not None:
        bits.append(f"pengukur kedua {mb['m2']:.2f} → {ma['m2']:.2f}")
    return "Ronde 3 · " + " · ".join(bits)


R3_JS = r"""
(function(){
var D=JSON.parse(document.getElementById('r3-data').textContent);var NAMES=JSON.parse(document.getElementById('r3-names').textContent);
var el=document.getElementById('r3ab');var st={i:0,list:[],res:[]};var cur=null;
function play(src){if(cur){cur.pause();}cur=new Audio(src);cur.play().catch(function(){});}
function shuffle(a){for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t;}return a;}
function start(){st.list=shuffle(D.map(function(p){return {id:p.id,g:p.g,after:p.after,before:p.before,afterIsA:Math.random()<0.5};}));st.i=0;st.res=[];show();}
function show(){if(st.i>=st.list.length){done();return;}var p=st.list[st.i];var a=p.afterIsA?p.after:p.before,b=p.afterIsA?p.before:p.after;
el.innerHTML='<p class="prog">Pasangan '+(st.i+1)+' dari '+st.list.length+'</p><div class="btns"><button type="button" class="r3play" data-src="'+a+'">▶ Suara A</button><button type="button" class="r3play" data-src="'+b+'">▶ Suara B</button></div>'+
'<p>Mana yang <strong>nadanya lebih jelas dan wajar</strong>?</p><div class="choices"><button type="button" data-c="A">A lebih baik</button><button type="button" data-c="B">B lebih baik</button><button type="button" data-c="=">Sama saja</button></div>';
el.querySelectorAll('button.r3play').forEach(function(btn){btn.addEventListener('click',function(){play(btn.getAttribute('data-src'));});});
el.querySelectorAll('button[data-c]').forEach(function(btn){btn.addEventListener('click',function(){var c=btn.getAttribute('data-c');var pick=c==='='?'sama':((c==='A')===p.afterIsA?'sesudah':'sebelum');st.res.push({id:p.id,g:p.g,pick:pick});st.i++;show();});});}
function cnt(rs){var s=0,b=0,q=0;rs.forEach(function(r){if(r.pick==='sesudah')s++;else if(r.pick==='sebelum')b++;else q++;});return {n:rs.length,s:s,b:b,q:q,p:rs.length?Math.round(100*s/rs.length):0};}
function done(){var all=cnt(st.res);var groups=Object.keys(NAMES).map(function(g){var c=cnt(st.res.filter(function(r){return r.g===g;}));return {g:g,c:c};}).filter(function(x){return x.c.n>0;});
var neu=groups.filter(function(x){return x.g==='ringan';})[0];var neuP=neu?neu.c.p:0;var pass=all.p>=70&&neuP>=60;
var per=groups.map(function(x){return NAMES[x.g]+': sesudah '+x.c.s+'/'+x.c.n+' ('+x.c.p+'%), sebelum '+x.c.b+', sama '+x.c.q;}).join('\n');
var txt='Uji A/B ronde 3 (samples-tone.html), '+new Date().toISOString().slice(0,10)+'\n'+all.n+' pasangan: sesudah '+all.s+' ('+all.p+'%), sebelum '+all.b+', sama '+all.q+'\n'+per+'\nLolos (sesudah >= 70% DAN nada ringan >= 60%): '+(pass?'YA':'TIDAK')+'\nRinci: '+st.res.map(function(r){return r.id+'='+r.pick;}).join(', ');
el.innerHTML='<p class="res">Selesai. Versi baru dipilih '+all.s+' dari '+all.n+' kali ('+all.p+'%). Kelompok nada ringan: '+neuP+'%.</p><p>Salin teks ini dan kirim ke Claude:</p><textarea readonly>'+txt+'</textarea><div class="btns"><button type="button" class="primary" id="r3-copy">Salin</button><button type="button" id="r3-again">Ulangi uji</button></div>';
var ta=el.querySelector('textarea');document.getElementById('r3-copy').addEventListener('click',function(ev){ta.select();try{navigator.clipboard.writeText(ta.value);}catch(e){document.execCommand('copy');}ev.target.textContent='Tersalin';});
document.getElementById('r3-again').addEventListener('click',start);}
document.getElementById('r3-start').addEventListener('click',start);
})();
"""


def build_round3(args):
    sel = r3_select(r3_candidates())
    R3_DIR.mkdir(parents=True, exist_ok=True)
    for old in R3_DIR.glob("*.mp3"):
        old.unlink()
    rows, cards = [], []
    for c in sel:
        data = r3_before_bytes(c)
        if not data or data == (ROOT / c["rel"]).read_bytes():
            log(f"[r3] {c['id']}: versi sebelum 4c tidak ada / sama, dilewati")
            continue
        (R3_DIR / f"{c['id']}.mp3").write_bytes(data)
        before = f"audio/tone-samples/r3-before/{c['id']}.mp3"
        after = c["rel"].removeprefix("public/")
        rows.append({"id": c["id"], "g": c["g"], "before": before, "after": after})
        tag = R3_GROUP_NAME[c["g"]]
        cards.append(f'<article class="card"><div class="title"><span class="hz" lang="zh-CN">{h(c["text"])}</span><span>{h(c["pinyin"])}</span>'
                     f'<span class="tag">{h(tag)}</span></div><div class="btns"><button type="button" class="play" data-src="{h(before)}">▶ Sebelum (asli)</button>'
                     f'<button type="button" class="play after" data-src="{h(after)}">▶ Sesudah</button></div><p class="small">{h(r3_nums(c["tuning"]))}</p></article>')
    counts = {g: sum(1 for r in rows if r["g"] == g) for g, _ in R3_QUOTA}
    block = f"""{M_START}
<h2 id="ronde3">4. Ronde 3: uji ulang terarah ({len(rows)} pasangan)</h2>
<div class="box howto"><p><strong>Ini bagian baru.</strong> Setelah uji A/B Anda (60 %), suku kata nada ringan (了 吗 呢 们 子 ...) diukur terpisah dan disetel dengan cara lain, rentang nada dibatasi, dan ada pengukur kedua. Tiap pasangan: versi ASLI (sebelum penyetelan) dan versi SEKARANG, diacak tanpa label.</p>
<p>Kelompok: {", ".join(f"{R3_GROUP_NAME[g]} {n}" for g, n in counts.items() if n)}. Syarat lolos: versi baru dipilih minimal 70 % DAN kelompok nada ringan minimal 60 %.</p>
<p class="small">Catatan: bagian 1-3 di atas tetap bisa dipakai, tetapi tombol "sesudah" di sana kini memutar file terbaru (sesudah ronde 3) untuk butir yang diubah lagi.</p></div>
<div class="box test" id="r3ab"><p>Dengarkan A dan B, pilih yang nadanya lebih jelas dan wajar. Di akhir, salin hasilnya dan kirim ke Claude.</p>
<div class="btns"><button type="button" class="primary" id="r3-start"{' disabled' if not rows else ''}>Mulai uji ronde 3</button></div></div>
<details><summary>Lihat daftar pasangan ronde 3 (dengarkan bebas)</summary><div class="grid2">{''.join(cards)}</div></details>
<script type="application/json" id="r3-data">{json.dumps(rows, ensure_ascii=False)}</script>
<script type="application/json" id="r3-names">{json.dumps(R3_GROUP_NAME, ensure_ascii=False)}</script>
<script>{R3_JS}</script>
{M_END}"""
    doc = OUT.read_text(encoding="utf-8")
    if M_START in doc:
        doc = doc[:doc.index(M_START)] + block + doc[doc.index(M_END) + len(M_END):]
    else:
        doc = doc.replace("</main>", block + "\n</main>", 1)
    nav_old = '<a href="#tebak">3. Tebak nada</a></nav>'
    if nav_old in doc:
        doc = doc.replace(nav_old, '<a href="#tebak">3. Tebak nada</a><a href="#ronde3">4. Ronde 3 (baru)</a></nav>', 1)
    OUT.write_text(doc, encoding="utf-8")
    (DATA / "4c-r3" / "samples-r3.json").write_text(json.dumps({"version": 1, "pairs": rows, "groups": counts}, ensure_ascii=False, indent=1) + "\n",
                                                   encoding="utf-8")
    sz = sum(p.stat().st_size for p in R3_DIR.glob("*.mp3"))
    log(f"[r3] {len(rows)} pasangan {counts}; sebelum: {sz / 1e3:.0f} KB")


# --------------------------------------------------------------------------
# Task 0b: bunyi huruf awal + contoh nada mengajar (bagian baru 5; bagian 1-4 tidak dibangun ulang)
# --------------------------------------------------------------------------

B0_START, B0_END = "<!-- tahap0b:mulai -->", "<!-- tahap0b:selesai -->"
B0_MEASURE = BDATA / "task-0b-measure.json"
# Gagal hanya di Whisper (ukuran lain lolos): telinga pemilik yang menentukan; sampai itu situs belum memakainya.
B0_WHISPER_TAG = '<span class="tag bad">Whisper gagal, ukuran lain lolos: perlu telinga pemilik (belum dipakai situs)</span>'


def b0_num(x, nd=2) -> str:
    return "-" if x is None else f"{x:.{nd}f}".replace(".", ",")


B0_JS = r"""
(function(){
var root=document.getElementById('b0');if(!root){return;}var cur=null;
function play(src){if(cur){cur.pause();}cur=new Audio(src);cur.play().catch(function(){});}
root.querySelectorAll('button.b0play').forEach(function(btn){btn.addEventListener('click',function(){play(btn.getAttribute('data-src'));});});
var picks={};var ta=document.getElementById('b0-text');var sum=document.getElementById('b0-sum');
function count(g){var s={baru:0,lama:0,sama:0,n:0};root.querySelectorAll('[data-g="'+g+'"]').forEach(function(c){s.n++;var p=picks[c.getAttribute('data-id')];if(p){s[p]++;}});return s;}
function update(){var a=count('huruf'),t=count('nada');var done=Object.keys(picks).length;
sum.textContent='Sudah dipilih '+done+' dari '+(a.n+t.n)+'. Bunyi huruf: baru '+a.baru+', lama '+a.lama+', sama '+a.sama+'. Contoh nada: baru '+t.baru+', lama '+t.lama+', sama '+t.sama+'.';
var rinci=Object.keys(picks).map(function(k){return k+'='+picks[k];}).join(', ');
ta.value='Uji Tahap 0b (samples-tone.html), '+new Date().toISOString().slice(0,10)+'\nBunyi huruf ('+a.n+'): baru '+a.baru+', lama '+a.lama+', sama '+a.sama+', belum '+(a.n-a.baru-a.lama-a.sama)+'\nContoh nada ('+t.n+'): baru '+t.baru+', lama '+t.lama+', sama '+t.sama+', belum '+(t.n-t.baru-t.lama-t.sama)+'\nRinci: '+rinci;}
root.querySelectorAll('.b0card').forEach(function(c){var id=c.getAttribute('data-id');c.querySelectorAll('button[data-p]').forEach(function(btn){btn.addEventListener('click',function(){picks[id]=btn.getAttribute('data-p');
c.querySelectorAll('button[data-p]').forEach(function(b){b.setAttribute('aria-pressed',b===btn?'true':'false');});update();});});});
document.getElementById('b0-copy').addEventListener('click',function(ev){ta.select();try{navigator.clipboard.writeText(ta.value);}catch(e){document.execCommand('copy');}ev.target.textContent='Tersalin';});
update();
})();
"""


def b0_pick(gid: str) -> str:
    return (f'<div class="choices" role="group" aria-label="Pilih yang lebih baik"><button type="button" data-p="baru" aria-pressed="false">Baru lebih baik</button>'
            f'<button type="button" data-p="lama" aria-pressed="false">Lama lebih baik</button><button type="button" data-p="sama" aria-pressed="false">Sama saja</button></div>')


def build_task0b(args):
    d = load(B0_MEASURE)
    if not d:
        sys.exit(f"{B0_MEASURE.relative_to(ROOT)} belum ada: jalankan python3 scripts/tts-basics/report_0b.py dulu")
    man = load(AUDIO / "basics" / "manifest.json")["files"]
    cards_i, cards_t = [], []
    for r in d["initials"]:
        b, a = r["before"], r["after"]
        if not a:
            continue
        old_src = f"audio/basics/{man[b['audioId']]['path']}"
        new_src = f"audio/basics/{man[a['audioId']]['path']}"
        failed = [k for k, v in (a.get("checks") or {}).items() if v is False]
        tag = ("" if a.get("ok") else B0_WHISPER_TAG if failed == ["whisper"]
               else '<span class="tag bad">belum lolos cek, tidak dipakai situs</span>')
        nums = (f"Panjang bagian bersuara: lama {b0_num(b['voicedSec'])} s, baru {b0_num(a['voicedSec'])} s "
                f"(guru {b0_num(r['teacherSec'])} s). Hembusan: lama {round(1000 * (b['vot'] or 0))} ms, baru {round(1000 * (a['vot'] or 0))} ms.")
        cards_i.append(
            f'<article class="card b0card" data-g="huruf" data-id="{h(r["initial"])}"><div class="title"><span class="hz" lang="zh-Latn-pinyin">{h(r["initial"])}</span>'
            f'<span>lama: <span lang="zh-CN">{h(b["hanzi"])}</span> {h(b["pinyin"])} · baru: {h(a["pinyin"])}</span>{tag}</div>'
            f'<div class="btns"><button type="button" class="b0play" data-src="{h(old_src)}">▶ Lama ({h(b["pinyin"])})</button>'
            f'<button type="button" class="b0play after" data-src="{h(new_src)}">▶ Baru ({h(a["pinyin"])})</button></div>'
            f'<p class="small">{h(nums)}</p>{b0_pick(r["initial"])}</article>')
    for r in d["tones"]:
        b, a = r["before"], r["after"]
        if not a:
            continue
        old_src = f"audio/basics/{man[b['audioId']]['path']}"
        new_src = f"audio/basics/{man[a['audioId']]['path']}"
        mb, ma = b["metrics"] or {}, a["metrics"] or {}
        tag = ("" if (a.get("ok") and a.get("shapeOk")) else B0_WHISPER_TAG if (a.get("shapeOk") and not a.get("click"))
               else '<span class="tag bad">belum lolos cek, tidak dipakai situs</span>')
        nums = f"Naik-turun nada: lama {b0_num(mb.get('span'), 1)} st, baru {b0_num(ma.get('span'), 1)} st. {a.get('why') or ''}"
        key = f"{r['set']}{r['tone']}"
        cards_t.append(
            f'<article class="card b0card" data-g="nada" data-id="{h(key)}"><div class="title"><span class="hz" lang="zh-CN">{h(r["hanzi"])}</span>'
            f'<span>{h(r["pinyin"])} · nada {r["tone"]}</span>{tag}</div>'
            f'<div class="btns"><button type="button" class="b0play" data-src="{h(old_src)}">▶ Lama</button>'
            f'<button type="button" class="b0play after" data-src="{h(new_src)}">▶ Baru</button></div>'
            f'<p class="small">{h(nums)}</p>{b0_pick(key)}</article>')
    block = f"""{B0_START}
<h2 id="tahap0b">5. Tahap 0b: bunyi huruf dan contoh nada (baru)</h2>
<div class="box howto"><p><strong>Ini bagian baru (task 0b).</strong> Suara tetap P3. Bagian 1-4 di atas tidak berubah.</p>
<p>A. <strong>Bunyi huruf awal</strong> ({len(cards_i)}): versi lama membaca satu kata contoh (b = 八 bā). Versi baru membaca seperti guru: semua nada 1 dan sedikit lebih panjang (b = bō, d = dē, j = jī ...). Yang diperpanjang hanya vokalnya.<br>
B. <strong>Contoh nada</strong> ({len(cards_t)}): 妈麻马骂, 八拔把爸, 衣姨椅意, 汤糖躺烫. Versi baru: nada 2 naik tajam di akhir, nada 3 turun jauh lalu naik, nada 4 langsung turun dari atas, nada 1 datar. Panjangnya sama.</p>
<p>Dengarkan "Lama" dan "Baru" di tiap kotak, lalu pilih. Di akhir, salin teks hasil dan kirim ke Claude. Tidak harus semua kotak dipilih.</p></div>
<div id="b0">
<h3>A. Bunyi huruf awal</h3>
<div class="grid2">{''.join(cards_i)}</div>
<h3>B. Contoh nada</h3>
<div class="grid2">{''.join(cards_t)}</div>
<div class="box"><p class="res" id="b0-sum" aria-live="polite"></p><label for="b0-text">Teks hasil (salin dan kirim ke Claude):</label>
<textarea id="b0-text" readonly></textarea><div class="btns"><button type="button" class="primary" id="b0-copy">Salin</button></div></div>
</div>
<script>{B0_JS}</script>
{B0_END}"""
    doc = OUT.read_text(encoding="utf-8")
    if B0_START in doc:
        doc = doc[:doc.index(B0_START)] + block + doc[doc.index(B0_END) + len(B0_END):]
    else:
        doc = doc.replace("</main>", block + "\n</main>", 1)
    nav_old = '<a href="#ronde3">4. Ronde 3 (baru)</a></nav>'
    if nav_old in doc:
        doc = doc.replace(nav_old, '<a href="#ronde3">4. Ronde 3</a><a href="#tahap0b">5. Tahap 0b (baru)</a></nav>', 1)
    OUT.write_text(doc, encoding="utf-8")
    log(f"[0b] halaman: {len(cards_i)} bunyi huruf, {len(cards_t)} contoh nada")


# --------------------------------------------------------------------------
# Task 0b ronde 2: 12 contoh nada + bunyi huruf z, tiga versi (lama, ronde 1, ronde 2) -- bagian baru 6;
# bagian 1-5 tidak dibangun ulang. Angka dari data/basics/task-0b2-measure.json (scripts/tts-basics/report_0b2.py).
# --------------------------------------------------------------------------

B2_START, B2_END = "<!-- tahap0b2:mulai -->", "<!-- tahap0b2:selesai -->"
B2_MEASURE = BDATA / "task-0b2-measure.json"
B2_CHECK_NAMES = {"whisper": "Whisper", "shape": "bentuk nada", "single": "1 suku kata", "noClick": "tanpa klik",
                  "hnr": "kejernihan (HNR)", "jitter": "kehalusan (jitter)", "smooth": "kontur halus", "offglide": "ekor vokal",
                  "noPrevoice": "tanpa dengung", "vowel": "vokal", "duration": "panjang", "affricate": "desis z",
                  "tone1": "nada 1"}
B2_CHOICES = (("r2", "Ronde 2 lebih baik"), ("r1", "Ronde 1"), ("lama", "Lama"), ("aneh", "Masih aneh"))

B2_JS = r"""
(function(){
var root=document.getElementById('tb2');if(!root){return;}var cur=null;
function play(src){if(cur){cur.pause();}cur=new Audio(src);cur.play().catch(function(){});}
root.querySelectorAll('button.b2play').forEach(function(btn){btn.addEventListener('click',function(){play(btn.getAttribute('data-src'));});});
var picks={};var ta=document.getElementById('tb2-text');var sum=document.getElementById('tb2-sum');
var cards=root.querySelectorAll('.b2card');
function update(){var s={r2:0,r1:0,lama:0,aneh:0};Object.keys(picks).forEach(function(k){s[picks[k]]++;});var done=Object.keys(picks).length;
sum.textContent='Sudah dipilih '+done+' dari '+cards.length+'. Ronde 2 lebih baik: '+s.r2+', ronde 1: '+s.r1+', lama: '+s.lama+', masih aneh: '+s.aneh+'.';
var rinci=[];cards.forEach(function(c){var id=c.getAttribute('data-id');if(picks[id]){rinci.push(id+'='+picks[id]);}});
ta.value='Uji Tahap 0b ronde 2 (samples-tone.html bagian 6), '+new Date().toISOString().slice(0,10)+'\n'+cards.length+' butir: ronde 2 '+s.r2+', ronde 1 '+s.r1+', lama '+s.lama+', masih aneh '+s.aneh+', belum '+(cards.length-done)+'\nRinci: '+rinci.join(', ');}
cards.forEach(function(c){var id=c.getAttribute('data-id');c.querySelectorAll('button[data-p]').forEach(function(btn){btn.addEventListener('click',function(){picks[id]=btn.getAttribute('data-p');
c.querySelectorAll('button[data-p]').forEach(function(b){b.setAttribute('aria-pressed',b===btn?'true':'false');});update();});});});
document.getElementById('tb2-copy').addEventListener('click',function(ev){ta.select();try{navigator.clipboard.writeText(ta.value);}catch(e){document.execCommand('copy');}ev.target.textContent='Tersalin';});
update();
})();
"""


def b2_card(key: str, title_html: str, sub: str, srcs: list[tuple[str, str | None]], r2: dict | None, nums: str) -> str:
    btns = "".join(
        f'<button type="button" class="b2play{" after" if lab.startswith("Ronde 2") else ""}" data-src="{h(src)}">▶ {h(lab)}</button>'
        if src else f'<button type="button" disabled>{h(lab)} (tidak ada)</button>' for lab, src in srcs)
    tag = ""
    if r2 is None:
        tag = '<span class="tag bad">file ronde 2 belum ada</span>'
    elif not r2.get("ok"):
        failed = [B2_CHECK_NAMES.get(k, k) for k, v in ((r2.get("round2") or {}).get("checks") or {}).items() if not v]
        tag = f'<span class="tag bad">mesin pengecek ragu: {h(", ".join(failed) or "cek gagal")}</span>'
    choices = "".join(f'<button type="button" data-p="{k}" aria-pressed="false">{h(v)}</button>' for k, v in B2_CHOICES)
    return (f'<article class="card b2card" data-id="{h(key)}"><div class="title">{title_html}<span>{h(sub)}</span>{tag}</div>'
            f'<div class="btns">{btns}</div><p class="small">{h(nums)}</p>'
            f'<div class="choices" role="group" aria-label="Pilih versi terbaik: {h(key)}">{choices}</div></article>')


def b2_src(m: dict | None) -> str | None:
    return f"audio/basics/{m['path']}" if m and m.get("path") else None


def b2_hnr(m: dict | None) -> str:
    v = ((m or {}).get("quality") or {}).get("hnr")
    return b0_num(v, 1)


def build_task0b2(args):
    d = load(B2_MEASURE)
    if not d:
        sys.exit(f"{B2_MEASURE.relative_to(ROOT)} belum ada: jalankan python3 scripts/tts-basics/report_0b2.py dulu")
    cards = []
    n_r2 = n_doubt = 0
    for t in d["tones"]:
        if t.get("approved"):
            continue  # 汤 糖 躺 烫: sudah disetujui pemilik (tetap tn2-*), tidak diuji ulang
        o, a, b = t.get("old"), t.get("r1"), t.get("r2")
        n_r2 += b is not None
        n_doubt += b is not None and not b.get("ok")
        span = lambda m: b0_num(((m or {}).get("contour") or {}).get("span"), 1)  # noqa: E731
        syl = lambda m: "-" if not m else str(m.get("syllables"))  # noqa: E731
        nums = (f"Naik-turun nada: lama {span(o)} st, ronde 1 {span(a)} st, ronde 2 {span(b)} st. "
                f"Jumlah suku kata terukur: {syl(o)} / {syl(a)} / {syl(b)}. Kejernihan (HNR): {b2_hnr(o)} / {b2_hnr(a)} / {b2_hnr(b)} dB.")
        if t["set"] == "ba":
            dg = lambda m: "-" if not m else str(((m.get("seg") or {}).get("prevoiceMs")))  # noqa: E731
            nums += f" Dengung sebelum b: {dg(o)} / {dg(a)} / {dg(b)} ms."
        key = f"{t['set']}{t['tone']}"
        cards.append(b2_card(key, f'<span class="hz" lang="zh-CN">{h(t["hanzi"])}</span>', f"{t['pinyin']} · nada {t['tone']}",
                             [("Lama", b2_src(o)), ("Ronde 1", b2_src(a)), ("Ronde 2", b2_src(b))], b, nums))
    z = d["z"]
    o, a, b = z.get("old"), z.get("r1"), z.get("r2")
    n_r2 += b is not None
    n_doubt += b is not None and not b.get("ok")
    ms_ = lambda m: "-" if not m else str(round(1000 * (m.get("vot") or 0)))  # noqa: E731
    vs = lambda m: b0_num((m or {}).get("voicedSec"))  # noqa: E731
    nums = (f"Desis ts (guru/rekaman asli ±100 ms): lama {ms_(o)} ms, ronde 1 {ms_(a)} ms, ronde 2 {ms_(b)} ms. "
            f"Panjang bagian bersuara: {vs(o)} / {vs(a)} / {vs(b)} s (guru 0,76 s).")
    cards.append(b2_card("z", '<span class="hz" lang="zh-Latn-pinyin">z</span>', "bunyi huruf zī (资)",
                         [("Lama (资 zī)", b2_src(o)), ("Ronde 1 (zī)", b2_src(a)), ("Ronde 2 (zī)", b2_src(b))], b, nums))
    block = f"""{B2_START}
<style>@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]) #tb2 button.after,:root:not([data-theme="light"]) #tb2 button.primary{{color:#1b1630}}:root:not([data-theme="light"]) #tb2 .tag.bad{{color:#ffa8a8;border-color:#ffa8a8}}}}</style>
<h2 id="tahap0b2">6. Tahap 0b ronde 2</h2>
<div class="box howto"><p><strong>Ini bagian baru (task 0b ronde 2).</strong> Suara tetap P3. Bagian 1-5 di atas tidak berubah.</p>
<p>Isinya hanya yang Anda kosongkan di bagian 5: 12 contoh nada (妈麻马骂, 八拔把爸, 衣姨椅意) dan bunyi huruf z. 汤糖躺烫 dan 22 bunyi huruf lain sudah Anda setujui, jadi tidak diuji lagi.</p>
<p>Tiap kotak punya tiga suara: <strong>Lama</strong>, <strong>Ronde 1</strong> (yang Anda dengar di bagian 5) dan <strong>Ronde 2</strong> (baru). Yang diperbaiki di ronde 2: dengung sebelum b dibuang (八 tidak lagi terdengar "m-ba"), bunyi m dipendekkan, ujung vokal yang berubah bunyi dipotong, gerak nada dibuat lebih halus dan sedikit lebih kecil, dan z diberi desis "ts" yang jelas.</p>
<p>Pilih satu per kotak, lalu salin teks hasil dan kirim ke Claude. Tanda <strong>"mesin pengecek ragu"</strong> berarti pengukur otomatis menemukan masalah; tetap dengarkan, telinga Anda yang memutuskan.</p></div>
<div id="tb2">
<div class="grid2">{''.join(cards)}</div>
<div class="box"><p class="res" id="tb2-sum" aria-live="polite"></p><label for="tb2-text">Teks hasil (salin dan kirim ke Claude):</label>
<textarea id="tb2-text" readonly></textarea><div class="btns"><button type="button" class="primary" id="tb2-copy">Salin</button></div></div>
</div>
<script>{B2_JS}</script>
{B2_END}"""
    doc = OUT.read_text(encoding="utf-8")
    if B2_START in doc:
        doc = doc[:doc.index(B2_START)] + block + doc[doc.index(B2_END) + len(B2_END):]
    else:
        doc = doc.replace(B0_END, B0_END + "\n" + block, 1)
    nav_old = '<a href="#tahap0b">5. Tahap 0b (baru)</a></nav>'
    if nav_old in doc:
        doc = doc.replace(nav_old, '<a href="#tahap0b">5. Tahap 0b</a><a href="#tahap0b2">6. Tahap 0b ronde 2 (baru)</a></nav>', 1)
    OUT.write_text(doc, encoding="utf-8")
    log(f"[0b2] halaman: {len(cards)} butir, {n_r2} file ronde 2, {n_doubt} diragukan mesin")


# --------------------------------------------------------------------------
# Task 0c stage B: Ronde 4 (ChineseFor.Us) -- bagian baru 7; bagian 1-6 tidak dibangun ulang.
# Daftar dari data/basics/basics.json review.round3, file + angka dari public/audio/basics/manifest.json (round3 di tiap entri).
# --------------------------------------------------------------------------

C0_START, C0_END = "<!-- tahap0c:mulai -->", "<!-- tahap0c:selesai -->"
C0_GROUPS = (("huruf", "A. Bunyi huruf awal"), ("akhiran", "B. Bunyi akhir"), ("nada", "C. Contoh nada"), ("bandel", "D. Suku kata bandel (五 机)"))
C0_CHECK_NAMES = {"whisper": "Whisper", "single": "1 suku kata", "noClick": "tanpa klik", "range": "rentang nada", "lufs": "volume",
                  "voiced": "panjang bersuara", "refMatch": "cocok rujukan", "fric": "desis z", "noPrevoice": "tanpa dengung", "tone": "nada", "tone1": "nada 1"}

C0_JS = r"""
(function(){
var root=document.getElementById('tc0');if(!root){return;}var cur=null;
function play(src){if(cur){cur.pause();}cur=new Audio(src);cur.play().catch(function(){});}
root.querySelectorAll('button.c0play').forEach(function(btn){btn.addEventListener('click',function(){play(btn.getAttribute('data-src'));});});
var picks={};var ta=document.getElementById('tc0-text');var sum=document.getElementById('tc0-sum');
var cards=root.querySelectorAll('.c0card');var names={huruf:'Bunyi huruf',akhiran:'Bunyi akhir',nada:'Contoh nada',bandel:'Suku kata bandel'};
function tally(g){var s={baru:0,lama:0,sama:0,n:0};cards.forEach(function(c){if(g&&c.getAttribute('data-g')!==g){return;}s.n++;var p=picks[c.getAttribute('data-id')];if(p){s[p]++;}});return s;}
function share(s){var d=s.baru+s.lama+s.sama;return d?Math.round(1000*s.baru/d)/10:null;}
function update(){var all=tally(null);var done=all.baru+all.lama+all.sama;var sh=share(all);
sum.textContent='Sudah dipilih '+done+' dari '+all.n+'. Baru lebih baik: '+all.baru+', sekarang lebih baik: '+all.lama+', sama saja: '+all.sama+'. '+(sh===null?'':'Porsi "baru": '+sh+' % (syarat lolos 70 %): '+(sh>=70?'LOLOS':'BELUM')+'.');
var lines=Object.keys(names).map(function(g){var t=tally(g);var x=share(t);return names[g]+' ('+t.n+'): baru '+t.baru+', sekarang '+t.lama+', sama '+t.sama+', belum '+(t.n-t.baru-t.lama-t.sama)+(x===null?'':', porsi baru '+x+' %');});
var rinci=[];cards.forEach(function(c){var id=c.getAttribute('data-id');if(picks[id]){rinci.push(id+'='+picks[id]);}});
ta.value='Uji Tahap 0c ronde 4 ChineseFor.Us (samples-tone.html bagian 7), '+new Date().toISOString().slice(0,10)+'\n'+all.n+' butir: baru '+all.baru+', sekarang '+all.lama+', sama '+all.sama+', belum '+(all.n-done)+(sh===null?'':'; porsi baru '+sh+' % ('+(sh>=70?'LOLOS':'BELUM')+' 70 %)')+'\n'+lines.join('\n')+'\nRinci: '+rinci.join(', ');}
cards.forEach(function(c){var id=c.getAttribute('data-id');c.querySelectorAll('button[data-p]').forEach(function(btn){btn.addEventListener('click',function(){picks[id]=btn.getAttribute('data-p');
c.querySelectorAll('button[data-p]').forEach(function(b){b.setAttribute('aria-pressed',b===btn?'true':'false');});update();});});});
document.getElementById('tc0-copy').addEventListener('click',function(ev){ta.select();try{navigator.clipboard.writeText(ta.value);}catch(e){document.execCommand('copy');}ev.target.textContent='Tersalin';});
update();
})();
"""


def c0_ms(x) -> str:
    return "-" if x is None else str(round(1000 * x))


def build_task0c(args):
    data = load(BDATA / "basics.json")
    items = (data.get("review") or {}).get("round3") or []
    man = load(AUDIO / "basics" / "manifest.json")["files"]
    groups = {g: [] for g, _ in C0_GROUPS}
    n_new = n_doubt = n_missing = 0
    for it in items:
        new, old = man.get(it["audioId"]), man.get(it["replaces"])
        if not old:
            continue
        r3 = (new or {}).get("round3") or {}
        after, before, ref = r3.get("after") or {}, r3.get("before") or {}, r3.get("ref") or {}
        tag = ""
        if not new:
            tag = '<span class="tag bad">file baru belum ada</span>'
            n_missing += 1
        elif not new.get("ok"):
            failed = [C0_CHECK_NAMES.get(k, k) for k, v in (r3.get("checks") or {}).items() if not v]
            tag = f'<span class="tag bad">mesin pengecek ragu: {h(", ".join(failed) or "cek gagal")}</span>'
            n_doubt += 1
        if new:
            n_new += 1
        nums = (f"Panjang total: sekarang {b0_num(before.get('total'))} s, baru {b0_num(after.get('total'))} s, rujukan {b0_num(ref.get('dur'))} s. "
                f"Bersuara: {b0_num(before.get('voicedSec'))} / {b0_num(after.get('voicedSec'))} / {b0_num(ref.get('voiced'))} s. "
                f"Hembusan/desis: {c0_ms(before.get('vot'))} / {c0_ms(after.get('vot'))} / {c0_ms(ref.get('vot'))} ms. "
                f"(urutan: sekarang / baru / rujukan; rujukan = median {ref.get('n', '-')} contoh)") if new else "Belum ada file baru."
        old_src = f"audio/basics/{old['path']}"
        buttons = (f'<button type="button" class="c0play" data-src="{h(old_src)}">▶ Sekarang</button>' +
                   (f'<button type="button" class="c0play after" data-src="{h("audio/basics/" + new["path"])}">▶ Baru</button>' if new
                    else '<button type="button" disabled>Baru (tidak ada)</button>'))
        title = (f'<span class="hz" lang="zh-CN">{h(it["hanzi"])}</span><span>{h(it["pinyin"])}'
                 f'{" · pakai " + h(it["replaces"]) if it["kind"] == "huruf" and it["replaces"] == "py-r2-z" else ""}</span>')
        choices = "".join(f'<button type="button" data-p="{k}" aria-pressed="false">{h(v)}</button>'
                          for k, v in (("baru", "Baru lebih baik"), ("lama", "Sekarang lebih baik"), ("sama", "Sama saja")))
        groups[it["kind"]].append(
            f'<article class="card c0card" data-g="{it["kind"]}" data-id="{h(it["audioId"])}"><div class="title">{title}{tag}</div>'
            f'<div class="btns">{buttons}</div><p class="small">{h(nums)}</p>'
            f'<div class="choices" role="group" aria-label="Pilih yang lebih baik: {h(it["audioId"])}">{choices}</div></article>')
    sections = "".join(f'<h3>{h(label)} ({len(groups[g])})</h3><div class="grid2">{"".join(groups[g])}</div>'
                       for g, label in C0_GROUPS if groups[g])
    total = sum(len(v) for v in groups.values())
    block = f"""{C0_START}
<style>@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]) #tc0 button.after,:root:not([data-theme="light"]) #tc0 button.primary{{color:#1b1630}}:root:not([data-theme="light"]) #tc0 .tag.bad{{color:#ffa8a8;border-color:#ffa8a8}}}}</style>
<h2 id="tahap0c">7. Ronde 4 (ChineseFor.Us)</h2>
<div class="box howto"><p><strong>Ini bagian baru (task 0c).</strong> Suara tetap P3. Bagian 1-6 di atas tidak berubah, dan situs belum memakai file di bagian ini.</p>
<p>ChineseFor.Us memberi izin kita mengikuti nada, panjang dan tempo mereka (suara asli mereka tidak dipakai dan tidak ada di sini). Angka mereka dibandingkan dengan file Tahap 0 yang kini dipakai situs; hanya yang bedanya nyata (panjang selisih lebih dari 25 %, hembusan p t k q c ch di luar rujukan, atau nada salah arah) dibuat ulang. Isinya {total} butir: bunyi huruf (termasuk <strong>z</strong>), bunyi akhir, contoh nada, dan 五 / 椅 / 机 yang dulu bandel.</p>
<p>Tiap kotak: <strong>Sekarang</strong> (file yang dipakai situs) dan <strong>Baru</strong>. Pilih satu per kotak, lalu salin teks hasil dan kirim ke Claude. Syarat lolos: "Baru lebih baik" minimal 70 % dari yang dipilih. Tanda <strong>"mesin pengecek ragu"</strong> artinya pengukur otomatis menemukan masalah; tetap dengarkan, telinga Anda yang memutuskan.</p></div>
<div id="tc0">
{sections}
<div class="box"><p class="res" id="tc0-sum" aria-live="polite"></p><label for="tc0-text">Teks hasil (salin dan kirim ke Claude):</label>
<textarea id="tc0-text" readonly></textarea><div class="btns"><button type="button" class="primary" id="tc0-copy">Salin</button></div></div>
</div>
<script>{C0_JS}</script>
{C0_END}"""
    doc = OUT.read_text(encoding="utf-8")
    if C0_START in doc:
        doc = doc[:doc.index(C0_START)] + block + doc[doc.index(C0_END) + len(C0_END):]
    else:
        doc = doc.replace("</main>", block + "\n</main>", 1)
    nav_old = '<a href="#tahap0b2">6. Tahap 0b ronde 2 (baru)</a></nav>'
    nav_old2 = '<a href="#tahap0b2">6. Tahap 0b ronde 2</a></nav>'
    for old in (nav_old, nav_old2):
        if old in doc:
            doc = doc.replace(old, '<a href="#tahap0b2">6. Tahap 0b ronde 2</a><a href="#tahap0c">7. Ronde 4 (baru)</a></nav>', 1)
            break
    OUT.write_text(doc, encoding="utf-8")
    log(f"[0c] halaman: {total} butir, {n_new} file baru, {n_doubt} diragukan mesin, {n_missing} belum ada")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before-ref", help="commit sebelum penyetelan (mis. 936a6e0)")
    ap.add_argument("--round3", action="store_true", help="hanya bagian Ronde 3 (bagian lama halaman tidak diubah)")
    ap.add_argument("--task0b", action="store_true", help="hanya bagian 5 Tahap 0b (bagian 1-4 tidak diubah)")
    ap.add_argument("--task0c", action="store_true", help="hanya bagian 7 Ronde 4 ChineseFor.Us (bagian 1-6 tidak diubah)")
    ap.add_argument("--task0b2", action="store_true", help="hanya bagian 6 Tahap 0b ronde 2 (bagian 1-5 tidak diubah)")
    a = ap.parse_args()
    if a.task0c:
        build_task0c(a)
    elif a.task0b2:
        build_task0b2(a)
    elif a.task0b:
        build_task0b(a)
    elif a.round3:
        build_round3(a)
    elif not a.before_ref:
        ap.error("--before-ref wajib (kecuali --round3)")
    else:
        build(a)


if __name__ == "__main__":
    main()
