# Task 0b — Bunyi huruf awal + contoh nada Tahap 0 (ikut cara guru AliMiMi)

Disetujui pemilik 2026-12-01 (obrolan langsung). Dasar: laporan "Laporan Rujukan Pelafalan Pinyin & Nada"
(Claude Docs, https://claude.ai/artifact/Hh7n5ygY6TLxig7hoVQuia) — 14 video AliMiMi diukur, 9 rujukan tertulis.
Keputusan pemilik: **suara tetap P3** (bukan rekaman asli), contoh/cara baca diganti, **diperlambat sesuai video**.
Video rujukan hanya untuk patokan ukur — tidak boleh diunggah ke repo atau dipasang di situs (hak cipta).

Model: Opus (sama seperti audio Tahap 0 / 4c). Cabang kerja: `task-0b`. Jalur suara = jalur 4c yang sudah ada
(`scripts/tts-basics`, `build-audio`/`tone-fix`), **tanpa jalur kedua**.

## Temuan yang mendasari (angka dari laporan)
- Guru membaca 23 huruf awal dengan **suku kata tetap bernada 1** (datar tinggi). P3 sekarang membaca contoh kata
  (`py-i-*` = 八 bā, 德 dé, 特 tè, 拿 ná, 日 rì, 词 cí, 牙 yá, 问 wèn …): 10/23 beda nada atau vokal.
- Panjang bagian bersuara: guru rata-rata **0,64 s** (0,42–0,84), P3 rata-rata **0,35 s** (q 0,20; h 0,23; m 0,24).
- File `py-i-k` berisi dua suku kata.
- **Dengung sebelum konsonan** (dilihat di spektrogram 2026-12-01): `py-i-b` (±100 ms getaran sebelum bibir membuka —
  b gaya Inggris/Indonesia), `py-i-p` (±50 ms), `py-i-k`, `py-i-j`, `py-i-x`, `py-i-sh`, `py-i-z` diawali gumpalan
  bersuara sebelum letupan/desis. Guru (suara sudah dipisah dari musik dengan Spleeter) tidak punya dengung ini.
  Penyebab belum pasti: b dibuat langsung oleh P3 ("text + 。"), p/k lewat potongan bingkai, j/x/sh/z lewat
  penyetelan nada metode A. d, g, t bersih.
- Hembusan guru (suara dipisah dari musik): t ±95–115 ms, k ±100–130 ms; d dan g ±5–35 ms; b ±0.
  P3: t ±70 ms, d dan g ±10 ms (sudah benar). p guru tidak terukur pasti (pemisah musik ikut meredam desah napas).
- Contoh nada: P3 nada 2 dan 3 sama-sama "turun sedikit lalu naik", rentang 4–6 semitone; guru 10–15.
  衣 yī tidak datar (4,6 st), 骂 mà dan 意 yì naik dulu sebelum turun, 椅 yǐ hanya turun.
- Panjang contoh nada guru TIDAK lebih lama dari P3 (á/ǎ ±0,42 s; P3 0,37–0,42 s) → nada diperbaiki bentuknya, bukan diperlambat.

## Yang dikerjakan
### A. Bunyi huruf (23 file baru)
1. Data: tambah di `data/basics/basics.json` per huruf awal satu butir bunyi huruf (field baru, mis. `reading`:
   `{"hanzi","pinyin","audioId"}`), **audioId baru** `py-r-<huruf>` — file lama `py-i-*` TIDAK ditimpa
   (`py-i-g` dipakai uji dengar ronde 3 di `samples-tone.html`; hasil pemilik belum masuk).
   Cara baca (semua nada 1, ikut ucapan guru yang terukur):
   b 玻 bō · p 坡 pō · m 摸 mō · f fō · d dē · t tē · n nē · l lē · g 哥 gē · k 科 kē · h 喝 hē · j 基 jī · q 七 qī ·
   x 西 xī · zh 知 zhī · ch 吃 chī · sh 诗 shī · r rī · z 资 zī · c 雌 cī · s 思 sī · y 衣 yī · w 乌 wū.
   Untuk fō, dē, tē, nē, lē, rī: pilih huruf/teks masukan yang membuat P3 mengucapkan suku kata itu dengan nada 1
   (cek pypinyin/Whisper); kalau P3 tidak bisa, pakai metode A Tahap 0 (samakan kontur nada ke audio-cmn) — suara tetap P3.
2. **Diperlambat sesuai video**: target panjang bagian bersuara = panjang guru per huruf (tabel di laporan),
   minimal 0,50 s, maksimal 0,85 s. Yang diperpanjang **hanya vokalnya**; bagian konsonan (letupan, hembusan p/t/k/q/c/ch,
   desis f/s/sh/x/h) tidak ikut diregang, supaya b/p tetap berbeda. Tinggi nada tidak berubah. Volume −16 LUFS seperti 4c.
3. Cek tiap file: Whisper (suku kata benar), pengecek nada (datar = nada 1), panjang dalam target, tidak ada klik,
   satu suku kata saja, **tanpa dengung/gumpalan bersuara sebelum konsonan** (cek otomatis: tidak ada getaran
   suara > 15 ms sebelum letupan/desis, kecuali m n l r y w yang memang bersuara). Hembusan: p/t/k/q/c/ch > 30 ms, b/d/g/j/z/zh ≤ 30 ms dan tanpa getaran sebelum letupan
   (Li 2025: tanpa hembusan 0–30 ms, dengan hembusan > 30 ms; bandingkan juga dengan audio-cmn tanpa musik).
4. Layar Tahap 0 pinyin: kartu huruf memutar bunyi huruf (`py-r-*`), lalu contoh kata yang sudah ada tetap tampil
   sebagai kata (mis. b → bō, lalu 八 bā). Tombol "Pelan" tetap = file yang sama diperlambat.

### B. Contoh nada Tahap 0 (perbaiki bentuk, bukan panjang)
Butir `tn-*` (妈麻马骂, 八拔把爸, 衣姨椅意, 汤糖躺烫): bentuk target untuk contoh mengajar
nada 1 datar; nada 2 mulai rendah, sedikit/tidak turun, naik tajam ≥ 8 st di akhir; nada 3 turun ≥ 6 st, tertahan
di bawah, naik lagi; nada 4 mulai paling tinggi dan langsung turun ≥ 8 st. File baru dengan audioId baru
(mis. `tn2-*`), file lama tidak ditimpa sampai hasil uji dengar ronde 3 masuk. Hanya untuk contoh nada Tahap 0;
kata/kalimat HSK 1 tidak diubah (tetap ukuran biasa 55/35/214/51).
Keputusan pemilik tetap berlaku: 五, 椅, 机/鸡 tetap suara P3 (tidak pakai rekaman asli sebagai suara akhir).

### C. Cara mengajar (kecil, opsional bila waktu cukup)
Warna nada situs yang sudah ada tetap dipakai (theme.css --tone-1..4; jangan ganti ke warna video). Tambahan bila waktu
cukup: gambar gerakan tangan per nada; urutan kartu tetap. Jangan meniru pinyin
angka tanpa perubahan nada (一百 ditulis yī bǎi di video — situs kita tetap mengajarkan yì bǎi).

## Penerimaan
- 23 file `py-r-*` + file contoh nada baru ada, lolos cek di atas; laporan angka sebelum/sesudah per huruf di
  `docs/tasks/task-0b-hasil.md` (panjang, nada, hembusan, Whisper).
- Halaman uji dengar: bagian baru "Tahap 0b" di `samples-tone.html` (bunyi lama vs baru per huruf + contoh nada),
  bagian 1–4 lama tidak berubah.
- npm ci, typecheck, lint, build, test, `check:data` lolos; cek browser 375/1920 px, axe 0.
- Status setelah selesai: "menunggu telinga pemilik" (Butuh pemilik: dengarkan bagian Tahap 0b).
- Task 10 (rilis v1.0.0) menunggu task ini juga.

---

## Ronde 2 (permintaan pemilik 2026-12-02)

Hasil dengar pemilik (samples-tone.html bagian 5, 2026-12-02):
- Bunyi huruf: 22/23 "baru lebih baik" (b p m f d t n l g k h **j** q x zh ch sh **r** c s y w). **z dikosongkan** = aneh / belum pas.
- Contoh nada: hanya 汤 糖 躺 烫 (tāng táng tǎng tàng) "baru". **12 dikosongkan** = aneh / belum pas:
  妈 麻 马 骂, 八 拔 把 爸, 衣 姨 椅 意 (versi lama juga tidak dipilih).
- Pemilik: "check kembali" yang belum pas terhadap video; rujukan tambahan menyusul dari pemilik.
Cakupan (dipilih pemilik): **hanya yang belum pas** (z + 12 contoh nada). Yang sudah disetujui tidak disentuh.

Model: Opus. Cabang: `task-0b2` (dari main). Jalur suara tetap jalur 4c/tts-basics (`scripts/tts-basics`,
`basics-audio.yml`), tanpa jalur kedua. Suara tetap P3, rekaman asli hanya sebagai patokan ukur.

### Petunjuk dari alat ukur (dugaan, harus dibuktikan dengan angka)
Lihat transkrip Whisper di `task-0b-hasil.md`:
- seri 八 拔 把 爸: Whisper mendengar "嘣吧 / 嗯吧 / Bub" = ada bunyi tambahan sebelum b → kemungkinan **dengung
  (getaran) sebelum letupan b** seperti `py-i-b` lama, atau suku kata ganda. Bunyi huruf b (`py-r-b`, lolos di telinga
  pemilik) bersih — bandingkan.
- seri 衣 姨 椅 意: Whisper mendengar "耶 (yē)" dan mengarang teks → **vokal i kemungkinan terdengar seperti "ie/ye"**
  atau kualitas suara rusak setelah penyetelan nada besar. `py-r-y` (yī, lolos) bisa jadi pembanding vokal.
- seri 妈 麻 马 骂: 麻 terdengar "妈妈" (dua suku kata?), 骂 "Mario/玛丽" → kemungkinan suku kata terpecah/ganda,
  atau naik-turun nada yang terlalu besar/kaku terdengar seperti mesin.
- seri 汤 (lolos) dipakai sebagai contoh "yang benar": cari apa yang beda (dasar file P3, kekuatan penyetelan, panjang).
- z (zī): Whisper selalu gagal ("叮咚", "音乐"); cek desis z (harus "ts" tanpa hembusan, desis pendek lalu vokal ɿ),
  vokal, dan dengung.

### Yang dikerjakan
1. **Diagnosa dulu, per file, dengan angka** (sebelum membuat ulang): untuk 13 file (`py-r-z`, 12 `tn2-*`) dan
   pembandingnya (`tn2-tang*`, `py-r-b`, `py-r-y`, `py-r-zh`, `py-r-c`, `py-r-s`, file lama `tn-*`, `py-i-z`), ukur:
   jumlah suku kata (puncak energi), getaran sebelum letupan, panjang, kontur nada (st, titik demi titik),
   kehalusan kontur (lompatan F0 antar bingkai, retak/patah), formant vokal F1/F2 dibanding rekaman asli audio-cmn
   suku kata yang sama (ma1–4, ba1–4, yi1–4, zi1; sudah dipakai metode A), jitter/shimmer/HNR sebelum vs sesudah
   penyetelan (tanda suara "mesin"/kasar). Tulis temuan di `docs/tasks/task-0b2-hasil.md`.
2. **Buat ulang** 13 file itu dengan **audioId baru** (mis. `tn3-*`, `py-r2-z`); file `py-i-*`, `py-r-*`, `tn-*`,
   `tn2-*` tidak ditimpa. Cara yang boleh dicoba (pilih berdasar diagnosa): dasar P3 lain (huruf/fonem/bingkai lain
   yang bunyi suku katanya bersih), buang dengung sebelum letupan, kontur nada yang lebih halus dan mengikuti bentuk
   guru/rekaman asli (bukan garis patah), penyetelan lebih ringan bila penyetelan besar merusak suara, menyalin cara
   yang membuat seri 汤 lolos. Patokan bentuk tetap seperti ronde 1 (nada 1 datar; 2 rendah lalu naik tajam;
   3 turun, tertahan, naik; 4 langsung turun) dan guru ±10–15 st, tetapi **kealamian suara lebih penting** daripada
   mengejar angka st maksimum.
3. Cek tiap file baru: Whisper (huruf/suku kata benar), pengecek nada, satu suku kata, tanpa getaran sebelum
   letupan, tanpa klik, HNR/jitter tidak lebih buruk dari file asli P3 tanpa setelan, vokal dekat rekaman asli.
4. **Pasang persetujuan pemilik**: j dan r (`py-r-j`, `py-r-r`) disetujui telinga pemilik 2026-12-02 walau Whisper
   gagal → situs memakai file itu (catat sebagai "disetujui pemilik"). z di situs tetap contoh kata saja sampai
   file baru disetujui. Contoh nada 汤 糖 躺 烫 tetap `tn2-*`. Contoh nada 12 lainnya di situs tidak diubah dulu
   (tetap seperti sekarang) sampai pemilik memilih di ronde 2.
5. Halaman uji dengar: bagian baru **"6. Tahap 0b ronde 2"** di `samples-tone.html`: per butir tiga pilihan untuk
   didengar (lama `tn-*`/`py-i-z`, ronde 1 `tn2-*`/`py-r-z`, ronde 2 baru) + pilihan "Ronde 2 lebih baik / Ronde 1 /
   Lama / Masih aneh", tombol salin hasil. Bagian 1–5 tidak berubah.
6. Rujukan tambahan dari pemilik (bila dikirim selama/ setelah ronde ini) dipakai sebagai patokan ukur tambahan;
   video/audionya tidak di-commit.

### Penerimaan
- 13 file baru lolos cek nomor 3 (yang gagal dicatat jujur dengan angka, tetap ditampilkan di halaman uji dengar
  dengan tanda "mesin pengecek ragu").
- `task-0b2-hasil.md` berisi diagnosa sebelum dan angka sesudah per file.
- npm ci, typecheck, lint, build, test, `check:data` lolos; tes Python tts-basics lolos; cek browser 375/1920 px, axe 0
  pada samples-tone.html dan layar Tahap 0.
- Status setelah selesai: "menunggu telinga pemilik" (Butuh pemilik: dengarkan bagian 6).
