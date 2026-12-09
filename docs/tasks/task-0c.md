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

## Stage C · rencana kerja (sesi terjadwal 2026-12-07, cabang `task-0c`, Sonnet; diperiksa Opus)
Tujuan: data + audio saja (tampilan tabel/latihan baru = stage D). Situs tidak boleh rusak: bagian Pinyin yang ada otomatis menampilkan 35 bunyi akhir.
1. **7 bunyi akhir baru** di `data/basics/basics.json` → `pinyin.finals`: ua, uai, uan, üan, iang, uang, iong (urutan masuk akal, mis. ua/uo/uai… setelah kelompok u; ia/ian/iang/iao/iong… kelompok i; üan setelah üe/ün). Format sama dengan yang ada (`sound`, `group`, `audioId: py-f-<sound>` (ü ditulis `v` di id bila id lama begitu), `hanzi` contoh umum nada 1 bila ada (mis. 花 huā? — pilih huruf yang dikenal/HSK 1 bila bisa: 话/花, 快, 晚/玩, 远/元, 两/想, 黄/忘, 用/熊), `pinyin`, `meaning` ID+EN, `distractors` 3 yang mirip tetapi beda). Tes `basics.test.ts` diperbarui (35 akhiran).
2. **Tabel suku kata** `data/basics/syllables.json` dibuat oleh skrip yang bisa diulang (`scripts/tts-basics/syllables.py` atau `scripts/build-syllables.ts`; daftar baku diambil dari pypinyin — mis. kumpulkan semua bacaan dari `pypinyin.pinyin_dict`, buang tanda nada, saring hanya yang terurai jadi salah satu dari 23 awalan (+ tanpa awalan, termasuk y/w) × 35 akhiran baku; buang seruan/bacaan tak baku: m, n, ng, hm, hng, ê, dll.). Hasil diharapkan ±395–415 suku kata. Tiap entri: `syllable` (pinyin tanpa nada, ü pakai ü; ditulis sesuai aturan ejaan: yi, wu, yu, ju/qu/xu, yue, …), `initial` ("" bila tanpa awalan), `final` (akhiran baku, mis. "you" → final "iu", "wen" → "un", "ju" → "ü"), `audioId: py-s-<syllable dgn ü→v>`, `hanzi` contoh (huruf paling umum untuk suku kata itu, nada apa pun, utamakan HSK 1/umum; boleh kosong bila tidak ada huruf umum), `tone` contoh audio = 1. Catat jumlah & yang dibuang di laporan.
3. **Audio P3** untuk 7 akhiran baru dan semua suku kata tabel (dibaca nada 1, seperti tabel ChineseFor.Us), lewat jalur yang ada `scripts/tts-basics/basics.py` + `.github/workflows/basics-audio.yml` (TANPA jalur kedua; tambahkan pembacaan `syllables.json` ke daftar item dan path pemicu workflow). Untuk suku kata tanpa huruf nada 1, pakai masukan fonem (`synth_ps`) seperti bunyi huruf 0b. Panjang mengikuti rujukan `data/reference/chinesefor-us.json` bila ada (suku kata/akhiran sama, nada 1), selain itu ±0,55–0,8 dtk. Gerbang: Whisper (cocok bunyi/pinyin tanpa nada, seperti bunyi huruf 0b) **≥ 96,3 % dari file baru**, nada 1 datar menurut pengecek nada, −16 LUFS ±1, mono 64 kbps. Yang gagal tetap disimpan tetapi dicatat di `data/basics/audio-issues.json` (stage D menandai/menyembunyikan tombolnya). File lama tidak ditimpa. Versi manifest naik.
4. `npm run build:question-bank` bila bank Tahap 0 berubah karena akhiran baru; `check:data` memeriksa `syllables.json` (jumlah 395–415, unik, terurai benar, tiap audioId ada di manifest atau di audio-issues).
5. Laporan `docs/tasks/task-0c-hasil.md` bagian "Stage C": jumlah suku kata, daftar dibuang, angka Whisper/LUFS, daftar gagal.
Acceptance stage C: 35 akhiran; syllables.json valid & dibuat ulang sama persis oleh skrip; audio semua item baru ada & Whisper ≥ 96,3 %; `git ls-files` tanpa audio ChineseFor.Us; `npm ci && npm run typecheck && npm run lint && npm test && npm run build && npm run check:data` hijau; bagian Pinyin di browser menampilkan 35 akhiran tanpa galat, tanpa scroll samping 375 px.

