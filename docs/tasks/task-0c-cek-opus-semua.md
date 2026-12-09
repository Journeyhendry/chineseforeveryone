# Pemeriksaan menyeluruh semua suara Tahap 0 (hanya laporan)

Dibuat 2026-12-09 (Opus). Hanya membaca dan mengukur: tidak ada file suara, `basics.json`, atau kode yang diubah. Tidak ada suara/video ChineseFor.Us yang diunduh atau dipakai (hanya angka di `data/reference/chinesefor-us.json` dan angka di dokumen sebelumnya).

**Penting:** Claude tidak bisa mendengar. Semua di bawah adalah hasil alat ukur. Alat ukur mesin hanya cocok ±60 % dengan telinga pemilik, jadi:
- **SALAH ANGKA** = angka jauh di luar batas literatur DAN penutur asli (kedua sumber sepakat). Bukan "pasti jelek di telinga", tetapi hampir pasti tidak sesuai bunyi Mandarin baku.
- **PERLU TELINGA** = angka di pinggir batas, atau alat ukur ragu. Telinga yang memutuskan.
- **LOLOS** = angka di dalam batas. **Bukan berarti suaranya bagus**; hanya tidak ada angka yang menyimpang.

Status situs yang dipakai: `main` commit `34bdaac` (6 suara Ronde 5 sudah terpasang: 资 雌 衣 中 云 拔). Hasil Ronde 5 dihormati: 6 file pilihan pemilik dihitung LOLOS (aturan 4: telinga pemilik); 五 tetap file sekarang; 躺 机 椅 versi Baru tidak disarankan lagi.

## Ringkasan

**201 file suara dipakai situs Tahap 0** (tanpa halaman uji dengar):

| Status | Jumlah |
|---|---|
| LOLOS | 121 |
| PERLU TELINGA | 49 |
| SALAH ANGKA | 31 |

Per bagian:

| Bagian | LOLOS | PERLU TELINGA | SALAH ANGKA |
|---|---|---|---|
| Huruf awal: contoh kata (八 坡 摸 …) | 12 | 3 | 8 |
| Huruf awal: cara baca (bō pō mō …) | 19 | 2 | 2 |
| Bunyi akhir (a o e …) | 18 | 8 | 2 |
| Nada: soal/latihan tebak nada (`tn-*`) | 7 | 4 | 5 |
| Nada: contoh ajar (`tn2/3/4-*`) | 14 | 1 | 1 |
| Nada ringan | 4 | 1 | 0 |
| Perubahan nada (3+3, 不, 一) | 14 | 3 | 0 |
| Radikal: contoh kata | 19 | 19 | 8 |
| Susunan huruf | 3 | 2 | 2 |
| Angka 1–10 | 4 | 5 | 1 |
| Salam | 7 | 1 | 2 |

Volume semua file baik: −16 LUFS (selisih ≤ 0,3).

## 5 temuan terpenting

1. **Ada bunyi tambahan sebelum konsonan di 11 file** (±120–190 ms, hampir sekeras vokal). Hasilnya terdengar seperti 2 suku kata. Whisper sendiri menulis 2 huruf: 鸡/机 → "无稽", 西 → "押忍", 诗 → "不是", 很 → "无痕", 新 → "不信", 吃 → "音讯", 茶 → "以下", 汉 → "遗憾", 姐 → "空姐", 怎 → "午餐". File: `py-i-j` = `rd-ji1-673a`, `py-i-x`, `py-i-sh`, `py-f-en`, `py-f-in`, `rd-chi1-5403`, `rd-cha2-8336`, `rd-han4-6c49`, `rd-jie3-59d0`, `rd-zen3-600e`. Mereka lolos gerbang lama karena gerbang hanya memeriksa "bunyi target ada di transkrip", bukan "jumlah suku kata". Ini juga menjelaskan kenapa 机 "terdengar aneh" bagi pemilik.
2. **你好 di bagian Salam (`ph-nihao`) tidak berubah nada.** 你 turun lalu datar rendah (nada 3), bukan naik (ní). Padahal aturan 3+3 diajarkan di Tahap 0, dan file 你好 di bagian Perubahan nada (`sd-nihao`) sudah benar. 你们好 (`ph-nimenhao`) juga janggal: 们 (nada ringan) panjang dan naik, 好 di akhir terpotong ±0,08 dtk.
3. **Soal tebak nada masih memakai file lama yang sudah diperbaiki di 0b.** Soal (`tn-*`) tidak ikut diganti saat contoh ajar diganti. Di 八 爸 把 (`tn-ba1/3/4`) masih ada dengung ±100 ms sebelum b, yang sudah dibuang di versi 0b. Hal yang sama ada di 八 contoh huruf b/angka 8 (`py-i-b` = `ph-n8`) dan 道 (`rd-dao4-9053`). Lalu 骂 (`tn-ma4`) hanya turun ±3,5 st lalu naik lagi (penutur asli ±7–9 st), 衣 (`tn-yi1`) naik-turun 3,3 st, dan 椅 (`tn-yi3`) turun terus tanpa naik. Akibatnya, nilai murid di soal nada bisa salah karena suaranya.
4. **Desis j/zh/z hampir hilang, dan hembusan t pada 躺 hilang.** Ukuran: 资 `py-i-z` 21 ms, 知 `py-i-zh` 26 ms, `py-r-zh` 21 ms, 基 `py-r-j` 26 ms, 找 `rd-zhao3` 27 ms. Penutur asli ±65–85 ms. Lalu 躺 (`tn2-tang3` contoh ajar, `tn-tang3` soal): hembusan t hanya ±26 ms (penutur asli ±98 ms), jadi bisa terdengar "dǎng". Contoh huruf q 七 (`py-i-q`) hembusannya 90 ms (asli ±189 ms) dan suaranya pendek (0,29 dtk). `py-r-j`, `py-r-zh`, dan `tn2-tang3` pernah disetujui telinga, tetapi persetujuan itu hanya membandingkan dengan versi lama. Literatur dan penutur asli sepakat angkanya terlalu kecil. Versi Baru 躺/机 di Ronde 5 juga ditolak, jadi yang perlu dibuat adalah **versi ketiga**, bukan memilih ulang.
5. **Penjelasan Tahap 0 untuk b d g / j zh z mengajarkan "bergetar" (seperti b d j Indonesia).** Contohnya: j "mirip j di *jin*", zh "j yang berat", z "dz". Padahal di Mandarin bedanya **hembusan**, bukan getar. Pembelajar Indonesia jadi cenderung mengucapkan 八 sebagai "mba"/"ba" bergetar, sama seperti dengung di file-file di atas. Lalu q dijelaskan "mirip c di *cium*", padahal c Indonesia tanpa hembusan (itu justru j Mandarin). Rincian di bagian Konsep.

## Daftar prioritas

### A. Harus dibuat ulang (angka pasti salah, dipakai situs)
Semua tetap suara P3, lewat jalur yang ada. Untuk tiap file baru, tambahkan di gerbang: **jumlah huruf di transkrip Whisper = jumlah suku kata**, dan **tidak ada bagian bersuara ≥ 60 ms sebelum konsonan**.
1. `ph-nihao` 你好: boleh langsung memakai suara `sd-nihao` yang sudah benar (keputusan untuk sesi pelaksana).
2. 11 file berbunyi tambahan (temuan 1). Untuk 机 (`rd-ji1-673a`) buat versi ketiga: tanpa bunyi tambahan, desis j ±60–90 ms, dan jangan pakai `tn4-ji1` (ditolak pemilik).
3. Dengung sebelum b/d: `tn-ba1`, `tn-ba3`, `tn-ba4`, `py-i-b`/`ph-n8`, `rd-dao4-9053`. Untuk soal `tn-ba*`, paling sederhana memakai file contoh ajar yang sudah lolos (`tn4-ba1`, `tn4-ba2`, `tn4-ba3`, `tn3-ba4`).
4. Desis j/zh/z lemah: `py-i-z`, `py-i-zh`, `py-r-j`, `py-r-zh`, `rd-zhao3-627e`. Ini sama dengan rencana stage B2 di `task-0c.md` poin 6b.
5. 躺 (`tn2-tang3`, `tn-tang3`): hembusan t ±80–110 ms, bentuk nada 3 tetap. Versi ketiga, bukan `tn4-tang3`.
6. Nada salah bentuk atau terlalu pendek: `tn-ma4` 骂, `cp-nan2` 男, `cp-guo2` 国 (nada 2 hampir tidak naik), `ph-nimenhao` 你们好, `py-i-m` 摸 (0,26 dtk), `py-i-q` 七.

### B. Cukup didengar pemilik (10 butir, urut paling penting)
1. **早上好** (`ph-zaoshanghao`): apakah 早 terdengar rendah (nada 3)? Alat mengukur 早 tinggi, setinggi nada 1.
2. **一 / 衣** (`tn-yi1` di soal, `ph-n1`, `sd-yi`): apakah terdengar datar tinggi, atau naik lalu turun?
3. **椅** (`tn-yi3` di soal = `rd-yi3-6905`): apakah terdengar nada 3, atau nada 4/1 yang lemah? Suaranya turun terus tanpa naik. Contoh ajar `tn3-yi3` sudah baik.
4. **好吗** (`tn-n-haoma`): apakah 吗 terdengar ringan, atau seperti "má"?
5. **不要** (`sd-buyao`): apakah 不 terdengar naik (bú)? Ini contoh inti aturan 不.
6. **拔** di soal (`tn-ba2`): naiknya lemah (3,8 st) dan ada dengung kecil. Apakah masih jelas nada 2?
7. **忙** di radikal (`rd-mang2-5fd9`): ini masih suara lama yang di Ronde 4 dinilai "terdengar nada 3". Bunyi akhir ang sudah diganti `py-r3-f-ang`. Apakah radikal 忙 ikut diganti?
8. **一年** (`sd-yinian`): apakah 年 terdengar naik?
9. **Nada 4 yang naik dulu** (`py-f-ve` 月, `rd-xie4-8c22` 谢, `rd-zhu4-4f4f` 住, `rd-han4` 汉): apakah terdengar "naik-turun" (seperti 2+4), bukan turun tegas?
10. **Desis s/sh/x pendek** (`py-i-s` 思 27 ms, `py-r-s` 思, `py-r-sh` 诗, `ph-n4` 四, `rd-shuo1` 说): apakah s/sh masih jelas? Penutur asli ±180–220 ms.

### C. Aman dibiarkan
- 121 file LOLOS. Di antaranya: 19 cara baca huruf (bō pō mō …, tempo guru yang disetujui 0b), semua contoh ajar nada kecuali 躺 (salah) dan 汤 (agak pendek), 14 dari 17 contoh perubahan nada, 7 dari 10 salam, nada ringan 哥哥 爸爸 谢谢 我的, dan 6 file Ronde 5.
- Volume (−16 LUFS) semua sudah seragam.
- Geseran kecil di bagian hening 15 file (`py-i-zh`, `tn-ba4`, `tn4-ba2` dan file uji dengar): tidak terdengar, cukup dicatat.
- 五 (`ph-n5`/`py-f-u`): nada 3-nya lemah menurut alat, tetapi pemilik sudah memilih "Sekarang". Biarkan.

## Konsep: apakah penjelasan Tahap 0 (ID+EN) benar?

**Sudah benar:** nada 1 tinggi datar (55), nada 2 naik dari tengah (35), nada 3 turun lalu naik sedikit dan di tengah kalimat hanya rendah (214 / 21), nada 4 turun tajam (51), dan nada ringan pendek dengan tinggi mengikuti suku kata sebelumnya. Aturan 3+3, 不, dan 一 lengkap dan benar. Catatan y/w "bukan bunyi awal sungguhan" benar. Penjelasan ui = uei, iu = iou, un = uen ("vokal utama") benar. Catatan zhi/chi/shi/ri/zi/ci/si "bukan i" benar. Penjelasan ü dan aturan titik hilang setelah j q x y benar.

