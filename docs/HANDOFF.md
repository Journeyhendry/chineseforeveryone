# HANDOFF — Xué Mandarin (versi lengkap, 2026-12-15)

Ditulis oleh Claude (sesi `session_013XgZ8uasR4PEaoWCrKz4BL`) atas permintaan pemilik: seluruh sesi, progres, akses, dan data dipadatkan agar agen lain bisa melanjutkan tanpa bertanya ulang.
Urutan baca untuk agen baru: `CLAUDE.md` → file ini → `docs/BUILD_PLAN.md` → `docs/PROGRESS.md` → `docs/tasks/task-0c.md` → `docs/tasks/task-0c-cek-opus-semua.md` → `docs/tasks/task-0c-hasil.md` (di cabang `task-0c`, bagian 7–8). Kalau file ini berbeda dari `git log` / PROGRESS.md, yang terbaru di git yang benar; periksa dulu.

---

## 1. Proyek

- Website gratis belajar Mandarin: Tahap 0 ("Dasar sebelum HSK 1": pinyin, nada, perubahan nada, coretan, radikal, ungkapan kelas) + HSK 1 (300 kata silabus 2025, 21 unit). Penjelasan Indonesia + Inggris.
- Repo publik `Journeyhendry/chineseforeveryone`; situs https://journeyhendry.github.io/chineseforeveryone/ (GitHub Pages, deploy lewat Actions HANYA dari `main`).
- Stack: Vite + React + TypeScript, hash router, progres di localStorage, font WenKai self-host, Hanzi Writer data lokal.
- Suara: P3 (perempuan) dan L3 (laki-laki), Kokoro TTS, dibuat lewat GitHub Actions. Rekaman penutur asli (Lingua Libre) hanya contoh tambahan, bukan suara utama.
- Syarat rilis (aturan pemilik): SEMUA harus selesai sebelum **v1.0.0 (task 10)**.
- Halaman uji dengar pemilik: `public/samples-tone.html` (anchor per bagian; hasil disalin pemilik sebagai teks lalu dikirim ke Claude).

## 2. Pemilik & cara kerja (WAJIB diikuti)

- Bahasa Indonesia. Tulisan pemilik sering berantakan: tebak maksud, jangan koreksi gaya tulis.
- Jawaban singkat ("caveman penuh"): jawaban dulu, tanpa basa-basi, tanpa istilah teknis (kalau terpaksa, jelaskan 1 kalimat awam). PRD tetap lengkap; hanya narasi di luar PRD yang singkat.
- Claude = perencana + pemeriksa, BUKAN penulis kode. Alur: tulis PRD (tujuan, scope, out-of-scope, kriteria lolos, file terkait) → delegasikan ke subagen **Haiku** tanpa menunggu diminta → gagal: ulang dengan **Sonnet effort medium** → Opus bila perlu (Opus gagal 2× → berhenti, catat di "Butuh pemilik" PROGRESS.md) → periksa hasil terhadap PRD → lapor: lolos / tidak lolos / temuan. Pertanyaan biasa (non-coding) dijawab langsung.
- Permintaan kabur → wawancara pemilik 1 pertanyaan sekali, jangan menebak diam-diam.
- Ide baru di tengah jalan → jangan pindah tugas; jawab "dicatat", simpan di `docs/IDEAS.md` "Ide parkir", lanjutkan; tawarkan daftar setelah tugas selesai.
- Pemilik tidak sanggup memeriksa semuanya → pakai agen Opus untuk cek silang; telinga pemilik hanya untuk daftar pendek (maks ±10 butir) lewat `samples-tone.html`.
- Jangan pernah menyatakan pemilik sudah menyetujui sesuatu yang belum ia katakan (kesalahan ini pernah terjadi 2026-12-07 dan dikoreksi). Pasang audio baru hanya setelah pemilik memilih "Baru" — kecuali penggantian file yang terbukti SALAH menurut angka (lihat §6 catatan B2, perlu dikonfirmasi pemilik).
- 2026-12-09 11:10 WIB: pemilik menghentikan SEMUA tugas terjadwal; lanjutan dikerjakan di sesi interaktif. Jangan menyalakan jadwal lagi tanpa diminta.
- Skill yang pemilik minta dimuat otomatis: caveman, ponytail, antislop, interview-me (tiap sesi); web/UI: impeccable, antislop-ui/-layoutmobile/-human/-copywriting; ERP: spec-driven-development, planning-and-task-breakdown, security-and-hardening, verification-before-completion; dokumen/riset: docs, deep-research; review hasil: code-review-and-quality.
- Atribusi commit: akhiri pesan dengan `Co-Authored-By: <model> <noreply@anthropic.com>` dan `Claude-Session: <url sesi>`.