## KEPUTUSAN PEMILIK 2026-12-09 ("setuju" atas rencana planner; rincian pemeriksa: `docs/tasks/task-0c-rekomendasi-ronde4.md`)
Pemilik tidak sanggup mendengar 53 pasangan; planner memutus berdasarkan aturan kepercayaan yang disetujui pemilik: (1) literatur → bentuk & rentang, (2) banyak penutur asli → ukuran tengah, (3) ChineseFor.Us/AliMiMi hanya pembanding, (4) bila tidak sepakat → telinga pemilik.
1. **Tempo:** bunyi huruf tetap seperti yang disetujui di 0b (diperlambat sesuai guru). Bunyi akhir & contoh nada memakai tempo penutur asli biasa (nada 1 ≈0,45, 2 ≈0,52, 3 ≈0,60, 4 ≈0,40 dtk; hembusan t ≈98, c/ch ≈143, q ≈189, x ≈197, p ≈80–100 ms).
2. **Dipasang Baru (5):** `py-r3-f-ang` (忙), `py-r3-f-er` (二), `tn4-ma3` (马), `tn4-ba1` (八), `tn4-ba3` (把). File lama dijaga (bisa dikembalikan).
3. **Tetap Sekarang (40):** semua butir Ronde 4 lainnya selain 10 butir di poin 4. Jangan dipasang.
4. **Ronde 5 (didengar pemilik, 10 butir saja):** `py-r3-z` (资), `py-r3-c` (雌), `py-r3-f-i` (衣), `py-r3-f-ong` (中), `py-r3-f-vn` (云), `tn4-ba2` (拔), `tn4-tang3` (躺), `tn4-ji1` (机), `tn4-wu3` (五), `tn4-yi3` (椅). Halaman `samples-tone.html` bagian 8 "Ronde 5" (Sekarang/Baru per kotak); tanpa memasang apa pun sebelum pemilik memilih. Ronde 5 bukan syarat tahap D; rilis (task 10) menunggu jawabannya.
5. **Stage C (aturan dua pengecek):** suku kata lolos bila Whisper ATAU Paraformer mengenali; bila keduanya gagal tanpa sepakat pada bunyi lain yang sama = kelemahan pengecek (beri tanda, tampilkan); bila keduanya sepakat pada bunyi lain yang sama = sembunyikan/buat ulang TANPA file sambungan (12 file: kei ken chua qia huang qun cuan lo she sen cou kua; 7 di antaranya file sambungan). Target ≥ 97 % (406/418). Ambang 96,3 % tidak dilonggarkan untuk kata biasa. Setelah itu gabung ke main dan lanjut stage D.
6. **Perbaikan teknis (stage B2, sebelum atau bersama C):** (a) setelan `teach0.8`/batas rentang di `scripts/tts-basics/round3.py` yang menahan nada 2 datar di +6,0 st dan ujung datar di −1,0 st; (b) desis j dan zh lemah (7–13 ms; penutur asli ±65–80 ms) pada `py-r-j`, `py-r-zh`, `tn4-ji1`: buat versi baru TANPA menimpa yang disetujui; masuk bagian "Ronde 5" jika sudah ada, kalau belum bagian berikutnya.
7. Pemeriksa tidak bisa mendengar; semua ini ukuran mesin. Relawan penutur asli (ide parkir) paling berguna untuk 10 butir poin 4.

## Stage C ronde 2 · aturan dua pengecek (sesi terjadwal 2026-12-09, cabang `task-0c`, Sonnet; diperiksa Opus)
Dasar: KEPUTUSAN PEMILIK 2026-12-09 poin 5. Cabang `task-0c` sudah digabung dengan `main` (5 file terpasang + halaman Ronde 5 ikut).

