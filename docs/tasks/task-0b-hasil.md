# Task 0b · hasil: bunyi huruf awal + contoh nada Tahap 0

Dibuat oleh `scripts/tts-basics/report_0b.py` dari file mp3 yang sudah di-commit dan manifest `public/audio/basics/manifest.json`. Claude tidak bisa mendengar: angka di sini dari alat ukur. Penentu akhir tetap telinga pemilik (halaman `samples-tone.html`, bagian **5. Tahap 0b**).

Suara tetap P3. File lama (`py-i-*`, `tn-*`) tidak diubah; semua file baru memakai nama baru (`py-r-*` untuk bunyi huruf, `tn2-*` untuk contoh nada).

## Ringkasan

Bunyi huruf awal: 23/23 file dibuat, **20/23 lolos semua cek** (dipakai situs).

| Cek | Lolos |
|---|---|
| Whisper mendengar suku kata yang benar | 20/23 |
| Pengecek nada: nada 1 datar | 23/23 |
| Panjang bagian bersuara dalam target ±0,06 s | 23/23 |
| Satu suku kata saja | 23/23 |
| Tanpa klik | 23/23 |
| Hembusan (VOT): p t k q c ch > 30 ms; b d g j z zh <= 30 ms tanpa getaran sebelum letupan | 12/12 (11 huruf lain tidak punya aturan ini) |

Contoh nada: 16/16 file dibuat; bentuk nada lolos **16/16** (file lama: 3/16); Whisper + pengecek nada lolos 15/16.

## Cara ukur (singkat)

- **Panjang bagian bersuara** = dari mulai getaran suara (pita suara bergetar) sampai akhir; sama dengan angka di `task-0b-rujukan.md` (P3 lama b 0,35 s di sana, 0,36 s di sini).
- **Hembusan (VOT)** = jarak dari letupan/desis (bunyi keras pertama yang punya desis di atas 2 kHz) sampai getaran suara mulai. Getaran sebelum letupan dicek terpisah.
- **Diperlambat**: hanya vokal yang diregang (PSOLA Praat). Bagian konsonan disalin persis dari suara P3, tinggi nada tidak diubah. Bila nada 1 P3 tidak datar, nadanya didatarkan (metode A, suara tetap P3).
- **Contoh nada**: file lama yang sudah lolos diberi bentuk nada yang lebih jelas; panjangnya tidak diubah.
- st = semiton (satuan naik-turun nada; 12 st = satu oktaf).

## Bunyi huruf awal: sebelum dan sesudah

Sebelum = file `py-i-*` (contoh kata). Sesudah = file `py-r-*` (bunyi huruf seperti guru). Panjang = bagian bersuara (detik). VOT dalam milidetik.

