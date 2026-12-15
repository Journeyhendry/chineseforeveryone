# Task 0c stage B · hasil: suara P3 mengikuti angka ChineseFor.Us

Dibuat oleh `scripts/tts-basics/report_0c.py --hasil` dari mp3 yang di-commit, `public/audio/basics/manifest.json` dan `data/reference/chinesefor-us.json` (hanya angka; tidak ada suara/video ChineseFor.Us di repo). Claude tidak bisa mendengar: semua angka dari alat ukur, telinga pemilik yang memutuskan (halaman `samples-tone.html` bagian 7 "Ronde 4 (ChineseFor.Us)").

Suara tetap P3 (Kokoro, jalur `scripts/tts-basics` + `basics-audio.yml`). File yang sudah disetujui telinga pemilik (`py-i-*`, `py-r-*`, `py-r2-*`, `tn-*`, `tn2-*`, `tn3-*`) tidak diubah dan situs tidak diganti; file baru: `py-r3-*` (bunyi huruf), `py-r3-f-*` (bunyi akhir), `tn4-*` (contoh nada, 五, 机).

Istilah: **total** = dari awal bunyi sampai akhir bagian bersuara; **bersuara** = bagian bergetar (vokal); **hembusan/desis** = waktu dari letupan/desis sampai getaran mulai (VOT); **st** = semiton; **LUFS** = kerasnya suara (target -16 ±1).

## 1. Tabel perbandingan file Tahap 0 yang dipakai situs vs rujukan

Aturan "beda nyata" (dari rencana 0c): panjang total selisih > 25 % ATAU hembusan p/t/k/q/c/ch di luar median rujukan ±30 % ATAU kontur nada salah arah. Potongan rujukan yang terpotong (< 0,4 dtk atau tanpa bagian bersuara, mis. h dan w di daftar urut) tidak dipakai. Rujukan nada 2/3/4 hanya 3 contoh per nada (video ChineseFor.Us hampir semuanya nada 1), jadi nada 2/3/4 dinilai tipis; rujukan nada 1 = median suku kata yang sama (ma, ba, yi, tang).

**Kesimpulan: 55 dari 73 file beda nyata.** Menurut jenis: huruf 13/24, akhiran 26/28, nada 11/16, bandel 5/5. Yang TIDAK beda nyata (dibiarkan): `py-r-b`, `py-r-d`, `py-r-h`, `py-r-j`, `py-r-m`, `py-r-n`, `py-r-s`, `py-r-sh`, `py-r-z`, `py-r2-z`, `py-f-ai`, `py-f-ve`, `tn3-ma4`, `tn3-ba4`, `tn3-yi2`, `tn3-yi4`, `tn2-tang4`. Tanpa rujukan: `py-r-w`. `py-r2-z` tidak lolos aturan di atas (selisih +16 %) tetapi tetap dibuat ulang karena prioritas pertama rencana (pemilik: z masih aneh) dan desisnya hanya 47 ms (rujukan 74-117 ms).

