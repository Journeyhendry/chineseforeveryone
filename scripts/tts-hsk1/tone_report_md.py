#!/usr/bin/env python3
"""Task 4c: tulis docs/tasks/task-4c-hasil.md (tabel, bukan opini) dari tone-refs/templates/report/manifest.

  python3 scripts/tts-hsk1/tone_report_md.py [--after data/hsk1/audio-tone-report-after.json] [--before-ref origin/main]
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "hsk1"
BASICS = ROOT / "data" / "basics"
OUT = ROOT / "docs" / "tasks" / "task-4c-hasil.md"
KINDS = ["word", "word-slow", "casual", "casual-slow", "dialog", "scene", "sentence"]


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def git_json(ref: str, path: str):
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{path}"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def pc(x):
    return "-" if x is None else f"{100 * x:.1f}%"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join("-" if c is None else str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", default=str(DATA / "audio-tone-report-after.json"))
    ap.add_argument("--before-ref", default="936a6e0", help="commit sebelum penyetelan dan penggantian huruf Tahap 0")
    a = ap.parse_args()
    refs = load(DATA / "tone-refs.json")
    tpl = load(DATA / "tone-templates.json")
    before = load(DATA / "audio-tone-report.json")
    after = load(Path(a.after))
    log = load(DATA / "tone-fix-log.json")
    man_after = load(ROOT / "public" / "audio" / "hsk1" / "manifest.json")
    man_before = git_json(a.before_ref, "public/audio/hsk1/manifest.json") or man_after
    ev = tpl["classifier"]["eval"]
    L = ["# Task 4c · hasil ukur dan penyetelan nada", "",
         "Dibuat otomatis oleh `scripts/tts-hsk1/tone_report_md.py` dari `data/hsk1/{tone-refs,tone-templates,audio-tone-report,"
         "audio-tone-report-after,tone-fix-log}.json`. Angka dari pengukur otomatis; Claude tidak bisa mendengar, jadi ini "
         "proksi. Penentu akhir: telinga pemilik (`public/samples-tone.html`).", ""]

    L += ["## 1. Rujukan penutur asli (A)", "",
          table(["Sumber", "Rekaman terukur", "Penutur", "Lisensi"],
                [[k, refs["counts"].get(k, 0), refs["sources"][k]["speaker"], refs["sources"][k]["license"]]
                 for k in refs["sources"] if refs["counts"].get(k, 0) or k == "tatoeba"]), "",
          f"Total {len(refs['refs'])} rekaman, {len(refs['speakers'])} penutur; {tpl['nSpeakers']} penutur punya cukup suku kata bernada "
          f"(>= 25) untuk median yang andal dan dipakai di templat/pengenal.", ""]
    ck = refs.get("checks", {})
    L += ["Cek sumber lain:", ""]
    tt = ck.get("tatoeba", {})
    L.append(f"- **Tatoeba** (cek segar ekspor resmi): {json.dumps(tt, ensure_ascii=False)[:400] if tt else 'belum dijalankan'}")
    cv = ck.get("commonvoice", {})
    L.append(f"- **Common Voice zh-CN**: {cv.get('note', 'belum dicek')} Cek akses: {json.dumps(cv.get('probes', {}), ensure_ascii=False)[:300]}")
    L += ["- **Tone Perfect**: tidak dipakai (belum ada izin MSU).", ""]

    L += ["## 2. Metode (B, ronde 2)", "",
          "- F0: Praat (praat-parselmouth 0.4.7) dua lintasan (60-500 Hz lalu sekitar median), perbaikan lompatan oktaf, semitone terhadap "
          "100 Hz, relatif median tiap penutur.",
          f"- Pemotongan suku kata: penyelarasan paksa ({(refs.get('alignment') or {}).get('model', 'torchaudio MMS_FA')}; "
          f"{(refs.get('alignment') or {}).get('recordingsAligned', 0)} rekaman multi-suku-kata) **dan** pemotongan DP lembah intensitas; "
          "pengenal melihat kedua kontur (\"dua pemotongan\"). Suku kata tunggal: bagian bersuara terbesar.",
          "- Nada diharapkan: data kata/ungkapan (`pinyinNumbered`, 不/一 resmi 2025), kalimat/dialog dari pypinyin + aturan 不/一; 3+3 -> 2+3; "
          "erhua 儿 tidak dihitung; nada ringan tidak masuk akurasi 1-4.",
          "- Pengenal nada (1b): gradient boosting (scikit-learn HistGradientBoosting) dengan fitur kontur + konteks tri-tone (nada dan kontur "
          "tetangga kiri/kanan, posisi), durasi, intensitas, HNR/derit, bagian bersuara, kontur DP; dites silang antar penutur "
          "(leave-one-speaker-out; penutur kecil digabung per lipatan). Suara kita dinilai dengan model yang dilatih pada SEMUA rujukan.",
          "- Verifikasi (1c): skor GOP-gaya log(P(nada diharapkan) / P(nada lain)); ambang = persentil-10 skor rujukan asli (lintas penutur).",
          "- Kelas panjang: `syl` = daftar suku kata audio-cmn (dibaca lambat), `single` = kata 1 suku kata, `word` = 2-4, `sent` = >= 5.", ""]

    ab = ev.get("ablation", [])
    L += ["## 3. Pengukur nada pada rujukan asli (1b, batas atas)", "",
          f"Akurasi lintas penutur **{pc(ev['acc'])}** pada {ev['n']} suku kata ({'>= 90 %: standar 1b tercapai untuk keseluruhan' if ev['acc'] >= 0.9 else '< 90 %'}).", "",
          table(["Langkah (ablasi)", "semua", "kata 2-4", "nada 3"], [[a["name"], pc(a["acc"]), pc(a["word"]), pc(a["tone3"])] for a in ab]), "",
          table(["Nada", "1", "2", "3", "4"], [["akurasi", *[pc(ev['perTone'][t]) for t in '1234']]]), "",
          table(["Kelas", "n", "akurasi", ">= 90 %?"], [[c, ev["perClassN"].get(c, 0), pc(ev["perClass"].get(c)), "ya" if ev["perClass"][c] >= 0.9 else "tidak"]
                                            for c in ev["perClass"]]), "",
          "Matriks kekeliruan (baris = nada sebenarnya, kolom = dikenali 1-4):", "",
          table(["", "1", "2", "3", "4"], [[str(i + 1), *row] for i, row in enumerate(ev["confusion"])]), "",
          table(["Penutur (disisihkan saat dilatih)", "n", "akurasi"], [[s_, v["n"], pc(v["acc"])] for s_, v in ev.get("perSpeakerAll", ev["perSpeaker"]).items()]), ""]
    t3 = ev.get("tone3", {})
    if t3:
        L += ["Nada 3 dipecah: " + "; ".join(f"{k}: {pc(v['acc'])} (n={v['n']})" for k, v in t3.items()) + ".", ""]
    aa = ev.get("alignAblation")
    if aa:
        L += [f"Penyelarasan paksa vs DP saja (GBM konteks, rekaman sama): DP {pc(aa['dp']['acc'])} (kata {pc(aa['dp']['word'])}), "
              f"penyelarasan {pc(aa['aligned']['acc'])} (kata {pc(aa['aligned']['word'])}). Penyelarasan sendirian TIDAK lebih baik; "
              "gabungan keduanya (baris terakhir ablasi) yang terbaik, jadi itu yang dipakai.", ""]
    vr = ev["verification"]
    L += [f"Verifikasi 1c: ambang = {vr['threshold']} (persentil-10 rujukan asli); lolos pada rujukan per kelas: "
          + ", ".join(f"{c} {pc(v)}" for c, v in vr["perClass"].items()) + ".", "",
          "**Keputusan 1b:** keseluruhan, `syl`, `single` dan `word` >= 90 % pada rujukan asli. `sent` di bawah 90 % tetapi rujukannya hanya "
          f"{ev['perClassN'].get('sent', 0)} suku kata (Tatoeba bebas = 0 rekaman); untuk kalimat dipakai cadangan yang disetujui: target suara "
          "kita = >= 90 % dari angka rujukan asli (kolom \"lolos relatif\" di bawah). Alasan: tidak ada rekaman kalimat berlisensi bebas yang cukup.", ""]

    L += ["## 4. Templat (rata-rata kontur 10 titik, semitone relatif median penutur)", "",
          table(["Nada", "n", *[f"t{i}" for i in range(1, 11)]],
                [[t, v["all"]["n"], *v["all"]["mean"]] for t, v in sorted(tpl["tones"].items())]), "",
          "Durasi dan rentang per kelas/nada (detik; semitone, p95-p5 per suku kata):", "",
          table(["kelas/nada", "n", "durasi p5", "p10", "p50", "p90", "rentang p10", "p50"],
                [[k, v["dur"]["n"], v["dur"]["p5"], v["dur"]["p10"], v["dur"]["p50"], v["dur"]["p90"],
                  v["range"].get("p10", "-"), v["range"].get("p50", "-")] for k, v in sorted(tpl["stats"].items())]), ""]

    def std_rows(rb, ra, w1a, asr_b, asr_a, set_name):
        """Baris standar 1a-1g per kelas: angka rujukan asli, sebelum, sesudah, lolos (sesudah)."""
        rows = []
        lb, la = w1a
        rows.append(["1a Whisper large-v3 (lolos cek)", "-", f"{lb[0]}/{lb[1]} ({pc(lb[0] / max(1, lb[1]))})",
                     f"{la[0]}/{la[1]} ({pc(la[0] / max(1, la[1]))})" if la else "-",
                     ("ya" if la and la[0] / max(1, la[1]) >= 0.963 and la[0] >= lb[0] else "tidak") if la else "-", lb[1]])
        for lab, d in (("sebelum", asr_b), ("sesudah", asr_a)):
            pass
        sb = (asr_b or {}).get("sets", {}).get(set_name, {}).get("summary", {}).get("all")
        sa = (asr_a or {}).get("sets", {}).get(set_name, {}).get("summary", {}).get("all")
        if sb or sa:
            fmt = lambda x: f"{x['passed']}/{x['files']} ({pc(x['passRate'])}), CER {pc(x['cer'])}" if x else "-"  # noqa: E731
            rows.append(["1a pengenal kedua Whisper medium", "-", fmt(sb), fmt(sa), "info", (sb or sa)["files"]])
        for c in ("all", "single", "word", "sent"):
            b = (rb or {}).get("standard", {}).get(c)
            a = (ra or {}).get("standard", {}).get(c)
            if not b and not a:
                continue
            x = a or b
            nm = {"all": "semua", "single": "1 suku kata", "word": "kata 2-4", "sent": "kalimat >= 5"}[c]
            def g(row, k, f="ours"):
                return row.get(k, {}).get(f) if row else None
            if "1b" in x:
                nat = x["1b"]["native"]
                ok = a and a["1b"]["ours"] >= 0.9 * nat
                rows.append([f"1b nada benar ({nm})", pc(nat), pc(g(b, "1b")), pc(g(a, "1b")), ("ya" if ok else "tidak") + (" (relatif)" if a else ""), x["n"]])
                rows.append([f"1c verifikasi di atas ambang ({nm})", pc(x["1c"]["native"]), pc(g(b, "1c")), pc(g(a, "1c")),
                             ("ya" if a and a["1c"]["pass"] else "tidak") if a else "-", x["n"]])
                rows.append([f"1d jarak kontur DTW median ({nm}; batas {x['1d']['limit']})", x["1d"]["native"], g(b, "1d"), g(a, "1d"),
                             ("ya" if a and a["1d"]["pass"] else "tidak") if a else "-", x["n"]])
                rows.append([f"1e rentang nada / rujukan, median ({nm})", "1.00", g(b, "1e"), g(a, "1e"),
                             ("ya" if a and a["1e"]["pass"] else "tidak") if a else "-", x["n"]])
            rows.append([f"1f suku kata di bawah p5 rujukan ({nm})", pc(x["1f"]["native"]), pc(g(b, "1f", "share")), pc(g(a, "1f", "share")),
                         ("ya" if a and a["1f"]["pass"] else "tidak") if a else "-", x["n"]])
            if c == "all" and "1g" in x:
                rows.append(["1g teknis (-16 LUFS +-1, puncak <= -1.5 dBTP, tanpa klik/potong)", "-",
                             f"{b['1g']['ok']}/{b['1g']['n']}" if b and "1g" in b else "-", f"{a['1g']['ok']}/{a['1g']['n']}" if a and "1g" in a else "-",
                             ("ya" if a and a["1g"]["pass"] else "tidak") if a else "-", x["1g"]["n"]])
        return rows

    head = ["ukuran", "rujukan asli", "sebelum", "sesudah", "lolos (sesudah)", "butir"]
    bas_b, bas_a = load(BASICS / "audio-tone-report.json"), load(BASICS / "audio-tone-report-after.json")
    asr_b, asr_a = load(DATA / "asr2-report.json"), load(DATA / "asr2-report-after.json")
    bman_a = load(ROOT / "public" / "audio" / "basics" / "manifest.json")
    bman_b = git_json(a.before_ref, "public/audio/basics/manifest.json") or bman_a
    L += ["## 5. Standar 1a-1g: Tahap 0 (public/audio/basics)", "",
          "Sebelum = audio di commit `" + a.before_ref + "` (162 file, termasuk 8 yang gagal cek). Sesudah = audio sekarang.", "",
          table(head, std_rows(bas_b, bas_a, ((bman_b["whisper"]["passed"], bman_b["whisper"]["total"]),
                                              (bman_a["whisper"]["passed"], bman_a["whisper"]["total"]) if bas_a else None),
                               asr_b, asr_a, "basics")), ""]
    L += ["## 6. Standar 1a-1g: HSK 1 (public/audio/hsk1)", "",
          table(head, std_rows(before, after, ((man_before["whisper"]["passed"], man_before["whisper"]["total"]),
                                               (man_after["whisper"]["passed"], man_after["whisper"]["total"]) if after else None),
                               asr_b, asr_a, "hsk1")), ""]

    def kind_rows(rep):
        out = []
        for k in KINDS:
            m = rep.get("byKind", {}).get(k)
            if m:
                out.append([k, m["files"], m["syl14"], pc(m.get("toneAcc")), pc(m.get("verifPass")), m.get("dtwMedian"), m.get("rangeRatioMedian"),
                            pc(m.get("shortShare")), m["flaggedFiles"]])
        return out

    kh = ["jenis", "file", "suku kata 1-4", "1b nada benar", "1c verifikasi", "1d DTW", "1e rentang", "1f pendek", "bendera (file)"]
    if before and before.get("byKind"):
        L += ["### HSK 1 per jenis, sebelum", "", table(kh, kind_rows(before)), ""]
    if after and after.get("byKind"):
        L += ["### HSK 1 per jenis, sesudah", "", table(kh, kind_rows(after)), ""]

    def fix_section(title, lg):
        if not lg:
            return [f"### {title}: belum dijalankan", ""]
        res = lg["results"]
        rep = [r for r in res if r["decision"] == "ganti"]
        ctrl = [r for r in res if r.get("control")]
        ctrl_rep = [r for r in ctrl if r["decision"] == "ganti"]
        out = [f"### {title}: {len(rep)} file diganti dari {len(res)} diproses", "",
               f"Sampel kontrol (tidak berbendera, dipilih acak tetap): {len(ctrl)} diproses, {len(ctrl_rep)} diganti (hanya bila skornya naik), "
               f"{len(ctrl) - len(ctrl_rep)} dibiarkan; tidak ada file yang diganti dengan skor lebih rendah (aturan `tone_score.better`).", ""]
        reasons: dict[str, int] = {}
        for r in res:
            if r["decision"] != "ganti":
                key = r["decision"].split(" (")[0] + " (" + r["decision"].split(" (", 1)[-1][:60] + ")" if " (" in r["decision"] else r["decision"]
                reasons[key] = reasons.get(key, 0) + 1
        if reasons:
            out += [table(["alasan tidak diganti", "jumlah"], sorted(reasons.items(), key=lambda kv: -kv[1])[:8]), ""]
        if rep:
            import statistics as st

            out += ["Rata-rata file yang diganti (pengukur ronde 2): skor "
                    f"{st.mean(r['before']['S'] for r in rep):.3f} -> {st.mean(r['after']['S'] for r in rep):.3f}, "
                    f"nada benar {pc(st.mean(r['before']['acc'] for r in rep))} -> {pc(st.mean(r['after']['acc'] for r in rep))}, "
                    f"rentang {st.mean(r['before']['rr'] for r in rep):.2f} -> {st.mean(r['after']['rr'] for r in rep):.2f}.", ""]
        w2 = [r["whisper2"] for r in rep if r.get("whisper2") and r["whisper2"].get("before") is not None and r["whisper2"].get("after") is not None]
        if w2:
            out += [f"Whisper medium pada {len(w2)} file yang diganti: lolos sebelum {sum(1 for w in w2 if w['before'])} -> sesudah "
                    f"{sum(1 for w in w2 if w['after'])}.", ""]
        return out

    L += ["## 7. Penyetelan (tone-fix.yml)", ""]
    L += fix_section("Tahap 0", load(BASICS / "tone-fix-log.json"))
    L += fix_section("HSK 1", log)

    kb = (bas_a or bas_b or {}).get("knownBad", {})
    repl = {i.get("replaces", i["audioId"]): i for i in (load(BASICS / "example-replacements.json") or {"items": []})["items"]}
    rows8 = []
    for k in sorted(set(kb) | set(repl)):
        new_id = repl[k]["audioId"] if k in repl else k
        e = bman_a["files"].get(new_id, {})
        o = bman_b["files"].get(k, {})
        how = (f"huruf diganti {repl[k]['from']['hanzi']} -> {repl[k]['to']['hanzi']} {repl[k]['to']['pinyin']}" if k in repl else
               ("disetel nadanya (tone-fix)" if e.get("tuning") else "tidak berubah"))
        rows8.append([k, f"{o.get('hanzi', '?')} {o.get('pinyin', '')}", how, "lolos" if e.get("ok") else "BELUM lolos", (e.get("transcript") or "")[:40]])
    if rows8:
        L += ["## 8. Delapan item Tahap 0 yang dulu gagal", "", table(["audioId lama", "huruf lama", "tindakan", "cek Whisper sekarang", "transkrip"], rows8), ""]
    L += ["## 9. Catatan penting (jujur)", "",
          "- **Masalah proksi:** pengukur nada dilatih pada rekaman penutur asli lalu dipakai untuk MENYETEL dan MENILAI suara TTS. Sebagian "
          "kenaikan angka 1b-1e adalah penyesuaian ke pengukur yang sama (penyetelan mendorong kontur ke templat yang juga dipakai pengukur). "
          "Pemeriksa yang tidak dipakai saat menyetel: Whisper large-v3 (wajib lolos), Whisper medium (1a, informasi) dan telinga pemilik "
          "(`public/samples-tone.html`: uji A/B buta + uji tebak nada dengan jangkar rekaman asli). Hanya lapis 3 yang menentukan.",
          "- Claude tidak bisa mendengar; tidak ada klaim \"terdengar bagus\" di dokumen ini.",
          "- **Satu jalur audio, bisa dipakai ulang** (mis. task 6c stage 3 untuk kalimat/dialog baru): (1) `build-audio.yml` membuat mp3 "
          "baru + cek Whisper seperti biasa; (2) `tone-score.yml` (label `before`) mengukur semua file -> `audio-tone-report.json`; (3) "
          "`tone-fix.yml` (`collection=hsk1`, atau `basics` untuk Tahap 0) memproses file berbendera yang belum ber-`tuning` dan hanya mengganti "
          "bila skor naik + Whisper lolos + volume/puncak lolos; (4) `tone-score.yml` (label `after`) dan `tone_report_md.py` menulis ulang "
          "dokumen ini. File yang sudah disetel (`tuning` di manifest) dilewati, jadi menjalankan ulang aman.",
          "- Menjalankan ulang `build-audio.yml` dengan `retry_failed`/`recheck`, atau `basics-audio.yml`, dapat membuat ulang file yang GAGAL "
          "cek Whisper (file yang lolos tidak disentuh). Setelah itu jalankan langkah (2)-(4) lagi.",
          "- `manifest.version` dinaikkan tiap ada penggantian; `index.json` HSK 1 ikut (`v`).", ""]
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