## 3. Akses & data (tanpa rahasia; tidak ada sandi/kunci di repo)

| Hal | Keterangan |
|---|---|
| Repo | push ke `main` dan cabang `task-*` lewat `gh`/git; jangan force-push, jangan tulis ulang riwayat. |
| Workflow Actions | `build-audio.yml`, `tone-score.yml`, `tone-fix.yml`, `basics-audio.yml` (+ `scripts/tts-basics/*`), `native-audio.yml`, `fetch-tatoeba.yml`, `casual-evidence.yml`, `tts-samples.yml`. Commit bot ("Data: basics audio (P3)") tidak memicu deploy. |
| Sandbox | memblokir hampir semua situs luar; kerja audio berat harus di Actions. Model sherpa-onnx (paraformer, whisper-tiny) tersedia dari GitHub releases; Hugging Face terblokir. |
| Alat ukur | praat-parselmouth (F0, VOT, durasi), pyworld/WORLD, tesseract/rapidocr/OpenCV, pypinyin, Whisper large-v3 (di Actions), wav2vec2+UTMOS (pengukur kedua). |
| Tugas terjadwal | `trig_01EiL1Zdw2qXfeCw3MXPZz2w` ("Bangun Xué Mandarin v1", tiap jam :40, model claude-opus-5-5) **NONAKTIF**; run terakhir gagal karena batas pemakaian (2026-12-09 06:03 UTC). `trig_019EkBXcsWdtvARGnArtB5s4` (pengingat berhenti) juga nonaktif. Jangan dihapus (riwayat). |
| Artefak Claude | Docs "Laporan Rujukan Pelafalan Pinyin & Nada" (14 video AliMiMi + 9 rujukan; https://claude.ai/artifact/Hh7n5ygY6TLxig7hoVQuia); Docs "PRD v1 — Website Belajar Mandarin (HSK 1)"; Design "Mockup v1" (laptop). Hanya pemilik yang bisa membukanya. |
| **TIDAK tersedia** | Video asli (ChineseFor.Us 11, Little Fox 12, AliMiMi 14) dan file kerja sementara sandbox lama (`/tmp/ref/*`, `/tmp/cfe_out/*`, `/mnt/user-data/uploads/*.mp4`). Sisa hanya angka di `data/reference/chinesefor-us.json` dan catatan `docs/tasks/task-4c-referensi-video.md`. Jangan minta video kembali kecuali pemilik menawarkan. |

### Izin & batas ChineseFor.Us (2026-12-02)
Pemilik: "kita boleh pakai audionya tetapi diganti menjadi audio P3; tidak perlu credit; nadanya boleh ikut, materi boleh, tapi suara asli tidak boleh dipakai; buat versi kita sendiri." Aturan: nada, durasi, tempo, materi boleh diikuti; suara/video asli TIDAK boleh ada di repo, `public/`, artifact Actions, atau tempat terbit mana pun; hanya angka turunan di `data/reference/chinesefor-us.json`. Suara akhir selalu P3 (L3 laki-laki). Catatan internal: `docs/IZIN-CHINESEFOR-US.md` (bila izin berubah: hapus JSON itu dan kembalikan suara). Little Fox (ada musik/lagu) dan AliMiMi (musik latar, hanya ukuran 0b) bukan sumber yang boleh dipakai langsung.

## 4. Urutan kepercayaan rujukan suara (disetujui pemilik 2026-12-07, "ok cocok")
1. Literatur fonetik menentukan bentuk & rentang nada (1=55, 2=35, 3=214, 4=51).
2. Banyak penutur asli (Lingua Libre + audio-cmn, 9–19 penutur) menentukan nilai tengah. Durasi satu suku kata: nada1 ≈0,45 s, nada2 ≈0,52, nada3 ≈0,60, nada4 ≈0,40. Hembusan (VOT): p ≈80–100 ms, t ≈98, c/ch ≈143, q ≈189, x ≈197 (cek Opus mengkalibrasi: t 102, q 207, x 202, j 84, z 76).
3. ChineseFor.Us & AliMiMi hanya pembanding.
4. Kalau 1–3 tidak sepakat: telinga pemilik memutuskan.
Pelajaran: meteran mesin hanya cocok ±60 % dengan telinga pemilik (A/B 4c) → selalu pisahkan "pasti salah angka" dan "perlu telinga"; jangan klaim "bagus" hanya dari angka; mesin tidak bisa menilai suara robot/serak. Gerbang: Whisper ≥ 96,3 %, −16 LUFS (±1), tanpa klik.

### Temuan analisis video rujukan (angka dari sesi lama)
- ChineseFor.Us: satu guru perempuan, 111 menit, 11 video, audio bersih. Video "400 suku kata" dibaca hampir datar nada 1, ±0,9 s/suku kata (bukan galat ekstraksi). Nada 2/3/4 hanya ±12 contoh bernada di data → nada 2/3/4 tetap memakai rujukan penutur asli. 23 inisial cocok dengan kita; 28 final kita vs ±35 standar (hilang: ua uai uan üan iang uang iong; Opus menambah ueng). Video z (L6): 0,65 s, bersuara ±580 ms, VOT ±74–117 ms, F0 ±302 Hz.
- Metode ajar yang kita belum punya: tabel suku kata (inisial × final, ±400), "baca setelah saya", pasangan minimal (ba/pa, kao/kou), latihan mendengar, konsep "vokal utama" (ui=uei, iu=iou, un=uen), SVG bentuk mulut ü.
- AliMiMi (14 video): huruf dibaca bō pō mō fō dst. (nada 1); dipakai di task 0b.

## 5. Konvensi ID audio (dari catatan; periksa `data/basics/basics.json` & `public/audio/basics/manifest.json`)
- `py-i-*` bunyi huruf awal versi lama; `py-r-*` bunyi huruf 0b; `py-r2-*` 0b ronde 2; `py-r3-*` 0c ronde 3/4 (juga `py-r3-f-*` bunyi akhir); `py-f-*` bunyi akhir lama.
- `tn-*` soal tebak nada lama; `tn2-*` 0b; `tn3-*` 0b ronde 2; `tn4-*` 0c; `rd-*` radikal; `ph-*` frasa/salam; `sd-*` perubahan nada (sandhi); `cp-*` contoh kata (compound); `b2-*` file baru stage B2.
- File lama TIDAK dihapus (dipakai riwayat dan halaman uji dengar); penggantian = ubah `audioId` di `basics.json` (+ `teach.audioId` untuk contoh ajar), regenerasi `data/basics/question-bank.json` (`npm run build:question-bank`), perbarui `src/lib/basics.test.ts`.
- Manifest: `public/audio/basics/manifest.json` (versi naik tiap ronde); `ownerApproved: <tanggal>` = lolos karena telinga pemilik meski gagal Whisper (contoh `py-r-j`, `py-r3-z`, `py-r3-f-vn`); situs tidak memutar item yang `ok:false` tanpa tanda itu.

## 6. STATUS (per git saat ditulis)

### Selesai & tayang di `main`
Task 1–9, 11, 2b, 3b–3d, 5b–5c, 6c (stage 0–5), 0, 0b, 0b ronde 2, 4c (ditutup), 0c stage A, B (ronde 4), ronde 5, stage C. Detail per task: `docs/PROGRESS.md`.
- Ronde 5 (hasil pemilik 2026-12-09, commit 34bdaac): 6 "Baru" terpasang (资 `py-r3-z`, 雌 `py-r3-c`, 衣 `py-r3-f-i`, 中 `py-r3-f-ong`, 云 `py-r3-f-vn`, 拔 `tn4-ba2`); 五 `tn4-wu3` tetap "Sekarang"; 躺 机 椅 tidak dipilih ("aneh suaranya", konteks tidak jelas bagi pemilik) → tetap suara sekarang. Lima suara sebelumnya (忙 二 马 八 把) terpasang di commit c57d36e.
- Stage C (commit 36e49e7, 13ef3d3): 35 bunyi akhir (+7), `data/basics/syllables.json` 411 suku kata, 418 file P3; aturan dua pengecek → 399 lolos, 9 "pengecek ragu" (ei en eng miu nou o rua seng tei; diputar, tanda di UI = stage D), 10 disembunyikan (den kei ken chua cuan lo she sen cou kua) → 408/418 (97,6 %) dipakai. Stage C ditulis di `main` — UI-nya belum ada (stage D).
- Cek Opus 201 file (commit 6bcf36c; `docs/tasks/task-0c-cek-opus-semua.md`): 121 lolos / 49 perlu telinga / 31 salah angka.

### 0c stage B2 — SELESAI DIKERJAKAN di cabang `task-0c`, BELUM di `main`
- Cabang remote `task-0c` HEAD `d10c76a` berada TEPAT DI ATAS `main` pada `ba95119` (tanpa cabang diverge; satu-satunya commit di `main` yang tidak ada di cabang adalah dokumen HANDOFF ini) → penggabungan harusnya bersih (fast-forward/merge biasa). Perintah: `git fetch origin task-0c && git merge origin/task-0c` di `main`, lalu jalankan tes + build, push, tunggu deploy hijau.
- Isi (55 file; tanpa audio asli ChineseFor.Us): `scripts/tts-basics/b2.py b2_data.py b2_page.py measure_b2.py test_b2.py test_round3.py`, mode `b2` di `basics.py`, perbaikan nada 2 di `round2.py` (naik sampai ujung bersuara), `basics.json`, `question-bank.json`, `manifest.json`, `audio-issues.json`, `samples-tone.html` (bagian 9 "Ronde 6"), `docs/tasks/task-0c-hasil.md` bagian 8.
- Hasil B2 (39 butir): **13 DIPASANG langsung** (lama ditandai SALAH menurut angka, baru LOLOS lima syarat): `cp-guo2`(过), `cp-nan2`(男), `py-f-en`, `py-i-b`, `py-i-m`, `py-i-sh`, `py-i-z`, `rd-cha2-8336`(茶), `rd-chi1-5403`(吃), `rd-dao4-9053`(到), `rd-jie3-59d0`(姐), `rd-zhao3-627e`(找), `tn-tang3`(躺); **4 penukaran file yang sudah ada**: `ph-nihao`→`sd-nihao`, `tn-ba1`→`tn4-ba1`, `tn-ba3`→`tn4-ba3`, `tn-ba4`→`tn3-ba4`; **16 hanya untuk Ronde 6** (belum dipasang); **10 GAGAL** (file lama tetap): `ph-zaoshanghao`(早 harus rendah), `py-f-in`, `py-i-j`, `py-i-q`, `py-i-x`, `py-i-zh`, `py-r-j`, `py-r-zh`, `rd-han4-6c49`(汉), `rd-zen3-600e`(怎) — Whisper satu kali jalan mendengar suku kata lain meski ukuran LOLOS (desis j/q/x/zh sulit dibaca Whisper). `rd-ji1-673a`(机) tidak dipasang (masuk Ronde 6 sebagai versi baru).
- Setelah B2: ukur semua file situs (`python scripts/tts-basics/measure_b2.py --site`): LOLOS 118 / PERLU TELINGA 49 / SALAH 36 (sebelumnya 106/49/53).
- Catatan konsep ID+EN b d g / j zh z q (dan pasangan p t k ch) diperbarui di B2 (beda = hembusan, bukan getar). Penjelasan nada 1–4, nada ringan, 3+3, 不, 一 tidak diubah.
- **Yang HARUS dikonfirmasi/diperiksa agen baru:** (a) 13 file + 4 penukaran dipasang tanpa didengar pemilik (dasar: file lama terbukti SALAH angka). Sebutkan ini ke pemilik dan masukkan sebagai kotak di Ronde 6 (Sekarang vs Baru) supaya bisa dikembalikan; (b) jalankan penuh `npm ci && npm run typecheck && npm run lint && npm run check:data && npm test && npm run build` di hasil gabungan — hasil CI cabang belum saya verifikasi sendiri; (c) hanya Actions "Basics audio (P3)" yang terlihat hijau di cabang; (d) kunci "SEDANG DIKERJAKAN B2" di PROGRESS.md masih terpasang (sudah basi, hapus saat menutup B2); (e) halaman Ronde 6 baru tayang setelah gabung ke `main`; (f) bug lama `round3.py`: batas nada 2 macet di +6,0 st dan ekor datar −1,0 st (sebagian diperbaiki di B2 untuk nada 2; periksa).
- Ringkasan hasil Ronde 6 saat dibuat: butir dengan "Dua-duanya aneh" tersedia sebagai pilihan.

### Sisa pekerjaan (urut)
1. Gabung B2 ke `main` + verifikasi (§6 butir a–f); tutup kunci B2 di PROGRESS.md.
2. Sisa daftar kerja Opus yang belum tuntas di B2 (cek hasil ukur `--site`): 你好/你们好 (nada 你 harus naik; 们/好), dengung b/d di soal `tn-*`, desis j/zh/z/x/q yang GAGAL Whisper (pertimbangkan gerbang pengukuran tambahan/lain, atau serahkan ke telinga pemilik), 骂 (turun ±7–9 st), 衣/一 (datar), 椅 (turun-naik), 躺 & 机 butuh versi ketiga bila pemilik menolak, 七 (q) hembusan ≥ ~190 ms. Gerbang baru (jumlah huruf Whisper = suku kata) sudah ada di mode `b2`.
3. **Stage D (UI):** 7 final baru + ueng; tabel suku kata (~400, `syllables.json`, ikut subset font); latihan "dengar & ulangi"; pasangan minimal (ba/pa, kao/kou; hembusan b/p); pasangan nada 2 suku kata; z/zh; -n/-ng; letak tanda nada; 儿化 (HSK 1: 一块儿, 好玩儿); konsep "vokal utama"; SVG mulut ü; tanda "pengecek ragu" di tombol dan sembunyikan 10 suspect; i18n ID/EN; axe 0; tanpa scroll samping di 375 px; mode gelap.
4. **Stage E:** periksa menyeluruh + kirim **Ronde 6** ke pemilik. Daftar 10 butir telinga (urut penting): 早上好 (早 rendah?), 一/衣 (datar?), 椅 di soal, 好吗 (吗 seperti má?), 不要 (不 naik bú?), 拔 di soal, 忙 di radikal, 一年, nada 4 naik-dulu (月 谢 住 汉), desis pendek (思 诗 四 说). Pasang hanya yang pemilik pilih "Baru"; jangan timpa yang sudah dipilih pemilik.
5. **Task 10:** cek akhir + rilis v1.0.0. Hanya boleh setelah 0c selesai dan pemilik menjawab uji dengar. Jalankan axe sungguhan (belum pernah jalan; catatan stage E task 11) dan pemeriksaan penuh.

## 7. Keputusan pemilik (kronologi inti)
- 2026-11-22: pilih suara P3 (perempuan) + L3 (laki-laki); HSK 1 = 300 kata silabus 2025 (task 2b); Tahap 0 dan dialog alami masuk v1.
- 2026-11-23: suku kata tunggal Tahap 0 → metode A (P3 baca, nada disamakan dengan audio-cmn).
- 2026-11-25: 4c dahulukan Tahap 0; 6b dibatalkan → 6c (animasi per kalimat/dialog, hybrid); rilis menunggu SEMUA; tanpa tenggat jam.
- 2026-11-30: pelajaran kecil + ujian + kelulusan level = task 11 (selesai); 4c ronde 3 disetujui; 3 suku kata bandel (五 椅 机/鸡) tetap P3.
- 2026-12-01: 4c ronde 3 TIDAK lolos → suara HSK 1 sekarang dipakai apa adanya, 4c ditutup; 0b disetujui (bunyi huruf 22/23 baru lebih baik; z belum pas).
- 2026-12-02: ChineseFor.Us izin (lihat §3); 0c disetujui (stage A–E); 12 contoh nada 0b ronde 2 "baru lebih baik"; "Tetap suara P3". Ide parkir "alat kerja" dicatat.
- 2026-12-07: pemilik "tidak sanggup periksa semuanya" → Opus mengecek silang; urutan rujukan (§4) disetujui.
- 2026-12-09: rencana 0c (5 suara dipasang, 40 dipertahankan, 10 didengar; aturan dua pengecek untuk stage C); hasil Ronde 5 (§6); daftar kerja Opus disetujui ("ok lanjut"); semua jadwal dihentikan.
- 2026-12-15: minta serah-terima lengkap ke agen lain (file ini).

Ide parkir (JANGAN dikerjakan sebelum pemilik memindahkannya): login Google/sinkron, tampilan HP + tulis dengan jari, HSK 2+, relawan penutur asli (kandidat untuk 躺 机 椅), "alat kerja" (skill terbaik, agen khusus proyek, kenapa sesi tidak bisa dimasukkan ke Project — penjelasan belum diberikan).

## 8. Aturan tugas terjadwal lama (masih berlaku sebagai aturan kerja)
(a) 6b dibatalkan, jangan lanjut. (b) 6c selesai. (c) 4c ditutup, jangan kerjakan ulang. (d) Task 11 selesai, jangan diulang. (e) Task 10 hanya bila 6c, 4c, 0c selesai DAN pemilik menjawab uji dengar. (f) Ide parkir bukan task. (g) Bila tidak ada tugas yang boleh diambil: kirim ringkasan singkat ke pemilik dan berhenti. (h) 0c: tahap B, C, D, E berurutan di cabang `task-0c`, satu tahap per run; jangan timpa audio yang disetujui pemilik (0b, tn3) tanpa bagian uji dengar baru; jalur 4c/tts-basics yang ada (tidak ada jalur kedua); Whisper ≥ 96,3 %, −16 LUFS, naikkan versi manifest; jangan pernah meminta video sumber; pakai kunci "SEDANG DIKERJAKAN" di PROGRESS.md (basi setelah 3 jam); commit WIP ke cabang tiap ≤ 45 menit; commit akhir satu pesan "Task XX: <judul>", `git pull --rebase` dulu, tunggu deploy hijau (`gh run list`), centang PROGRESS.md, hapus kunci.

## 9. Risiko & catatan
- 资 dulu diputar lewat suara perangkat (file lama gagal cek dan tak disetujui); sekarang `py-r3-z`.
- Alat ukur pembagi suku kata untuk kata 2–3 huruf masih perkiraan; 31 file dinilai manual oleh Opus.
- Bot Tatoeba bisa mengubah kalimat dan membuat CI gagal sampai `audio-items.json` dibuat ulang (PROGRESS "Catatan & temuan").
- `哪些` ikut dibuat ulang saat `build-audio.yml` dijalankan lagi (koreksi pelafalan tak tersimpan di manifest); betulkan sebelum menjalankannya.
- Pelajar mungkin menganggap suara terlalu lambat (tempo guru); tidak bisa dibuktikan mesin — minta telinga pemilik/relawan.