| Jenis | File | Bunyi | Total kita (s) | Total rujukan (s) | Selisih % | Bersuara kita / rujukan (s) | Hembusan kita / rujukan (ms) | Arah nada | n | Beda nyata |
|---|---|---|---|---|---|---|---|---|---|---|
| huruf | `py-r-b` | b | 0.65 | 0.72 | -10 | 0.63 / 0.67 | 6 / 9 (9-34) | - | 3 | tidak |
| huruf | `py-r-c` | c | 0.59 | 0.86 | -32 | 0.50 / 0.64 | 90 / 240 (237-244) | - | 2 | **YA: panjang, hembusan** |
| huruf | `py-r-ch` | ch | 0.59 | 1.12 | -48 | 0.50 / 0.87 | 70 / 204 (69-359) | - | 7 | **YA: panjang, hembusan** |
| huruf | `py-r-d` | d | 0.66 | 0.77 | -15 | 0.64 / 0.71 | 4 / 57 (57-57) | - | 1 | tidak |
| huruf | `py-r-f` | f | 0.58 | 0.80 | -27 | 0.50 / 0.73 | 76 / 172 (156-262) | - | 3 | **YA: panjang** |
| huruf | `py-r-g` | g | 0.58 | 0.81 | -28 | 0.56 / 0.72 | 21 / 34 (19-57) | - | 5 | **YA: panjang** |
| huruf | `py-r-h` | h | 0.93 | 1.04 | -11 | 0.83 / 0.85 | 103 / 212 (181-244) | - | 2 | tidak |
| huruf | `py-r-j` | j | 0.75 | 0.80 | -6 | 0.73 / 0.69 | 0 / 88 (74-109) | - | 6 | tidak |
| huruf | `py-r-k` | k | 0.92 | 0.91 | 2 | 0.84 / 0.73 | 77 / 142 (114-149) | - | 4 | **YA: hembusan** |
| huruf | `py-r-l` | l | 0.66 | 0.96 | -31 | 0.65 / 0.90 | 11 / 52 (52-52) | - | 1 | **YA: panjang** |
| huruf | `py-r-m` | m | 0.73 | 0.86 | -14 | 0.73 / 0.82 | 2 / 47 (47-47) | - | 1 | tidak |
| huruf | `py-r-n` | n | 0.67 | 0.85 | -21 | 0.65 / 0.81 | 2 / 64 (62-77) | - | 3 | tidak |
| huruf | `py-r-p` | p | 0.56 | 0.90 | -38 | 0.49 / 0.72 | 66 / 147 (74-184) | - | 3 | **YA: panjang, hembusan** |
| huruf | `py-r-q` | q | 0.82 | 0.94 | -12 | 0.69 / 0.70 | 129 / 253 (232-274) | - | 2 | **YA: hembusan** |
| huruf | `py-r-r` | r | 0.67 | 0.97 | -31 | 0.65 / 0.88 | 18 / 77 (1-287) | - | 5 | **YA: panjang** |
| huruf | `py-r-s` | s | 0.86 | 1.10 | -22 | 0.77 / 0.77 | 85 / 353 (317-389) | - | 2 | tidak |
| huruf | `py-r-sh` | sh | 0.82 | 0.99 | -18 | 0.74 / 0.87 | 69 / 324 (87-416) | - | 5 | tidak |
| huruf | `py-r-t` | t | 0.65 | 0.87 | -25 | 0.61 / 0.77 | 41 / 154 (154-154) | - | 1 | **YA: hembusan** |
| huruf | `py-r-w` | w | 0.61 | - | - | 0.58 / - | 26 / - | - | 0 | tanpa rujukan |
| huruf | `py-r-x` | x | 0.73 | 1.16 | -37 | 0.58 / 0.82 | 144 / 346 (319-374) | - | 2 | **YA: panjang** |
| huruf | `py-r-y` | y | 0.53 | 0.90 | -41 | 0.52 / 0.78 | 8 / 184 (184-184) | - | 1 | **YA: panjang** |
| huruf | `py-r-z` | z | 0.79 | 0.69 | 14 | 0.76 / 0.62 | 8 / 96 (74-117) | - | 2 | tidak |
| huruf | `py-r-zh` | zh | 0.65 | 0.89 | -26 | 0.64 / 0.78 | -3 / 80 (19-431) | - | 8 | **YA: panjang** |
| huruf | `py-r2-z` | z | 0.80 | 0.69 | 16 | 0.76 / 0.62 | 47 / 96 (74-117) | - | 2 | tidak |
| akhiran | `py-f-a` | a (阿 ā) | 0.36 | 0.92 | -60 | 0.34 / 0.86 | 18 / 22 (2-167) | - | 21 | **YA: panjang** |
| akhiran | `py-f-ai` | ai (菜 cài) | 0.37 | 0.45 | -18 | 0.27 / 0.40 | 87 / 66 (49-161) | - | 6 | tidak |
| akhiran | `py-f-an` | an (三 sān) | 0.38 | 0.81 | -54 | 0.25 / 0.76 | 116 / 63 (59-157) | - | 6 | **YA: panjang** |
| akhiran | `py-f-ang` | ang (忙 máng) | 0.34 | 0.60 | -44 | 0.33 / 0.56 | 0 / 72 (9-172) | - | 7 | **YA: panjang** |
| akhiran | `py-f-ao` | ao (好 hǎo) | 0.42 | 0.91 | -54 | 0.30 / 0.80 | 113 / 56 (14-171) | - | 9 | **YA: panjang** |
| akhiran | `py-f-e` | e (鹅 é) | 0.41 | 0.68 | -40 | 0.39 / 0.64 | 12 / 26 (2-149) | - | 15 | **YA: panjang** |
| akhiran | `py-f-ei` | ei (杯 bēi) | 0.30 | 0.88 | -66 | 0.30 / 0.81 | 0 / 69 (26-69) | - | 3 | **YA: panjang** |
| akhiran | `py-f-en` | en (很 hěn) | 0.46 | 0.92 | -50 | 0.28 / 0.86 | 181 / 52 (9-177) | - | 7 | **YA: panjang** |
| akhiran | `py-f-eng` | eng (冷 lěng) | 0.42 | 0.92 | -54 | 0.42 / 0.86 | 1 / 70 (39-167) | - | 6 | **YA: panjang** |
| akhiran | `py-f-er` | er (二 èr) | 0.29 | 0.43 | -33 | 0.26 / 0.39 | 26 / 103 (14-167) | - | 4 | **YA: panjang** |
| akhiran | `py-f-i` | i (衣 yī) | 0.38 | 0.86 | -56 | 0.35 / 0.80 | 22 / 12 (4-114) | - | 7 | **YA: panjang** |
| akhiran | `py-f-ia` | ia (家 jiā) | 0.36 | 0.77 | -53 | 0.28 / 0.69 | 61 / 86 (19-152) | - | 2 | **YA: panjang** |
| akhiran | `py-f-ian` | ian (天 tiān) | 0.33 | 0.86 | -62 | 0.26 / 0.81 | 73 / 156 (152-159) | - | 2 | **YA: panjang** |
| akhiran | `py-f-iao` | iao (小 xiǎo) | 0.41 | 0.77 | -47 | 0.26 / 0.72 | 143 / 86 (24-147) | - | 2 | **YA: panjang** |
| akhiran | `py-f-ie` | ie (写 xiě) | 0.36 | 0.83 | -57 | 0.23 / 0.78 | 119 / 151 (54-157) | - | 3 | **YA: panjang** |
| akhiran | `py-f-in` | in (新 xīn) | 0.47 | 0.85 | -45 | 0.24 / 0.77 | 221 / 136 (114-157) | - | 2 | **YA: panjang** |
| akhiran | `py-f-ing` | ing (星 xīng) | 0.31 | 0.99 | -68 | 0.23 / 0.91 | 82 / 147 (142-152) | - | 2 | **YA: panjang** |
| akhiran | `py-f-iu` | iu (六 liù) | 0.31 | 0.53 | -41 | 0.30 / 0.49 | 0 / 162 (162-162) | - | 1 | **YA: panjang** |
| akhiran | `py-f-o` | o (波 bō) | 0.34 | 0.86 | -61 | 0.32 / 0.81 | 14 / 22 (6-59) | - | 15 | **YA: panjang** |
| akhiran | `py-f-ong` | ong (中 zhōng) | 0.35 | 1.08 | -67 | 0.26 / 1.02 | 96 / 46 (12-177) | - | 4 | **YA: panjang** |
| akhiran | `py-f-ou` | ou (狗 gǒu) | 0.38 | 0.93 | -60 | 0.36 / 0.85 | 17 / 34 (9-177) | - | 8 | **YA: panjang** |
| akhiran | `py-f-u` | u (五 wǔ) | 0.43 | 0.82 | -48 | 0.40 / 0.76 | 32 / 22 (7-147) | - | 12 | **YA: panjang** |
| akhiran | `py-f-ui` | ui (对 duì) | 0.31 | 0.47 | -35 | 0.24 / 0.45 | 50 / 62 (62-62) | - | 1 | **YA: panjang** |
| akhiran | `py-f-un` | un (孙 sūn) | 0.37 | 0.92 | -60 | 0.24 / 0.85 | 110 / 157 (42-162) | - | 3 | **YA: panjang** |
| akhiran | `py-f-uo` | uo (我 wǒ) | 0.42 | 0.89 | -53 | 0.38 / 0.83 | 28 / 116 (59-172) | - | 2 | **YA: panjang** |
| akhiran | `py-f-v` | v (雨 yǔ) | 0.33 | 1.11 | -70 | 0.32 / 1.03 | 1 / 82 (82-82) | - | 1 | **YA: panjang** |
| akhiran | `py-f-ve` | ve (月 yuè) | 0.44 | 0.47 | -7 | 0.43 / 0.43 | 1 / 42 (42-42) | - | 1 | tidak |
| akhiran | `py-f-vn` | vn (云 yún) | 0.31 | 0.69 | -54 | 0.30 / 0.65 | 1 / 151 (151-151) | - | 1 | **YA: panjang** |
| nada | `tn3-ma1` | 妈 ma1 | 0.32 | 0.75 | -57 | 0.32 / 0.70 | 1 / 44 (29-157) | benar | 4 | **YA: panjang** |
| nada | `tn3-ma2` | 麻 ma2 | 0.40 | 0.53 | -26 | 0.39 / 0.48 | 1 / 97 (44-167) | benar | 3 | **YA: panjang** |
| nada | `tn3-ma3` | 马 ma3 | 0.38 | 0.75 | -50 | 0.38 / 0.70 | 1 / 44 (24-69) | benar | 3 | **YA: panjang** |
| nada | `tn3-ma4` | 骂 ma4 | 0.30 | 0.39 | -23 | 0.30 / 0.29 | 2 / 57 (36-161) | benar | 3 | tidak |
| nada | `tn3-ba1` | 八 ba1 | 0.29 | 0.59 | -50 | 0.29 / 0.53 | 3 / 34 (14-161) | benar | 7 | **YA: panjang** |
| nada | `tn3-ba2` | 拔 ba2 | 0.34 | 0.53 | -37 | 0.33 / 0.48 | 2 / 97 (44-167) | benar | 3 | **YA: panjang** |
| nada | `tn3-ba3` | 把 ba3 | 0.35 | 0.75 | -53 | 0.35 / 0.70 | 2 / 44 (24-69) | benar | 3 | **YA: panjang** |
| nada | `tn3-ba4` | 爸 ba4 | 0.32 | 0.39 | -18 | 0.32 / 0.29 | 2 / 57 (36-161) | benar | 3 | tidak |
| nada | `tn3-yi1` | 衣 yi1 | 0.43 | 0.88 | -51 | 0.41 / 0.83 | 16 / 24 (16-159) | benar | 3 | **YA: panjang** |
| nada | `tn3-yi2` | 姨 yi2 | 0.43 | 0.53 | -20 | 0.42 / 0.48 | 7 / 97 (44-167) | benar | 3 | tidak |
| nada | `tn3-yi3` | 椅 yi3 | 0.42 | 0.75 | -44 | 0.40 / 0.70 | 18 / 44 (24-69) | benar | 3 | **YA: panjang** |
| nada | `tn3-yi4` | 意 yi4 | 0.43 | 0.39 | 10 | 0.40 / 0.29 | 21 / 57 (36-161) | benar | 3 | tidak |
| nada | `tn2-tang1` | 汤 tang1 | 0.29 | 0.87 | -67 | 0.22 / 0.65 | 64 / 212 (194-312) | benar | 3 | **YA: panjang** |
| nada | `tn2-tang2` | 糖 tang2 | 0.40 | 0.53 | -25 | 0.32 / 0.48 | 77 / 97 (44-167) | benar | 3 | **YA: panjang** |
| nada | `tn2-tang3` | 躺 tang3 | 0.41 | 0.75 | -45 | 0.39 / 0.70 | 19 / 44 (24-69) | benar | 3 | **YA: panjang** |
| nada | `tn2-tang4` | 烫 tang4 | 0.32 | 0.39 | -18 | 0.24 / 0.29 | 74 / 57 (36-161) | benar | 3 | tidak |
| bandel | `ph-n5` | 五 wǔ | 0.43 | 0.93 | -54 | 0.41 / 0.89 | 15 / 91 (32-154) | benar | 3 | **YA: panjang** |
| bandel | `rd-yi3-6905` | 椅 yǐ | 0.41 | 0.88 | -54 | 0.38 / 0.83 | 24 / 24 (16-159) | salah | 3 | **YA: panjang, arah nada** |
| bandel | `tn-yi3` | 椅 yǐ | 0.41 | 0.88 | -54 | 0.38 / 0.83 | 24 / 24 (16-159) | salah | 3 | **YA: panjang, arah nada** |
| bandel | `rd-ji1-673a` | 机 jī | 0.45 | 0.83 | -46 | 0.23 / 0.74 | 222 / 212 (102-216) | benar | 3 | **YA: panjang** |
| bandel | `py-i-j` | 鸡 jī | 0.45 | 0.83 | -46 | 0.23 / 0.74 | 222 / 212 (102-216) | benar | 3 | **YA: panjang** |

## 2. File baru: sebelum → sesudah

Sebelum = file yang dipakai situs. Sesudah = file baru. Rujukan = median angka ChineseFor.Us. Semua gerbang: 1 suku kata, tanpa klik, rentang nada ≤ 1,3× rujukan (rujukan datar: lantai 1 st), −16 LUFS ±1, panjang bersuara ±0,07 dtk dari sasaran, tidak beda nyata lagi, Whisper (bunyi huruf/akhiran: bunyinya benar + nada 1; contoh nada: bunyi + nada benar).

