# Task 0c · Lengkapi pinyin Tahap 0 + suara mengikuti nada/tempo ChineseFor.Us (suara tetap P3)
Disetujui pemilik 2026-12-02 11:09 WIB, "langsung dimulai". Pemilik: nada di video ChineseFor.Us (terutama b p m f dst.) dan nada 1–4 "sudah pas".

## Izin & aturan (WAJIB)
Lihat `docs/IZIN-CHINESEFOR-US.md` dan bagian TAMBAHAN di `docs/tasks/task-4c.md`: boleh mengikuti nada (kontur), durasi, tempo, materi; **suara aslinya tidak boleh ada di repo/situs**; hasil akhir = suara P3 (L3 untuk laki-laki). Tanpa kredit di situs. Video Little Fox: tidak dipakai (izin belum ada). Video/audio asli hanya ada di sandbox sesi pemilik (`/mnt/user-data/uploads`, `/tmp/ref/audio`) — **sesi terjadwal tidak punya akses**, jadi Stage A hanya bisa dikerjakan di sesi pemilik; hasilnya (angka saja) di-commit ke `data/reference/chinesefor-us.json`, dan stage berikutnya bisa dikerjakan sesi mana pun.

## Tujuan
1. Bunyi akhir lengkap (tambah ua, uai, uan, üan, iang, uang, iong; total ±35) + tabel suku kata (awalan × akhiran, ±400, bisa diklik, suara P3).
2. Suara P3 Tahap 0 (awalan, akhiran, nada 1–4) mengikuti nada & durasi/tempo rujukan ChineseFor.Us, timbre tetap P3.
3. Metode mengajar mereka: latihan "dengar–ulangi" (jeda untuk menirukan), pasangan pembeda (ba/pa, kao/kou), latihan mendengar, "vokal utama" (ui=uei, iu=iou, un=uen), gambar bentuk mulut ü.

## Alat (sudah dicek ada di sandbox)
ffmpeg (potong, 16 kHz), praat-parselmouth (F0), pyworld/WORLD (analisis–sintesis ulang: ganti F0 + durasi, pertahankan timbre), tesseract / rapidocr + OpenCV (membaca tulisan suku kata di layar video sebagai label pasti), sherpa-onnx paraformer & whisper-tiny dari GitHub releases (pengecek kedua), pypinyin. Pipeline suara tetap `build-audio.yml` → `tone-score.yml` → `tone-fix.yml` (jangan buat jalur kedua); P3 dari Kokoro (sudah ada).

## Stage
- **A · Rujukan berlabel (hanya di sesi pemilik, Sonnet).** Label tiap bunyi dari TULISAN DI LAYAR (slate suku kata/huruf tampil saat diucapkan) + cek urutan; potong dengan jeda senyap; simpan per bunyi: label pinyin, nada, durasi, kontur F0 20 titik (semiton relatif median), tinggi median. Cari bagian yang MENGAJARKAN NADA 1–4 (mis. video alfabet 20 menit, panduan alfabet, pelajaran) supaya contoh nada 2/3/4 cukup (kini hanya ±14). Keluaran `data/reference/chinesefor-us.json` (angka saja; DILARANG menyimpan audio). Acceptance: ≥ 95 % label benar pada cek acak 60 butir (diperiksa Opus lewat gambar layar + pitch); jumlah per awalan/akhiran/nada dilaporkan.
- **B · Suara P3 mengikuti rujukan (Sonnet, workflow).** Untuk tiap suku kata Tahap 0 yang punya rujukan: sintesis ulang P3 dengan F0 + durasi rujukan (batas rentang ≤ 1,3×), lalu Whisper ≥ 96,3 %, −16 LUFS, versi manifest naik. Tiga suku kata bandel (五 wǔ, 椅 yǐ, 机 jī) dicoba di sini; bila gagal tetap P3 apa adanya. Halaman uji dengar pemilik "Ronde 4 (ChineseFor.Us)" sebelum–sesudah, bar ≥ 70 % "sesudah".
- **C · Data baru (Sonnet).** 7 bunyi akhir + tabel suku kata (daftar baku dari pypinyin, hanya yang valid) + audio P3; `check:data` hijau; Whisper dicek.
- **D · Latihan & UI (Opus).** Tabel suku kata di layar lebar & 375 px, "dengar–ulangi" (jeda ±1× panjang bunyi), pasangan pembeda, latihan mendengar, "vokal utama", SVG bentuk mulut ü; i18n ID/EN; axe 0; tanpa scroll samping.
- **E · Periksa + uji dengar pemilik (Opus).** Tidak ada audio/video asli di repo (periksa `git ls-files`), `docs/IZIN-CHINESEFOR-US.md` terpasang.

## Di luar scope
Mengubah isi HSK 1; memakai Little Fox; mengganti suara P3/L3; kredit di situs.