**Tujuan:** 24 suku kata yang gagal Whisper (bagian 6 di `task-0c-hasil.md`) diputus dengan aturan dua pengecek, 12 yang "salah ucap" dibuat ulang tanpa sambungan, lalu stage C digabung ke main.

**Scope**
1. `scripts/tts-basics/basics.py`, hanya untuk item suku kata (`py-s-*`) dan 7 akhiran baru (`py-f-*` yang dibuat `make_syllable`):
   a. Paraformer dijalankan setiap kali Whisper (transkripsi bebas) gagal — tidak lagi hanya bila transkrip tanpa huruf Han. Lolos bila Paraformer mengenali suku kata target (`sound_hits` yang ada) → `gate: "paraformer"`.
   b. Bila Whisper DAN Paraformer gagal: hitung bunyi yang didengar tiap pengecek = bacaan tanpa nada (pypinyin, heteronim) dari huruf Han di transkrip bebasnya; transkrip dengan > 3 huruf Han (kalimat acak, mis. "请不吝点赞") diabaikan. Bila ada bunyi ≠ target yang didengar KEDUA pengecek → `verdict: "suspect"` (kemungkinan salah ucap: TIDAK diputar). Selain itu → `verdict: "checkerWeak"` (kelemahan pengecek: DIPUTAR, diberi tanda). Simpan di entri manifest: `checkers: {whisper: [...bunyi], paraformer: "teks", paraformerSyllables: [...]}`, `verdict`, dan `checkerWeak: true` bila checkerWeak.
   c. 12 suku kata `kei ken chua qia huang qun cuan lo she sen cou kua` dibuat ulang TANPA dasar sambungan (`syll_splice_bases` dilewati untuk item ini; juga jangan pilih kandidat berlabel "sambungan"). Hasil barunya diputus dengan aturan a/b.
   d. Item suku kata lain yang gagal: cek ulang file yang ADA dengan aturan a/b dulu; hanya bila hasilnya `suspect` boleh dibuat ulang (tanpa sambungan). File yang sudah lolos (`ok: true`) tidak disentuh (byte sama).
   e. Kenaikan versi pengecek (`SYLL_CHECK`/manifest `version` naik) supaya hanya item gagal yang diproses ulang; semua lain dilewati.
2. `src/lib/basics-audio-files.ts` `playable()`: juga `checkerWeak === true` → boleh diputar. Tes unit baru (ok / ownerApproved / checkerWeak / suspect).
3. `data/basics/audio-issues.json`: item checkerWeak tetap tercatat dengan `checkerWeak: true` + transkrip kedua pengecek (stage D memberi tanda di tombol); item suspect tercatat dengan `verdict: "suspect"`.
4. `scripts/check-data.ts`: `checkerWeak` hanya boleh pada `py-s-*`/`py-f-*` dan wajib punya transkrip kedua pengecek.
5. Workflow `basics-audio.yml` yang ada dijalankan di cabang (push), tunggu selesai, tarik commit bot. Tanpa jalur kedua.
6. Laporan `docs/tasks/task-0c-hasil.md` bagian 7: tabel 24 suku kata (Whisper dengar, Paraformer dengar, verdict, dibuat ulang?, lolos?), hitungan akhir.

**Out of scope:** tampilan/tanda di layar (stage D), subset font, stage B2 (setelan round3 + desis j/zh), mengubah file yang disetujui pemilik, menurunkan ambang 96,3 % untuk kata HSK.

**Acceptance criteria**
- Bisa dipakai (ok ATAU checkerWeak) ≥ 406/418 (≥ 97 %); yang `suspect` tidak diputar situs.
- Sebelum pembuatan ulang, klasifikasi file lama cocok dengan daftar pemilik: 12 file daftar = suspect (boleh selisih ≤ 2, dijelaskan), `ca`/`cang` lolos lewat Paraformer.
- Tidak ada file `py-s-*` yang lolos sebelumnya berubah byte; tidak ada file dari daftar 12 yang berasal dari sambungan.
- Whisper/LUFS/nada 1 tetap jadi gerbang; −16 LUFS ±1 semua file baru; versi manifest naik.
- `npm ci && npm run typecheck && npm run lint && npm test && npm run build && npm run check:data` hijau; `python -m pytest scripts/tts-basics` (tes yang ada) hijau.
- `git ls-files` tanpa audio/video ChineseFor.Us.