| Huruf | Sebelum | Panjang sebelum | VOT sebelum | Sesudah | Target (guru) | Panjang sesudah | Diregang | VOT sesudah | Getaran sebelum letupan | Nada (deteksi) | Rentang nada (st) | Whisper sesudah | Lolos semua |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| b | 八 bā | 0,35 | 15 | bō | 0,64 (0,64) | 0,63 | x2,31 | 6 | tidak | 1 | 0,12 | 播。 (exact) | ya |
| p | 坡 pō (2 bagian) | 0,27 | 126 | pō | 0,50 (0,45) | 0,49 | x2,18 | 66 | tidak | 1 | 0,10 | 破。 (sound+f0) | ya |
| m | 摸 mō | 0,24 | 1 | mō | 0,73 (0,73) | 0,73 | x2,76 | 2 | tidak | 1 | 0,11 | What? / x3: Mod。Mod。Mod。 / prompt 0b: What? / x3: 抹。抹。抹。 (sound(x3)+f0(prompt 0b)) | ya |
| f | 发 fā | 0,31 | 14 | fō | 0,50 (0,47) | 0,50 | x2,30 | 76 | tidak | 1 | 0,10 | 4 / x3: 4、4、4 / prompt 0b: 四声练习。 / x3: 风。风。风。 / tanpa prompt: 4 / x3: 佛佛佛 (sound(x3)+f0(tanpa prompt)) | ya |
| d | 德 dé | 0,33 | 13 | dē | 0,64 (0,64) | 0,64 | x3,91 | 4 | tidak | 1 | 0,07 | / x3: 对。对。对。 / prompt 0b: 灯。 / x3: 三声练习。 / tanpa prompt:  / x3: 嘚 嘚 嘚 (exact(x3)(tanpa prompt)) | ya |
| t | 特 tè | 0,28 | 30 | tē | 0,61 (0,61) | 0,61 | x2,72 | 41 | tidak | 1 | 0,09 | 特别好听的音乐。 / x3: 特。特。特。 (sound(x3)+f0) | ya |
| n | 拿 ná | 0,41 | 4 | nē | 0,65 (0,65) | 0,65 | x3,42 | 2 | tidak | 1 | 0,09 | 呢。 (sound+f0) | ya |
| l | 拉 lā | 0,39 | 21 | lē | 0,66 (0,66) | 0,65 | x2,61 | 11 | tidak | 1 | 0,07 | 录音 / x3: 录音。 / prompt 0b: 练习。 / x3: 乐。乐。乐。 (sound(x3)+f0(prompt 0b)) | ya |
| g | 哥 gē | 0,33 | 22 | gē | 0,56 (0,56) | 0,56 | x2,33 | 21 | tidak | 1 | 0,09 | Good. / x3: 歌。歌。歌。 (exact(x3)) | ya |
| k | 科 kē (2 bagian) | 0,23 | 115 | kē | 0,84 (0,84) | 0,84 | x3,22 | 77 | tidak | 1 | 0,11 | 歌。 / x3: Cut Cut Cut / prompt 0b: 歌。 / x3: 可。可。可。 (sound(x3)+f0(prompt 0b)) | ya |
| h | 喝 hē | 0,24 | 104 | hē | 0,83 (0,83) | 0,83 | x4,09 | 103 | tidak | 1 | 0,07 | 和。 (sound+f0) | ya |
| j | 鸡 jī (2 bagian) | 0,23 | 222 | jī | 0,73 (0,73) | 0,73 | x3,03 | 0 | tidak | 1 | 0,10 | / x3: 录音。 / prompt 0b: 五声练习。 / x3: 呼吸。呼吸。呼吸。 / tanpa prompt: 明镜需要您的支持 / x3: 喂喂喂 (none) | **tidak** |
| q | 七 qī | 0,20 | 79 | qī | 0,69 (0,69) | 0,69 | x3,69 | 129 | tidak | 1 | 0,09 | 7,8,9,10,11,12 / x3: 字幕由 Amara.org 社群提供 / prompt 0b: 七声练习。 / x3: 起。起。起。 (sound(x3)+f0(prompt 0b)) | ya |
| x | 西 xī (2 bagian) | 0,24 | 225 | xī | 0,58 (0,58) | 0,58 | x3,28 | 144 | tidak | 1 | 0,08 | 游戏。 (sound+f0) | ya |
| zh | 知 zhī | 0,36 | 2 | zhī | 0,65 (0,65) | 0,64 | x2,02 | -3 | tidak | 1 | 0,15 | 音乐。 / x3: 音质。音质。音质。 (sound(x3)+f0) | ya |
| ch | 吃 chī | 0,28 | 70 | chī | 0,50 (0,44) | 0,50 | x2,14 | 70 | tidak | 1 | 0,09 | 吃。 (exact) | ya |
| sh | 诗 shī (2 bagian) | 0,24 | 226 | shī | 0,74 (0,74) | 0,74 | x5,07 | 69 | tidak | 1 | 0,07 | 声音。 / x3: 是。是。是。 (sound(x3)+f0) | ya |
| r | 日 rì | 0,28 | 1 | rī | 0,65 (0,65) | 0,65 | x2,34 | 18 | tidak | 1 | 0,09 | / x3:  / prompt 0b: 拼音四声练习。 / x3: 咦?咦?咦? / tanpa prompt: 耶 / x3: 耶!耶!耶! (none) | **tidak** |
| z | 资 zī (2 bagian) | 0,22 | 129 | zī | 0,76 (0,76) | 0,76 | x2,27 | 8 | tidak | 1 | 0,11 | 音乐。 / x3: 变多变多变多 / prompt 0b: 叮咚。 / x3: 拼音四声练习。 / tanpa prompt: 叮咚 / x3: 叮噹 叮噹 叮噹 (none) | **tidak** |
| c | 词 cí | 0,33 | 74 | cī | 0,50 (0,42) | 0,50 | x3,14 | 90 | tidak | 1 | 1,56 | 词。 (sound+f0) | ya |
| s | 思 sī | 0,25 | 13 | sī | 0,77 (0,77) | 0,77 | x3,90 | 85 | tidak | 1 | 0,09 | 嘶。 (exact) | ya |
| y | 牙 yá | 0,41 | 8 | yī | 0,52 (0,52) | 0,52 | x1,83 | 8 | tidak | 1 | 1,77 | 词曲 李宗盛 / x3: 唯一唯一唯一 (sound(x3)+f0) | ya |
| w | 问 wèn | 0,34 | 9 | wū | 0,58 (0,58) | 0,58 | x1,59 | 26 | tidak | 1 | 0,12 | 录音。 / x3: 我。我。我。 / prompt 0b: 五声。 (sound+f0(prompt 0b)) | ya |