**Perlu dibetulkan (urut penting):**
1. **b d g, j zh z diajarkan lewat bunyi bergetar.** j "mirip j di *jin*", zh "j yang berat", z "dz" (EN "ds in kids"), dan b belum punya catatan. Di Mandarin keenamnya **tanpa getar dan tanpa hembusan**. Padanan Indonesia yang paling dekat justru p t k c yang lembut: b ≈ p di "pagi", d ≈ t, g ≈ k, j ≈ c di "cari" dengan lidah datar, zh ≈ c dengan lidah ditekuk, z ≈ "ts" tanpa hembusan. Pasangannya (p t k q ch c) = yang sama ditambah hembusan kuat.
2. **q "mirip c di *cium*"**: c Indonesia tidak berhembus, jadi itu justru j Mandarin. Sebaiknya: "c di *cium* + hembusan kuat (kertas bergerak)".
3. **h "dari tenggorokan"**: h Mandarin dibuat di pangkal lidah dekat langit-langit belakang (seperti "kh" ringan). "Tenggorokan" adalah h Indonesia. Cukup hapus kata "tenggorokan".
4. **Nada 3:** tambahkan "nada paling rendah dan paling panjang". Tambahkan juga "di depan nada 1/2/4/ringan hanya turun-rendah", supaya cocok dengan suara 你们/老师/我的.
5. **Pengantar pinyin:** "suku kata = awal + akhir + nada" sebaiknya diberi tambahan "bunyi awal boleh kosong (ā, ài, ān)".
6. **一个 yí ge:** tambahkan catatan "个 aslinya gè (nada 4), jadi 一 jadi yí". Tanpa catatan ini contohnya tampak melanggar aturan, karena tertulis ge (ringan).
7. **EN e "u in but"** dan **ID e "ê di emas"**: masih bisa diterima. Lebih aman ditambah "seperti e pepet Indonesia, lidah ditarik ke belakang".

## Bunyi akhir yang masih hilang di situs (`main`)
Ada di situs: 28 bunyi akhir. Masih hilang: **ua, uai, uan, üan, iang, uang, iong** (sesuai PRD 0c). Selain itu juga **ueng** (weng 翁) dan **ê** (jarang, boleh dilewati). Daftar baku ±36, jadi setelah 7 + ueng = 36. Ketujuhnya ada di cabang `task-0c` (stage C, tabel suku kata) yang belum masuk `main`, jadi tidak diperiksa di sini. ueng tidak ada di daftar PRD: tambahkan.

## Metode ajar yang masih kurang
Yang sudah direncanakan di stage D tetapi belum ada di `main`: dengar-ulangi (jeda menirukan), pasangan pembeda, latihan mendengar, "vokal utama", dan gambar mulut ü. Tambahan yang penting untuk murid Indonesia:
1. **Pasangan hembusan** b/p, d/t, g/k, j/q, z/c, zh/ch, dengan latihan kertas. Ini kesalahan paling umum orang Indonesia, dan terkait langsung dengan konsep nomor 1.
2. **Pasangan nada dua suku kata** (20 kombinasi, mis. māma–máma). Nada jarang terdengar sendiri. Saat ini hanya ada 4 set satu suku kata.
3. **Pasangan lidah lurus vs ditekuk** (z/zh, c/ch, s/sh) dan j q x vs zh ch sh.
4. **-n vs -ng** (an/ang, en/eng, in/ing) dalam bentuk latihan dengar, bukan hanya catatan.
5. **Aturan letak tanda nada** (a > o/e > …; iu/ui tanda di huruf terakhir).
6. **儿化 (akhiran -r)**: HSK 1 memuat 一块儿, 好玩儿, 面条儿, 没事儿, tetapi Tahap 0 belum menjelaskan -r.
7. **Nada 3 setengah dan nada ringan setelah tiap nada** (1/2/3/4 + ringan) sebagai latihan dengar.

## Cara kerja dan batas
- **Diukur sendiri** (Praat lewat parselmouth + ffmpeg) di 267 file mp3 Tahap 0. Yang diukur: panjang bunyi, mulai bersuara, bunyi sebelum getar suara (hembusan/desis), kontur nada 10 titik, bunyi bersuara tambahan sebelum konsonan, dengung sebelum b/d/g, dan LUFS. Transkrip Whisper dan tanda lolos diambil dari `manifest.json` (Whisper tidak dijalankan ulang). `tone-score.yml` tidak perlu dijalankan.
- **Alat ukur dikalibrasi dulu pada penutur asli** dengan alat yang sama. Lingua Libre di repo (173 rekaman satu suku kata, beberapa penutur) memberi: t 102, c 178, q 207, x 202, j 84, z 76, zh 108, s 177, sh 219 ms. Angka ini dekat dengan angka di PRD (t 98, c/ch 143, q 189, x 197). Panjang suku kata: nada 1 0,54, nada 2 0,54, nada 3 0,58, nada 4 0,41 dtk. Untuk nada 1, alat ini sedikit lebih panjang karena desis awal ikut terhitung. Ditambah 76 rekaman suku kata audio-cmn (satu penutur, diambil lewat git, CC BY-SA, hanya untuk ukur).
- **Batas status:** nada 1 rentang ≤ 2,2 st LOLOS, > 3,5 SALAH. Nada 2 naik ≥ 4,5 st LOLOS, < 2,5 SALAH. Nada 3 rentang ≥ 3,5 LOLOS, < 2,0 SALAH. Nada 4 turun ≥ 5 LOLOS, < 3,5 SALAH. Panjang: di luar 10–90 % penutur asli (±10 %) = PERLU TELINGA; < 0,75× batas bawah atau > 1,6× batas atas = SALAH. Hembusan p t k q c ch dan desis j z zh: < ½ atau > 2,2× nilai tengah penutur asli = SALAH. Desis s sh x f h yang pendek hanya PERLU TELINGA, karena bunyinya tetap dikenali walau pendek.
- **Cara baca huruf** (bō pō mō …) dinilai terhadap tempo guru 0,5–0,85 dtk (keputusan 0b). Selain itu dinilai terhadap tempo penutur asli (keputusan 2026-12-09).
- **Batas:**
  - Suku kata dalam kata 2–3 huruf dibagi dengan perkiraan, jadi 31 file kata/frasa diperiksa per suku kata dari jejak nada lalu dinilai manual.
  - Kealamian (bunyi robot, serak) tidak bisa diukur.
  - Untuk p dan c, rekaman penutur asli sedikit.
  - Tabel suku kata stage C ada di cabang, bukan `main`, jadi tidak termasuk.
  - Suara kalimat adegan (`scene/*.mp3`) yang dibuka dari Tahap 0 tidak termasuk.

## Tabel 1 · 201 file yang dipakai situs
Urutan mengikuti `basics.json`. "st" = semiton (1 st ≈ selisih satu not piano). "asli" = nilai tengah penutur asli.