## Ronde 5 · hasil dengar pemilik (2026-12-09)
Halaman `samples-tone.html` bagian 8, 10 butir Sekarang / Baru. Hasil pemilik:

| Butir | Sekarang → Baru | Hasil | Tindakan |
|---|---|---|---|
| 资 zī | `py-r-z` (situs) → `py-r3-z` | Baru | dipasang (reading huruf z) |
| 雌 cī | `py-r-c` → `py-r3-c` | Baru | dipasang (reading huruf c) |
| 衣 yī | `py-f-i` → `py-r3-f-i` | Baru | dipasang (akhiran i) |
| 中 zhōng | `py-f-ong` → `py-r3-f-ong` | Baru | dipasang (akhiran ong) |
| 云 yún | `py-f-vn` → `py-r3-f-vn` | Baru | dipasang (akhiran ün) |
| 拔 bá | `tn3-ba2` → `tn4-ba2` | Baru | dipasang (teach nada 2) |
| 五 wǔ | `tn4-wu3` vs suara sekarang | Sekarang | tetap suara sekarang |
| 躺 tǎng | `tn2-tang3` → `tn4-tang3` | tidak dipilih ("aneh suaranya") | tetap suara sekarang |
| 机 jī | `rd-ji1-673a` → `tn4-ji1` | tidak dipilih ("aneh suaranya") | tetap suara sekarang |
| 椅 yǐ | `tn3-yi3` → `tn4-yi3` | tidak dipilih ("aneh suaranya") | tetap suara sekarang |

Ringkasan: 6 Baru, 1 Sekarang, 0 sama, 3 tidak dipilih. 躺 机 椅 menjadi kandidat untuk penutur asli sukarelawan.

Perubahan teknis:
- `data/basics/basics.json`: 6 audioId diganti (teach untuk 拔, reading untuk 资 雌, akhiran untuk 衣 中 云). Tidak ada file mp3 yang dihapus.
- `public/audio/basics/manifest.json`: `py-r3-z` dan `py-r3-f-vn` gagal cek Whisper (`ok: false`), jadi situs tidak akan memutarnya tanpa persetujuan. Pemilik sudah memilih Baru, maka keduanya diberi `ownerApproved: 2026-12-09`. Cara ini sama dengan `py-r-j` (ronde 0b).
- `data/basics/question-bank.json` dibangkitkan ulang (`npm run build:question-bank`), 269 soal Tahap 0; soal dengar untuk 资 dan 云 kini memakai file baru.
- `src/lib/basics.test.ts`: daftar file yang dipasang (11 = 5 ronde 4 + 6 ronde 5), penanda `tn4-*` untuk 拔, dan pengecualian bunyi huruf z/c.

Catatan: halaman uji dengar sebelumnya memberi label "Sekarang" untuk 资 dengan `py-r2-z`, sedangkan situs memakai `py-r-z`. `py-r-z` tidak lolos cek dan tidak diberi persetujuan, jadi situs sebelumnya memakai suara perangkat untuk 资. Setelah perubahan ini situs memutar `py-r3-z`.