Masukan suara P3 yang dipakai per huruf (fonem = suku kata bernada 1 dikirim langsung ke P3; 'metode A' = nada didatarkan):

- b → bō: fonem 'ㄅㄛ1.' + metode A (nada 1 didatarkan)
- p → pō: fonem ㄆㄛ1, speed 1.0 + metode A (nada 1 didatarkan)
- m → mō: fonem ㄇㄛ1, speed 1.0 + metode A (nada 1 didatarkan)
- f → fō: fonem ㄈㄛ1, speed 1.0 + metode A (nada 1 didatarkan)
- d → dē: bingkai fonem 'ㄉㄜ1, ㄉㄜ1, ㄉㄜ1.' -> tengah + metode A (nada 1 didatarkan)
- t → tē: fonem ㄊㄜ1, speed 1.0 + metode A (nada 1 didatarkan)
- n → nē: bingkai fonem 'ㄋㄜ1, ㄋㄜ1.' -> pertama + metode A (nada 1 didatarkan)
- l → lē: fonem ㄌㄜ1, speed 1.0 + metode A (nada 1 didatarkan)
- g → gē: fonem ㄍㄜ1, speed 1.0 + metode A (nada 1 didatarkan)
- k → kē: fonem ㄎㄜ1, speed 1.0 + metode A (nada 1 didatarkan)
- h → hē: fonem ㄏㄜ1, speed 1.0 + metode A (nada 1 didatarkan)
- j → jī: huruf 基, speed 1.0 + metode A (nada 1 didatarkan) + desis tengah vokal dimampatkan
- q → qī: fonem ㄑㄧ1, speed 1.0 + metode A (nada 1 didatarkan)
- x → xī: fonem ㄒㄧ1, speed 1.0 + metode A (nada 1 didatarkan)
- zh → zhī: fonem ㄓ十1, speed 1.0 + metode A (nada 1 didatarkan)
- ch → chī: huruf 吃, speed 1.0 + metode A (nada 1 didatarkan)
- sh → shī: fonem ㄕ十1, speed 1.0 + metode A (nada 1 didatarkan)
- r → rī: fonem 'ㄖ十1.' + metode A (nada 1 didatarkan)
- z → zī: fonem ㄗㄭ1, speed 0.85 + metode A (nada 1 didatarkan) + desis tengah vokal dimampatkan
- c → cī: bingkai fonem 'ㄘㄭ1, ㄘㄭ1, ㄘㄭ1.' -> tengah
- s → sī: huruf 思, speed 1.0 + metode A (nada 1 didatarkan)
- y → yī: bingkai 衣，衣。 -> pertama
- w → wū: fonem ㄨ1, speed 0.85 + metode A (nada 1 didatarkan)