| id | kata | peran | nada target | nada terukur | durasi dtk / target | friksi-hembusan ms (target) | LUFS | Whisper | status | catatan |
|---|---|---|---|---|---|---|---|---|---|---|
| `py-i-b` | 八 bā | huruf awal: contoh kata | 1 (55) | datar ±0,7 st | 0,41 / 0,45 (0,36–0,62) | 46 (b: 25) | -16,1 | lolos | **SALAH ANGKA** | dengung ±90 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b) |
| `py-r-b` | 玻 bō | huruf awal: cara baca | 1 (55) | datar ±0,1 st | 0,69 / 0,5–0,85 (tempo guru, disetujui 0b) | 22 (b: 25) | -16,1 | lolos | **LOLOS** |  |
| `py-i-p` | 坡 pō | huruf awal: contoh kata | 1 (55) | datar ±2,7 st | 0,45 / 0,45 (0,36–0,62) | 54 (p: 90) | -16,1 | lolos | **PERLU TELINGA** | nada 1 kurang datar (2,7 st); ada dengung pendek ±80 ms sebelum konsonan; hembusan/desis p pendek (54 ms; asli ±90) |
| `py-r-p` | 坡 pō | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,62 / 0,5–0,85 (tempo guru, disetujui 0b) | 91 (p: 90) | -16,0 | lolos | **LOLOS** |  |
| `py-i-m` | 摸 mō | huruf awal: contoh kata | 1 (55) | datar ±1,6 st | 0,26 / 0,45 (0,36–0,62) | 5 | -16,1 | lolos | **SALAH ANGKA** | terlalu pendek (0,26 dtk) |
| `py-r-m` | 摸 mō | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,84 / 0,5–0,85 (tempo guru, disetujui 0b) | 15 | -16,2 | lolos | **LOLOS** |  |
| `py-i-f` | 发 fā | huruf awal: contoh kata | 1 (55) | datar ±0,6 st | 0,40 / 0,45 (0,36–0,62) | 42 (f: 130) | -16,0 | lolos | **LOLOS** |  |
| `py-r-f` | 佛 fō | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,62 / 0,5–0,85 (tempo guru, disetujui 0b) | 101 (f: 130) | -16,2 | lolos | **LOLOS** |  |
| `py-i-d` | 德 dé | huruf awal: contoh kata | 2 (35) | naik 5,7 st, turun dulu 2,3 | 0,38 / 0,52 (0,44–0,65) | 27 (d: 25) | -16,0 | lolos | **PERLU TELINGA** | agak pendek (0,38 dtk) |
| `py-r-d` | 嘚 dē | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,68 / 0,5–0,85 (tempo guru, disetujui 0b) | 27 (d: 25) | -16,1 | lolos | **LOLOS** |  |
| `py-i-t` | 特 tè | huruf awal: contoh kata | 4 (51) | turun 8,9 st | 0,36 / 0,40 (0,31–0,51) | 87 (t: 98) | -16,0 | lolos | **LOLOS** |  |
| `py-r-t` | 特 tē | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,81 / 0,5–0,85 (tempo guru, disetujui 0b) | 71 (t: 98) | -16,0 | lolos | **LOLOS** |  |
| `py-i-n` | 拿 ná | huruf awal: contoh kata | 2 (35) | naik 5,6 st, turun dulu 2,0 | 0,47 / 0,52 (0,44–0,65) | 32 | -16,2 | lolos | **LOLOS** |  |
| `py-r-n` | 讷 nē | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,69 / 0,5–0,85 (tempo guru, disetujui 0b) | 25 | -16,1 | lolos | **LOLOS** |  |
| `py-i-l` | 拉 lā | huruf awal: contoh kata | 1 (55) | datar ±0,6 st | 0,46 / 0,45 (0,36–0,62) | 56 | -16,0 | lolos | **LOLOS** |  |
| `py-r-l` | 乐 lē | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,70 / 0,5–0,85 (tempo guru, disetujui 0b) | 27 | -16,0 | lolos | **LOLOS** |  |
| `py-i-g` | 哥 gē | huruf awal: contoh kata | 1 (55) | datar ±0,8 st | 0,40 / 0,45 (0,36–0,62) | 36 (g: 25) | -16,1 | lolos | **LOLOS** |  |
| `py-r-g` | 哥 gē | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,64 / 0,5–0,85 (tempo guru, disetujui 0b) | 52 (g: 25) | -16,0 | lolos | **LOLOS** |  |
| `py-i-k` | 科 kē | huruf awal: contoh kata | 1 (55) | datar ±1,0 st | 0,66 / 0,45 (0,36–0,62) | 136 (k: 120) | -16,1 | lolos | **LOLOS** |  |
| `py-r-k` | 科 kē | huruf awal: cara baca | 1 (55) | datar ±0,1 st | 0,95 / 0,5–0,85 (tempo guru, disetujui 0b) | 97 (k: 120) | -16,2 | lolos | **LOLOS** |  |
| `py-i-h` | 喝 hē | huruf awal: contoh kata | 1 (55) | datar ±1,5 st | 0,39 / 0,45 (0,36–0,62) | 130 (h: 110) | -16,0 | lolos | **LOLOS** |  |
| `py-r-h` | 喝 hē | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,98 / 0,5–0,85 (tempo guru, disetujui 0b) | 120 (h: 110) | -16,0 | lolos | **LOLOS** |  |
| `py-i-j` | 鸡 jī | huruf awal: contoh kata | 1 (55) | datar ±0,3 st | 0,47 / 0,45 (0,36–0,62) | 44 (j: 80) | -16,0 | lolos | **SALAH ANGKA** | ada bunyi tambahan ±150 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '5G。'); hembusan/desis j pendek (44 ms; asli ±80) |
| `py-r-j` | 基 jī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,78 / 0,5–0,85 (tempo guru, disetujui 0b) | 26 (j: 80) | -16,0 | disetujui pemilik | **SALAH ANGKA** | hembusan/desis j hampir hilang (26 ms; asli ±80); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `py-i-q` | 七 qī | huruf awal: contoh kata | 1 (55) | datar ±0,5 st | 0,29 / 0,45 (0,36–0,62) | 90 (q: 189) | -16,1 | lolos | **SALAH ANGKA** | agak pendek (0,29 dtk); hembusan/desis q hampir hilang (90 ms; asli ±189) |
| `py-r-q` | 七 qī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,88 / 0,5–0,85 (tempo guru, disetujui 0b) | 146 (q: 189) | -16,0 | lolos | **LOLOS** |  |
| `py-i-x` | 西 xī | huruf awal: contoh kata | 1 (55) | datar ±0,3 st | 0,51 / 0,45 (0,36–0,62) | 49 (x: 197) | -16,0 | lolos | **SALAH ANGKA** | ada bunyi tambahan ±155 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '押忍。'); desis x pendek (49 ms; asli ±197) |
| `py-r-x` | 西 xī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,78 / 0,5–0,85 (tempo guru, disetujui 0b) | 162 (x: 197) | -16,1 | lolos | **LOLOS** |  |
| `py-i-zh` | 知 zhī | huruf awal: contoh kata | 1 (55) | datar ±0,3 st | 0,41 / 0,45 (0,36–0,62) | 26 (zh: 70) | -16,1 | lolos | **SALAH ANGKA** | hembusan/desis zh hampir hilang (26 ms; asli ±70); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `py-r-zh` | 知 zhī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,69 / 0,5–0,85 (tempo guru, disetujui 0b) | 21 (zh: 70) | -16,0 | lolos | **SALAH ANGKA** | hembusan/desis zh hampir hilang (21 ms; asli ±70); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `py-i-ch` | 吃 chī | huruf awal: contoh kata | 1 (55) | datar ±0,5 st | 0,39 / 0,45 (0,36–0,62) | 101 (ch: 143) | -16,1 | lolos | **LOLOS** |  |
| `py-r-ch` | 吃 chī | huruf awal: cara baca | 1 (55) | datar ±0,1 st | 0,61 / 0,5–0,85 (tempo guru, disetujui 0b) | 100 (ch: 143) | -16,0 | lolos | **LOLOS** |  |
| `py-i-sh` | 诗 shī | huruf awal: contoh kata | 1 (55) | datar ±0,5 st | 0,52 / 0,45 (0,36–0,62) | 70 (sh: 200) | -16,1 | lolos | **SALAH ANGKA** | ada bunyi tambahan ±140 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '不是。'); desis sh pendek (70 ms; asli ±200) |
| `py-r-sh` | 诗 shī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,85 / 0,5–0,85 (tempo guru, disetujui 0b) | 86 (sh: 200) | -16,1 | lolos | **PERLU TELINGA** | desis sh pendek (86 ms; asli ±200); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `py-i-r` | 日 rì | huruf awal: contoh kata | 4 (51) | turun 6,7 st | 0,32 / 0,40 (0,31–0,51) | 6 | -16,0 | lolos | **LOLOS** |  |
| `py-r-r` | 日 rī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,70 / 0,5–0,85 (tempo guru, disetujui 0b) | 25 | -16,0 | disetujui pemilik | **LOLOS** |  |
| `py-i-z` | 资 zī | huruf awal: contoh kata | 1 (55) | datar ±0,5 st | 0,39 / 0,45 (0,36–0,62) | 21 (z: 70) | -15,9 | lolos | **SALAH ANGKA** | hembusan/desis z hampir hilang (21 ms; asli ±70) |
| `py-r3-z` | 资 zī | huruf awal: cara baca | 1 (55) | datar ±0,1 st | 0,72 / 0,5–0,85 (tempo guru, disetujui 0b) | 96 (z: 70) | -16,0 | disetujui pemilik | **LOLOS** | dipilih telinga pemilik di Ronde 5 (aturan 4) → dianggap LOLOS |
| `py-i-c` | 词 cí | huruf awal: contoh kata | 2 (35) | naik 4,9 st, turun dulu 1,9 | 0,45 / 0,52 (0,44–0,65) | 101 (c: 143) | -16,1 | lolos | **LOLOS** |  |
| `py-r3-c` | 雌 cī | huruf awal: cara baca | 1 (55) | datar ±0,8 st | 0,85 / 0,5–0,85 (tempo guru, disetujui 0b) | 211 (c: 143) | -16,1 | lolos | **LOLOS** | hembusan/desis c panjang (211 ms; asli ±143); dipilih telinga pemilik di Ronde 5 (aturan 4) → dianggap LOLOS |
| `py-i-s` | 思 sī | huruf awal: contoh kata | 1 (55) | datar ±0,7 st | 0,40 / 0,45 (0,36–0,62) | 27 (s: 177) | -15,9 | lolos | **PERLU TELINGA** | desis s pendek (27 ms; asli ±177) |
| `py-r-s` | 思 sī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,96 / 0,5–0,85 (tempo guru, disetujui 0b) | 101 (s: 177) | -16,0 | lolos | **PERLU TELINGA** | desis s pendek (101 ms; asli ±177); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `py-i-y` | 牙 yá | huruf awal: contoh kata | 2 (35) | naik 5,5 st, turun dulu 1,9 | 0,48 / 0,52 (0,44–0,65) | 46 | -16,1 | lolos | **LOLOS** |  |
| `py-r-y` | 衣 yī | huruf awal: cara baca | 1 (55) | datar ±2,0 st | 0,61 / 0,5–0,85 (tempo guru, disetujui 0b) | 46 | -16,0 | lolos | **LOLOS** |  |
| `py-i-w` | 问 wèn | huruf awal: contoh kata | 4 (51) | turun 5,1 st | 0,43 / 0,40 (0,31–0,51) | 17 | -16,1 | lolos | **LOLOS** |  |
| `py-r-w` | 乌 wū | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,64 / 0,5–0,85 (tempo guru, disetujui 0b) | 46 | -15,9 | lolos | **LOLOS** |  |
| `py-f-a` | 阿 ā | bunyi akhir | 1 (55) | datar ±0,5 st | 0,45 / 0,45 (0,36–0,62) | 45 | -16,1 | lolos | **LOLOS** |  |
| `py-f-o` | 波 bō | bunyi akhir | 1 (55) | datar ±0,3 st | 0,38 / 0,45 (0,36–0,62) | 32 (b: 25) | -15,9 | lolos | **LOLOS** |  |
| `py-f-e` | 鹅 é | bunyi akhir | 2 (35) | naik 5,5 st, turun dulu 2,2 | 0,47 / 0,52 (0,44–0,65) | 52 | -16,2 | lolos | **LOLOS** |  |
| `py-r3-f-i` | 衣 yī | bunyi akhir | 1 (55) | datar ±0,0 st | 0,86 / 0,45 (0,36–0,62) | 45 | -16,1 | lolos | **LOLOS** | agak panjang (0,86 dtk); dipilih telinga pemilik di Ronde 5 (aturan 4) → dianggap LOLOS |
| `py-f-u` | 五 wǔ | bunyi akhir | 3 (214) | turun 3,2, naik 2,7 st | 0,47 / 0,60 (0,42–0,72) | 56 | -16,2 | lolos | **PERLU TELINGA** | nada 3 lemah (3,2 st; penutur asli ≥4) |
| `py-f-v` | 雨 yǔ | bunyi akhir | 3 (214) | turun 3,2, naik 2,5 st | 0,42 / 0,60 (0,42–0,72) | 17 | -16,1 | lolos | **PERLU TELINGA** | nada 3 lemah (3,2 st; penutur asli ≥4) |
| `py-f-ai` | 菜 cài | bunyi akhir | 4 (51) | turun 5,6 st | 0,39 / 0,40 (0,31–0,51) | 132 (c: 143) | -16,2 | lolos | **LOLOS** |  |
| `py-f-ei` | 杯 bēi | bunyi akhir | 1 (55) | datar ±0,8 st | 0,41 / 0,45 (0,36–0,62) | 7 (b: 25) | -16,1 | lolos | **LOLOS** |  |
| `py-f-ui` | 对 duì | bunyi akhir | 4 (51) | turun 7,4 st | 0,41 / 0,40 (0,31–0,51) | 67 (d: 25) | -16,1 | lolos | **LOLOS** |  |
| `py-f-ao` | 好 hǎo | bunyi akhir | 3 (214) | turun 2,0, naik 2,7 st | 0,45 / 0,60 (0,42–0,72) | 137 (h: 110) | -16,1 | lolos | **PERLU TELINGA** | nada 3 lemah (2,7 st; penutur asli ≥4) |
| `py-f-ou` | 狗 gǒu | bunyi akhir | 3 (214) | turun 3,6, naik 1,8 st | 0,43 / 0,60 (0,42–0,72) | 52 (g: 25) | -16,2 | lolos | **LOLOS** |  |
| `py-f-iu` | 六 liù | bunyi akhir | 4 (51) | turun 7,7 st | 0,34 / 0,40 (0,31–0,51) | 7 | -16,1 | lolos | **LOLOS** |  |
| `py-f-ie` | 写 xiě | bunyi akhir | 3 (214) | turun 2,3, naik 0,0 st | 0,41 / 0,60 (0,42–0,72) | 137 (x: 197) | -16,1 | lolos | **PERLU TELINGA** | nada 3 lemah (2,4 st; penutur asli ≥4); tanpa naik di akhir (turun terus); desis x pendek (137 ms; asli ±197) |
| `py-f-ve` | 月 yuè | bunyi akhir | 4 (51) | turun 6,4 st, naik dulu 4,1 | 0,48 / 0,40 (0,31–0,51) | 40 | -16,1 | lolos | **PERLU TELINGA** | naik dulu 4,1 st sebelum turun |
| `py-r3-f-er` | 二 èr | bunyi akhir | 4 (51) | turun 7,7 st | 0,49 / 0,40 (0,31–0,51) | 51 | -16,0 | lolos | **LOLOS** | dipasang planner 2026-12-09 tanpa didengar |
| `py-f-an` | 三 sān | bunyi akhir | 1 (55) | datar ±0,8 st | 0,47 / 0,45 (0,36–0,62) | 137 (s: 177) | -16,1 | lolos | **LOLOS** |  |
| `py-f-en` | 很 hěn | bunyi akhir | 3 (214) | turun 1,9, naik 1,7 st | 0,51 / 0,60 (0,42–0,72) | 50 (h: 110) | -16,0 | lolos | **SALAH ANGKA** | nada 3 lemah (2,1 st; penutur asli ≥4); ada bunyi tambahan ±120 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '无痕。') |
| `py-f-in` | 新 xīn | bunyi akhir | 1 (55) | datar ±0,4 st | 0,52 / 0,45 (0,36–0,62) | 60 (x: 197) | -16,1 | lolos | **SALAH ANGKA** | ada bunyi tambahan ±145 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '不信。'); desis x pendek (60 ms; asli ±197) |
| `py-f-un` | 孙 sūn | bunyi akhir | 1 (55) | datar ±0,7 st | 0,40 / 0,45 (0,36–0,62) | 132 (s: 177) | -16,1 | lolos | **LOLOS** |  |
| `py-r3-f-vn` | 云 yún | bunyi akhir | 2 (35) | naik 7,6 st | 0,79 / 0,52 (0,44–0,65) | 31 | -16,1 | disetujui pemilik | **LOLOS** | naik lalu datar di akhir; agak panjang (0,79 dtk); dipilih telinga pemilik di Ronde 5 (aturan 4) → dianggap LOLOS |
| `py-r3-f-ang` | 忙 máng | bunyi akhir | 2 (35) | naik 7,6 st | 0,75 / 0,52 (0,44–0,65) | 21 | -16,0 | lolos | **PERLU TELINGA** | agak panjang (0,75 dtk); dipasang planner 2026-12-09 tanpa didengar |
| `py-f-eng` | 冷 lěng | bunyi akhir | 3 (214) | turun 4,0, naik 2,8 st | 0,47 / 0,60 (0,42–0,72) | 32 | -16,1 | lolos | **LOLOS** |  |
| `py-f-ing` | 星 xīng | bunyi akhir | 1 (55) | datar ±1,0 st | 0,40 / 0,45 (0,36–0,62) | 85 (x: 197) | -16,1 | lolos | **PERLU TELINGA** | desis x pendek (85 ms; asli ±197) |
| `py-r3-f-ong` | 中 zhōng | bunyi akhir | 1 (55) | datar ±0,0 st | 1,22 / 0,45 (0,36–0,62) | 116 (zh: 70) | -16,1 | lolos | **LOLOS** | terlalu panjang (1,22 dtk); dipilih telinga pemilik di Ronde 5 (aturan 4) → dianggap LOLOS |
| `py-f-uo` | 我 wǒ | bunyi akhir | 3 (214) | turun 3,9, naik 2,7 st | 0,43 / 0,60 (0,42–0,72) | 46 | -16,1 | lolos | **LOLOS** |  |
| `py-f-ia` | 家 jiā | bunyi akhir | 1 (55) | datar ±0,3 st | 0,69 / 0,45 (0,36–0,62) | 86 (j: 80) | -16,0 | lolos | **LOLOS** |  |
| `py-f-ian` | 天 tiān | bunyi akhir | 1 (55) | datar ±0,8 st | 0,46 / 0,45 (0,36–0,62) | 96 (t: 98) | -16,1 | lolos | **LOLOS** |  |
| `py-f-iao` | 小 xiǎo | bunyi akhir | 3 (214) | turun 4,1, naik 2,4 st | 0,45 / 0,60 (0,42–0,72) | 75 (x: 197) | -16,1 | lolos | **PERLU TELINGA** | ada dengung pendek ±70 ms sebelum konsonan; desis x pendek (75 ms; asli ±197) |
| `tn-ma1` | 妈 mā | nada: soal/latihan | 1 (55) | datar ±0,4 st | 0,36 / 0,45 (0,36–0,62) | 10 | -16,1 | lolos | **LOLOS** |  |
| `tn3-ma1` | 妈 mā | nada: contoh ajar | 1 (55) | datar ±0,0 st | 0,33 / 0,45 (0,36–0,62) | 6 | -16,1 | lolos | **LOLOS** |  |
| `tn-ma2` | 麻 má | nada: soal/latihan | 2 (35) | naik 5,0 st, turun dulu 2,1 | 0,45 / 0,52 (0,44–0,65) | 15 | -16,1 | lolos | **LOLOS** |  |
| `tn3-ma2` | 麻 má | nada: contoh ajar | 2 (35) | naik 7,6 st | 0,40 / 0,52 (0,44–0,65) | 7 | -16,0 | lolos | **LOLOS** |  |
| `tn-ma3` | 马 mǎ | nada: soal/latihan | 3 (214) | turun 4,5, naik 2,6 st | 0,43 / 0,60 (0,42–0,72) | 27 | -16,2 | lolos | **LOLOS** |  |
| `tn4-ma3` | 马 mǎ | nada: contoh ajar | 3 (214) | turun 5,8, naik 2,6 st | 0,71 / 0,60 (0,42–0,72) | 6 | -16,0 | lolos | **LOLOS** | dipasang planner 2026-12-09 tanpa didengar |
| `tn-ma4` | 骂 mà | nada: soal/latihan | 4 (51) | turun 3,2 st, naik dulu 1,6 | 0,45 / 0,40 (0,31–0,51) | 30 | -16,1 | lolos | **SALAH ANGKA** | nada 4 kurang turun (3,2 st) |
| `tn3-ma4` | 骂 mà | nada: contoh ajar | 4 (51) | turun 8,2 st | 0,33 / 0,40 (0,31–0,51) | 7 | -16,1 | lolos | **LOLOS** |  |
| `tn-ba1` | 八 bā | nada: soal/latihan | 1 (55) | datar ±0,9 st | 0,45 / 0,45 (0,36–0,62) | 32 (b: 25) | -16,1 | lolos | **SALAH ANGKA** | dengung ±100 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b) |
| `tn4-ba1` | 八 bā | nada: contoh ajar | 1 (55) | datar ±0,0 st | 0,56 / 0,45 (0,36–0,62) | 42 (b: 25) | -16,0 | lolos | **LOLOS** | dipasang planner 2026-12-09 tanpa didengar |
| `tn-ba2` | 拔 bá | nada: soal/latihan | 2 (35) | naik 3,8 st | 0,47 / 0,52 (0,44–0,65) | 26 (b: 25) | -16,0 | lolos | **PERLU TELINGA** | naikan nada 2 lemah (3,8 st; penutur asli ≥5); dengung ±50 ms sebelum b |
| `tn4-ba2` | 拔 bá | nada: contoh ajar | 2 (35) | naik 7,6 st | 0,51 / 0,52 (0,44–0,65) | 45 (b: 25) | -16,0 | lolos | **LOLOS** | ada geseran DC kecil di jeda (teknis, tidak terdengar); dipilih telinga pemilik di Ronde 5 (aturan 4) → dianggap LOLOS |
| `tn-ba3` | 把 bǎ | nada: soal/latihan | 3 (214) | turun 3,3, naik 2,8 st | 0,48 / 0,60 (0,42–0,72) | 40 (b: 25) | -16,2 | lolos | **SALAH ANGKA** | nada 3 lemah (3,3 st; penutur asli ≥4); dengung ±100 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b) |
| `tn4-ba3` | 把 bǎ | nada: contoh ajar | 3 (214) | turun 5,7, naik 3,3 st | 0,72 / 0,60 (0,42–0,72) | 12 (b: 25) | -16,0 | lolos | **LOLOS** | dipasang planner 2026-12-09 tanpa didengar |
| `tn-ba4` | 爸 bà | nada: soal/latihan | 4 (51) | turun 8,1 st | 0,48 / 0,40 (0,31–0,51) | 37 (b: 25) | -16,1 | lolos | **SALAH ANGKA** | dengung ±110 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `tn3-ba4` | 爸 bà | nada: contoh ajar | 4 (51) | turun 7,6 st | 0,34 / 0,40 (0,31–0,51) | 7 (b: 25) | -16,1 | lolos | **LOLOS** |  |
| `tn-yi1` | 衣 yī | nada: soal/latihan | 1 (55) | datar ±3,3 st | 0,42 / 0,45 (0,36–0,62) | 57 | -16,1 | lolos | **PERLU TELINGA** | nada 1 kurang datar (3,3 st) |
| `tn3-yi1` | 衣 yī | nada: contoh ajar | 1 (55) | datar ±0,0 st | 0,45 / 0,45 (0,36–0,62) | 30 | -16,0 | lolos | **LOLOS** |  |
| `tn-yi2` | 姨 yí | nada: soal/latihan | 2 (35) | naik 5,5 st, turun dulu 1,6 | 0,46 / 0,52 (0,44–0,65) | 50 | -16,1 | lolos | **LOLOS** |  |
| `tn3-yi2` | 姨 yí | nada: contoh ajar | 2 (35) | naik 8,8 st | 0,44 / 0,52 (0,44–0,65) | 51 | -16,0 | lolos | **LOLOS** |  |
| `tn-yi3` | 椅 yǐ | nada: soal/latihan | 3 (214) | turun 2,3, naik 0,0 st | 0,45 / 0,60 (0,42–0,72) | 41 | -16,0 | lolos | **PERLU TELINGA** | nada 3 lemah (2,3 st; penutur asli ≥4); tanpa naik di akhir (turun terus) |
| `tn3-yi3` | 椅 yǐ | nada: contoh ajar | 3 (214) | turun 5,7, naik 3,2 st | 0,43 / 0,60 (0,42–0,72) | 42 | -16,0 | disetujui pemilik | **LOLOS** | Ronde 5: versi Baru (tn4-yi3) "aneh" → tetap file ini |
| `tn-yi4` | 意 yì | nada: soal/latihan | 4 (51) | turun 7,2 st, naik dulu 3,8 | 0,40 / 0,40 (0,31–0,51) | 57 | -16,1 | lolos | **LOLOS** |  |
| `tn3-yi4` | 意 yì | nada: contoh ajar | 4 (51) | turun 8,1 st | 0,44 / 0,40 (0,31–0,51) | 36 | -16,1 | lolos | **LOLOS** |  |
| `tn-tang1` | 汤 tāng | nada: soal/latihan | 1 (55) | datar ±1,3 st | 0,30 / 0,45 (0,36–0,62) | 95 (t: 98) | -16,1 | lolos | **PERLU TELINGA** | agak pendek (0,30 dtk) |
| `tn2-tang1` | 汤 tāng | nada: contoh ajar | 1 (55) | datar ±0,1 st | 0,30 / 0,45 (0,36–0,62) | 95 (t: 98) | -16,1 | lolos | **PERLU TELINGA** | agak pendek (0,30 dtk); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `tn-tang2` | 糖 táng | nada: soal/latihan | 2 (35) | naik 5,1 st, turun dulu 1,6 | 0,41 / 0,52 (0,44–0,65) | 110 (t: 98) | -16,1 | lolos | **LOLOS** |  |
| `tn2-tang2` | 糖 táng | nada: contoh ajar | 2 (35) | naik 8,1 st | 0,41 / 0,52 (0,44–0,65) | 106 (t: 98) | -16,0 | lolos | **LOLOS** |  |
| `tn-tang3` | 躺 tǎng | nada: soal/latihan | 3 (214) | turun 3,3, naik 2,9 st | 0,42 / 0,60 (0,42–0,72) | 26 (t: 98) | -16,2 | lolos | **SALAH ANGKA** | nada 3 lemah (3,3 st; penutur asli ≥4); hembusan/desis t hampir hilang (26 ms; asli ±98) |
| `tn2-tang3` | 躺 tǎng | nada: contoh ajar | 3 (214) | turun 7,7, naik 2,5 st | 0,43 / 0,60 (0,42–0,72) | 26 (t: 98) | -16,2 | lolos | **SALAH ANGKA** | hembusan/desis t hampir hilang (26 ms; asli ±98); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama); Ronde 5: versi Baru (tn4-tang3) "aneh" → tetap file ini |
| `tn-tang4` | 烫 tàng | nada: soal/latihan | 4 (51) | turun 8,0 st | 0,33 / 0,40 (0,31–0,51) | 102 (t: 98) | -16,1 | lolos | **LOLOS** |  |
| `tn2-tang4` | 烫 tàng | nada: contoh ajar | 4 (51) | turun 8,8 st | 0,34 / 0,40 (0,31–0,51) | 100 (t: 98) | -16,0 | lolos | **LOLOS** |  |
| `tn-n-gege` | 哥哥 gēge | nada ringan | 1+ringan | 哥 datar tinggi, 哥(ringan) lebih rendah & pendek | 0,49 / — | — | -16,2 | lolos | **LOLOS** |  |
| `tn-n-baba` | 爸爸 bàba | nada ringan | 4+ringan | 爸 turun 8 st, 爸(ringan) rendah & pendek | 0,46 / — | — | -16,1 | lolos | **LOLOS** |  |
| `tn-n-xiexie` | 谢谢 xièxie | nada ringan | 4+ringan | 谢 turun 6 st, ringan rendah & pendek | 0,58 / — | — | -16,2 | lolos | **LOLOS** |  |
| `tn-n-haoma` | 好吗 hǎoma | nada ringan | 3+ringan | 好 mulai tinggi (≈tinggi nada 1) lalu turun 5 st; 吗 lebih panjang dari 好 dan naik ke atas | 0,49 / — | — | -16,1 | lolos | **PERLU TELINGA** | 好 bisa terdengar nada 4 dan 吗 seperti má (nada 2); nada ringan mestinya pendek |
| `tn-n-wode` | 我的 wǒde | nada ringan | 3+ringan | 我 turun rendah, 的 lebih tinggi & pendek | 0,46 / — | — | -16,1 | lolos | **LOLOS** |  |
| `sd-nihao` | 你好 ní hǎo | perubahan nada | 2+3 | 你 naik ±3 st, 好 turun rendah | 0,54 / — | — | -15,9 | lolos | **LOLOS** |  |
| `sd-henhao` | 很好 hén hǎo | perubahan nada | 2+3 | 很 turun-naik, 好 rendah | 0,54 / — | — | -16,1 | lolos | **LOLOS** |  |
| `sd-keyi` | 可以 ké yǐ | perubahan nada | 2+3 | 可 naik, 以 rendah | 0,55 / — | — | -16,1 | lolos | **LOLOS** |  |
| `sd-shuiguo` | 水果 shuí guǒ | perubahan nada | 2+3 | 水 naik 5 st, 果 turun rendah | 0,56 / — | — | -16,2 | lolos | **LOLOS** |  |
| `sd-bushi` | 不是 bú shì | perubahan nada | 2+4 | 不 naik 5 st, 是 turun 7 st | 0,52 / — | — | -16,0 | lolos | **LOLOS** | ada bunyi kecil 30 ms sebelum 不 (tidak penting) |
| `sd-budui` | 不对 bú duì | perubahan nada | 2+4 | 不 naik, 对 turun 8 st | 0,48 / — | — | -16,0 | lolos | **LOLOS** |  |
| `sd-buyao` | 不要 bú yào | perubahan nada | 2+4 | 不 hanya naik ±2–3 st, 要 turun 6 st | 0,41 / — | — | -16,1 | lolos | **PERLU TELINGA** | bú lemah: bisa terdengar datar/bù — justru contoh inti aturan 不 |
| `sd-buhao` | 不好 bù hǎo | perubahan nada | 4+3 | 不 turun 8 st, 好 rendah | 0,54 / — | — | -16,0 | lolos | **LOLOS** |  |
| `sd-buchi` | 不吃 bù chī | perubahan nada | 4+1 | 不 turun, 吃 datar tinggi | 0,55 / — | — | -15,9 | lolos | **LOLOS** |  |
| `sd-bulai` | 不来 bù lái | perubahan nada | 4+2 | 不 turun, 来 naik 5 st | 0,51 / — | — | -16,0 | lolos | **LOLOS** |  |
| `sd-yi` | 一 yī | perubahan nada | 1 (55) | datar ±3,4 st | 0,42 / 0,45 (0,36–0,62) | 55 | -16,1 | lolos | **PERLU TELINGA** | nada 1 kurang datar (3,4 st) |
| `sd-diyi` | 第一 dì yī | perubahan nada | 4+1 | 第 turun, 一 datar tinggi | 0,64 / — | — | -16,0 | lolos | **LOLOS** |  |
| `sd-yitian` | 一天 yì tiān | perubahan nada | 4+1 | 一 turun, 天 datar | 0,54 / — | — | -16,0 | lolos | **LOLOS** |  |
| `sd-yinian` | 一年 yì nián | perubahan nada | 4+2 | 一 turun 8 st; 年 hampir datar lalu naik ±3 st hanya di ujung | 0,54 / — | — | -16,0 | lolos | **PERLU TELINGA** | nián lemah (penutur asli dalam kata ±5–6 st) |
| `sd-yige` | 一个 yí ge | perubahan nada | 2+ringan | 一 naik 5 st, 个 turun pendek | 0,51 / — | — | -16,1 | lolos | **LOLOS** |  |
| `sd-yixia` | 一下 yí xià | perubahan nada | 2+4 | 一 naik 5 st, 下 turun 8 st | 0,65 / — | — | -16,1 | lolos | **LOLOS** |  |
| `sd-yiban` | 一半 yí bàn | perubahan nada | 2+4 | 一 naik, 半 turun | 0,53 / — | — | -16,1 | lolos | **LOLOS** |  |
| `rd-ni3-4f60` | 你 nǐ | radikal: contoh | 3 (214) | turun 3,3, naik 2,6 st | 0,43 / 0,60 (0,42–0,72) | 22 | -16,0 | lolos | **PERLU TELINGA** | nada 3 lemah (3,3 st; penutur asli ≥4) |
| `rd-ta1-4ed6` | 他 tā | radikal: contoh | 1 (55) | datar ±1,7 st | 0,41 / 0,45 (0,36–0,62) | 71 (t: 98) | -16,2 | lolos | **PERLU TELINGA** | nada 1 agak rendah |
| `rd-xiu1-4f11` | 休 xiū | radikal: contoh | 1 (55) | datar ±1,7 st | 0,35 / 0,45 (0,36–0,62) | 95 (x: 197) | -16,2 | lolos | **PERLU TELINGA** | desis x pendek (95 ms; asli ±197) |
| `rd-zhu4-4f4f` | 住 zhù | radikal: contoh | 4 (51) | turun 5,5 st, naik dulu 5,6 | 0,36 / 0,40 (0,31–0,51) | 122 (zh: 70) | -16,0 | lolos | **PERLU TELINGA** | naik dulu 5,6 st sebelum turun; hembusan/desis zh panjang (122 ms; asli ±70) |
| `rd-chi1-5403` | 吃 chī | radikal: contoh | 1 (55) | datar ±2,9 st | 0,46 / 0,45 (0,36–0,62) | 65 (ch: 143) | -16,0 | lolos | **SALAH ANGKA** | nada 1 kurang datar (2,9 st); ada bunyi tambahan ±130 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '音讯。'); hembusan/desis ch hampir hilang (65 ms; asli ±143) |
| `rd-he1-559d` | 喝 hē | radikal: contoh | 1 (55) | datar ±0,9 st | 0,39 / 0,45 (0,36–0,62) | 122 (h: 110) | -16,1 | lolos | **LOLOS** |  |
| `rd-jiao4-53eb` | 叫 jiào | radikal: contoh | 4 (51) | turun 5,5 st, naik dulu 1,5 | 0,38 / 0,40 (0,31–0,51) | 122 (j: 80) | -16,2 | lolos | **LOLOS** |  |
| `rd-chang4-5531` | 唱 chàng | radikal: contoh | 4 (51) | turun 7,4 st | 0,37 / 0,40 (0,31–0,51) | 81 (ch: 143) | -16,2 | lolos | **PERLU TELINGA** | hembusan/desis ch pendek (81 ms; asli ±143) |
| `rd-ma1-5988` | 妈 mā | radikal: contoh | 1 (55) | datar ±0,4 st | 0,36 / 0,45 (0,36–0,62) | 15 | -16,0 | lolos | **LOLOS** |  |
| `rd-jie3-59d0` | 姐 jiě | radikal: contoh | 3 (214) | turun 2,5, naik 1,6 st | 0,55 / 0,60 (0,42–0,72) | 34 (j: 80) | -16,2 | lolos | **SALAH ANGKA** | nada 3 lemah (2,5 st; penutur asli ≥4); ada bunyi tambahan ±190 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '空姐。'); hembusan/desis j hampir hilang (34 ms; asli ±80) |
| `rd-mei4-59b9` | 妹 mèi | radikal: contoh | 4 (51) | turun 6,7 st | 0,32 / 0,40 (0,31–0,51) | 5 | -16,0 | lolos | **LOLOS** |  |
| `rd-ta1-5979` | 她 tā | radikal: contoh | 1 (55) | datar ±1,5 st | 0,43 / 0,45 (0,36–0,62) | 67 (t: 98) | -16,0 | lolos | **PERLU TELINGA** | nada 1 agak rendah |
| `rd-mei2-6ca1` | 没 méi | radikal: contoh | 2 (35) | naik 5,5 st, turun dulu 1,6 | 0,41 / 0,52 (0,44–0,65) | 6 | -16,0 | lolos | **LOLOS** |  |
| `rd-han4-6c49` | 汉 hàn | radikal: contoh | 4 (51) | turun 6,4 st, naik dulu 4,3 | 0,53 / 0,40 (0,31–0,51) | 54 (h: 110) | -16,2 | lolos | **SALAH ANGKA** | naik dulu 4,3 st sebelum turun; ada bunyi tambahan ±135 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '遗憾。') |
| `rd-xiao4-6821` | 校 xiào | radikal: contoh | 4 (51) | turun 6,1 st | 0,33 / 0,40 (0,31–0,51) | 80 (x: 197) | -16,2 | lolos | **PERLU TELINGA** | desis x pendek (80 ms; asli ±197) |
| `rd-ji1-673a` | 机 jī | radikal: contoh | 1 (55) | datar ±0,3 st | 0,47 / 0,45 (0,36–0,62) | 44 (j: 80) | -16,0 | lolos | **SALAH ANGKA** | ada bunyi tambahan ±150 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '5G。'); hembusan/desis j pendek (44 ms; asli ±80); Ronde 5: versi Baru (tn4-ji1) "aneh" → tetap file ini |
| `rd-yi3-6905` | 椅 yǐ | radikal: contoh | 3 (214) | turun 2,3, naik 0,0 st | 0,45 / 0,60 (0,42–0,72) | 41 | -16,0 | lolos | **PERLU TELINGA** | nada 3 lemah (2,3 st; penutur asli ≥4); tanpa naik di akhir (turun terus) |
| `rd-zhuo1-684c` | 桌 zhuō | radikal: contoh | 1 (55) | datar ±0,9 st | 0,40 / 0,45 (0,36–0,62) | 40 (zh: 70) | -16,2 | lolos | **PERLU TELINGA** | ada dengung pendek ±70 ms sebelum konsonan; hembusan/desis zh pendek (40 ms; asli ±70) |
| `rd-ming2-660e` | 明 míng | radikal: contoh | 2 (35) | naik 5,5 st, turun dulu 2,4 | 0,47 / 0,52 (0,44–0,65) | 22 | -16,2 | lolos | **LOLOS** |  |
| `rd-zao3-65e9` | 早 zǎo | radikal: contoh | 3 (214) | turun 4,2, naik 2,8 st | 0,45 / 0,60 (0,42–0,72) | 122 (z: 70) | -16,2 | lolos | **PERLU TELINGA** | hembusan/desis z panjang (122 ms; asli ±70) |
| `rd-shi2-65f6` | 时 shí | radikal: contoh | 2 (35) | naik 5,3 st, turun dulu 1,7 | 0,36 / 0,52 (0,44–0,65) | 92 (sh: 200) | -16,0 | lolos | **PERLU TELINGA** | agak pendek (0,36 dtk); desis sh pendek (92 ms; asli ±200) |
| `rd-wan3-665a` | 晚 wǎn | radikal: contoh | 3 (214) | turun 3,4, naik 2,6 st | 0,47 / 0,60 (0,42–0,72) | 17 | -16,1 | lolos | **PERLU TELINGA** | nada 3 lemah (3,4 st; penutur asli ≥4) |
| `rd-da3-6253` | 打 dǎ | radikal: contoh | 3 (214) | turun 3,9, naik 2,7 st | 0,46 / 0,60 (0,42–0,72) | 25 (d: 25) | -16,2 | lolos | **PERLU TELINGA** | dengung ±50 ms sebelum d |
| `rd-zhao3-627e` | 找 zhǎo | radikal: contoh | 3 (214) | turun 1,8, naik 0,0 st | 0,53 / 0,60 (0,42–0,72) | 27 (zh: 70) | -16,2 | lolos | **SALAH ANGKA** | nada 3 hampir datar (1,8 st); hembusan/desis zh hampir hilang (27 ms; asli ±70) |
| `rd-shuo1-8bf4` | 说 shuō | radikal: contoh | 1 (55) | datar ±1,4 st | 0,37 / 0,45 (0,36–0,62) | 70 (sh: 200) | -16,0 | lolos | **PERLU TELINGA** | desis sh pendek (70 ms; asli ±200) |
| `rd-hua4-8bdd` | 话 huà | radikal: contoh | 4 (51) | turun 6,2 st | 0,41 / 0,40 (0,31–0,51) | 132 (h: 110) | -16,2 | lolos | **LOLOS** |  |
| `rd-qing3-8bf7` | 请 qǐng | radikal: contoh | 3 (214) | turun 2,7, naik 2,4 st | 0,40 / 0,60 (0,42–0,72) | 106 (q: 189) | -16,1 | lolos | **PERLU TELINGA** | nada 3 lemah (2,7 st; penutur asli ≥4); hembusan/desis q pendek (106 ms; asli ±189) |
| `rd-xie4-8c22` | 谢 xiè | radikal: contoh | 4 (51) | turun 6,5 st, naik dulu 5,2 | 0,40 / 0,40 (0,31–0,51) | 162 (x: 197) | -16,2 | lolos | **PERLU TELINGA** | naik dulu 5,2 st sebelum turun |
| `rd-mang2-5fd9` | 忙 máng | radikal: contoh | 2 (35) | naik 3,4 st, turun dulu 2,0 | 0,47 / 0,52 (0,44–0,65) | 21 | -16,1 | lolos | **PERLU TELINGA** | naikan nada 2 lemah (3,4 st; penutur asli ≥5) |
| `rd-xiang3-60f3` | 想 xiǎng | radikal: contoh | 3 (214) | turun 3,2, naik 2,7 st | 0,44 / 0,60 (0,42–0,72) | 100 (x: 197) | -16,2 | lolos | **PERLU TELINGA** | nada 3 lemah (3,2 st; penutur asli ≥4); desis x pendek (100 ms; asli ±197) |
| `rd-nin2-60a8` | 您 nín | radikal: contoh | 2 (35) | naik 5,1 st, turun dulu 2,0 | 0,46 / 0,52 (0,44–0,65) | 17 | -16,1 | lolos | **LOLOS** |  |
| `rd-zen3-600e` | 怎 zěn | radikal: contoh | 3 (214) | turun 2,3, naik 1,4 st | 0,48 / 0,60 (0,42–0,72) | 34 (z: 70) | -16,2 | lolos | **SALAH ANGKA** | nada 3 lemah (2,3 st; penutur asli ≥4); ada bunyi tambahan ±145 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '午餐。'); hembusan/desis z hampir hilang (34 ms; asli ±70) |
| `rd-cai4-83dc` | 菜 cài | radikal: contoh | 4 (51) | turun 7,6 st | 0,35 / 0,40 (0,31–0,51) | 100 (c: 143) | -16,1 | lolos | **LOLOS** |  |
| `rd-cha2-8336` | 茶 chá | radikal: contoh | 2 (35) | naik 5,0 st, turun dulu 1,3 | 0,53 / 0,52 (0,44–0,65) | 49 (ch: 143) | -16,1 | lolos | **SALAH ANGKA** | ada bunyi tambahan ±145 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '以下。'); hembusan/desis ch hampir hilang (49 ms; asli ±143) |
| `rd-ping2-82f9` | 苹 píng | radikal: contoh | 2 (35) | naik 5,2 st, turun dulu 1,7 | 0,42 / 0,52 (0,44–0,65) | 122 (p: 90) | -16,1 | lolos | **LOLOS** |  |
| `rd-jia1-5bb6` | 家 jiā | radikal: contoh | 1 (55) | datar ±0,3 st | 0,40 / 0,45 (0,36–0,62) | 86 (j: 80) | -16,0 | lolos | **LOLOS** |  |
| `rd-zi4-5b57` | 字 zì | radikal: contoh | 4 (51) | turun 8,2 st | 0,32 / 0,40 (0,31–0,51) | 66 (z: 70) | -16,0 | lolos | **LOLOS** |  |
| `rd-ke4-5ba2` | 客 kè | radikal: contoh | 4 (51) | turun 8,0 st | 0,31 / 0,40 (0,31–0,51) | 101 (k: 120) | -16,0 | lolos | **LOLOS** |  |
| `rd-fan4-996d` | 饭 fàn | radikal: contoh | 4 (51) | turun 5,4 st | 0,40 / 0,40 (0,31–0,51) | 46 (f: 130) | -16,3 | lolos | **LOLOS** |  |
| `rd-jiao3-997a` | 饺 jiǎo | radikal: contoh | 3 (214) | turun 3,5, naik 2,7 st | 0,41 / 0,60 (0,42–0,72) | 66 (j: 80) | -16,2 | lolos | **LOLOS** |  |
| `rd-wen4-95ee` | 问 wèn | radikal: contoh | 4 (51) | turun 6,4 st | 0,42 / 0,40 (0,31–0,51) | 16 | -16,0 | lolos | **LOLOS** |  |
| `rd-jian1-95f4` | 间 jiān | radikal: contoh | 1 (55) | datar ±0,5 st | 0,36 / 0,45 (0,36–0,62) | 76 (j: 80) | -15,9 | lolos | **LOLOS** |  |
| `rd-zhe4-8fd9` | 这 zhè | radikal: contoh | 4 (51) | turun 8,2 st | 0,33 / 0,40 (0,31–0,51) | 50 (zh: 70) | -16,0 | lolos | **LOLOS** |  |
| `rd-hai2-8fd8` | 还 hái | radikal: contoh | 2 (35) | naik 5,1 st, turun dulu 2,6 | 0,45 / 0,52 (0,44–0,65) | 112 (h: 110) | -16,2 | lolos | **PERLU TELINGA** | turun dulu 2,6 st (bisa terdengar nada 3) |
| `rd-bian1-8fb9` | 边 biān | radikal: contoh | 1 (55) | datar ±1,0 st | 0,39 / 0,45 (0,36–0,62) | 31 (b: 25) | -16,1 | lolos | **LOLOS** |  |
| `rd-dao4-9053` | 道 dào | radikal: contoh | 4 (51) | turun 10,0 st | 0,41 / 0,40 (0,31–0,51) | 26 (d: 25) | -16,2 | lolos | **SALAH ANGKA** | dengung ±80 ms sebelum d (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b) |
| `cp-hao3` | 好 hǎo | susunan huruf | 3 (214) | turun 1,5, naik 2,2 st | 0,47 / 0,60 (0,42–0,72) | 132 (h: 110) | -16,2 | lolos | **PERLU TELINGA** | nada 3 lemah (2,2 st; penutur asli ≥4) |
| `cp-ming2` | 明 míng | susunan huruf | 2 (35) | naik 5,0 st, turun dulu 1,6 | 0,46 / 0,52 (0,44–0,65) | 11 | -16,0 | lolos | **LOLOS** |  |
| `cp-xiu1` | 休 xiū | susunan huruf | 1 (55) | datar ±1,7 st | 0,35 / 0,45 (0,36–0,62) | 95 (x: 197) | -16,2 | lolos | **PERLU TELINGA** | desis x pendek (95 ms; asli ±197) |
| `cp-zi4` | 字 zì | susunan huruf | 4 (51) | turun 8,3 st | 0,32 / 0,40 (0,31–0,51) | 65 (z: 70) | -16,0 | lolos | **LOLOS** |  |
| `cp-nan2` | 男 nán | susunan huruf | 2 (35) | naik 2,3 st, turun dulu 1,6 | 0,41 / 0,52 (0,44–0,65) | 22 | -16,1 | lolos | **SALAH ANGKA** | nada 2 hampir tidak naik (2,3 st) |
| `cp-guo2` | 国 guó | susunan huruf | 2 (35) | naik 0,4 st, turun dulu 1,1 | 0,39 / 0,52 (0,44–0,65) | 47 (g: 25) | -16,1 | lolos | **SALAH ANGKA** | nada 2 hampir tidak naik (0,4 st); agak pendek (0,39 dtk) |
| `cp-wen4` | 问 wèn | susunan huruf | 4 (51) | turun 7,8 st | 0,43 / 0,40 (0,31–0,51) | 7 | -16,1 | lolos | **LOLOS** |  |
| `ph-n1` | 一 yī | angka | 1 (55) | datar ±3,4 st | 0,42 / 0,45 (0,36–0,62) | 55 | -16,1 | lolos | **PERLU TELINGA** | nada 1 kurang datar (3,4 st) |
| `ph-n2` | 二 èr | angka | 4 (51) | turun 7,0 st | 0,33 / 0,40 (0,31–0,51) | 51 | -16,1 | lolos | **LOLOS** |  |
| `ph-n3` | 三 sān | angka | 1 (55) | datar ±1,4 st | 0,47 / 0,45 (0,36–0,62) | 136 (s: 177) | -16,2 | lolos | **LOLOS** |  |
| `ph-n4` | 四 sì | angka | 4 (51) | turun 8,1 st | 0,42 / 0,40 (0,31–0,51) | 26 (s: 177) | -16,0 | lolos | **PERLU TELINGA** | desis s pendek (26 ms; asli ±177) |
| `ph-n5` | 五 wǔ | angka | 3 (214) | turun 2,8, naik 2,7 st | 0,47 / 0,60 (0,42–0,72) | 51 | -16,2 | lolos | **PERLU TELINGA** | nada 3 lemah (2,8 st; penutur asli ≥4); Ronde 5: pemilik memilih file sekarang (bukan tn4-wu3) |
| `ph-n6` | 六 liù | angka | 4 (51) | turun 5,9 st, naik dulu 2,8 | 0,34 / 0,40 (0,31–0,51) | 32 | -16,2 | lolos | **LOLOS** |  |
| `ph-n7` | 七 qī | angka | 1 (55) | datar ±0,7 st | 0,30 / 0,45 (0,36–0,62) | 100 (q: 189) | -16,0 | lolos | **PERLU TELINGA** | agak pendek (0,30 dtk); hembusan/desis q pendek (100 ms; asli ±189) |
| `ph-n8` | 八 bā | angka | 1 (55) | datar ±0,7 st | 0,41 / 0,45 (0,36–0,62) | 46 (b: 25) | -16,1 | lolos | **SALAH ANGKA** | dengung ±90 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b) |
| `ph-n9` | 九 jiǔ | angka | 3 (214) | turun 4,4, naik 2,6 st | 0,41 / 0,60 (0,42–0,72) | 67 (j: 80) | -16,1 | lolos | **LOLOS** |  |
| `ph-n10` | 十 shí | angka | 2 (35) | naik 5,8 st, turun dulu 1,4 | 0,37 / 0,52 (0,44–0,65) | 101 (sh: 200) | -16,0 | lolos | **PERLU TELINGA** | agak pendek (0,37 dtk); desis sh pendek (101 ms; asli ±200) |
| `ph-nihao` | 你好 nǐ hǎo | salam | 2+3 (sandhi) | 你 TURUN 96→92 st lalu datar rendah (nada 3 setengah), tidak naik | 0,55 / — | — | -16,1 | lolos | **SALAH ANGKA** | aturan 3+3 tidak terjadi: terdengar "nǐ hǎo" kaku, Bandingkan sd-nihao (benar), Ini salam paling penting |
| `ph-ninhao` | 您好 nín hǎo | salam | 2+3 | 您 naik, 好 rendah | 0,54 / — | — | -16,2 | lolos | **LOLOS** |  |
| `ph-nimenhao` | 你们好 nǐmen hǎo | salam | 3+ringan+3 | 们 (ringan) 0,20 dtk dan naik tinggi; 好 di akhir hanya ±0,08 dtk bersuara | 0,71 / — | — | -16,1 | lolos | **SALAH ANGKA** | durasi terbalik: ringan panjang, nada 3 akhir terpotong (penutur asli ≥0,13 dtk bersuara) |
| `ph-laoshihao` | 老师好 lǎoshī hǎo | salam | 3+1+3 | 老 rendah, 师 datar tinggi, 好 rendah berderit | 0,80 / — | — | -16,1 | lolos | **LOLOS** |  |
| `ph-zaoshanghao` | 早上好 zǎoshang hǎo | salam | 3+ringan+3 | 早 terukur TINGGI (≈97–102 st, setinggi nada 1) dan ada patahan; 上 turun penuh seperti nada 4; 好 rendah ✓ | 1,10 / — | — | -16,2 | lolos | **PERLU TELINGA** | 早 mestinya rendah (nada 3 setengah), Batas suku kata tidak pasti, jadi perlu telinga |
| `ph-xiexie` | 谢谢 xièxie | salam | 4+ringan | 谢 turun 7 st, ringan rendah | 0,59 / — | — | -16,2 | lolos | **LOLOS** | ada bunyi kecil 40 ms sebelum x (lemah, −19 dB) |
| `ph-bukeqi` | 不客气 bú kèqi | salam | 2+4+ringan | 不 naik 6 st, 客 turun, 气 ringan pendek | 0,74 / — | — | -16,1 | lolos | **LOLOS** |  |
| `ph-duibuqi` | 对不起 duìbuqǐ | salam | 4+ringan+3 | 对 turun, 不 ringan, 起 rendah | 0,70 / — | — | -16,0 | lolos | **LOLOS** |  |
| `ph-meiguanxi` | 没关系 méi guānxi | salam | 2+1+ringan | 没 naik, 关 datar, 系 ringan pendek | 0,71 / — | — | -16,2 | lolos | **LOLOS** |  |
| `ph-zaijian` | 再见 zàijiàn | salam | 4+4 | 再 turun 7 st, 见 turun 5 st | 0,55 / — | — | -16,1 | lolos | **LOLOS** |  |
## Tabel 2 · 6 file yang baru diganti Ronde 5 (tidak diputar lagi)