| File baru | Ganti | Total sebelum → sesudah (rujukan) | Bersuara sebelum → sesudah (rujukan) | Hembusan ms sebelum → sesudah (rujukan) | Rentang F0 st sebelum → sesudah | LUFS | Whisper | Lolos gerbang |
|---|---|---|---|---|---|---|---|---|
| `py-r3-c` | `py-r-c` | 0.59 → 0.83 (0.86) | 0.50 → 0.63 (0.64) | 90 → 199 (240) | 1.7 → 1.7 | -16.1 | 词。 | ya |
| `py-r3-ch` | `py-r-ch` | 0.59 → 1.08 (1.12) | 0.50 → 0.87 (0.87) | 70 → 201 (204) | 0.1 → 0.1 | -16.0 | 车。 / x3: 吃啊。吃啊。吃啊。 | ya |
| `py-r3-f` | `py-r-f` | 0.58 → 0.77 (0.80) | 0.50 → 0.69 (0.73) | 76 → 77 (172) | 0.1 → 0.1 | -16.2 | 4 / x3: 4、4、4 // prompt 0b: 四声练习。 / x3: 四声练习。 // tanpa prompt: Fall /  | ya |
| `py-r3-g` | `py-r-g` | 0.58 → 0.69 (0.81) | 0.56 → 0.67 (0.72) | 21 → 21 (34) | 0.1 → 0.1 | -16.0 | Good. / x3: 歌。歌。歌。 | ya |
| `py-r3-k` | `py-r-k` | 0.92 → 0.87 (0.91) | 0.84 → 0.73 (0.73) | 77 → 138 (142) | 0.1 → 0.1 | -16.1 | 好。 / x3: 好。好。好。 // prompt 0b: 喝。 / x3: 可。可。可。 | ya |
| `py-r3-l` | `py-r-l` | 0.66 → 0.91 (0.96) | 0.65 → 0.90 (0.90) | 11 → 6 (52) | 0.1 → 0.1 | -15.9 | 录音。 / x3: 录音。 // prompt 0b: 练习。 / x3: 练习。 // tanpa prompt: 了 | ya |
| `py-r3-p` | `py-r-p` | 0.56 → 0.87 (0.90) | 0.49 → 0.72 (0.72) | 66 → 147 (147) | 0.1 → 0.1 | -16.0 | 普通话录音。 / x3: 普通话录音。 // prompt 0b: 呼。 / x3: 普洱 普洱 普洱 // tanpa prompt: 破 | ya |
| `py-r3-q` | `py-r-q` | 0.82 → 0.96 (0.94) | 0.69 → 0.70 (0.70) | 129 → 253 (253) | 0.1 → 0.1 | -16.2 | 指定。 / x3: 字幕由 Amara.org 社群提供 // prompt 0b: 吱吱。 | ya |
| `py-r3-r` | `py-r-r` | 0.67 → 0.90 (0.97) | 0.65 → 0.88 (0.88) | 18 → 18 (77) | 0.1 → 0.1 | -16.0 |  / x3:  // prompt 0b: 拼音四声练习。 / x3: 咦?咦?咦? // tanpa prompt: i know you | TIDAK: whisper |
| `py-r3-t` | `py-r-t` | 0.65 → 0.91 (0.87) | 0.61 → 0.73 (0.77) | 41 → 172 (154) | 0.1 → 0.1 | -16.2 | 剧场——YoYo Television Series Exclusive / x3: 特。特。特。 | ya |
| `py-r3-x` | `py-r-x` | 0.73 → 1.03 (1.16) | 0.58 → 0.84 (0.82) | 144 → 186 (346) | 0.1 → 0.1 | -16.2 | 嘶嘶嘶嘶嘶。 / x3: 嘶嘶嘶嘶嘶 // prompt 0b: 四声练习。 / x3: 四声练习。 // tanpa prompt: 四季 | ya |
| `py-r3-y` | `py-r-y` | 0.53 → 0.79 (0.90) | 0.52 → 0.78 (0.78) | 8 → 13 (184) | 2.4 → 0.1 | -16.2 | 妮依。 | ya |
| `py-r3-zh` | `py-r-zh` | 0.65 → 0.75 (0.89) | 0.64 → 0.74 (0.78) | -3 → 1 (80) | 0.1 → 0.2 | -16.0 | 音乐。 / x3: 音质。音质。音质。 | ya |
| `py-r3-z` | `py-r2-z` | 0.35 → 0.71 (0.69) | 0.22 → 0.62 (0.62) | 129 → 91 (96) | 0.2 → 0.2 | -16.0 | 嘶。 / x3: 风。风。风。 // prompt 0b: 四声练习 / x3: 三声练习。 // tanpa prompt: 3 / x3 | TIDAK: whisper |
| `py-r3-f-a` | `py-f-a` | 0.36 → 0.88 (0.92) | 0.34 → 0.86 (0.86) | 18 → 18 (22) | 0.7 → 0.5 | -16.0 | 嗯啊。 | ya |
| `py-r3-f-an` | `py-f-an` | 0.38 → 0.88 (0.81) | 0.25 → 0.75 (0.76) | 116 → 118 (63) | 1.3 → 0.6 | -16.1 | 3、2、1 | ya |
| `py-r3-f-ang` | `py-f-ang` | 0.34 → 0.56 (0.60) | 0.33 → 0.55 (0.56) | 0 → 0 (72) | 4.0 → 7.7 | -16.0 | 吗? / x3: 慢。慢。慢。 // prompt 0b: 忙。 | ya |
| `py-r3-f-ao` | `py-f-ao` | 0.42 → 0.92 (0.91) | 0.30 → 0.80 (0.80) | 113 → 113 (56) | 3.1 → 3.2 | -16.2 | 好。 | ya |
| `py-r3-f-e` | `py-f-e` | 0.41 → 0.66 (0.68) | 0.39 → 0.65 (0.64) | 12 → 10 (26) | 6.4 → 6.4 | -16.0 | 额。 | ya |
| `py-r3-f-ei` | `py-f-ei` | 0.30 → 0.81 (0.88) | 0.30 → 0.81 (0.81) | 0 → 2 (69) | 1.7 → 1.1 | -16.2 | 拜拜。 / x3: 喂。喂。喂。 // prompt 0b: 拜拜。 / x3: 背背背 | ya |
| `py-r3-f-en` | `py-f-en` | 0.46 → 1.05 (0.92) | 0.28 → 0.86 (0.86) | 181 → 182 (52) | 3.5 → 3.3 | -16.0 | 不寒。 / x3: 武汉。 // prompt 0b: 不寒。 / x3: 武汉。武汉。 // tanpa prompt: 嗨 / x3:  | TIDAK: single, whisper |
| `py-r3-f-eng` | `py-f-eng` | 0.42 → 0.87 (0.92) | 0.42 → 0.87 (0.86) | 1 → 1 (70) | 4.4 → 4.3 | -16.0 | 一棱。 | ya |
| `py-r3-f-er` | `py-f-er` | 0.29 → 0.44 (0.43) | 0.26 → 0.41 (0.39) | 26 → 27 (103) | 7.8 → 7.8 | -16.0 | iOS。 / x3: Ire'sIre'sIre's // prompt 0b: 二声。 | ya |
| `py-r3-f-i` | `py-f-i` | 0.38 → 0.83 (0.86) | 0.35 → 0.80 (0.80) | 22 → 23 (12) | 4.3 → 0.1 | -16.1 | 音乐。 / x3: 音乐。 // prompt 0b: 音乐。 / x3: 一一一一 | ya |
| `py-r3-f-ia` | `py-f-ia` | 0.36 → 0.77 (0.77) | 0.28 → 0.69 (0.69) | 61 → 61 (86) | 0.3 → 0.1 | -16.0 | 佳佳 | TIDAK: single |
| `py-r3-f-ian` | `py-f-ian` | 0.33 → 0.88 (0.86) | 0.26 → 0.81 (0.81) | 73 → 76 (156) | 0.9 → 0.8 | -16.0 | 天。 | ya |
| `py-r3-f-iao` | `py-f-iao` | 0.41 → 0.92 (0.77) | 0.26 → 0.76 (0.72) | 143 → 145 (86) | 3.5 → 3.4 | -16.0 | 小。 | ya |
| `py-r3-f-ie` | `py-f-ie` | 0.36 → 0.90 (0.83) | 0.23 → 0.77 (0.78) | 119 → 121 (151) | 2.3 → 3.4 | -16.2 | 写。 | ya |
| `py-r3-f-in` | `py-f-in` | 0.47 → 1.00 (0.85) | 0.24 → 0.77 (0.77) | 221 → 222 (136) | 0.8 → 0.7 | -16.0 | 不信。 | TIDAK: single |
| `py-r3-f-ing` | `py-f-ing` | 0.31 → 0.99 (0.99) | 0.23 → 0.91 (0.91) | 82 → 82 (147) | 2.7 → 0.1 | -15.9 | 声音。 / x3: 声音。声音。声音。 // prompt 0b: 练习 / x3: 四声练习。 // tanpa prompt: 熊熊 / | ya |
| `py-r3-f-iu` | `py-f-iu` | 0.31 → 0.49 (0.53) | 0.30 → 0.49 (0.49) | 0 → 0 (162) | 7.8 → 7.8 | -15.9 | 流。 | ya |
| `py-r3-f-o` | `py-f-o` | 0.34 → 0.78 (0.86) | 0.32 → 0.76 (0.81) | 14 → 14 (22) | 0.4 → 0.4 | -16.0 | 不。 / x3: 录音。录音。 // prompt 0b: 四声练习。 / x3: 砰砰砰 // tanpa prompt: BOOM! / | ya |
| `py-r3-f-ong` | `py-f-ong` | 0.35 → 1.18 (1.08) | 0.26 → 1.09 (1.02) | 96 → 96 (46) | 3.5 → 0.1 | -16.1 | 中。 | ya |
| `py-r3-f-ou` | `py-f-ou` | 0.38 → 0.82 (0.93) | 0.36 → 0.80 (0.85) | 17 → 17 (34) | 4.8 → 4.2 | -15.9 | Goal. / x3: Goal.Goal.Goal. // prompt 0b: 狗儿。 | ya |
| `py-r3-f-u` | `py-f-u` | 0.43 → 0.83 (0.82) | 0.40 → 0.80 (0.76) | 32 → 32 (22) | 4.4 → 3.9 | -16.2 | WOW! / x3: 挖屋。挖屋。挖屋。 | ya |
| `py-r3-f-ui` | `py-f-ui` | 0.31 → 0.51 (0.47) | 0.24 → 0.45 (0.45) | 50 → 48 (62) | 7.5 → 7.3 | -16.2 | 对。 | ya |
| `py-r3-f-un` | `py-f-un` | 0.37 → 0.93 (0.92) | 0.24 → 0.81 (0.85) | 110 → 110 (157) | 0.8 → 0.1 | -16.1 | 声音。 / x3: swing swing swing // prompt 0b: 三声练习 / x3: 三声练习。 // tanpa pr | TIDAK: whisper |
| `py-r3-f-uo` | `py-f-uo` | 0.42 → 0.86 (0.89) | 0.38 → 0.83 (0.83) | 28 → 30 (116) | 4.5 → 4.4 | -16.0 | 哇。 / x3: 我我我 | ya |
| `py-r3-f-v` | `py-f-v` | 0.33 → 1.04 (1.11) | 0.32 → 1.03 (1.03) | 1 → 1 (82) | 4.0 → 5.0 | -16.0 | 嗯。 / x3: 录音室。 // prompt 0b: 词曲 李宗盛 / x3: 四声练习。 // tanpa prompt: 嗯 / x3 | TIDAK: whisper |
| `py-r3-f-vn` | `py-f-vn` | 0.31 → 0.66 (0.69) | 0.30 → 0.65 (0.65) | 1 → 16 (151) | 2.0 → 7.7 | -16.1 | 语音。 / x3: 远。远。远。 // prompt 0b: 语音 / x3: 语音语音语音 // tanpa prompt: 嗯 / x3 | TIDAK: whisper |
| `tn4-ma1` | `tn3-ma1` | 0.32 → 0.70 (0.75) | 0.32 → 0.70 (0.70) | 1 → 2 (44) | 0.1 → 0.1 | -16.0 | 吗? | ya |
| `tn4-ma2` | `tn3-ma2` | 0.40 → 0.48 (0.53) | 0.39 → 0.48 (0.48) | 1 → 0 (97) | 8.5 → 7.6 | -16.2 | 吗? | ya |
| `tn4-ma3` | `tn3-ma3` | 0.38 → 0.70 (0.75) | 0.38 → 0.70 (0.70) | 1 → 2 (44) | 6.3 → 6.3 | -16.0 | 吗? | ya |
| `tn4-ba1` | `tn3-ba1` | 0.29 → 0.53 (0.59) | 0.29 → 0.53 (0.53) | 3 → 2 (34) | 0.1 → 0.1 | -16.0 | 吧。 | ya |
| `tn4-ba2` | `tn3-ba2` | 0.34 → 0.48 (0.53) | 0.33 → 0.48 (0.48) | 2 → 3 (97) | 9.6 → 7.7 | -16.0 | 吧。 | ya |
| `tn4-ba3` | `tn3-ba3` | 0.35 → 0.70 (0.75) | 0.35 → 0.70 (0.70) | 2 → 2 (44) | 6.6 → 6.5 | -16.0 | 吧。 | ya |
| `tn4-yi1` | `tn3-yi1` | 0.43 → 0.86 (0.88) | 0.41 → 0.83 (0.83) | 16 → 36 (24) | 0.1 → 0.1 | -16.0 | 嗯。 / x3: 嗯。嗯。嗯。 // prompt 0b: 嗯。 / x3: 三声练习。 // tanpa prompt: 优优独播 / x | TIDAK: whisper |
| `tn4-yi3` | `tn3-yi3` | 0.42 → 0.72 (0.75) | 0.40 → 0.70 (0.70) | 18 → 21 (44) | 6.3 → 5.5 | -16.0 | 误音。 / x3: VVVV // prompt 0b: 五声练习。 / x3: 五音五音五音 // tanpa prompt: 蜜蜂 /  | TIDAK: whisper |
| `tn4-tang1` | `tn2-tang1` | 0.29 → 0.71 (0.87) | 0.22 → 0.65 (0.65) | 64 → 64 (212) | 0.1 → 0.1 | -16.0 | 汤。 | ya |
| `tn4-tang2` | `tn2-tang2` | 0.40 → 0.56 (0.53) | 0.32 → 0.48 (0.48) | 77 → 77 (97) | 9.2 → 7.7 | -15.9 | 疼。 / x3: 糖 糖 糖 | ya |
| `tn4-tang3` | `tn2-tang3` | 0.41 → 0.72 (0.75) | 0.39 → 0.70 (0.70) | 19 → 21 (44) | 8.3 → 8.3 | -16.2 | 一行。 / x3: 笔行。 // prompt 0b: 一行。 / x3: 鼻鼾声。 // tanpa prompt: 啪啪啪� / x3: | TIDAK: whisper |
| `tn4-wu3` | `ph-n5` | 0.43 → 0.92 (0.93) | 0.40 → 0.89 (0.89) | 32 → 33 (91) | 4.4 → 6.5 | -16.0 | 嗯? / x3: 录音。 // prompt 0b: 嗯? / x3: 温柔。温柔。温柔。 // tanpa prompt: 嗯? / x3 | TIDAK: whisper |
| `tn4-ji1` | `rd-ji1-673a` | 0.75 → 0.76 (0.83) | 0.73 → 0.74 (0.74) | 0 → 8 (212) | 0.1 → 0.1 | -16.0 |  / x3: 录音。 // prompt 0b: 练习。 / x3: 五音。五音。五音。 // tanpa prompt: 咪 / x3:  | TIDAK: whisper |

