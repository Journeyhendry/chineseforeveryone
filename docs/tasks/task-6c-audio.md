# Task 6c stage 3 — audio kalimat/dialog adegan (hasil)

Tanggal: 2026-11-30. Jalur suara = jalur 4c (tidak ada jalur kedua): `build-audio.yml` → `tone-score.yml` (before) → `tone-fix.yml` (`collection=hsk1`, `sentences=308`) → `tone-score.yml` (after). Semua dijalankan di cabang `task-6c`.

## Isi
- Jenis item baru `scene` di `scripts/tts-hsk1/hsk1_items.py`: kalimat utama + baris dialog dari `data/hsk1/word-sentences.json` (300 kalimat, 69 baris dialog) dan `data/basics/scene-dialogs.json` (4 salam Tahap 0, 8 baris). Total 381 baris; 73 dilewati karena teks + suara yang sama sudah punya file (35 dari kalimat/dialog lama, 38 baris adegan yang berulang). **308 file baru: 217 P3, 91 L3** (L3 bila tokohnya laki-laki menurut `dialogs-natural.json` `speakers`, sama dengan layar).
- File: `public/audio/hsk1/scene/<wordId>-s.mp3` (kalimat) dan `<wordId>-dNN.mp3` (baris dialog). Layar menemukan file lewat teks di `index.json`, jadi kartu adegan (dan jendela adegan Tahap 0) kini memutar file, bukan suara perangkat. Tombol "Pelan" memutar file yang sama lebih lambat (seperti kalimat Tatoeba).
- `rebuild_tone.py`: `scene` dihitung kelas kalimat (jatah `sentences`, kenaikan skor minimal 0,10) dan didahulukan dari kalimat Tatoeba lama; entri laporan yang sudah tidak ada di manifest dilewati (dulu membuat tone-fix gagal).
- Cek: tes vitest baru (semua 381 baris punya item dengan suara yang benar), `check:data` membandingkan daftar item dengan aturan yang sama, pytest baru untuk urutan rencana tone-fix.

## Angka (pengukur ronde 2 4c; Claude tidak bisa mendengar)
| | sebelum penyetelan | sesudah |
|---|---|---|
| nada benar rata-rata baris adegan | 65,5 % | 76,5 % |
| baris adegan berbendera | 260 / 308 | 195 / 308 |
| 1b suku kata (kelas `scene`) | 65,9 % | 75,8 % |
| 1e rentang nada | 0,83 | 0,90 (lolos) |
| 1f suku kata terlalu pendek | — | 2,3 % (lolos) |

123 dari 308 file disetel (diganti hanya bila skor naik + Whisper lolos + volume/puncak lolos). Kelas kalimat seluruhnya (1.561 file) tetap lolos standar 1b relatif (76,7 %, target relatif terhadap penutur asli). Belum lolos, sama seperti 4c: 1c dan 1g (tanda klik di 76 file adegan baru; volume dan puncak benar).

Whisper large-v3: **304 / 308 lolos (98,7 %)**. Gagal: 现在十点零五分 (Whisper menulis angka 10点05分 — ucapannya benar), 我家前边有一个商店 (Whisper menulis 前面 — bentuk lain kata yang sama), 哪些是你的 (terdengar 那些, masalah lama P3 pada 哪些), 好，八块吧. Keempatnya tetap diputar dan tercatat di `data/hsk1/audio-issues.json`.

Proses penyetelan ini juga menyetel ulang 31 file kata/kata-pelan, 3 kalimat, 4 dialog, 3 ungkapan yang berbendera tetapi belum punya `tuning` (aturan 4c: hanya bila skor naik).

## Data
Laporan "sebelum" dan log tone-fix putaran ini disimpan di `data/hsk1/6c-stage3/` supaya laporan dasar 4c (`audio-tone-report.json`, `tone-fix-log.json`, dipakai `samples-tone.html` dan `task-4c-hasil.md`) tidak tertimpa. `audio-tone-report-after.json` = ukuran terbaru semua file (termasuk adegan).

## Hubungan dengan hasil A/B pemilik (task 4c, `docs/tasks/task-4c-ab-pemilik.md`)
Uji A/B pemilik (60 %, belum lolos) menunjukkan penyetelan lemah pada suku kata bernada ringan. Penyetelan adegan memakai cara yang sama: 37 dari 123 file adegan yang disetel memuat huruf yang biasanya bernada ringan (了 吗 呢 吧 的 们 子). Bila ronde 4c berikutnya mengubah aturan nada ringan atau pemilik menolak penyetelan, file adegan ikut diproses ulang lewat jalur yang sama; versi dasar (belum disetel) ada di commit `81ee35f` cabang `task-6c` (`public/audio/hsk1/scene/`). Tidak ada file yang dipakai di uji A/B pemilik yang berubah pada putaran ini.