| id | kata | peran | nada target | nada terukur | durasi dtk / target | friksi-hembusan ms (target) | LUFS | Whisper | status | catatan |
|---|---|---|---|---|---|---|---|---|---|---|
| `py-r-z` | 资 zī | huruf awal: cara baca | 1 (55) | datar ±0,0 st | 0,80 / 0,5–0,85 (tempo guru, disetujui 0b) | 42 (z: 70) | -16,0 | gagal (tidak diputar) | **PERLU TELINGA** | hembusan/desis z pendek (42 ms; asli ±70); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `py-r-c` | 雌 cī | huruf awal: cara baca | 1 (55) | datar ±0,8 st | 0,60 / 0,5–0,85 (tempo guru, disetujui 0b) | 97 (c: 143) | -16,0 | lolos | **PERLU TELINGA** | hembusan/desis c pendek (97 ms; asli ±143); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `py-f-i` | 衣 yī | bunyi akhir | 1 (55) | datar ±3,4 st | 0,42 / 0,45 (0,36–0,62) | 55 | -16,1 | lolos | **PERLU TELINGA** | nada 1 kurang datar (3,4 st) |
| `py-f-vn` | 云 yún | bunyi akhir | 2 (35) | naik 2,0 st | 0,43 / 0,52 (0,44–0,65) | 32 | -16,2 | lolos | **SALAH ANGKA** | nada 2 hampir tidak naik (2,0 st) |
| `py-f-ong` | 中 zhōng | bunyi akhir | 1 (55) | datar ±2,8 st | 0,40 / 0,45 (0,36–0,62) | 116 (zh: 70) | -16,2 | lolos | **PERLU TELINGA** | nada 1 kurang datar (2,8 st) |
| `tn3-ba2` | 拔 bá | nada: contoh ajar | 2 (35) | naik 9,0 st | 0,35 / 0,52 (0,44–0,65) | 35 (b: 25) | -16,2 | lolos | **PERLU TELINGA** | agak pendek (0,35 dtk); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
## Tabel 3 · 60 file khusus halaman uji dengar (tidak dipakai situs)
Untuk catatan saja. File `py-r3-*`/`tn4-*` di sini panjang 0,8–1,2 dtk (tempo guru ChineseFor.Us), jadi banyak yang ditandai panjang. Ini sejalan dengan keputusan planner yang membiarkannya tetap tidak dipasang.

