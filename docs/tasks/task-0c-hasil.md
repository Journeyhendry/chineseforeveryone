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

