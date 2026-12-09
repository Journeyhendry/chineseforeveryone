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

## KEPUTUSAN PEMILIK 2026-12-09 ("setuju" atas rencana planner; rincian pemeriksa: `docs/tasks/task-0c-rekomendasi-ronde4.md`)
Pemilik tidak sanggup mendengar 53 pasangan; planner memutus berdasarkan aturan kepercayaan yang disetujui pemilik: (1) literatur → bentuk & rentang, (2) banyak penutur asli → ukuran tengah, (3) ChineseFor.Us/AliMiMi hanya pembanding, (4) bila tidak sepakat → telinga pemilik.
1. **Tempo:** bunyi huruf tetap seperti yang disetujui di 0b (diperlambat sesuai guru). Bunyi akhir & contoh nada memakai tempo penutur asli biasa (nada 1 ≈0,45, 2 ≈0,52, 3 ≈0,60, 4 ≈0,40 dtk; hembusan t ≈98, c/ch ≈143, q ≈189, x ≈197, p ≈80–100 ms).
2. **Dipasang Baru (5):** `py-r3-f-ang` (忙), `py-r3-f-er` (二), `tn4-ma3` (马), `tn4-ba1` (八), `tn4-ba3` (把). File lama dijaga (bisa dikembalikan).
3. **Tetap Sekarang (40):** semua butir Ronde 4 lainnya selain 10 butir di poin 4. Jangan dipasang.
4. **Ronde 5 (didengar pemilik, 10 butir saja):** `py-r3-z` (资), `py-r3-c` (雌), `py-r3-f-i` (衣), `py-r3-f-ong` (中), `py-r3-f-vn` (云), `tn4-ba2` (拔), `tn4-tang3` (躺), `tn4-ji1` (机), `tn4-wu3` (五), `tn4-yi3` (椅). Halaman `samples-tone.html` bagian 8 "Ronde 5" (Sekarang/Baru per kotak); tanpa memasang apa pun sebelum pemilik memilih. Ronde 5 bukan syarat tahap D; rilis (task 10) menunggu jawabannya.
5. **Stage C (aturan dua pengecek):** suku kata lolos bila Whisper ATAU Paraformer mengenali; bila keduanya gagal tanpa sepakat pada bunyi lain yang sama = kelemahan pengecek (beri tanda, tampilkan); bila keduanya sepakat pada bunyi lain yang sama = sembunyikan/buat ulang TANPA file sambungan (12 file: kei ken chua qia huang qun cuan lo she sen cou kua; 7 di antaranya file sambungan). Target ≥ 97 % (406/418). Ambang 96,3 % tidak dilonggarkan untuk kata biasa. Setelah itu gabung ke main dan lanjut stage D.
6. **Perbaikan teknis (stage B2, sebelum atau bersama C):** (a) setelan `teach0.8`/batas rentang di `scripts/tts-basics/round3.py` yang menahan nada 2 datar di +6,0 st dan ujung datar di −1,0 st; (b) desis j dan zh lemah (7–13 ms; penutur asli ±65–80 ms) pada `py-r-j`, `py-r-zh`, `tn4-ji1`: buat versi baru TANPA menimpa yang disetujui; masuk bagian "Ronde 5" jika sudah ada, kalau belum bagian berikutnya.
7. Pemeriksa tidak bisa mendengar; semua ini ukuran mesin. Relawan penutur asli (ide parkir) paling berguna untuk 10 butir poin 4.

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