| id | kata | peran | nada target | nada terukur | durasi dtk / target | friksi-hembusan ms (target) | LUFS | Whisper | status | catatan |
|---|---|---|---|---|---|---|---|---|---|---|
| `py-f-ang` | 忙 máng | review | 2 (35) | naik 4,3 st, turun dulu 1,6 | 0,47 / 0,52 (0,44–0,65) | 21 | -16,1 | lolos | **PERLU TELINGA** | naikan nada 2 lemah (4,3 st; penutur asli ≥5) |
| `py-f-er` | 二 èr | review | 4 (51) | turun 7,6 st | 0,33 / 0,40 (0,31–0,51) | 51 | -16,0 | lolos | **LOLOS** |  |
| `py-r2-z` | 资 zī | review | 1 (55) | datar ±0,0 st | 0,82 / 0,5–0,85 (tempo guru, disetujui 0b) | 55 (z: 70) | -16,0 | lolos | **LOLOS** |  |
| `py-r3-ch` | 吃 chī | review | 1 (55) | datar ±0,0 st | 1,11 / 0,5–0,85 (tempo guru, disetujui 0b) | 231 (ch: 143) | -16,0 | lolos | **PERLU TELINGA** | lebih panjang dari tempo guru (1,11 dtk); hembusan/desis ch panjang (231 ms; asli ±143); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `py-r3-f` | 佛 fō | review | 1 (55) | datar ±0,0 st | 0,83 / 0,5–0,85 (tempo guru, disetujui 0b) | 96 (f: 130) | -16,2 | lolos | **LOLOS** | ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `py-r3-f-a` | 阿 ā | review | 1 (55) | datar ±0,4 st | 0,97 / 0,45 (0,36–0,62) | 45 | -16,0 | lolos | **PERLU TELINGA** | agak panjang (0,97 dtk) |
| `py-r3-f-an` | 三 sān | review | 1 (55) | datar ±0,5 st | 0,97 / 0,45 (0,36–0,62) | 137 (s: 177) | -16,1 | lolos | **PERLU TELINGA** | agak panjang (0,97 dtk) |
| `py-r3-f-ao` | 好 hǎo | review | 3 (214) | turun 1,6, naik 3,0 st | 0,95 / 0,60 (0,42–0,72) | 141 (h: 110) | -16,2 | lolos | **PERLU TELINGA** | nada 3 lemah (3,0 st; penutur asli ≥4); agak panjang (0,95 dtk) |
| `py-r3-f-e` | 鹅 é | review | 2 (35) | naik 5,3 st, turun dulu 1,8 | 0,74 / 0,52 (0,44–0,65) | 51 | -16,0 | lolos | **LOLOS** |  |
| `py-r3-f-ei` | 杯 bēi | review | 1 (55) | datar ±0,6 st | 0,92 / 0,45 (0,36–0,62) | 6 (b: 25) | -16,2 | lolos | **PERLU TELINGA** | agak panjang (0,92 dtk); dengung ±50 ms sebelum b |
| `py-r3-f-en` | 很 hěn | review | 3 (214) | turun 2,1, naik 2,0 st | 1,08 / 0,60 (0,42–0,72) | 50 (h: 110) | -16,0 | gagal (tidak diputar) | **SALAH ANGKA** | nada 3 lemah (2,4 st; penutur asli ≥4); agak panjang (1,08 dtk); ada bunyi tambahan ±120 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '不寒。') |
| `py-r3-f-eng` | 冷 lěng | review | 3 (214) | turun 3,7, naik 2,7 st | 0,92 / 0,60 (0,42–0,72) | 30 | -16,0 | lolos | **PERLU TELINGA** | agak panjang (0,92 dtk) |
| `py-r3-f-ia` | 家 jiā | review | 1 (55) | datar ±0,0 st | 1,10 / 0,45 (0,36–0,62) | 86 (j: 80) | -16,0 | gagal (tidak diputar) | **SALAH ANGKA** | terlalu panjang (1,10 dtk) |
| `py-r3-f-ian` | 天 tiān | review | 1 (55) | datar ±0,7 st | 1,01 / 0,45 (0,36–0,62) | 96 (t: 98) | -16,0 | lolos | **SALAH ANGKA** | terlalu panjang (1,01 dtk) |
| `py-r3-f-iao` | 小 xiǎo | review | 3 (214) | turun 3,3, naik 2,9 st | 0,95 / 0,60 (0,42–0,72) | 70 (x: 197) | -16,0 | lolos | **PERLU TELINGA** | nada 3 lemah (3,3 st; penutur asli ≥4); agak panjang (0,95 dtk); ada dengung pendek ±70 ms sebelum konsonan; desis x pendek (70 ms; asli ±197) |
| `py-r3-f-ie` | 写 xiě | review | 3 (214) | turun 3,7, naik 3,1 st | 0,96 / 0,60 (0,42–0,72) | 142 (x: 197) | -16,2 | lolos | **PERLU TELINGA** | agak panjang (0,96 dtk) |
| `py-r3-f-in` | 新 xīn | review | 1 (55) | datar ±0,5 st | 1,04 / 0,45 (0,36–0,62) | 60 (x: 197) | -16,0 | gagal (tidak diputar) | **SALAH ANGKA** | terlalu panjang (1,04 dtk); ada bunyi tambahan ±145 ms sebelum konsonan (terdengar 2 suku kata; Whisper: '不信。'); desis x pendek (60 ms; asli ±197) |
| `py-r3-f-ing` | 星 xīng | review | 1 (55) | datar ±0,0 st | 1,10 / 0,45 (0,36–0,62) | 87 (x: 197) | -15,9 | lolos | **SALAH ANGKA** | terlalu panjang (1,10 dtk); desis x pendek (87 ms; asli ±197) |
| `py-r3-f-iu` | 六 liù | review | 4 (51) | turun 7,7 st | 0,53 / 0,40 (0,31–0,51) | 11 | -15,9 | lolos | **LOLOS** |  |
| `py-r3-f-o` | 波 bō | review | 1 (55) | datar ±0,3 st | 0,82 / 0,45 (0,36–0,62) | 30 (b: 25) | -16,0 | lolos | **PERLU TELINGA** | agak panjang (0,82 dtk) |
| `py-r3-f-ou` | 狗 gǒu | review | 3 (214) | turun 3,1, naik 1,8 st | 0,88 / 0,60 (0,42–0,72) | 50 (g: 25) | -15,9 | lolos | **PERLU TELINGA** | nada 3 lemah (3,1 st; penutur asli ≥4); agak panjang (0,88 dtk) |
| `py-r3-f-u` | 五 wǔ | review | 3 (214) | turun 2,7, naik 2,6 st | 0,86 / 0,60 (0,42–0,72) | 57 | -16,2 | lolos | **PERLU TELINGA** | nada 3 lemah (2,7 st; penutur asli ≥4); agak panjang (0,86 dtk) |
| `py-r3-f-ui` | 对 duì | review | 4 (51) | turun 7,2 st | 0,61 / 0,40 (0,31–0,51) | 70 (d: 25) | -16,2 | lolos | **PERLU TELINGA** | agak panjang (0,61 dtk) |
| `py-r3-f-un` | 孙 sūn | review | 1 (55) | datar ±0,1 st | 0,97 / 0,45 (0,36–0,62) | 130 (s: 177) | -16,1 | gagal (tidak diputar) | **PERLU TELINGA** | agak panjang (0,97 dtk) |
| `py-r3-f-uo` | 我 wǒ | review | 3 (214) | turun 3,4, naik 2,6 st | 0,89 / 0,60 (0,42–0,72) | 47 | -16,0 | lolos | **PERLU TELINGA** | nada 3 lemah (3,4 st; penutur asli ≥4); agak panjang (0,89 dtk) |
| `py-r3-f-v` | 雨 yǔ | review | 3 (214) | turun 3,8, naik 3,1 st | 1,14 / 0,60 (0,42–0,72) | 16 | -16,0 | gagal (tidak diputar) | **PERLU TELINGA** | agak panjang (1,14 dtk) |
| `py-r3-g` | 哥 gē | review | 1 (55) | datar ±0,0 st | 0,76 / 0,5–0,85 (tempo guru, disetujui 0b) | 52 (g: 25) | -16,0 | lolos | **LOLOS** | ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `py-r3-k` | 科 kē | review | 1 (55) | datar ±0,0 st | 0,91 / 0,5–0,85 (tempo guru, disetujui 0b) | 155 (k: 120) | -16,1 | lolos | **LOLOS** |  |
| `py-r3-l` | 乐 lē | review | 1 (55) | datar ±0,2 st | 0,96 / 0,5–0,85 (tempo guru, disetujui 0b) | 27 | -15,9 | lolos | **LOLOS** | ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `py-r3-p` | 坡 pō | review | 1 (55) | datar ±0,0 st | 0,94 / 0,5–0,85 (tempo guru, disetujui 0b) | 172 (p: 90) | -16,0 | lolos | **PERLU TELINGA** | hembusan/desis p panjang (172 ms; asli ±90) |
| `py-r3-q` | 七 qī | review | 1 (55) | datar ±0,4 st | 1,00 / 0,5–0,85 (tempo guru, disetujui 0b) | 262 (q: 189) | -16,2 | lolos | **PERLU TELINGA** | lebih panjang dari tempo guru (1,00 dtk); hembusan/desis q panjang (262 ms; asli ±189); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `py-r3-r` | 日 rī | review | 1 (55) | datar ±0,0 st | 0,94 / 0,5–0,85 (tempo guru, disetujui 0b) | 26 | -16,0 | gagal (tidak diputar) | **LOLOS** |  |
| `py-r3-t` | 特 tē | review | 1 (55) | datar ±0,0 st | 1,07 / 0,5–0,85 (tempo guru, disetujui 0b) | 197 (t: 98) | -16,2 | lolos | **PERLU TELINGA** | lebih panjang dari tempo guru (1,07 dtk); hembusan/desis t panjang (197 ms; asli ±98) |
| `py-r3-x` | 西 xī | review | 1 (55) | datar ±0,0 st | 1,08 / 0,5–0,85 (tempo guru, disetujui 0b) | 54 (x: 197) | -16,2 | lolos | **PERLU TELINGA** | lebih panjang dari tempo guru (1,08 dtk); ada dengung pendek ±90 ms sebelum konsonan; desis x pendek (54 ms; asli ±197); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `py-r3-y` | 衣 yī | review | 1 (55) | datar ±0,0 st | 0,88 / 0,5–0,85 (tempo guru, disetujui 0b) | 40 | -16,2 | lolos | **LOLOS** |  |
| `py-r3-zh` | 知 zhī | review | 1 (55) | datar ±0,1 st | 0,78 / 0,5–0,85 (tempo guru, disetujui 0b) | 21 (zh: 70) | -16,0 | lolos | **SALAH ANGKA** | hembusan/desis zh hampir hilang (21 ms; asli ±70); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `tn2-ba1` | 八 bā | review | 1 (55) | datar ±0,0 st | 0,47 / 0,45 (0,36–0,62) | 20 (b: 25) | -16,1 | lolos | **SALAH ANGKA** | dengung ±120 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `tn2-ba2` | 拔 bá | review | 2 (35) | naik 8,4 st | 0,47 / 0,52 (0,44–0,65) | 25 (b: 25) | -16,0 | lolos | **PERLU TELINGA** | dengung ±50 ms sebelum b |
| `tn2-ba3` | 把 bǎ | review | 3 (214) | turun 7,7, naik 2,8 st | 0,48 / 0,60 (0,42–0,72) | 36 (b: 25) | -16,2 | lolos | **SALAH ANGKA** | dengung ±110 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b) |
| `tn2-ba4` | 爸 bà | review | 4 (51) | turun 8,8 st | 0,48 / 0,40 (0,31–0,51) | 31 (b: 25) | -16,2 | lolos | **SALAH ANGKA** | dengung ±110 ms sebelum b (b/d/g mestinya tanpa getar di depan; sudah dibuang di versi 0b); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `tn2-ma1` | 妈 mā | review | 1 (55) | datar ±0,0 st | 0,36 / 0,45 (0,36–0,62) | 6 | -16,0 | lolos | **LOLOS** |  |
| `tn2-ma2` | 麻 má | review | 2 (35) | naik 9,2 st | 0,43 / 0,52 (0,44–0,65) | 15 | -16,0 | lolos | **LOLOS** |  |
| `tn2-ma3` | 马 mǎ | review | 3 (214) | turun 7,6, naik 2,7 st | 0,42 / 0,60 (0,42–0,72) | 27 | -16,2 | lolos | **LOLOS** |  |
| `tn2-ma4` | 骂 mà | review | 4 (51) | turun 9,5 st | 0,47 / 0,40 (0,31–0,51) | 27 | -16,1 | lolos | **LOLOS** |  |
| `tn2-yi1` | 衣 yī | review | 1 (55) | datar ±0,0 st | 0,42 / 0,45 (0,36–0,62) | 46 | -16,0 | lolos | **LOLOS** |  |
| `tn2-yi2` | 姨 yí | review | 2 (35) | naik 9,2 st | 0,47 / 0,52 (0,44–0,65) | 56 | -16,1 | lolos | **LOLOS** |  |
| `tn2-yi3` | 椅 yǐ | review | 3 (214) | turun 9,3, naik 3,0 st | 0,45 / 0,60 (0,42–0,72) | 42 | -16,1 | gagal (tidak diputar) | **LOLOS** |  |
| `tn2-yi4` | 意 yì | review | 4 (51) | turun 8,8 st | 0,41 / 0,40 (0,31–0,51) | 51 | -16,1 | lolos | **LOLOS** |  |
| `tn3-ba1` | 八 bā | review | 1 (55) | datar ±0,0 st | 0,32 / 0,45 (0,36–0,62) | 41 (b: 25) | -16,2 | lolos | **PERLU TELINGA** | agak pendek (0,32 dtk); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `tn3-ba3` | 把 bǎ | review | 3 (214) | turun 6,2, naik 3,4 st | 0,36 / 0,60 (0,42–0,72) | 11 (b: 25) | -16,2 | lolos | **PERLU TELINGA** | agak pendek (0,36 dtk); file ini disetujui telinga pemilik di 0b (sebagai lebih baik dari versi lama) |
| `tn3-ma3` | 马 mǎ | review | 3 (214) | turun 6,2, naik 2,6 st | 0,39 / 0,60 (0,42–0,72) | 2 | -16,0 | lolos | **LOLOS** |  |
| `tn4-ji1` | 机 jī | review | 1 (55) | datar ±0,0 st | 0,81 / 0,45 (0,36–0,62) | 27 (j: 80) | -16,0 | gagal (tidak diputar) | **SALAH ANGKA** | agak panjang (0,81 dtk); hembusan/desis j hampir hilang (27 ms; asli ±80) |
| `tn4-ma1` | 妈 mā | review | 1 (55) | datar ±0,0 st | 0,73 / 0,45 (0,36–0,62) | 2 | -16,0 | lolos | **PERLU TELINGA** | agak panjang (0,73 dtk) |
| `tn4-ma2` | 麻 má | review | 2 (35) | naik 6,7 st | 0,50 / 0,52 (0,44–0,65) | 6 | -16,2 | lolos | **LOLOS** | ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `tn4-tang1` | 汤 tāng | review | 1 (55) | datar ±0,1 st | 0,72 / 0,45 (0,36–0,62) | 96 (t: 98) | -16,0 | lolos | **PERLU TELINGA** | agak panjang (0,72 dtk) |
| `tn4-tang2` | 糖 táng | review | 2 (35) | naik 7,6 st | 0,57 / 0,52 (0,44–0,65) | 110 (t: 98) | -15,9 | lolos | **PERLU TELINGA** | naik lalu datar di akhir; ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `tn4-tang3` | 躺 tǎng | review | 3 (214) | turun 7,2, naik 2,3 st | 0,73 / 0,60 (0,42–0,72) | 26 (t: 98) | -16,2 | gagal (tidak diputar) | **SALAH ANGKA** | hembusan/desis t hampir hilang (26 ms; asli ±98) |
| `tn4-wu3` | 五 wǔ | review | 3 (214) | turun 2,7, naik 6,1 st | 0,95 / 0,60 (0,42–0,72) | 52 | -16,0 | gagal (tidak diputar) | **PERLU TELINGA** | agak panjang (0,95 dtk) |
| `tn4-yi1` | 衣 yī | review | 1 (55) | datar ±0,0 st | 0,89 / 0,45 (0,36–0,62) | 32 | -16,0 | gagal (tidak diputar) | **PERLU TELINGA** | agak panjang (0,89 dtk); ada geseran DC kecil di jeda (teknis, tidak terdengar) |
| `tn4-yi3` | 椅 yǐ | review | 3 (214) | turun 2,5, naik 4,3 st | 0,74 / 0,60 (0,42–0,72) | 46 | -16,0 | gagal (tidak diputar) | **LOLOS** |  |