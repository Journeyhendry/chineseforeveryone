#!/usr/bin/env python3
"""Task 0c stage B2: tulis bagian 9 "Ronde 6" di public/samples-tone.html (antara penanda ronde6:mulai / ronde6:selesai).

Bentuk sama dengan bagian 8 (Ronde 5): tiap kotak Sekarang / Baru. Kotak hanya punya "Baru" bila file kandidatnya ada di manifest
dan lolos gerbang (ok); kalau tidak, kotak berisi "Sekarang" + pertanyaan "Terdengar benar?". Tidak ada file yang dipasang dari sini.
Bisa diulang (hasil sama bila manifest sama):  python scripts/tts-basics/b2_page.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts" / "tts"))

import b2_data  # noqa: E402

try:
    import b2  # noqa: E402
    import measure_b2 as mb  # noqa: E402
except ImportError:  # lingkungan lokal tanpa parselmouth: pakai angka tersimpan di manifest
    b2 = None
    mb = None

PAGE = ROOT / "public" / "samples-tone.html"
AUDIO = ROOT / "public" / "audio" / "basics"
MARK_A, MARK_B = "<!-- ronde6:mulai -->", "<!-- ronde6:selesai -->"

# (kunci kotak, id lama di situs, id kandidat, keterangan)
BOXES_A = [  # versi baru file yang dulu disetujui pemilik
    ("py-r-j", "py-r-j", "b2-py-r-j", "bunyi huruf j (cara baca): desis j"),
    ("py-r-zh", "py-r-zh", "b2-py-r-zh", "bunyi huruf zh (cara baca): desis zh"),
    ("tn2-tang3", "tn2-tang3", "b2-tn2-tang3", "contoh ajar nada 3: hembusan t"),
    ("rd-ji1-673a", "rd-ji1-673a", "b2-rd-ji1-673a", "kata 机 di radikal: tanpa bunyi tambahan, desis j"),
]
BOXES_B = [  # 10 butir "cukup didengar"
    ("ph-zaoshanghao", "ph-zaoshanghao", "b2-ph-zaoshanghao", "apakah 早 terdengar rendah?"),
    ("ph-n1", "ph-n1", "b2-ph-n1", "apakah 一 / 衣 terdengar datar tinggi (juga di soal nada dan aturan 一)?"),
    ("tn-yi3", "tn-yi3", "tn3-yi3", "椅 di soal: nada 3 (contoh ajar yang sudah baik)"),
    ("tn-n-haoma", "tn-n-haoma", "b2-tn-n-haoma", "apakah 吗 terdengar ringan?"),
    ("sd-buyao", "sd-buyao", "b2-sd-buyao", "apakah 不 terdengar naik (bú)?"),
    ("tn-ba2", "tn-ba2", "tn4-ba2", "拔 di soal: nada 2 lebih jelas naik"),
    ("rd-mang2-5fd9", "rd-mang2-5fd9", "py-r3-f-ang", "忙 di radikal: suara bunyi akhir yang sudah dipasang"),
    ("sd-yinian", "sd-yinian", "b2-sd-yinian", "apakah 年 terdengar naik?"),
    ("py-f-ve", "py-f-ve", "b2-py-f-ve", "月: nada 4 turun tegas (bukan naik dulu)"),
    ("rd-xie4-8c22", "rd-xie4-8c22", "b2-rd-xie4-8c22", "谢: nada 4 turun tegas"),
    ("rd-zhu4-4f4f", "rd-zhu4-4f4f", "b2-rd-zhu4-4f4f", "住: nada 4 turun tegas"),
    ("rd-han4-6c49", "rd-han4-6c49", None, "汉: nada 4 turun tegas (file ini sudah dipasang bila lolos)"),
    ("py-i-s", "py-i-s", "b2-py-i-s", "思 (contoh): desis s"),
    ("py-r-s", "py-r-s", "b2-py-r-s", "思 (cara baca): desis s"),
    ("py-r-sh", "py-r-sh", "b2-py-r-sh", "诗 (cara baca): desis sh"),
    ("ph-n4", "ph-n4", "b2-ph-n4", "四: desis s"),
    ("rd-shuo1-8bf4", "rd-shuo1-8bf4", "b2-rd-shuo1-8bf4", "说: desis sh"),
]
BOXES_C = [  # 10 suara baru B2 + 4 penukaran yang dipasang otomatis (file lama terbukti salah angka; bisa dikembalikan bila tidak cocok)
    ("pasang-py-i-b", "py-i-b", "b2-py-i-b", "八 (huruf b & angka 8): dengung sebelum b dibuang"),
    ("pasang-py-i-m", "py-i-m", "b2-py-i-m", "摸 (huruf m): diperpanjang sesuai rujukan"),
    ("pasang-py-f-en", "py-f-en", "b2-py-f-en", "很 (akhiran en): bunyi tambahan sebelum konsonan dibuang"),
    ("pasang-rd-chi1-5403", "rd-chi1-5403", "b2-rd-chi1-5403", "吃 (radikal 口): bunyi tambahan dibuang, desis ch diperjelas"),
    ("pasang-rd-cha2-8336", "rd-cha2-8336", "b2-rd-cha2-8336", "茶 (radikal 艹): bunyi tambahan dibuang, desis ch diperjelas"),
    ("pasang-rd-han4-6c49", "rd-han4-6c49", "b2-rd-han4-6c49", "汉 (radikal 氵): bunyi tambahan dibuang, nada 4 tegas"),
    ("pasang-rd-dao4-9053", "rd-dao4-9053", "b2-rd-dao4-9053", "到 (radikal 辶): dengung sebelum d dibuang"),
    ("pasang-rd-zhao3-627e", "rd-zhao3-627e", "b2-rd-zhao3-627e", "找 (radikal 扌): bunyi tambahan dibuang, desis zh diperjelas"),
    ("pasang-cp-nan2", "cp-nan2", "b2-cp-nan2", "男 (susunan huruf): nada 2 naik lebih tegas"),
    ("pasang-tn-tang3", "tn-tang3", "b2-tn-tang3", "躺 (soal nada 3): hembusan t diperjelas"),
    ("tukar-ph-nihao", "ph-nihao", "sd-nihao", "你好 (salam): ditukar ke rekaman perubahan nada (你 naik ní)"),
    ("tukar-tn-ba1", "tn-ba1", "tn4-ba1", "八 (soal nada 1): ditukar ke contoh ajar tanpa dengung b"),
    ("tukar-tn-ba3", "tn-ba3", "tn4-ba3", "把 (soal nada 3): ditukar ke contoh ajar tanpa dengung b"),
    ("tukar-tn-ba4", "tn-ba4", "tn3-ba4", "爸 (soal nada 4): ditukar ke contoh ajar tanpa dengung b"),
]


def site_ids() -> set[str]:
    d = json.loads((ROOT / "data" / "basics" / "basics.json").read_text(encoding="utf-8"))
    d.pop("review", None)
    return set(b2_data.nodes(d))


def human(m: dict, key: str) -> str | None:
    v = m.get(key)
    return None if v is None else str(v)


def numbers(old: dict | None, new: dict | None, ini: str) -> str:
    """Kalimat angka (sekarang -> baru) untuk keterangan kotak."""
    if not old:
        return ""
    parts = []

    def pair(label, key, unit, fmt="{:.0f}"):
        a, b = old.get(key), (new or {}).get(key)
        if a is None:
            return
        s = f"{label}: sekarang {fmt.format(a)}{unit}"
        if new is not None and b is not None:
            s += f", baru {fmt.format(b)}{unit}"
        parts.append(s)

    if ini:
        pair("hembusan/desis", "fric", " ms")
        pair("bunyi bersuara sebelum konsonan", "extra", " ms")
    pair("panjang", "total", " dtk", "{:.2f}")
    for lab, k in (("nada naik", "c_rise"), ("nada turun", "c_dropToEnd"), ("naik dulu", "c_earlyRise")):
        if old.get(k) is not None and old.get(k) >= 2:
            pair(lab, k, " st", "{:.1f}")
    return ". ".join(parts) + ("." if parts else "")


def card(key: str, hanzi: str, pinyin: str, now_id: str, new_id: str | None, note: str, nums: str, *, installed: bool = False) -> str:
    if installed and new_id:
        choices = [("baru", "Terpasang (baru) lebih baik"), ("sekarang", "Kembalikan ke lama"), ("sama", "Sama saja"), ("aneh", "Dua-duanya aneh")]
        btns = (f'<button type="button" class="c6play" data-src="audio/basics/{now_id}.mp3">▶ Lama</button>'
                f'<button type="button" class="c6play after" data-src="audio/basics/{new_id}.mp3">▶ Terpasang (baru)</button>')
    else:
        choices = ([("baru", "Baru lebih baik"), ("sekarang", "Sekarang lebih baik"), ("sama", "Sama saja"), ("aneh", "Dua-duanya aneh")]
                   if new_id else [("ya", "Ya, terdengar benar"), ("tidak", "Tidak, terdengar aneh")])
        btns = f'<button type="button" class="c6play" data-src="audio/basics/{now_id}.mp3">▶ Sekarang</button>'
        if new_id:
            btns += f'<button type="button" class="c6play after" data-src="audio/basics/{new_id}.mp3">▶ Baru</button>'
    ch = "".join(f'<button type="button" data-p="{p}" aria-pressed="false">{t}</button>' for p, t in choices)
    q = "" if new_id else '<p class="small">Belum ada versi baru yang lolos pemeriksaan mesin. Dengarkan saja: apakah suara ini terdengar benar?</p>'
    return (f'<article class="card c6card" data-id="{key}"><div class="title"><span class="hz" lang="zh-CN">{hanzi}</span>'
            f'<span>{pinyin}</span></div><p class="small">{note}</p><div class="btns">{btns}</div>{q}'
            f'{f"<p class=small>{nums}</p>" if nums else ""}'
            f'<div class="choices" role="group" aria-label="Pilih: {key}">{ch}</div></article>')


SCRIPT = """<script>
(function(){
var root=document.getElementById('tc6');if(!root){return;}var cur=null;
function play(src){if(cur){cur.pause();}cur=new Audio(src);cur.play().catch(function(){});}
root.querySelectorAll('button.c6play').forEach(function(btn){btn.addEventListener('click',function(){play(btn.getAttribute('data-src'));});});
var picks={};var ta=document.getElementById('tc6-text');var sum=document.getElementById('tc6-sum');
var cards=root.querySelectorAll('.c6card');
function update(){var s={baru:0,sekarang:0,sama:0,aneh:0,ya:0,tidak:0};Object.keys(picks).forEach(function(k){s[picks[k]]++;});
var done=Object.keys(picks).length;
sum.textContent='Sudah dipilih '+done+' dari '+cards.length+'.';
var rinci=[];cards.forEach(function(c){var id=c.getAttribute('data-id');if(picks[id]){rinci.push(id+'='+picks[id]);}});
ta.value='Uji ronde 6 (samples-tone.html bagian 9), '+new Date().toISOString().slice(0,10)+'\\n'+cards.length+' butir: baru '+s.baru+', sekarang '+s.sekarang+', sama '+s.sama+', dua-duanya aneh '+s.aneh+', benar '+s.ya+', aneh '+s.tidak+', belum '+(cards.length-done)+'\\n'+rinci.join(', ');}
cards.forEach(function(c){var id=c.getAttribute('data-id');c.querySelectorAll('button[data-p]').forEach(function(btn){btn.addEventListener('click',function(){picks[id]=btn.getAttribute('data-p');
c.querySelectorAll('button[data-p]').forEach(function(b){b.setAttribute('aria-pressed',b===btn?'true':'false');});update();});});});
document.getElementById('tc6-copy').addEventListener('click',function(ev){ta.select();try{navigator.clipboard.writeText(ta.value);}catch(e){document.execCommand('copy');}ev.target.textContent='Tersalin';});
update();
})();
</script>"""


def build() -> str:
    man = json.loads((AUDIO / "manifest.json").read_text(encoding="utf-8"))["files"]
    site = site_ids()
    review = {r["audioId"]: r for r in json.loads((ROOT / "data" / "basics" / "basics.json").read_text(encoding="utf-8"))["review"]["b2"]}
    from_site = b2_data.nodes({k: v for k, v in json.loads((ROOT / "data" / "basics" / "basics.json").read_text(encoding="utf-8")).items()
                               if k != "review"})

    def now_of(old_id: str) -> str:
        b = f"b2-{old_id}"
        return b if b in site else old_id

    def usable(aid: str | None) -> bool:
        if not aid:
            return False
        f = man.get(aid)
        return bool(f and (AUDIO / f["path"]).exists() and (f.get("ok") or not aid.startswith("b2-")) and
                    (not aid.startswith("b2-") or f.get("ok")))

    def measure_pair(now: str, new_id: str | None, ok_new: bool, hanzi: str, pinyin: str) -> str:
        if len(re.findall(r"[㐀-鿿]", hanzi)) != 1:
            return ""
        ini = ""
        if b2 is not None:
            try:
                ini = b2.sh.split_pinyin(pinyin)[0]
            except Exception:  # noqa: BLE001
                ini = ""
        else:
            m = re.match(r"^(zh|ch|sh|[bpmfdtnlgkhjqxrzcsyw])", pinyin.lower())
            ini = m.group(1) if m else ""
        if mb is not None and (AUDIO / f"{now}.mp3").exists():
            try:
                spec = mb.spec_for(now, hanzi, pinyin)
                mo = mb.measure_file(AUDIO / f"{now}.mp3", spec, lufs=False)
                mn = mb.measure_file(AUDIO / f"{new_id}.mp3", spec, lufs=False) if ok_new and new_id else None
                return numbers(mo, mn, ini)
            except ImportError:
                pass
        # Fallback tanpa parselmouth: ambil angka before/after dari manifest (b2.*)
        meta_new = man.get(new_id or "", {}).get("b2") or {}
        meta_now = man.get(now, {}).get("b2") or {}
        mo = meta_new.get("before") or meta_now.get("after") or meta_now.get("before")
        mn = meta_new.get("after") if ok_new else None
        return numbers(mo, mn, ini)

    def render(boxes, *, installed: bool = False) -> tuple[str, int, int]:
        html, n_new = "", 0
        for key, old_id, new_id, note in boxes:
            now = old_id if installed else now_of(old_id)
            node = from_site.get(old_id) or from_site.get(now) or (from_site.get(new_id) if new_id else None)
            if node:
                hanzi, pinyin = node[0]["hanzi"], node[0]["pinyin"]
            else:
                meta = man.get(new_id or "") or man.get(old_id) or {}
                hanzi, pinyin = meta.get("hanzi", "?"), meta.get("pinyin", "?")
            ok_new = usable(new_id) and new_id != now
            nums = measure_pair(now, new_id, ok_new, hanzi, pinyin)
            html += card(key, hanzi, pinyin, now, new_id if ok_new else None, note, nums, installed=installed)
            n_new += 1 if ok_new else 0
        return html, len(boxes), n_new

    ha, na, newa = render(BOXES_A)
    hb, nb, newb = render(BOXES_B)
    hc, nc, _newc = render(BOXES_C, installed=True)
    return (f'{MARK_A}\n<h2 id="ronde6">9. Ronde 6</h2>\n'
            '<div class="box howto"><p><strong>Ini bagian baru (task 0c stage B2).</strong> Bagian 1-8 di atas tidak berubah. '
            'Situs belum memakai file "Baru" di bagian A dan B; Anda memutuskan. Untuk bagian C, suara baru sudah dipasang karena '
            'file lamanya terbukti salah angka — tetap Anda dengar supaya bisa dikembalikan kalau ada yang tidak cocok.</p>'
            '<p>Pilih satu per kotak, boleh tidak semua. Kotak yang hanya punya <strong>Sekarang</strong> belum punya versi baru yang '
            'lolos pemeriksaan mesin: cukup jawab apakah suaranya terdengar benar. Di akhir, salin teks hasil dan kirim ke sesi obrolan.</p></div>\n'
            f'<div id="tc6">\n<h3>A. Versi baru file yang dulu Anda setujui ({na}; {newa} punya versi baru)</h3>\n<div class="grid2">{ha}</div>\n'
            f'<h3>B. Butir yang cukup didengar ({nb}; {newb} punya versi baru)</h3>\n<div class="grid2">{hb}</div>\n'
            f'<h3>C. Suara B2 yang sudah terpasang — cek apakah cocok atau kembalikan ({nc})</h3>\n<div class="grid2">{hc}</div>\n'
            '<div class="box"><p class="res" id="tc6-sum" aria-live="polite"></p><label for="tc6-text">Teks hasil (salin dan kirim ke sesi obrolan):</label>\n'
            '<textarea id="tc6-text" readonly></textarea><div class="btns"><button type="button" class="primary" id="tc6-copy">Salin</button></div></div>\n'
            f'</div>\n{SCRIPT}\n{MARK_B}')


def main() -> int:
    page = PAGE.read_text(encoding="utf-8")
    section = build()
    if MARK_A in page:
        a, b = page.index(MARK_A), page.index(MARK_B) + len(MARK_B)
        page = page[:a] + section + page[b:]
    else:
        anchor = "<!-- ronde5:selesai -->"
        page = page.replace(anchor, anchor + "\n" + section, 1)
    nav_old = '<a href="#ronde5">8. Ronde 5</a>'
    if '#ronde6' not in page:
        page = page.replace(nav_old, nav_old + '<a href="#ronde6">9. Ronde 6</a>', 1)
    PAGE.write_text(page, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
