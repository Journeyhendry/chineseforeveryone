# Standar Kualitas Audio v2 — Xué Mandarin

Dokumen ini menetapkan standar resmi produksi, perbaikan, dan pemeriksaan audio Xué Mandarin hasil FGD 4 panelis, `/plan-ceo-review`, dan persetujuan pemilik. Standar ini melengkapi [STANDAR-UKUR-SUARA.md](STANDAR-UKUR-SUARA.md) dengan audit dengar multimodal dan kebijakan bebas lisensi ketat.

---

## 1. Garis Merah Lisensi (Wajib 100%)

- **Mesin & bobot produksi wajib Apache-2.0 / MIT / CC0 / produksi sendiri:**
  - Utama: `Kokoro-82M v1.1-zh` (`zf_001` = P3 wanita guru utama, `zm_010` = L3 pria dialog).
  - Cadangan kasus sulit / *erhua*: `Fun-CosyVoice3-0.5B-2512` atau `CosyVoice2-0.5B` (kode + bobot Apache-2.0), dengan *zero-shot cloning* **hanya** dari klip referensi P3/L3 Kokoro milik proyek sendiri.
- **Dilarang permanen di produksi maupun kloning:**
  - Audio/video berhak cipta (`ChineseFor.Us`, `AliMiMi`, `Little Fox`) — hanya boleh dipakai lokal di luar repo sebagai referensi dengar & tolok ukur pedagogi.
  - `F5-TTS` (bobot CC BY-NC 4.0 non-komersial) dan `Edge-TTS` (proprietary Microsoft).

---

## 2. Hierarki Referensi Saat Terjadi Beda Pendapat

1. **Tier 1 — Otoritas Fonologi Mutlak:** PSC (*Putonghua Shuiping Ceshi*) & sistem nada 5-tingkat Chao (`55`, `35`, `214/21`, `51`, nada netral) untuk bacaan baku, kontras aspirasi, vokal apikal `z/c/s` & `zh/ch/sh/r`, *erhua* tertulis (`儿`), dan *sandhi* wajib (`T3+T3`, `一`, `不`).
2. **Tier 2 — Pedagogi Pemula Indonesia:** `ChineseFor.Us` (patokan tempo guru Tahap 0: 0,55–0,85 dtk/suku kata, nol musik) + `Yoyo Chinese` + `AllSet Learning`.
3. **Tier 3 — Jangkar Akustik Terbuka:** `Tone Perfect (MSU)`, `hugolpz/audio-cmn` (CC0), dan `Lingua Libre` (CC BY-SA, khusus aksen PSC) sebagai jangkar ukur & uji dengar (tidak disisipkan acak di dek utama P3/L3).
4. **Tier 4 — Inspirasi Ritme Saja:** `AliMiMi` & `Little Fox` (lagu/musik anak, tidak pernah mengalahkan Tier 1–3).

---

## 3. Kebijakan Produksi & Mastering

- **Strategi Hibrida (Kokoro-First, CosyVoice-Fallback):**
  - Kunci (*lock*) seluruh berkas Kokoro P3/L3 yang sudah lulus audit dengar agar tidak terkena regresi.
  - Perbaiki kasus rusak lewat jalur Kokoro bersih terlebih dahulu: normalisasi teks (`〇→零`, `5000→五千`, `……→，`), koreksi fonem Zhuyin lintas kalimat, dan ekstraksi dari kalimat pembawa (*carrier phrase* dengan `pred_dur`) agar bebas dengung awal (*pre-voicing*).
  - Item yang tetap gagal di dekoder Kokoro (mis. *erhua* `-r` pada `面条儿`/`一点儿`/`有点儿`, vokal `外`/`玩`/`晚`, atau suku kata langka) diperbaiki lewat mesin Apache-2.0 kedua (`CosyVoice`) menggunakan referensi suara P3 bersih.