**Ringkas: 40 lolos semua gerbang, 13 gagal, 0 tidak dibuat (dari 53).**

### Yang gagal gerbang

- `py-r3-r`: whisper
- `py-r3-z`: whisper
- `py-r3-f-en`: single, whisper
- `py-r3-f-ia`: single
- `py-r3-f-in`: single
- `py-r3-f-un`: whisper
- `py-r3-f-v`: whisper
- `py-r3-f-vn`: whisper
- `tn4-yi1`: whisper
- `tn4-yi3`: whisper
- `tn4-tang3`: whisper
- `tn4-wu3`: whisper
- `tn4-ji1`: whisper

## 3. Run Actions yang dipakai

- 47725411779 (push 7a8b643): percobaan pertama semua 55 file (24 lolos).
- 47731542244 (dispatch): lanjutan, selesai item yang tertunda (tn4-tang2).
- 47732049246 (push cef2a48): bunyi akhir bernada 2-4 diperbaiki (nada dijaga, rasio panjang), batas rentang lantai 1,5 st, variasi lebih banyak (38 lolos dari 53).
- 47736333732 (push bc21082): percobaan ulang: z desis surut berangsur, kontur ringan, squeeze (40 lolos).
- 47742664924 (dispatch): lanjutan tn4-tang3. Hasil akhir 40 lolos, 13 gagal dari 53.



# Stage C · data baru (+7 akhiran, tabel suku kata) + audio P3 nada 1

Dikerjakan 2026-12-07 (sesi terjadwal, Sonnet) di cabang `task-0c`. Hanya data + audio; tampilan tabel/latihan = stage D.

## 1. Tujuh bunyi akhir baru (35 akhiran)

`data/basics/basics.json` -> `pinyin.finals` kini 35 butir (28 lama + 7 baru), urutan: `üan` setelah `ün`; `ua uo uai uan uang` setelah `ong`; `ia ian iang iao iong`.

| akhiran | audioId | contoh | nada audio |
|---|---|---|---|
| ua | `py-f-ua` | 花 huā | 1 |
| uai | `py-f-uai` | 快 kuài | 4 (jalur biasa; huruf nada 1 untuk uai tidak ada di subset font) |
| uan | `py-f-uan` | 关 guān | 1 |
| üan | `py-f-van` | 元 yuán | 2 (jalur biasa; idem) |
| iang | `py-f-iang` | 香 xiāng | 1 |
| uang | `py-f-uang` | 光 guāng | 1 |
| iong | `py-f-iong` | 兄 xiōng | 1 |

Huruf contoh dipilih dari subset font WenKai yang sudah ada (tes font di `basics.test.ts` tetap hijau); data coretan 5 huruf baru (`public/hanzi/`) dibuat `npm run build:strokes`. Tes `basics.test.ts`: tepat 35 akhiran; `question-bank.json` Tahap 0 dibangun ulang (283 soal).

## 2. Tabel suku kata