## Contoh nada: sebelum dan sesudah

Syarat bentuk: nada 1: datar (rentang <= 1,5 st); nada 2: mulai rendah, turun awal <= 1,5 st, naik >= 8 st; nada 3: turun >= 6 st, tertahan rendah, naik lagi >= 2 st; nada 4: puncak di awal, turun >= 8 st.

| Huruf | Nada | Sebelum (`tn-*`) | Bentuk lolos | Sesudah (`tn2-*`) | Bentuk lolos | Panjang sebelum → sesudah (s) | Whisper + nada | Transkrip Whisper sesudah |
|---|---|---|---|---|---|---|---|---|
| 妈 mā | 1 | rentang 0,6 st | ya | rentang 0,1 st | ya | 0,68 → 0,68 | ya | 妈。 (exact) |
| 麻 má | 2 | turun awal 2,5, naik 5,5 st | **tidak** | turun awal 0,1, naik 9,6 st | ya | 0,75 → 0,75 | ya | 妈妈。 (sound+f0) |
| 马 mǎ | 3 | turun 5,1, naik lagi 3,0 st | **tidak** | turun 8,0, naik lagi 3,1 st | ya | 0,72 → 0,72 | ya | 吗? (exact) |
| 骂 mà | 4 | turun 3,9 (puncak di 27 %) st | **tidak** | turun 10,3 (puncak di 0 %) st | ya | 0,75 → 0,77 | ya | 卖。 / x3: Mario, Mario, Mario。 / prompt 0b: 卖。 / x3: 玛丽玛丽玛丽 (sound(x3)+f0(prompt 0b)) |
| 八 bā | 1 | rentang 2,7 st | **tidak** | rentang 0,1 st | ya | 0,77 → 0,79 | ya | 嘣吧。 (sound+f0) |
| 拔 bá | 2 | turun awal 0,7, naik 4,2 st | **tidak** | turun awal 0,1, naik 9,5 st | ya | 0,78 → 0,78 | ya | Bub. / x3: bubbubbub / prompt 0b: 吧! (sound+f0(prompt 0b)) |
| 把 bǎ | 3 | turun 3,9, naik lagi 3,1 st | **tidak** | turun 8,1, naik lagi 3,2 st | ya | 0,79 → 0,79 | ya | 嗯吧。 (sound+f0) |
| 爸 bà | 4 | turun 8,2 (puncak di 4 %) st | ya | turun 9,4 (puncak di 0 %) st | ya | 1,08 → 1,13 | ya | 嘣吧! (sound+f0) |
| 衣 yī | 1 | rentang 4,7 st | **tidak** | rentang 0,1 st | ya | 0,72 → 0,74 | ya | 耶。 / x3: 耶。耶。耶。 / prompt 0b: 耶。 / x3: 一一一 (exact(x3)(prompt 0b)) |
| 姨 yí | 2 | turun awal 2,0, naik 6,1 st | **tidak** | turun awal 0,2, naik 9,5 st | ya | 0,79 → 0,79 | ya | 音乐。 / x3: 耶。耶。耶。 / prompt 0b: 一。 (exact(prompt 0b)) |
| 椅 yǐ | 3 | turun 2,5, naik lagi 0,1 st | **tidak** | turun 9,7, naik lagi 3,6 st | ya | 0,76 → 0,76 | **tidak** | 音乐。 / x3: 普通话录音。 / prompt 0b: 五声练习。 / x3: 普尼斯。普尼斯。普尼斯。 / tanpa prompt: 噗咽 / x3: 不念不念不念 (none) |
| 意 yì | 4 | turun 7,8 (puncak di 47 %) st | **tidak** | turun 9,5 (puncak di 0 %) st | ya | 0,70 → 0,72 | ya | 耶! / x3: 一一一 (exact(x3)) |
| 汤 tāng | 1 | rentang 2,2 st | **tidak** | rentang 0,1 st | ya | 0,59 → 0,64 | ya | 汤。 (exact) |
| 糖 táng | 2 | turun awal 2,1, naik 6,1 st | **tidak** | turun awal 0,1, naik 8,5 st | ya | 0,75 → 0,75 | ya | 疼。 / x3: 糖。糖。糖。 (exact(x3)) |
| 躺 tǎng | 3 | turun 4,1, naik lagi 3,3 st | **tidak** | turun 8,2, naik lagi 3,0 st | ya | 0,77 → 0,77 | ya | 一行。 / x3: 一行。一行。一行。 / prompt 0b: 一行。 / x3: 一行。一行。一行。 / tanpa prompt: 伊唐 (sound+f0(tanpa prompt)) |
| 烫 tàng | 4 | turun 8,2 (puncak di 0 %) st | ya | turun 9,6 (puncak di 0 %) st | ya | 0,67 → 0,67 | ya | 烫。 (exact) |