- **0% PSOLA Agresif:** Dilarang meregang/menggeser nada dengan PSOLA yang menimbulkan artefak metalik/robotik.
- **Tombol Lambat (`SLOW_RATE = 0.78`):** Memutar berkas normal yang sudah bersih dengan `preservesPitch = true` di [audio.ts](../src/lib/audio.ts) (`slow: {}` di `public/audio/hsk1/index.json`). Tidak lagi memakai hasil sintesis Kokoro `speed=0.75` yang menimbulkan suku kata hantu (`yīn`/`wū`).
- **Mastering Seragam:** `24 kHz`, mono, `MP3 64 kbps`, kekerasan `-16,0 ± 0,5 LUFS` (batas tolak `±1,0 LUFS`), puncak `≤ -1,5 dBTP`, hening awal `60–120 ms` (target 80 ms), hening akhir `80–150 ms` (target 120 ms), *raised-cosine fade* `8 ms` awal / `15 ms` akhir.

---

## 4. Klasifikasi Cacat & Gerbang Kelulusan v1.0.0

- **P0 — Blocker Mutlak (Target 0%):** Salah fonem/vokal/nada/*sandhi*, suku kata ganda atau hilang, tanda baca terbaca, suku kata hantu di tombol Lambat, suara metalik PSOLA, serta huruf `儿` tertulis yang tidak dilafalkan `-r`.
- **P1 — Blocker Fondasi Pemula Indonesia (Target 0% di Tahap 0 & 300 kata HSK 1):** Dengung hidung/vokal palsu sebelum konsonan (`n-dà`, `ng-gěi`, `en-kāi`, `wū-jī`) dan klik potongan awal.
- **Variasi Alami Diterima (Bukan Cacat):** Suara serak rendah (*creaky voice*) alami di dasar nada 3, *half-3rd tone* non-final, reduksi ringan nada netral, dan variasi pitch alami kalimat.
- **Gerbang QA v1.0.0 (MVP Cepat & Ketat):**
  - **L0:** Higienitas teks & peta fonem pra-TTS.
  - **L1:** Cek sinyal DSP otomatis (LUFS, True Peak, durasi, bebas klik, batas hening).
  - **L3:** **Audit dengar multimodal Antigravity 100%** pada setiap berkas yang diperbaiki (tidak pernah mengandalkan Whisper saja).
  - **L4:** Uji dengar akhir oleh pemilik sebelum penutupan ronde.

---

## 5. Catatan Pembaruan — Penutur Asli Manusia untuk Suku Kata Tunggal Tahap 0 (2026-12-16)

- Hasil uji dengar pemilik menemukan keterbatasan mendasar TTS percakapan (`Kokoro-82M`) pada suku kata tunggal terisolasi (Nada 2–4 terlalu mirip secara F0, vokal `ō` terpotong, hembusan `b/p/m/f` kurang tegas).
- Atas persetujuan pemilik, seluruh **687 berkas 1 suku kata Tahap 0** (249/249 item tunggal `basics.json` + 410/411 suku kata tabel Pinyin `py-s-*` + ID cadangan Misi 1–8) diganti dengan rekaman studio **penutur asli wanita Chen Wang** dari [Audio-CMN (`hugolpz/audio-cmn`, commit `3b48e380`, CC BY-SA 4.0)](https://github.com/hugolpz/audio-cmn), dimaster seragam ke `-16,0 ± 1,0 LUFS` (`≤ -1,5 dBTP`, `24 kHz mono MP3 64 kbps`) dengan atribusi penuh di `CREDITS.md` & `#/sumber`.
- Frasa multi-suku kata Tahap 0 (`sd-*`, `ph-*`, `tn-n-*`), `py-s-len`, serta seluruh materi HSK 1 tetap memakai `Kokoro-82M v1.1-zh` P3/L3 bersih (Apache-2.0).
- **Verifikasi F0 objektif + audit dengar berurutan:** Nada 1 (`~305 Hz` datar), Nada 2 (`205→323 Hz` naik tegas), Nada 3 (`mǎ/bǎ/yǐ/tǎng` turun dalam `122–154 Hz`, `557–888 ms`), Nada 4 (`300→203 Hz` jatuh tegas tanpa pantulan), serta kontras aspirasi `b/p` (+127 ms), `d/t` (+63 ms), `g/k` (+44 ms), `j/q` (+82 ms), `z/c` (+150 ms) semuanya lulus mutlak.