- Skrip yang bisa diulang: `python scripts/tts-basics/syllables.py` (`--check` membandingkan dengan file di repo). pypinyin 0.53.0 + jieba 0.42.1 (dipatok di `requirements.txt`). Dijalankan dua kali = byte sama (dicek `test_syllables.py`, ikut di workflow).
- Sumber: semua bacaan semua huruf di `pypinyin.pinyin_dict` (420 bacaan tanpa nada), diurai jadi awalan (23 + tanpa awalan) x akhiran (35) dengan aturan ejaan (yi, wu, yu, you = y+iu, wen = w+un, ju = j+ü, weng = w+ong, ...). Pengurai ditulis dua kali terpisah (Python `syllables.py`, TypeScript `src/lib/syllables.ts`) supaya ejaan diperiksa silang; fonem suara dicocokkan dengan `misaki.zh_frontend` (395/395 suku kata ber-huruf sama).
- **Jumlah: 411 suku kata** (batas 395-415), tiap entri: `syllable`, `initial`, `final`, `audioId` (`py-s-<suku kata, ü -> v>`), `hanzi` (huruf paling umum menurut kamus jieba, GB 2312 tingkat 1, huruf HSK 1 diutamakan; kosong untuk 16 suku kata tanpa huruf umum: ei, eng, fo, dei, den, dia, tei, nou, lo, len, kei, zhei, chua, shei, rua, cen), `tone` 1.
- Keputusan ejaan yang perlu dilihat Opus: `weng` = w + `ong` (akhiran baku tidak punya `ueng`); `y` dan `w` dihitung sebagai awalan (yi = y+i, wu = w+u); `er` = tanpa awalan + er.
- **Dibuang (9 bacaan):**
- `fiao`: bacaan tak baku di pypinyin (tidak ada di tabel suku kata baku)
- `hm`: seruan (suku kata konsonan tanpa vokal)
- `hng`: seruan (suku kata konsonan tanpa vokal)
- `m`: seruan (suku kata konsonan tanpa vokal)
- `n`: seruan (suku kata konsonan tanpa vokal)
- `ng`: seruan (suku kata konsonan tanpa vokal)
- `nun`: bacaan tak baku di pypinyin (tidak ada di tabel suku kata baku)
- `yo`: tidak terurai ke 35 akhiran baku (yo = i+o, hanya seruan 哟)
- `ê`: seruan (akhiran ê berdiri sendiri, bukan salah satu dari 35 akhiran)
- `check:data` (+ `src/lib/syllables.test.ts`): jumlah 395-415, suku kata unik, awalan/akhiran sah, ejaan awalan+akhiran = suku kata, audioId benar dan unik, nada 1, hanzi kosong/satu huruf Han, tiap audioId ada di manifest atau di `audio-issues.json`.

## 3. Audio P3 (nada 1)

Jalur yang ada: `scripts/tts-basics/basics.py` + `.github/workflows/basics-audio.yml` (tanpa jalur kedua). Perubahan: `syllables.json` dibaca ke daftar item, ditambahkan ke `paths` pemicu, 12 shard (dulu 6), `test_syllables.py` di langkah tes. Jalur baru `make_syllable` (awalan `py-s-` dan 5 akhiran nada 1):

1. Dasar P3 nada 1 dari fonem misaki langsung (`synth_ps`, seperti bunyi huruf 0b), huruf bernada 1 bila G2P-nya sama dengan fonem, bingkai "X, X." dan beberapa kecepatan.
2. Panjang bagian bersuara = median rujukan `data/reference/chinesefor-us.json` (suku kata nada 1, 408 dari 416 suku kata punya rujukan; batas 0,50-0,85 dtk), selain itu 0,62 dtk; vokal diregang (`shape.stretch_vowel`), lalu panjang alami dan setengah jalan sebagai cadangan; nada 1 didatarkan (metode A) bila perlu.
3. Gerbang keras: Whisper large-v3 (cek `check0b`: 3 prompt + 3x ulang, ditambah pencocokan huruf Latin dengan prompt pinyin lain), nada 1 datar menurut `tonecheck.py`, -16 LUFS +-1, tanpa klik; mp3 mono 64 kbps 24 kHz. "Satu suku kata" (satu puncak kenyaringan) hanya penentu urutan kandidat karena letupan b p d t g k terhitung dua puncak.
4. File lama tidak ditimpa; versi manifest naik (7 -> 11); yang gagal tetap disimpan dan tercatat di `data/basics/audio-issues.json` (situs tidak memutarnya).

**Hasil (manifest versi 11):**

- File baru: **418** (411 suku kata + 7 akhiran). 7/7 akhiran baru lolos; suku kata lolos 349/411.
- **Whisper lolos: 356/418 = 85,2 % (target 96,3 % TIDAK tercapai).** Semua 62 yang gagal hanya gagal Whisper (nada 1, -16 LUFS, tanpa klik lolos semua).
- LUFS 418 file: -16,3 s.d. -15,8 (rata-rata -16,05; 0 di luar -16 +-1). Mono 64 kbps 24 kHz. Total 4,1 MB.
- Nada: semua file lolos terdeteksi nada 1 datar (kecuali `py-f-uai` nada 4 dan `py-f-van` nada 2 yang memang mengikuti hurufnya).
- Panjang: bagian bersuara rata-rata 0,68 dtk (0,19-0,86), 388/416 dalam +-0,06 dtk dari sasaran rujukan; panjang file rata-rata 1,13 dtk karena jeda 0,15 dtk di awal dan akhir (sama dengan semua file Tahap 0).
- Penyebab gagal: Whisper menulis kata lain yang bunyinya dekat (mis. cha -> 超, ken -> 看, hang -> 哼, kua -> 快, shui -> 飞, cong -> 松) atau teks acak untuk bunyi tanpa kata umum (ei, eng, nou, den, tei, ...). Pencocokan Latin dengan prompt pinyin lain tidak menolong (Whisper menulis ejaan Inggris, mis. "tay"). Cek manual dengan telinga belum dilakukan.

**Gagal Whisper (62):** `a`, `o`, `ei`, `ou`, `er`, `en`, `eng`, `ba`, `me`, `miu`, `fou`, `den`, `tei`, `nu`, `nou`, `lo`, `len`, `kei`, `ken`, `kua`, `ha`, `hang`, `hong`, `huang`, `jiong`, `qiu`, `qun`, `qia`, `zhei`, `zhun`, `cha`, `chan`, `chen`, `chua`, `chuai`, `she`, `shei`, `shui`, `re`, `ri`, `rua`, `zu`, `ca`, `ci`, `cou`, `cang`, `ceng`, `cong`, `cuan`, `sa`, `su`, `sao`, `sou`, `sen`, `sun`, `seng`, `you`, `yun`, `ying`, `weng`, `wo`, `wai`.

## 4. Run Actions

| run | pemicu | hasil |
|---|---|---|
| 47752294397 | push 849dd2e (data + skrip) | success: 347 dari 418 file dibuat (sisa tertunda batas waktu), 293 lolos |
| 47757902336 | dispatch otomatis (lanjutan) | cancelled (saya batalkan: masih memakai skrip lama dengan galat prompt) |
| 47758571765 | push f98368b (cek "satu suku kata" jadi lunak, variasi panjang) | success |
| 47764937936 | dispatch otomatis | cancelled (skrip lama) |
| 47765225105 | push 0c39636 (pencocokan Latin, kecepatan tambahan) | success |
| 47773300905 | dispatch otomatis (lanjutan) | success; manifest `complete: true`, 0 tertunda |

## 5. Belum selesai / meragukan

- **Whisper 85,2 % < 96,3 %.** Tiap kandidat yang lolos ukuran tetapi gagal Whisper sudah dicoba sampai 12 kandidat per suku kata; Whisper sendiri tidak andal untuk bunyi tunggal tanpa kata (juga pada 0b: 249/267). Jalan keluar yang perlu keputusan pemilik: dengar langsung 62 file yang gagal (file ada di `public/audio/basics/py-s-*.mp3`) dan setujui yang benar lewat `ownerApproved` (cara j/r di 0b), atau mengganti pengecek (mis. pengecek kedua paraformer), atau menerima persentase ini.
- Stage D harus menandai/menyembunyikan tombol suara untuk 62 butir itu (`audio-issues.json`); `playable()` sudah tidak memutarnya.
- 16 suku kata tidak punya huruf contoh (`hanzi` kosong) dan puluhan suku kata langka (dei, den, kei, nou, zhei, shei, rua, ...) sulit dikenali Whisper walau sah di tabel baku.
- Subset font WenKai belum memuat huruf contoh `syllables.json` (build font hanya membaca `basics.json` dan `data/hsk1`): stage D perlu menambah `data/basics/syllables.json` ke `scripts/font/build_font.py` dan menjalankan workflow font.
- `uai` dan `üan` memakai huruf bernada 4/2 (tidak ada huruf nada 1 di subset font), jadi audionya bukan nada 1.

## 6. Status 2026-12-07 15:50 UTC (sesi terjadwal; diperiksa Opus) — DIHENTIKAN, butuh pemilik

Setelah putaran perbaikan 1–6 oleh Opus (manifest versi 15): suku kata lolos **394/418 = 94,3 %** (gerbang: whisper 385, latin 6, paraformer 1, forced 2), naik 356 → 375 → 386 → 388 → 394 tetapi tetap di bawah 96,3 % (perlu 403). Semua cek lain hijau di ujung cabang `task-0c` (7fcb294): typecheck, lint, 1.788 tes, `check:data`; tidak ada audio ChineseFor.Us di `git ls-files`.
Sesuai BUILD_PLAN §2.6 (Opus gagal lebih dari 2×) stage C dihentikan dan **belum digabung ke main**.
Masih gagal Whisper (24): ca, cang, chua, cou, cuan, den, ei, en, eng, huang, kei, ken, kua, lo, miu, nou, o, qia, qun, rua, sen, seng, she, tei — kebanyakan suku kata tanpa kata umum yang memang sulit dikenali Whisper bila diucapkan sendiri.
Pilihan untuk pemilik: (1) terima 94,3 % (24 tombol suara itu disembunyikan, stage D lanjut); (2) pemilik mendengar 24 file itu dan menyetujui yang benar (cara j/r di 0b); (3) coba lagi dengan cara lain.