## Daftar kerja dari cek Opus (DISETUJUI pemilik 2026-12-09)
Laporan pemeriksaan semua suara Tahap 0: `docs/tasks/task-0c-cek-opus-semua.md`. Urutan kerja yang disetujui pemilik (salinan dari PROGRESS.md):
1. 11 file berbunyi tambahan sebelum konsonan (鸡/机 西 诗 很 新 吃 茶 汉 姐 怎) + 你好 di bagian Salam (nada 你 harus naik) + 你们好 (durasi 们/好).
2. Dengung sebelum b/d (八/把/爸/道 di soal tn-*; pakai file contoh ajar yang sudah lolos bila paling sederhana).
3. Desis/hembusan: j/zh/z (资 知 py-r-zh py-r-j 找), 躺 dan 机 (butuh versi ketiga), 七 (q).
4. 骂 男 国 摸 dibuat ulang; 骂 turun ±7-9 st; 衣/一 datar; 椅 harus turun-naik.
5. Perbaiki teks konsep b d g / j zh z (beda hembusan, bukan getar; b≈p "pagi", j≈c "cari"; q bukan "c di cium"). Penjelasan nada 1-4, nada ringan, 3+3/不/一 sudah benar, jangan diubah.
6. Aturan gerbang baru: jumlah huruf transkrip Whisper harus sama dengan jumlah suku kata (cegah bunyi tambahan lolos).
7. Final hilang masuk stage D: ua uai uan üan iang uang iong + ueng; metode kurang: pasangan hembusan b/p, pasangan nada dua suku kata, z/zh, -n/-ng, letak tanda nada, 儿化.
Lalu: pemilik mendengar 10 butir (早上好, 一/衣, 椅 di soal, 好吗, 不要, 拔 di soal, 忙 di radikal, 一年, nada 4 naik-dulu 月 谢 住 汉, desis pendek 思 诗 四 说) — kirim sebagai halaman "Ronde 6" bentuk seperti Ronde 5.
Aturan tetap: file lolos/dipilih pemilik tidak ditimpa; hanya pasang yang terbukti lebih baik; pemilik mendengar sebelum dipasang bila ragu; tidak ada audio asli ChineseFor.Us di repo.

## Stage B2 · rencana kerja (sesi terjadwal 2026-12-09 04:15 UTC, cabang `task-0c`, Sonnet; diperiksa Opus)
Dasar: KEPUTUSAN PEMILIK 2026-12-09 poin 6 + "Daftar kerja dari cek Opus" butir 1–6 (butir 7 = stage D). Angka & batas status: `docs/tasks/task-0c-cek-opus-semua.md` (bagian "Cara kerja dan batas"). Claude tidak bisa mendengar: semua keputusan pasang memakai ukuran mesin; yang ragu → telinga pemilik (Ronde 6).

**Tujuan:** suara Tahap 0 yang dipakai situs dan angkanya "SALAH" dibuat ulang (suara tetap P3, jalur yang ada), gerbang baru mencegah bunyi tambahan lolos, setelan round3 tidak lagi memotong nada, teks konsep b d g / j zh z / q dibetulkan, dan halaman "Ronde 6" siap untuk telinga pemilik.