## Hubungan dengan 0b (video guru AliMiMi, 1 Des) — ditambahkan 2026-12-02 11:20 WIB
- 14 video AliMiMi (Claude Docs "Laporan Rujukan Pelafalan Pinyin & Nada", ukuran di `task-0b-rujukan.md`) sudah dipakai task 0b (bunyi huruf bō pō mō fō…, nada 1, panjang 0,5–0,85 dtk, contoh nada tn3). Videonya TIDAK ada di sandbox mana pun sekarang; hanya angka di repo. Izin penggunaan audio AliMiMi: tidak ada → tetap hanya patokan ukur (sudah begitu di 0b).
- Video AliMiMi berlatar musik → hembusan p/t/k tidak terukur; ChineseFor.Us bersih → bisa mengukur hembusan (VOT) dan panjang bunyi huruf. ChineseFor.Us (ada izin) menjadi rujukan UTAMA angka bunyi huruf/nada; angka AliMiMi hanya pembanding silang. Bila beda besar (panjang bunyi huruf, nada), laporkan, jangan menimpa hasil 0b yang sudah disetujui telinga pemilik tanpa uji dengar baru.
- **Sisa 0b yang menunggu "rujukan tambahan pemilik" = bunyi huruf `z`** (pemilik 2026-12-02: z masih aneh). Video ChineseFor.Us pelajaran 6 (z c s, kode 3dc24305) adalah rujukan itu → PRIORITAS PERTAMA stage A dan B: ukur z (panjang, desis ts, hembusan) dan buat ulang `py-r2-z` lalu masukkan ke halaman uji dengar.
- Hasil dengar pemilik: 12 contoh nada `tn3-*` sudah "lebih baik" (terpasang). Stage B hanya membandingkan dengan rujukan ChineseFor.Us dan mengubah bila selisih nyata; kalau tidak, biarkan.

## Stage B · rencana kerja (sesi terjadwal 2026-12-02, cabang `task-0c`)
Urutan:
1. **z dulu.** Buat file baru `py-r3-z` (jangan timpa `py-i-z`, `py-r-z`, `py-r2-z`) dari P3 lewat jalur yang ada (`scripts/tts-basics/*`, workflow `basics-audio.yml`; tanpa jalur kedua). Sasaran dari `data/reference/chinesefor-us.json` (awalan z, video 3dc24305 + 82df46eb; suku kata zi sebagai pembanding): panjang total ±0,65–0,73 dtk, bagian bersuara ±580–660 ms, desis ts (hembusan/VOT) ±74–117 ms di depan vokal, vokal ɿ langsung setelah desis (tanpa bagian "i/e" sebelum desis, F2 ±1600 Hz), nada 1 datar (kontur rujukan, rentang ≤ 1,3×). Gerbang: Whisper (lihat cara ronde 2 untuk bunyi huruf), 1 suku kata, −16 LUFS ±1, tidak ada klik.
2. **Bandingkan bunyi Tahap 0 lain** (awalan `py-r-*`/`py-r2-*`, akhiran `py-i-*`, contoh nada `tn3-*`/`tn2-*`, suku kata tunggal termasuk 五/椅/机鸡) dengan rujukan: tabel panjang, bersuara, VOT, rentang kontur. "Beda nyata" = panjang selisih > 25 % ATAU VOT p/t/k/q/c/ch di luar rentang rujukan ±30 % ATAU kontur nada salah arah. Hanya yang beda nyata dibuat ulang sebagai file BARU (`py-r3-*`, `tn4-*`, dst.). File yang sudah disetujui telinga pemilik (0b: `py-r-*`, `tn3-*`) TIDAK ditimpa dan situs TIDAK diganti sampai pemilik mendengar.
3. **五 / 椅 / 机鸡**: coba sekali dengan kontur + durasi rujukan (bila ada di JSON); gagal gerbang → tetap file P3 sekarang.
4. **Halaman uji dengar** `public/samples-tone.html` bagian 7 "Ronde 4 (ChineseFor.Us)": tiap kotak Sekarang / Baru, pilihan "Baru lebih baik / Sekarang lebih baik / Sama saja", hasil bisa disalin; bar lolos ≥ 70 % "Baru".
5. Laporan angka `docs/tasks/task-0c-hasil.md` (sebelum/sesudah per file, siapa yang lolos gerbang).
Acceptance stage B: py-r3-z ada & lolos gerbang (atau alasan gagal terukur), tabel perbandingan lengkap, file baru hanya untuk beda nyata, semua file baru lolos Whisper/−16 LUFS, versi manifest naik, bagian 7 halaman uji dengar jalan (skrip tanpa galat di browser), tidak ada audio/video ChineseFor.Us di repo (`git ls-files`), `npm run typecheck && lint && test && build && check:data` hijau.