## 7. Stage C ronde 2: aturan dua pengecek (2026-12-09, Sonnet; run 48219685173, commit bot 0420b12)

**Aturan:** suku kata lolos bila Whisper ATAU Paraformer mengenali. Bila keduanya gagal: kedua pengecek sepakat mendengar bunyi lain yang sama = `suspect` (kemungkinan salah ucap, TIDAK diputar); selain itu = `checkerWeak` (kelemahan pengecek, DIPUTAR dan diberi tanda). Transkrip dengan lebih dari 3 huruf Han (kalimat acak) diabaikan. Kode: `scripts/tts-basics/checkers.py` + `check_syllable` di `basics.py`; tes `test_checkers.py`; situs memutar `checkerWeak` (`playable()`); `check:data` memeriksa `checkerWeak`. Versi pengecek (`SYLL_CHECK`) 8 -> 9, versi manifest naik. Run pertama (48219212438) gagal karena 5 butir ronde 5 yang terpasang muncul dua kali di `basics.json` (audioId kembar); diperbaiki jadi satu item.

**24 suku kata yang gagal Whisper** (klasifikasi file lama sebelum dibuat ulang; "dengar" = bunyi dari huruf di transkrip):

| suku kata | Whisper dengar | Paraformer dengar | klasifikasi file lama | dibuat ulang? | hasil akhir |
|---|---|---|---|---|---|
| ca | - | 擦 | lolos (Paraformer) | tidak (file lama dipakai) | lolos Paraformer |
| cang | san | san | suspect | ya (tanpa sambungan) | lolos Paraformer |
| chua | peng/shuang/zhuai/zhuan/zhuang | zhuan | suspect | ya (tanpa sambungan) | checkerWeak |
| cou | hao/san/xiao/zao | chan/hou | checkerWeak | ya (tanpa sambungan) | checkerWeak |
| cuan | ai/an/zuo | zun | checkerWeak | ya (tanpa sambungan) | checkerWeak |
| den | de/deng/dong/tong | deng/ding | suspect | ya (tanpa sambungan) | suspect |
| ei | - | - | checkerWeak | tidak (file lama dipakai) | checkerWeak |
| en | wen/wo | - | checkerWeak | tidak (file lama dipakai) | checkerWeak |
| eng | fang/pu | n/ng | checkerWeak | tidak (file lama dipakai) | checkerWeak |
| huang | huan/ying | huan/ying | suspect | ya (tanpa sambungan) | lolos Whisper |
| kei | hei/mo/mu | hei | suspect | ya (tanpa sambungan) | checkerWeak |
| ken | heng/hng/kang/keng/kong | - | checkerWeak | ya (tanpa sambungan) | checkerWeak |
| kua | ku/wu | n/ng | checkerWeak | ya (tanpa sambungan) | checkerWeak |
| lo | er/lu/ma/mi/mo/yin | - | checkerWeak | ya (tanpa sambungan) | checkerWeak |
| miu | hao/miao/niu | niu | suspect | ya (tanpa sambungan) | checkerWeak |
| nou | lu/nao/yin | - | checkerWeak | tidak (file lama dipakai) | checkerWeak |
| o | xi/yi/yu | yu | suspect | ya (tanpa sambungan) | checkerWeak |
| qia | cha/jie/ju/sha/xie/xu/zu | cha/jie/sha/xie | suspect | ya (tanpa sambungan) | lolos Whisper |
| qun | juan/lian/quan/xi/zhong | juan/quan | suspect | ya (tanpa sambungan) | lolos Paraformer |
| rua | lu/re/ruan/ruo/yin | ruan | suspect | ya (tanpa sambungan) | checkerWeak |
| sen | shi/ze/zi | zhen | checkerWeak | ya (tanpa sambungan) | checkerWeak |
| seng | qing/sheng/yin | sheng | suspect | ya (tanpa sambungan) | checkerWeak |
| she | lian/shi/ti/xi/xiao/xiu/xu | shi/ti | suspect | ya (tanpa sambungan) | checkerWeak |
| tei | bai | - | checkerWeak | tidak (file lama dipakai) | checkerWeak |

**Aturan tambahan (reviu, keputusan pemilik 2026-12-09):** untuk 12 suku kata daftar pemilik (kei ken chua qia huang qun cuan lo she sen cou kua) `checkerWeak` TIDAK boleh: hanya diputar bila lolos satu gerbang (whisper / latin / paraformer / forced), selain itu `suspect` (disembunyikan; alasan "daftar pemilik 2026-12-09: wajib lolos pengecek"). Kode: `enforce_owner_list` di `checkers.py` (dipanggil di `finalize`, tanpa membuat ulang audio); 9 entri berubah dari checkerWeak ke suspect (kei ken chua cuan lo she sen cou kua), file mp3 tidak berubah.

**Hitungan akhir 418 file baru (411 suku kata + 7 akhiran):** 399 lolos (ok), 9 checkerWeak (diputar, bertanda: ei en eng miu nou o rua seng tei), 10 suspect (disembunyikan: den + 9 dari daftar pemilik) = **408/418 bisa dipakai (97,6 %)**, target 406. Whisper bebas/latin/paraformer/forced pada yang lolos: 387 / 6 / 4 / 2. Semua 418 file -16 LUFS +-1 (nada 1 datar, tanpa klik). 12 suku kata daftar pemilik: lolos `qia` `huang` (Whisper) dan `qun` (Paraformer); suspect (disembunyikan) `kei ken chua cuan lo she sen cou kua`; tidak satu pun berasal dari sambungan. File yang sudah lolos tidak berubah.

**Catatan jujur:**
- Klasifikasi file lama: dari 12 daftar pemilik, 6 `suspect` (kei chua qia huang qun she) dan 6 `checkerWeak` (ken cuan lo sen cou kua): selisih 6, lebih dari batas 2. Sebabnya aturan "dua pengecek sepakat pada bunyi mana pun", termasuk bacaan lain huruf berulang (heteronim), dan transkrip Whisper bisa berisi banyak huruf berbeda. `ca` lolos lewat Paraformer; `cang` file lama `suspect` (keduanya dengar san) tetapi versi baru lolos lewat Paraformer.
- Tabel di atas menunjukkan hasil akhir sebelum aturan daftar pemilik; hasil akhir 9 butir daftar pemilik yang checkerWeak kini suspect.
- `checkerWeak` berarti "pengecek tidak setuju" bukan "sudah benar"; telinga pemilik/relawan tetap yang menentukan. `tei` dan `nou` (checkerWeak, file sambungan) tidak ada di daftar 12, tidak diubah.
- `den` tetap `suspect` (Whisper dan Paraformer sama-sama dengar deng): disembunyikan oleh situs (stage D).
- Pembersihan otomatis di `finalize` sempat menghapus file lama yang tidak ada lagi di daftar item setelah pemasangan ronde 5 (`py-f-ang`, `py-f-er`, `tn3-ba1`, `tn3-ba3`, `tn3-ma3`), padahal halaman uji dengar masih merujuknya. File dan entri manifest dipulihkan dan `finalize` kini mempertahankan entri lolos yang tidak lagi ada di daftar.


## 8. Stage B2 (2026-12-09, Sonnet; run 48230127921 + 48234398752, commit bot 355a172 dan 4427e9b)

Alat ukur baru: `scripts/tts-basics/measure_b2.py` (uji: `test_b2.py`). Pemeriksaan baru di `basics.py` (mode `b2`): jumlah huruf Whisper satu kali jalan = jumlah suku kata (x3 = 3 kali), tidak ada bunyi bersuara >= 60 ms sebelum konsonan awal, ditambah syarat lama (bunyi Whisper, nada F0, -16 LUFS +-1, tanpa klik). Nada 2 di `round2.py` kini naik sampai ujung (`voiced_end`); nada 1/3/4 tidak berubah (diuji di `test_round3.py`). File lama tidak diubah dan tidak dihapus. Suara tetap P3 (Kokoro); tidak ada rekaman ChineseFor.Us/AliMiMi/asli di repo.

Hasil: 13 dipasang di situs, 16 hanya di Ronde 6, 10 gagal (39 butir). Penukaran file yang sudah ada (tanpa audio baru): `ph-nihao` -> `sd-nihao`, `tn-ba1` -> `tn4-ba1`, `tn-ba3` -> `tn4-ba3`, `tn-ba4` -> `tn3-ba4`. Catatan konsep huruf b d g j zh z q (dan pasangan p t k ch) diperbarui (ID+EN); penjelasan nada 1-4, nada netral, 3+3, 不, 一 tidak berubah.

Kolom "Sebelum"/"Sesudah": status dari measure_b2 dan angka (bunyi bersuara tambahan sebelum konsonan, panjang desis, panjang total). Hanya butir yang lolos pemeriksaan baru DAN yang sebelumnya SALAH dipasang; butir yang sebelumnya LOLOS/PERLU TELINGA hanya ke Ronde 6. Tahap "lama" = diperbaiki dari file lama; "baru" = dari sintesis Kokoro baru.

