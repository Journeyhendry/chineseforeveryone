# RELEASE v1.0.0 — Laporan Pra-Rilis Xué Mandarin

Status: **SIAP UJI DENGAR RONDE 6 & UNGGAH** (tanggal pemeriksaan: 2026-12-15). Tag `v1.0.0` dibuat setelah pemilik login GitHub, mendorong `main`, dan mengirim hasil uji dengar **Ronde 6** (`public/samples-tone.html#ronde6`).

---

## 1. Ringkasan Kelengkapan Fitur v1

- **Tahap 0 · Dasar sebelum HSK 1:**
  - Pinyin: 23 bunyi awal (cara baca guru + contoh kata + mode pelan) & 35 bunyi akhir (+7 tambahan), tabel interaktif 401 suku kata (9 `checkerWeak` bertanda `?`, 10 `suspect` disembunyikan, mode kelompok & matriks + pencarian), latihan **Dengar & ulangi**, **Pasangan pembeda bunyi** (hembusan, lidah datar vs ditekuk, `-n/-ng`, vokal mirip) + mini-kuis dengar, vokal utama (`ui`/`iu`/`un`), aturan letak tanda nada, akhiran `-r` (儿化), diagram SVG bentuk mulut `ü`.
  - Nada: 4 nada + nada ringan + 4 set kontras + **Pasangan nada 2 suku kata (20 kombinasi)** termasuk setengah nada 3, nada ringan setelah tiap nada, dan latihan tebak pasangan.
  - Perubahan nada (`3+3`, `不`, `一` + catatan `一个`), 8 coretan dasar + aturan urutan (Hanzi Writer offline), 14 radikal + susunan huruf, angka 1–10 & salam dasar (dengan tautan adegan dialog).
  - Latihan per bagian & ujian kelulusan Tahap 0.
- **HSK 1 (300 kata silabus 2025, 21 unit):**
  - Peta jalur berliku ala Duolingo (83 pelajaran kecil 3–4 kata, bintang 1–3, gulir otomatis ke posisi aktif + tombol "Lihat di peta"), ujian unit acak, tes loncat, ujian kelulusan level HSK 1 + lencana SVG.
  - 300 adegan ilustrasi SVG Keluarga Xiǎo dengan balon bicara kalimat/dialog per baris, animasi coretan Hanzi Writer offline, efek suara umpan balik (mematuhi pengaturan `soundEffects`), ulangan harian Leitner 5 kotak, 4 mini-game, kamus penuh, halaman Sumber, mode gelap, dan antarmuka ID/EN.

---

## 2. Hasil Pemeriksaan Otomatis

| Pemeriksaan | Perintah | Hasil |
|---|---|---|
| Tipe TypeScript | `npm run typecheck` | Lolos (0 galat) |
| Linter (`oxlint`) | `npm run lint` | Lolos (0 warning, 0 error, 207 berkas) |
| Integritas data & tautan | `npm run check:data` | Lolos (`OK: all ids and links are fine`, 300 kata, 411 suku kata, 1.779 + 283 soal) |
| Tes unit & deterministik | `npm test` | Lolos (48 berkas tes, 1.796 tes lulus, 0 gagal) |
| Build produksi | `npm run build` | Lolos (`dist/assets/index-*.js` 320,18 kB / 97,68 kB gzip; `syllables` dimuat terpisah 5,81 kB gzip) |
| Izin sumber (tanpa video/audio asli) | `git ls-files "*.mp4" "*.wav" "*.m4a" "*chinesefor*" "*alimimi*" "*littlefox*"` | Lolos (hanya `data/reference/chinesefor-us.json`, 0 audio/video referensi) |

---

## 3. Hasil Audit Browser & Aksesibilitas (`axe-core` Sungguhan)

Diperiksa pada build produksi (`npm run preview`) menggunakan Chromium headless + **`axe-core`** (`wcag2a`, `wcag2aa`, `wcag21aa`, `best-practice`) di **11 rute utama** (`#/belajar`, `#/belajar/dasar`, `#/belajar/dasar/pinyin`, `#/belajar/dasar/nada`, `#/belajar/dasar/perubahan-nada`, `#/belajar/unit/u01`, `#/belajar/unit/u01/pelajaran/1`, `#/kamus`, `#/progres`, `#/pengaturan`, `samples-tone.html#ronde6`):

- **Total pemeriksaan:** 42 kombinasi (mode terang & gelap × 375 px & 1366 px, plus cek 1920 px di peta).
- **Pelanggaran `axe-core`:** **0** (menutup catatan Task 11 stage E).
- **Horizontal overflow (`scrollWidth > innerWidth`):** **0 px** di semua ukuran layar (termasuk tampilan "Matriks penuh" tabel suku kata di 375 px yang menggulir di dalam wadahnya sendiri).
- **Galat konsol / jaringan 404:** **0**.
- **Halaman Ronde 6 (`samples-tone.html#ronde6`):** 35 kotak (Bagian A: 4, Bagian B: 17, Bagian C: 14), **59/59** tautan berkas audio diverifikasi mengembalikan respons berhasil, tombol "Salin" berfungsi normal.

---

## 4. Langkah Penutupan Menuju Tag `v1.0.0`

1. Pemilik login GitHub (`gh auth login`) lalu dorong `main` (`git push origin main`) dan pastikan workflow deploy GitHub Pages hijau.
2. Pemilik membuka `https://journeyhendry.github.io/chineseforeveryone/samples-tone.html#ronde6`, mendengar butir yang diinginkan (termasuk Bagian C untuk suara B2 yang terpasang), lalu mengirim teks hasilnya.
3. Pasang pilihan pemilik dari Ronde 6, jalankan ulang cek penuh, centang **Task 10** di `docs/PROGRESS.md`, dan tandai rilis `git tag v1.0.0`.