**Scope**
1. **Alat ukur (laporan, tanpa Whisper)** `scripts/tts-basics/measure_b2.py` (+ tes sintetis): per file mp3 ukur panjang total, bagian bersuara, hembusan/desis (VOT) awal, bunyi bersuara sebelum konsonan (ms), dengung sebelum b/d/g (ms), kontur nada 10 titik (st relatif), rentang/arah nada, LUFS; status LOLOS / PERLU TELINGA / SALAH memakai batas di laporan cek Opus (nada 1 rentang ≤ 2,2 st; nada 2 naik ≥ 4,5 st; nada 3 rentang ≥ 3,5 st; nada 4 turun ≥ 5 st; hembusan/desis p t k q c ch j z zh di antara ½× dan 2,2× nilai tengah penutur asli: t 102, c 178, q 207, x 202, j 84, z 76, zh 108, s 177, sh 219 ms, p ±90; panjang per nada: 1 0,36–0,62, 2 0,44–0,65, 3 0,42–0,72, 4 0,31–0,51 dtk untuk contoh kata/soal; cara baca huruf `py-r*` memakai tempo guru 0,5–0,85 dtk). Kata 2–3 suku kata: bagi per suku kata dari jejak nada (perkiraan) — cukup arah nada tiap suku kata.
2. **Gerbang baru di `basics.py`** (berlaku untuk file BARU stage ini; file lama tidak digagalkan ulang): (a) jumlah huruf Han di transkrip Whisper sekali-putar = jumlah suku kata item (x3 = 3× jumlah suku kata); (b) tidak ada bagian bersuara ≥ 60 ms sebelum konsonan awal (pakai alat butir 1); (c) gerbang lama tetap (Whisper bunyi, nada F0, −16 LUFS ±1, tanpa klik, rentang ≤ 1,3×). Versi cek naik supaya hanya item stage ini diproses.
3. **Perbaikan `round3.py` (B2a):** nada 2 tidak boleh berhenti datar di +6,0 st dan ujung tidak boleh datar di −1,0 st (setelan `teach0.8`/batas rentang). Nada 2 naik sampai akhir; tes sintetis baru di `test_round3.py` membuktikan ujung kontur nada 2 masih naik (≥ 1 st di 25 % terakhir) dan nada 1/3/4 tidak berubah.
4. **File BARU, dipasang bila lolos gerbang butir 2 DAN status alat ukur berubah dari SALAH ke LOLOS** (id baru, mis. awalan `b2-` + id lama; file lama tidak diubah byte-nya dan tidak dihapus; `basics.json` audioId diganti seperti Ronde 5):
   - Bunyi tambahan sebelum konsonan: `py-i-j` (=`rd-ji1-673a` bila dipakai bersama, KECUALI 机 lihat butir 5), `py-i-x`, `py-i-sh`, `py-f-en`, `py-f-in`, `rd-chi1-5403`, `rd-cha2-8336`, `rd-han4-6c49`, `rd-jie3-59d0`, `rd-zen3-600e`.
   - `ph-nihao` 你好 → pakai file `sd-nihao` yang sudah benar (cukup ganti audioId). `ph-nimenhao` 你们好 dibuat ulang (们 pendek-ringan, 好 tidak terpotong).
   - Dengung sebelum b/d: soal `tn-ba1`→`tn4-ba1`, `tn-ba3`→`tn4-ba3`, `tn-ba4`→`tn3-ba4` (pakai file contoh ajar yang sudah lolos/dipilih); `py-i-b`/`ph-n8` 八 dan `rd-dao4-9053` 道 dibuat ulang tanpa dengung (≤ 20 ms bersuara sebelum letupan).
   - Desis lemah (bukan file disetujui pemilik): `py-i-z` 资 (atau pakai `py-r3-z` bila memang sama bunyinya dan lolos ukur), `py-i-zh` 知, `rd-zhao3-627e` 找 → desis j/z ±60–95 ms, zh ±70–120 ms.
   - `py-i-q` 七: hembusan q ±150–220 ms, panjang ≥ 0,36 dtk. `py-i-m` 摸: panjang ≥ 0,36 dtk.
   - Nada salah: `tn-ma4` 骂 (turun ≥ 7 st, tanpa naik di ujung), `cp-nan2` 男 dan `cp-guo2` 国 (naik ≥ 4,5 st).
   - `tn-tang3` (soal 躺): hembusan t ±80–120 ms, bentuk nada 3 tetap — TIDAK memakai `tn4-tang3` (ditolak pemilik).
   Yang gagal setelah percobaan: tetap file lama, dicatat dengan alasan terukur.
5. **File BARU hanya untuk didengar (TIDAK dipasang) — halaman `public/samples-tone.html` bagian 9 "Ronde 6"**, bentuk sama dengan bagian 8 (Sekarang / Baru per kotak, pilihan "Baru lebih baik / Sekarang lebih baik / Sama saja / Dua-duanya aneh", teks hasil bisa disalin):
   - Versi baru file yang dulu disetujui pemilik: `py-r-j` (desis j ±65–90 ms), `py-r-zh` (desis zh ±70–110 ms), `tn2-tang3` 躺 contoh ajar (hembusan t ±80–120 ms; versi ketiga, bukan `tn4-tang3`), 机 `rd-ji1-673a` versi ketiga (tanpa bunyi tambahan, desis j ±60–90 ms, bukan `tn4-ji1`).
   - 10 butir "cukup didengar" dari laporan cek Opus bagian B: 早上好 (`ph-zaoshanghao`, 早 rendah), 一/衣 (`tn-yi1`/`ph-n1`/`sd-yi` datar), 椅 di soal (`tn-yi3` → kandidat `tn3-yi3`), 好吗 (`tn-n-haoma`, 吗 ringan), 不要 (`sd-buyao`, 不 naik), 拔 di soal (`tn-ba2` → kandidat `tn4-ba2`), 忙 di radikal (`rd-mang2-5fd9` → kandidat `py-r3-f-ang`), 一年 (`sd-yinian`, 年 naik), nada 4 naik-dulu (`py-f-ve` 月, `rd-xie4-8c22` 谢, `rd-zhu4-4f4f` 住, `rd-han4-6c49` 汉 — satu kotak per file), desis pendek (`py-i-s`/`py-r-s` 思, `py-r-sh` 诗, `ph-n4` 四, `rd-shuo1-8bf4` 说 — satu kotak per file). Untuk tiap butir: Baru = kandidat yang memperbaiki angka yang disebut (atau file kandidat yang sudah ada seperti di atas); bila tidak ada kandidat yang lolos gerbang, kotak hanya berisi "Sekarang" + pertanyaan "Terdengar benar? Ya / Tidak".
   - Bila file butir 4 juga muncul di butir 5 (mis. `rd-han4-6c49`), yang dipasang menurut butir 4 dan kotak Ronde 6 memakai file yang sudah dipasang sebagai "Sekarang".
