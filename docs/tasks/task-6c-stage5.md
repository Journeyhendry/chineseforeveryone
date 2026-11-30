# Task 6c stage 5 — Adegan kalimat/dialog di Tahap 0

Bagian dari `docs/tasks/task-6c.md`. Model: Opus (pelaksana), kalimat/dialog baru dinilai pemeriksa kedua Sonnet.

## Tujuan
Bagian "Ungkapan kelas" (angka 1–10 + salam) dan "Radikal" di Tahap 0 memakai adegan bergambar yang sama dengan kenalan kata
(kalimat/dialog diputar baris demi baris, balon muncul satu per satu). Bagian pinyin, nada, perubahan nada, dan coretan tetap memakai peraga yang ada.

## Scope
1. **Angka 1–10** (semua kata HSK 1, semua sudah punya adegan stage 2/4): tiap ubin angka bisa membuka adegan kata itu (pakai komponen `WordScene` yang sudah ada, data kalimat dari `word-sentences.json`).
2. **Salam (10)**: 6 sudah kata HSK 1 (你好 谢谢 不客气 对不起 没关系 再见) → pakai adegan kata itu. 4 bukan entri kata (您好 你们好 老师好 早上好) → **4 adegan baru** dengan dialog pendek 2–3 baris (hanya kata HSK 1, kata luar ≤ 1 per baris dan dicatat), sistem rakit yang sama (`scenes.json` → `npm run build:scenes`, tokoh Keluarga Xiǎo/pendukung), balon = teks dialog.
3. **Radikal (14)**: tiap radikal punya 1 "contoh dalam kalimat": adegan kata HSK 1 yang memuat huruf contoh (huruf tunggal bukan kata → pakai kata gabungan HSK 1 yang memuatnya, mis. 妈 → 妈妈, 校 → 学校). Huruf contoh disorot di kalimat.
4. Data tautan disimpan di **file terpisah** `data/basics/scene-links.json` (jangan ubah isi `basics.json` yang sedang disentuh task 4c), dicocokkan lewat `audioId`/huruf, dengan tes bahwa semua tautan menunjuk adegan + kalimat yang ada.
5. Teks UI baru di `src/i18n/id.json` dan `en.json`.

## Di luar scope
Audio file untuk kalimat/dialog baru (stage 3, menunggu 4c; sementara suara perangkat seperti stage 2). Mengubah peraga pinyin/nada/coretan. Mengubah suara Tahap 0 (task 4c).

## Kriteria lolos
- 10/10 angka, 10/10 salam, 14/14 radikal punya adegan yang bisa dibuka & diputar; cek otomatis di tes/`check:visuals`.
- 4 adegan salam baru: balon = teks dialog, ekor ke pembicara, balon tidak menutupi wajah (cek otomatis yang sudah ada); dialog dinilai ≥ 4 oleh pemeriksa kedua.
- Keyboard (Tab ke tombol buka, Enter/Spasi memutar), kurangi gerak = diam & balon penuh, axe 0 pelanggaran terang & gelap, tanpa scroll samping 375 px & 1920 px.
- Halaman awal tidak bertambah berat berarti (adegan dimuat hanya saat dibuka).
- `npm ci`, typecheck, lint, test, `check:data`, `check:visuals`, build, deploy lolos.

## Hasil penilaian pemeriksa kedua (Sonnet, 2026-11-30)
Ronde 1: 您好 / 你们好 / 早上好 nilai kewajaran 3 (apel di pasar tidak dibeli "两个"; pelayan biasa bilang 几位; di rumah cukup 早). Ronde 2 setelah diperbaiki:
| Dialog | Kewajaran | Kejelasan | Alur |
|---|---|---|---|
| 您好 (您好！您要什么？ / 我要苹果。) | 4 | 4 | 5 |
| 你们好 (你们好！几位？ / 四个人。) — 位 di luar HSK 1 | 4 | 5 | 5 |
| 老师好 (老师好！ / 同学们好！请坐。) | 5 | 4 | 5 |
| 早上好 (妈妈，早上好！ / 早！吃早饭吧！) | 4 | 5 | 5 |