Kolom Whisper: semua percobaan dipisah ' / ' (x3 = file diulang tiga kali; 'prompt 0b' = dengan kalimat awal latihan pinyin; 'tanpa prompt' = tanpa kalimat awal). Dalam kurung = cara lolos (`exact` = huruf Han bernada persis; `sound` = bunyi suku kata benar dan nada dicek dari F0; `none` = tidak lolos). Whisper large-v3 sering mengarang teks pada suku kata tunggal (mis. 录音, 音乐, 字幕由 Amara.org), jadi transkrip aneh pada file yang lolos berarti lolos lewat percobaan lain.

## Yang gagal atau lemah

- j (jī): **Whisper gagal, ukuran lain lolos — perlu telinga pemilik** (panjang 0,73 s, rentang nada 0,10 st, VOT 0 ms, tanpa getaran sebelum letupan, satu suku kata). Whisper mendengar: / x3: 录音。 / prompt 0b: 五声练习。 / x3: 呼吸。呼吸。呼吸。 / tanpa prompt: 明镜需要您的支持 / x3: 喂喂喂. Sampai pemilik setuju, situs memakai contoh kata saja untuk huruf ini.
- r (rī): **Whisper gagal, ukuran lain lolos — perlu telinga pemilik** (panjang 0,65 s, rentang nada 0,09 st, VOT 18 ms, tanpa getaran sebelum letupan, satu suku kata). Whisper mendengar: / x3:  / prompt 0b: 拼音四声练习。 / x3: 咦?咦?咦? / tanpa prompt: 耶 / x3: 耶!耶!耶!. Sampai pemilik setuju, situs memakai contoh kata saja untuk huruf ini.
- z (zī): **Whisper gagal, ukuran lain lolos — perlu telinga pemilik** (panjang 0,76 s, rentang nada 0,11 st, VOT 8 ms, tanpa getaran sebelum letupan, satu suku kata). Whisper mendengar: 音乐。 / x3: 变多变多变多 / prompt 0b: 叮咚。 / x3: 拼音四声练习。 / tanpa prompt: 叮咚 / x3: 叮噹 叮噹 叮噹. Sampai pemilik setuju, situs memakai contoh kata saja untuk huruf ini.
- 椅 yǐ: **Whisper gagal, ukuran lain lolos — perlu telinga pemilik** (bentuk nada lolos: turun 9.66 st (>= 6), tertahan rendah 46%, naik lagi 3.57 st (>= 2); nada terdeteksi 3). Whisper mendengar: 音乐。 / x3: 普通话录音。 / prompt 0b: 五声练习。 / x3: 普尼斯。普尼斯。普尼斯。 / tanpa prompt: 噗咽 / x3: 不念不念不念. Sampai pemilik setuju, situs memakai file lama.

## Butuh pemilik

Dengarkan `samples-tone.html` bagian **5. Tahap 0b**: bunyi lama vs baru per huruf dan contoh nada lama vs baru, pilih yang lebih baik, lalu salin hasilnya ke Claude.