6. **Teks konsep (ID + EN) di `data/basics/basics.json`** (cek Opus "Perlu dibetulkan" 1–2): b d g, j zh z dijelaskan sebagai TANpa getar dan tanpa hembusan (b ≈ p di "pagi", d ≈ t, g ≈ k, j ≈ c di "cari" lidah datar, zh ≈ c lidah ditekuk, z ≈ "ts" tanpa hembusan); pasangan p t k q ch c = sama + hembusan kuat; q = "c di *cium* + hembusan kuat (kertas bergerak)". Penjelasan nada 1–4, nada ringan, 3+3/不/一 TIDAK diubah.
7. `npm run build:question-bank` bila soal berubah; `src/lib/basics.test.ts` diperbarui (daftar file terpasang); manifest versi naik; workflow `basics-audio.yml` dijalankan lewat push ke `task-0c` (jalur yang ada, TANPA jalur kedua), tunggu selesai, tarik commit bot.
8. Laporan `docs/tasks/task-0c-hasil.md` bagian 8 "Stage B2": tabel per file (id lama → id baru, angka sebelum/sesudah dari alat butir 1, Whisper transkrip + jumlah huruf, LUFS, dipasang / Ronde 6 / gagal + alasan) + hasil alat ukur gerbang (a) dijalankan ke SEMUA file yang dipakai situs (hanya laporan).

**Out of scope:** stage D (tabel/latihan/UI, final ueng, metode ajar baru), mengubah file yang disetujui pemilik (`py-r-*` 0b, `tn3-*`, file Ronde 4/5 terpasang), memasang apa pun dari butir 5, mengganti suara P3/L3, menurunkan ambang 96,3 % untuk kata HSK, audio ChineseFor.Us di repo, penjelasan nada.

**Acceptance criteria**
- Semua file butir 4 yang dipasang: gerbang butir 2 lolos (Whisper bunyi + jumlah huruf = jumlah suku kata + tanpa bunyi bersuara ≥ 60 ms sebelum konsonan) dan status alat ukur LOLOS (bukan SALAH) pada angka yang jadi alasan dibuat ulang; −16 LUFS ±1.
- File lama tetap ada dengan byte sama (`git diff --stat` tidak menyentuh mp3 lama); file disetujui pemilik tidak diganti di `basics.json`.
- `test_round3.py` memuat tes nada 2 naik sampai akhir; `python -m pytest scripts/tts-basics` hijau.
- Bagian 9 "Ronde 6" di `samples-tone.html`: semua tombol memutar file yang ada (0 galat konsol, 0 tautan 404), teks hasil bisa disalin, tanpa scroll samping 375 px.
- Teks konsep ID+EN sesuai butir 6; penjelasan nada tidak berubah (diff hanya di bagian huruf awal).
- `npm ci && npm run typecheck && npm run lint && npm test && npm run build && npm run check:data` hijau.
- `git ls-files` tanpa audio/video ChineseFor.Us.