| Id lama -> baru | Sebelum | Sesudah | Whisper (transkrip) | LUFS | Hasil |
|---|---|---|---|---|---|
| `cp-guo2` -> `b2-cp-guo2` | SALAH: ekstra 0 ms, desis 22 ms, total 0.253 dtk | LOLOS: ekstra 0 ms, desis 15 ms, total 0.511 dtk | GOOD! | x3: 过。过。过。 (satu huruf: 3 dari 3 x 1) | -16.1 | dipasang |
| `cp-nan2` -> `b2-cp-nan2` | SALAH: ekstra 0 ms, desis 6 ms, total 0.348 dtk | LOLOS: ekstra 0 ms, desis 10 ms, total 0.522 dtk | 男。 (satu huruf: 0 dari 3 x 1) | -16.0 | dipasang |
| `ph-n1` -> `b2-ph-n1` | SALAH: ekstra 0 ms, desis 22 ms, total 0.381 dtk | LOLOS: ekstra 0 ms, desis 20 ms, total 0.514 dtk | 音乐。 | x3: 耶。耶。耶。 || prompt 0b: 一。 (satu huruf: 4 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `ph-n4` -> `b2-ph-n4` | PERLU TELINGA: ekstra 0 ms, desis 14 ms, total 0.287 dtk | LOLOS: ekstra 0 ms, desis 120 ms, total 0.451 dtk | 数字。 | x3: sus. sus. sus. || prompt 0b: 四声练习 | x3: 四声练习。 || tanpa prompt: 四 (satu huruf: 5 dari 3 x 1) | -16.1 | Ronde 6 (bagian 9) |
| `ph-nimenhao` -> `b2-ph-nimenhao` | LOLOS: ekstra None ms, desis None ms, total 0.447 dtk | LOLOS: ekstra None ms, desis None ms, total 0.271 dtk | 你们好。 (satu huruf: 0 dari 3 x 3) | -16.2 | Ronde 6 (bagian 9) |
| `ph-zaoshanghao` -> `b2-ph-zaoshanghao` | LOLOS: ekstra None ms, desis None ms, total 0.721 dtk | LOLOS: ekstra None ms, desis None ms, total 0.736 dtk | 早上好。 (satu huruf: 0 dari 3 x 3) | -16.2 | GAGAL: cek B2 gagal: zaoRendah |
| `py-f-en` -> `b2-py-f-en` | SALAH: ekstra 150 ms, desis 28 ms, total 0.308 dtk | LOLOS: ekstra 0 ms, desis 101 ms, total 0.574 dtk | 哼。 | x3: 很。很。很。 (satu huruf: 3 dari 3 x 1) | -16.0 | dipasang |
| `py-f-in` -> `b2-py-f-in` | SALAH: ekstra 210 ms, desis 39 ms, total 0.28 dtk | LOLOS: ekstra 0 ms, desis 145 ms, total 0.461 dtk | 先。 | x3: 先。先。先。 || prompt 0b: 先。 | x3: 先。先。先。 || tanpa prompt: 先 | x3: 先先先 (satu huruf: 3 dari 3 x 1) | -16.0 | GAGAL: bunyi: transkrip tidak berbunyi 'xin'; cek B2 gagal: whisper |
| `py-f-ve` -> `b2-py-f-ve` | LOLOS: ekstra 0 ms, desis 1 ms, total 0.439 dtk | LOLOS: ekstra 0 ms, desis 2 ms, total 0.399 dtk | 热。 | x3: 对。对。对。 || prompt 0b: 热。 | x3: 练习。 || tanpa prompt: 耶! | x3: 月 月 月 (satu huruf: 3 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `py-i-b` -> `b2-py-i-b` | SALAH: ekstra 90 ms, desis 1 ms, total 0.288 dtk | LOLOS: ekstra 0 ms, desis 1 ms, total 0.46 dtk | 吧。 (satu huruf: 0 dari 3 x 1) | -16.0 | dipasang |
| `py-i-j` -> `b2-py-i-j` | SALAH: ekstra 190 ms, desis 38 ms, total 0.266 dtk | LOLOS: ekstra 0 ms, desis 77 ms, total 0.466 dtk | 继续。 (satu huruf: 0 dari 3 x 1) | -16.0 | GAGAL: cek B2 gagal: han |
| `py-i-m` -> `b2-py-i-m` | SALAH: ekstra 0 ms, desis 1 ms, total 0.242 dtk | LOLOS: ekstra 0 ms, desis 2 ms, total 0.459 dtk | 摸。 (satu huruf: 0 dari 3 x 1) | -16.0 | dipasang |
| `py-i-q` -> `b2-py-i-q` | SALAH: ekstra 0 ms, desis 79 ms, total 0.282 dtk | LOLOS: ekstra 0 ms, desis 182 ms, total 0.459 dtk | 词。 | x3: 中文字幕志愿者 李宗盛 || prompt 0b: 七声练习。 | x3: 起立起立起立 (satu huruf: 6 dari 3 x 1) | -16.0 | GAGAL: cek B2 gagal: han |
| `py-i-s` -> `b2-py-i-s` | SALAH: ekstra 0 ms, desis 13 ms, total 0.269 dtk | LOLOS: ekstra 0 ms, desis 122 ms, total 0.458 dtk | 嘶。 (satu huruf: 0 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `py-i-sh` -> `b2-py-i-sh` | SALAH: ekstra 180 ms, desis 54 ms, total 0.296 dtk | LOLOS: ekstra 0 ms, desis 145 ms, total 0.39 dtk | 是。 (satu huruf: 0 dari 3 x 1) | -16.0 | dipasang |
| `py-i-x` -> `b2-py-i-x` | SALAH: ekstra 210 ms, desis 32 ms, total 0.274 dtk | LOLOS: ekstra 0 ms, desis 147 ms, total 0.512 dtk | C。 | x3: C。C。C。 || prompt 0b: 练习。 (satu huruf: 2 dari 3 x 1) | -16.0 | GAGAL: cek B2 gagal: han |
| `py-i-z` -> `b2-py-i-z` | SALAH: ekstra 110 ms, desis 29 ms, total 0.25 dtk | LOLOS: ekstra 0 ms, desis 67 ms, total 0.463 dtk | 嘶。 | x3: 字。字。字。 (satu huruf: 3 dari 3 x 1) | -16.0 | dipasang |
| `py-i-zh` -> `b2-py-i-zh` | SALAH: ekstra 0 ms, desis 2 ms, total 0.374 dtk | LOLOS: ekstra 0 ms, desis 80 ms, total 0.449 dtk | 许致。 (satu huruf: 0 dari 3 x 1) | -16.0 | GAGAL: cek B2 gagal: han |
| `py-r-j` -> `b2-py-r-j` | SALAH: ekstra 0 ms, desis 0 ms, total 0.753 dtk | LOLOS: ekstra 0 ms, desis 72 ms, total 0.803 dtk | 本歌曲来自〖云上工作 | x3: VVVVV || prompt 0b: 四声练习 | x3: 五一 五一 五一 || tanpa prompt: 福利 | x3: 福利福利福利 (satu huruf: 6 dari 3 x 1) | -16.2 | GAGAL: bunyi: transkrip tidak berbunyi 'ji'; cek B2 gagal: whisper, han |
| `py-r-s` -> `b2-py-r-s` | PERLU TELINGA: ekstra 0 ms, desis 85 ms, total 0.864 dtk | LOLOS: ekstra 0 ms, desis 127 ms, total 0.904 dtk | 嘶。 (satu huruf: 0 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `py-r-sh` -> `b2-py-r-sh` | PERLU TELINGA: ekstra 0 ms, desis 69 ms, total 0.817 dtk | LOLOS: ekstra 0 ms, desis 140 ms, total 0.887 dtk | 声音。 | x3: 是。是。是。 (satu huruf: 3 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `py-r-zh` -> `b2-py-r-zh` | SALAH: ekstra 0 ms, desis -3 ms, total 0.653 dtk | LOLOS: ekstra 0 ms, desis 88 ms, total 0.743 dtk |  | x3: 其实。其实。其实。 || prompt 0b: 请不吝点赞 订� | x3: 七日。七日。七日。 || tanpa prompt: 中文字幕志愿 | x3: 七日七日七日 (satu huruf: 6 dari 3 x 1) | -16.0 | GAGAL: bunyi: transkrip tidak berbunyi 'zhi'; cek B2 gagal: whisper, han |
| `rd-cha2-8336` -> `b2-rd-cha2-8336` | SALAH: ekstra 140 ms, desis 23 ms, total 0.346 dtk | LOLOS: ekstra 0 ms, desis 119 ms, total 0.592 dtk | 啥? | x3: 茶?茶?茶? (satu huruf: 3 dari 3 x 1) | -16.1 | dipasang |
| `rd-chi1-5403` -> `b2-rd-chi1-5403` | SALAH: ekstra 180 ms, desis 34 ms, total 0.25 dtk | LOLOS: ekstra 0 ms, desis 117 ms, total 0.455 dtk | 吃。 (satu huruf: 0 dari 3 x 1) | -16.0 | dipasang |
| `rd-dao4-9053` -> `b2-rd-dao4-9053` | SALAH: ekstra 90 ms, desis 1 ms, total 0.278 dtk | LOLOS: ekstra 0 ms, desis 57 ms, total 0.399 dtk | 到 (satu huruf: 0 dari 3 x 1) | -16.0 | dipasang |
| `rd-han4-6c49` -> `b2-rd-han4-6c49` | SALAH: ekstra 170 ms, desis 31 ms, total 0.31 dtk | LOLOS: ekstra 0 ms, desis 29 ms, total 0.397 dtk | 看。 | x3: 看。 || prompt 0b: 看。 | x3: 看。 || tanpa prompt: 看! | x3: 看 看 看 (satu huruf: 3 dari 3 x 1) | -16.0 | GAGAL: bunyi: transkrip tidak berbunyi 'han'; cek B2 gagal: whisper |
| `rd-ji1-673a` -> `b2-rd-ji1-673a` | SALAH: ekstra 190 ms, desis 38 ms, total 0.266 dtk | LOLOS: ekstra 0 ms, desis 58 ms, total 0.514 dtk | C。 | x3: T。T。T。 || prompt 0b: 七声练习。 | x3: 四声练习。 || tanpa prompt: C | x3: 雞雞雞 (satu huruf: 3 dari 3 x 1) | -16.1 | Ronde 6 (bagian 9) |
| `rd-jie3-59d0` -> `b2-rd-jie3-59d0` | SALAH: ekstra 200 ms, desis 25 ms, total 0.316 dtk | LOLOS: ekstra 0 ms, desis 78 ms, total 0.575 dtk | 继续。 | x3: 姐。姐。姐。 (satu huruf: 3 dari 3 x 1) | -16.0 | dipasang |
| `rd-shuo1-8bf4` -> `b2-rd-shuo1-8bf4` | PERLU TELINGA: ekstra 0 ms, desis 59 ms, total 0.286 dtk | LOLOS: ekstra 0 ms, desis 148 ms, total 0.506 dtk | 说。 (satu huruf: 0 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `rd-xie4-8c22` -> `b2-rd-xie4-8c22` | LOLOS: ekstra 0 ms, desis 139 ms, total 0.361 dtk | LOLOS: ekstra 0 ms, desis 146 ms, total 0.4 dtk | 接。 (satu huruf: 0 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `rd-zen3-600e` -> `b2-rd-zen3-600e` | SALAH: ekstra 160 ms, desis 31 ms, total 0.296 dtk | LOLOS: ekstra 0 ms, desis 77 ms, total 0.578 dtk | 正。 | x3: 正。正。正。 || prompt 0b: 字幕志愿者 杨茜 | x3: 正。正。正。 || tanpa prompt: 讚! | x3: 讚讚讚 (satu huruf: 3 dari 3 x 1) | -16.1 | GAGAL: bunyi: transkrip tidak berbunyi 'zen'; cek B2 gagal: whisper |
| `rd-zhao3-627e` -> `b2-rd-zhao3-627e` | SALAH: ekstra 170 ms, desis 2 ms, total 0.314 dtk | LOLOS: ekstra 0 ms, desis 89 ms, total 0.638 dtk | 招。 (satu huruf: 0 dari 3 x 1) | -15.9 | dipasang |
| `rd-zhu4-4f4f` -> `b2-rd-zhu4-4f4f` | SALAH: ekstra 0 ms, desis 34 ms, total 0.321 dtk | LOLOS: ekstra 0 ms, desis 95 ms, total 0.445 dtk | 注。 (satu huruf: 0 dari 3 x 1) | -16.0 | Ronde 6 (bagian 9) |
| `sd-buyao` -> `b2-sd-buyao` | LOLOS: ekstra None ms, desis None ms, total 0.328 dtk | LOLOS: ekstra None ms, desis None ms, total 0.326 dtk | 不要。 (satu huruf: 0 dari 3 x 2) | -16.0 | Ronde 6 (bagian 9) |
| `sd-yinian` -> `b2-sd-yinian` | LOLOS: ekstra None ms, desis None ms, total 0.446 dtk | LOLOS: ekstra None ms, desis None ms, total 0.503 dtk | 一年。 (satu huruf: 0 dari 3 x 2) | -16.0 | Ronde 6 (bagian 9) |
| `tn-ma4` -> `b2-tn-ma4` | PERLU TELINGA: ekstra 0 ms, desis -1 ms, total 0.335 dtk | LOLOS: ekstra 0 ms, desis 2 ms, total 0.4 dtk | 吗? (satu huruf: 0 dari 3 x 1) | -16.1 | Ronde 6 (bagian 9) |
| `tn-n-haoma` -> `b2-tn-n-haoma` | LOLOS: ekstra None ms, desis None ms, total 0.456 dtk | LOLOS: ekstra None ms, desis None ms, total 0.377 dtk | 好吗? (satu huruf: 0 dari 3 x 2) | -16.2 | Ronde 6 (bagian 9) |
| `tn-tang3` -> `b2-tn-tang3` | SALAH: ekstra 90 ms, desis 0 ms, total 0.33 dtk | LOLOS: ekstra 0 ms, desis 99 ms, total 0.657 dtk | 腾音。 | x3: 通。通。通。 || prompt 0b: 腾音 | x3: 腾。腾。 || tanpa prompt: 湯 (satu huruf: 3 dari 3 x 1) | -16.1 | dipasang |
| `tn2-tang3` -> `b2-tn2-tang3` | SALAH: ekstra 80 ms, desis 1 ms, total 0.33 dtk | LOLOS: ekstra 0 ms, desis 100 ms, total 0.581 dtk | 糖。 (satu huruf: 0 dari 3 x 1) | -16.1 | Ronde 6 (bagian 9) |

Gagal (file lama tetap dipakai, file b2 tidak dipasang dan tidak ditawarkan sebagai "Baru"): lihat kolom Hasil. Penyebab umum: Whisper large-v3 satu kali jalan mendengar suku kata lain atau jumlah huruf tidak sama dengan jumlah suku kata (desis j/q/x/zh/zhi terdengar sebagai suku kata lain meski ukurannya sudah LOLOS). Kandidat per butir sudah dibatasi (8 ke Whisper); percobaan lanjutan di luar rencana stage B2.

Catatan di luar daftar: 坡 (`py-i-p`), `tn-ba2`, `tn-tang3`/`tn2-tang3` ikut terdeteksi punya bunyi tambahan oleh alat ukur; hanya yang ada di PRD dikerjakan (`tn-tang3`, `tn2-tang3` ada di daftar; `py-i-p` dan `tn-ba2` tidak).

### Pengukuran semua file yang dipakai situs (laporan saja, gerbang a)

Perintah: `python scripts/tts-basics/measure_b2.py --site`. Setelah perubahan stage B2 (203 butir bersuara): LOLOS 118, PERLU TELINGA 49, SALAH 36. Sebelum perubahan (208 butir): LOLOS 106, PERLU TELINGA 49, SALAH 53. Bentuk nada dan panjang suku kata dihitung per file; angka ini ukuran mesin, bukan pengganti telinga pemilik.

### Penyelarasan akhir pasca-gerbang ketat (commit `a7ddef5` / `7455dc3` / `d10c76a`, 2026-12-15)

Commit `a7ddef5` memperketat gerbang B2 (jumlah huruf x1 dan x3 + suku kata target terdengar) lalu bot memperbarui `manifest.json` di `7455dc3` dan `d10c76a`, namun sesi sebelumnya berhenti sebelum menyelaraskan `basics.json`, bank soal, dan halaman Ronde 6. Penyelarasan akhir terhadap `manifest.json` (`d10c76a`):

- **4 file dikembalikan ke audio lama** karena `ok: false` setelah gerbang diperketat: `b2-cp-guo2` (国, gagal `han`), `b2-py-i-sh` (诗, gagal `tone`), `b2-py-i-z` (资, gagal `whisper`), `b2-rd-jie3-59d0` (姐, gagal `han`).
- **1 file baru dipasang** karena `ok: true` setelah pembuatan ulang `7455dc3`: `b2-rd-han4-6c49` (汉, `rd-han4-6c49` → `b2-rd-han4-6c49`).
- **Total terpasang di situs (semua `ok: true` di manifest):** **10 suara baru B2** (`b2-cp-nan2`, `b2-py-f-en`, `b2-py-i-b` [huruf b + angka 8], `b2-py-i-m`, `b2-rd-cha2-8336`, `b2-rd-chi1-5403`, `b2-rd-dao4-9053`, `b2-rd-han4-6c49`, `b2-rd-zhao3-627e`, `b2-tn-tang3`) + **4 penukaran file yang sudah ada** (`ph-nihao`→`sd-nihao`, `tn-ba1`→`tn4-ba1`, `tn-ba3`→`tn4-ba3`, `tn-ba4`→`tn3-ba4`).
- **Halaman Ronde 6 (`public/samples-tone.html` bagian 9):** diperbarui dengan `scripts/tts-basics/b2_page.py` — Bagian A & B hanya menawarkan tombol "Baru" untuk kandidat yang `ok: true`, dan **Bagian C** ditambahkan memuat seluruh 10 suara baru + 4 penukaran agar pemilik dapat mendengar langsung dan meminta pengembalian bila tidak cocok.
- **Keputusan pemilik (2026-12-15):** utang-atik suara bandel lewat mesin dihentikan; sisanya diputuskan telinga pemilik lewat Ronde 6 (atau relawan penutur asli di v2).
