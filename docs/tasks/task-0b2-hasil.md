# Task 0b ronde 2 · diagnosa dan hasil: contoh nada 妈麻马骂 八拔把爸 衣姨椅意 + bunyi huruf z

Dibuat oleh `scripts/tts-basics/report_0b2.py` dari mp3 yang di-commit, manifest `public/audio/basics/manifest.json` dan rekaman asli audio-cmn (hanya patokan ukur, tidak di-commit). Claude tidak bisa mendengar: semua angka dari alat ukur; telinga pemilik yang memutuskan (halaman `samples-tone.html`, bagian **6. Tahap 0b ronde 2**).

Suara tetap P3. File lama (`py-i-*`, `tn-*`) dan ronde 1 (`py-r-*`, `tn2-*`) tidak diubah. File baru: `tn3-*` (12 contoh nada) dan `py-r2-z`. Video guru tidak tersedia di lingkungan kerja; patokan guru = angka di `task-0b-rujukan.md`.

Istilah: **st** = semiton (12 st = satu oktaf). **Dengung** = getaran pita suara sebelum letupan b / desis z. **HNR** = perbandingan suara jernih vs desah/serak (dB, makin tinggi makin jernih). **Jitter/shimmer** = goyangan tinggi/keras suara antar getaran (%, makin kecil makin halus). **F1/F2** = dua resonansi mulut yang menentukan bunyi vokal (Hz). **Bark** = jarak bunyi vokal seperti didengar telinga (di bawah ~1 hampir sama). **Ekor** = 20 % akhir vokal.

## 1. Diagnosa (sebelum membuat ulang)

### Ringkasan per seri

- **八 拔 把 爸** (Whisper ronde 1: 嘣吧 / 嗯吧 / Bub): dugaan **terbukti**. P3 mengucapkan b dengan **dengung keras sebelum letupan**: getaran bibir tertutup 80–160 ms (energi < 600 Hz, tanpa energi > 2 kHz), hampir sekeras vokalnya, lalu lembah 10–16 dB dan baru letupan. Akibatnya pengukur suku kata menghitung **2 puncak** di file lama dan **2** di ronde 1 (seharusnya 1). Ronde 1 tidak punya cek satu suku kata untuk contoh nada, dan cek dengung lama tidak menangkapnya karena letupan dideteksi di awal dengung. Rekaman asli ba1–4: dengung 0–10 ms, 1 puncak. `py-r-b` (lolos telinga): dengung lemah (−13 sampai −17 dB).
- **妈 麻 马 骂** (Whisper: 麻 → 妈妈, 骂 → Mario / 玛丽): dua penyebab terukur. (1) **Bunyi m terlalu panjang dan keras**: 0,09–0,13 s selevel vokal (asli audio-cmn 0,07–0,08 s, naik pelan dari −13 dB). (2) **Ekor vokal berubah warna** (a → ə/i: F1 turun ke ~350 Hz, F2 naik) dan pada 骂 ditambah ekor serak/desah ~100 ms: pergeseran ekor 1,2–2,8 Bark dan ekor itu masih keras (−5 dB); pada rekaman asli ekor melemah/serak sehingga angka formant ekornya tidak andal (tidak dipakai sebagai pembanding). Kontur ronde 1 dipasang di seluruh bagian bersuara, jadi puncak nada 2 (+8 st) dan dasar nada 4 (−5,8 st) jatuh tepat di ekor yang berubah warna itu → terdengar seperti suku kata kedua. Suku kata tetap 1 puncak (bukan dua suku kata sungguhan); kontur ronde 1 tidak patah (lompatan antar 10 ms 0,06–0,78 st), tetapi rentangnya 8,3–11,6 st (asli 7,6–8,4 st).
- **衣 姨 椅 意** (Whisper: 耶 yē): dugaan **terbukti sebagian**. Vokal i P3 lebih terbuka dari i asli (F1 di tengah 417–567 Hz, asli 279–323 Hz) dan di ekor **bergeser ke e**: F2 di 80 % turun ke 2520–2734 Hz (asli tetap 3136–3305 Hz), pergeseran ekor 0,8–2,2 Bark → "i-e" = 耶. Penyetelan besar ronde 1 juga menurunkan kejernihan: HNR 衣 20,8→20,6, 姨 19,4→18,2, 椅 20,6→17,4, 意 18,0→18,1 dB.
- **汤 糖 躺 烫** (lolos telinga, pembanding): t tanpa dengung, akhiran ng — bagian akhir yang berubah adalah bunyi ng itu sendiri (wajar). HNR ronde 1 tidak turun (22,6→22,9, 20,8→20,2, 14,6→14,2, 18,0→19,6 dB). Metode ronde 1 sama persis untuk 汤; jadi yang membuat 汤 lolos adalah dasar P3-nya (tanpa dengung, tanpa ekor vokal yang terbuka), bukan setelannya.
- **z (zī)** (Whisper: 叮咚 / 音乐 / 变多): dasar P3 punya **getaran mirip "i/e" sebelum desis ts**, dan ronde 1 meregang vokal mulai dari awal getaran itu, sehingga bagian depan ber-F2 tinggi (mirip i/e) jadi 0,34 s sebelum vokal z yang sebenarnya (`py-i-z` lama 0,15 s; rekaman asli: vokal ɿ langsung setelah desis, F2 ±1600 Hz dari awal). Desis ts praktis hilang: hembusan/desis terukur 8 ms (asli audio-cmn 104 ms, `py-i-z` lama 129 ms). Aturan ronde 1 "z ≤ 30 ms" justru meloloskan file tanpa desis (untuk afrikat, angka ini = panjang desis, bukan hembusan). Ronde 2: desis z disyaratkan 25–110 ms (ada tetapi pendek).

### Angka per file (sebelum)

Lama = `tn-*` (P3 tanpa setelan bentuk), R1 = `tn2-*` (ronde 1), asli = audio-cmn suku kata yang sama. Kontur = 6 titik (0 %, 20 % … 100 %) dalam st relatif median. Dengung = getaran sebelum letupan (ms). m = panjang bunyi m (s). Lompatan = lompatan F0 terbesar antar 10 ms (st). Retak = putus suara di tengah.

| Huruf | Versi | Suku kata | Bersuara (s) | Dengung (ms) | m (s) | Kontur (st) | Rentang | Lompatan | Retak | Jitter % | Shimmer % | HNR dB | F1/F2 tengah | F1/F2 ekor 80 % | Ekor (Bark) | Jarak ke asli (Bark) | Whisper |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 妈 mā | lama | 1 | 0,32 | 0 | 0,13 | -0,1 -0,2 +0,1 -0,0 +0,2 +0,1 | 0,6 | 0,13 | 0 | 0,97 | 4,65 | 20,1 | 775/1659 | 758/1689 | 1,2 | 0,98 | 妈。 |
| 妈 mā | R1 | 1 | 0,32 | 0 | 0,13 | +0,0 +0,0 +0,0 +0,0 -0,0 -0,1 | 0,1 | 0,06 | 0 | 1,21 | 4,45 | 20,6 | 728/1443 | 788/1744 | 0,9 | 1,33 | 妈。 |
| 妈 mā | asli | 1 | 0,38 | 0 | 0,07 | -1,6 -0,2 +0,6 -0,1 +0,2 -0,1 | 3,4 | 1,59 | 0 | 0,36 | 3,24 | 23,5 | 898/1553 | 392/1543 | 4,4 | - | - |
| 麻 má | lama | 1 | 0,39 | 0 | 0,09 | +2,5 -0,3 -1,6 -0,8 +2,1 +4,2 | 5,9 | 0,93 | 0 | 0,91 | 4,57 | 17,6 | 523/1552 | 677/1575 | 2,1 | 2,29 | 妈妈。 |
| 麻 má | R1 | 1 | 0,39 | 0 | 0,09 | -1,9 -2,3 -1,7 +2,0 +5,6 +7,9 | 10,2 | 0,56 | 0 | 1,08 | 4,06 | 16,6 | 554/1539 | 717/1615 | 2,4 | 2,02 | 妈妈。 |
| 麻 má | asli | 1 | 0,24 | 0 | 0,08 | +1,0 -0,2 -0,2 -0,8 +4,9 +6,9 | 7,7 | 4,28 | 0 | 1,31 | 6,78 | 17,5 | 808/1476 | 365/1602 | 3,4 | - | - |
| 马 mǎ | lama | 1 | 0,37 | 0 | 0,12 | +4,6 +1,1 -1,2 -1,4 +0,1 +2,2 | 6,2 | 0,79 | 0 | 0,71 | 3,62 | 17,6 | 716/1774 | 712/1673 | 1,8 | - | 吗? |
| 马 mǎ | R1 | 1 | 0,37 | 0 | 0,12 | +6,0 +3,7 -1,1 -2,3 -1,4 +2,1 | 8,3 | 0,78 | 0 | 1,11 | 4,28 | 15,7 | 725/1777 | 718/1660 | 0,9 | - | 吗? |
| 马 mǎ | asli | 1 | 0,42 | 0 | 0,07 | +6,2 +3,9 +1,1 -1,2 -2,1 -1,6 | 8,4 | 1,77 | 0 | 2,35 | 9,29 | 7,7 | 1417/1619 | 1223/1569 | 4,4 | - | - |
| 骂 mà | lama | 1 | 0,32 | 0 | 0,10 | -0,0 +1,5 +2,4 -0,3 -3,0 -1,0 | 6,1 | 1,39 | 0 | 1,56 | 4,89 | 14,5 | 846/1650 | 738/2099 | 2,8 | 0,41 | 抹。 |
| 骂 mà | R1 | 1 | 0,32 | 0 | 0,11 | +5,7 +3,8 +1,2 -1,2 -3,7 -5,8 | 11,6 | 0,72 | 0 | 0,99 | 5,17 | 15,1 | 838/1621 | 678/2109 | 0,0 | 0,28 | 卖。 / x3: Mario, Mario, Mario。 // prompt 0b: 卖。 / x3: 玛丽玛丽玛丽 |
| 骂 mà | asli | 1 | 0,27 | 0 | 0,07 | +1,8 +1,0 +2,9 +1,1 -2,9 -4,7 | 7,6 | 1,88 | 0 | 1,01 | 4,33 | 13,4 | 812/1571 | 815/1592 | 0,4 | - | - |
| 八 bā | lama | 2 | 0,39 | 130 | 0,00 | -2,8 -0,3 +0,5 +0,1 -0,1 +0,3 | 3,4 | 0,91 | 0 | 1,21 | 4,17 | 16,5 | 884/1850 | 670/1640 | 0,5 | 0,91 | 嗯吧。 |
| 八 bā | R1 | 2 | 0,40 | 140 | 0,00 | -0,7 +0,0 +0,0 -0,0 +0,0 +0,1 | 0,7 | 0,60 | 0 | 1,13 | 4,17 | 17,6 | 854/1491 | 702/1701 | 0,5 | 0,57 | 嘣吧。 |
| 八 bā | asli | 1 | 0,31 | 10 | 0,00 | +0,3 -0,2 +0,1 -0,0 -0,1 +0,7 | 1,1 | 0,64 | 0 | 0,35 | 3,27 | 20,8 | 887/1612 | 666/1580 | 0,9 | - | - |
| 拔 bá | lama | 2 | 0,33 | 80 | 0,00 | -0,2 +0,5 -0,7 -0,1 +2,6 +3,9 | 4,6 | 0,62 | 1 | 1,15 | 2,88 | 16,4 | 691/1767 | 575/1512 | 1,5 | 1,02 | Bad / x3: 吧。吧。吧。 |
| 拔 bá | R1 | 2 | 0,31 | 90 | 0,00 | -0,1 +0,1 -0,5 +1,0 +6,1 +10,0 | 10,5 | 0,76 | 1 | 1,13 | 2,90 | 15,6 | 690/1753 | 631/1598 | 1,5 | 0,98 | Bub. / x3: bubbubbub // prompt 0b: 吧! |
| 拔 bá | asli | 1 | 0,29 | 10 | 0,00 | +0,7 -1,6 -1,0 +0,6 +3,5 +7,3 | 8,9 | 1,20 | 0 | 0,90 | 5,62 | 13,4 | 733/1528 | 700/1610 | 1,1 | - | - |
| 把 bǎ | lama | 2 | 0,43 | 120 | 0,00 | +3,7 +0,7 -1,1 -1,2 +0,3 +2,4 | 5,2 | 0,48 | 0 | 1,04 | 5,61 | 14,6 | 808/1568 | 670/1585 | 1,5 | 0,28 | 吧。 |
| 把 bǎ | R1 | 2 | 0,42 | 120 | 0,00 | +7,2 +4,3 -0,7 -2,2 -1,6 +2,2 | 9,5 | 1,14 | 0 | 1,10 | 5,66 | 14,2 | 789/1542 | 662/1526 | 0,6 | 0,34 | 嗯吧。 |
| 把 bǎ | asli | 2 | 0,22 | 0 | 0,00 | +3,1 +1,8 +0,9 -1,1 -3,3 -5,7 | 8,8 | 2,05 | 0 | 1,94 | 12,90 | 6,9 | 834/1520 | 704/1489 | 0,8 | - | - |
| 爸 bà | lama | 2 | 0,42 | 160 | 0,00 | +4,4 +4,1 +1,9 -1,6 -3,4 -4,5 | 8,9 | 0,76 | 0 | 0,83 | 5,31 | 16,8 | 802/1742 | 814/1311 | 1,5 | 0,75 | 嘣吧! |
| 爸 bà | R1 | 2 | 0,42 | 180 | 0,00 | +4,4 +3,4 +1,1 -1,2 -3,4 -5,4 | 10,1 | 0,45 | 0 | 1,27 | 5,93 | 16,5 | 798/1695 | 829/1425 | 1,3 | 0,63 | 嘣吧! |
| 爸 bà | asli | 1 | 0,24 | 0 | 0,00 | +2,7 +1,9 +1,3 -1,6 -4,2 -5,5 | 8,2 | 0,69 | 0 | 1,16 | 6,14 | 13,3 | 864/1592 | 817/1494 | 0,0 | - | - |
| 衣 yī | lama | 1 | 0,35 | 0 | 0,00 | -2,2 -0,1 +1,4 +1,5 -1,0 -1,0 | 4,8 | 0,97 | 0 | 0,61 | 3,20 | 20,8 | 430/3221 | 522/2598 | 1,9 | 0,98 | 1. |
| 衣 yī | R1 | 1 | 0,36 | 0 | 0,00 | +0,1 -0,0 -0,0 +0,0 -0,0 -0,0 | 0,1 | 0,08 | 0 | 0,81 | 4,32 | 20,6 | 440/3255 | 609/2611 | 2,4 | 1,07 | 耶。 / x3: 耶。耶。耶。 // prompt 0b: 耶。 / x3: 一一一 |
| 衣 yī | asli | 1 | 0,37 | 0 | 0,00 | -0,5 -0,8 -0,2 +0,1 +0,0 +0,6 | 2,3 | 0,75 | 0 | 0,55 | 3,32 | 25,9 | 323/3252 | 315/3212 | 0,2 | - | - |
| 姨 yí | lama | 1 | 0,41 | 0 | 0,00 | +1,2 -0,8 -1,4 -0,3 +2,8 +5,2 | 6,6 | 0,50 | 0 | 0,90 | 3,24 | 19,4 | 511/3098 | 566/2520 | 2,0 | 2,11 | 一。 |
| 姨 yí | R1 | 1 | 0,41 | 0 | 0,00 | -2,5 -2,6 -1,8 +1,9 +5,4 +7,8 | 10,5 | 0,65 | 0 | 1,11 | 2,77 | 18,2 | 494/3087 | 661/2566 | 2,1 | 1,97 | 音乐。 / x3: 耶。耶。耶。 // prompt 0b: 一。 |
| 姨 yí | asli | 1 | 0,40 | 0 | 0,00 | -0,1 -2,2 -0,8 +0,8 +3,8 +11,1 | 13,2 | 1,58 | 0 | 0,83 | 5,17 | 20,4 | 279/3146 | 294/3305 | 0,4 | - | - |
| 椅 yǐ | lama | 1 | 0,38 | 0 | 0,00 | +1,4 +0,6 +0,2 -0,2 -1,0 -1,1 | 2,9 | 0,32 | 0 | 0,83 | 4,52 | 20,6 | 567/2984 | 530/2734 | 0,8 | - | 红叶。 / x3: 同意。同意。同意。 |
| 椅 yǐ | R1 | 1 | 0,38 | 0 | 0,00 | +7,5 +5,0 -0,9 -2,5 -1,6 +3,1 | 10,1 | 0,91 | 0 | 1,34 | 4,86 | 17,4 | 558/2932 | 536/2717 | 0,8 | - | 音乐。 / x3: 普通话录音。 // prompt 0b: 五声练习。 / x3: 普尼斯。普尼斯。普尼斯。 // tanpa prompt: 噗咽 / x3: 不念不念不念 |
| 椅 yǐ | asli | 2 | 0,33 | 0 | 0,00 | +4,6 +1,2 +0,4 -0,8 -2,7 -2,4 | 8,8 | 2,30 | 0 | 1,14 | 4,97 | 11,1 | 2904/4146 | 293/3136 | 0,8 | - | - |
| 意 yì | lama | 1 | 0,36 | 0 | 0,00 | -2,8 +0,2 +2,8 +2,3 -3,2 -2,4 | 8,7 | 2,03 | 0 | 1,26 | 4,76 | 18,0 | 417/3146 | 606/2637 | 2,2 | 1,21 | 1. |
| 意 yì | R1 | 1 | 0,34 | 0 | 0,00 | +5,0 +3,4 +1,2 -1,2 -3,3 -5,3 | 10,3 | 0,44 | 0 | 0,92 | 5,49 | 18,1 | 412/3196 | 601/2633 | 2,5 | 1,20 | 耶! / x3: 一一一 |
| 意 yì | asli | 1 | 0,30 | 0 | 0,00 | +2,6 +1,2 +1,4 -0,2 -2,6 -2,6 | 6,1 | 1,60 | 0 | 0,80 | 4,57 | 21,7 | 292/2956 | 221/3285 | 6,9 | - | - |
| 汤 tāng (lolos) | lama | 1 | 0,23 | 20 | 0,00 | +0,4 +0,0 -0,4 +0,1 +0,0 -1,3 | 2,2 | 1,32 | 0 | 0,35 | 2,56 | 22,6 | 507/1358 | 368/1246 | 1,8 | 0,86 | 汤。 |
| 汤 tāng (lolos) | R1 | 1 | 0,22 | 30 | 0,00 | -0,1 +0,0 -0,0 +0,0 +0,0 -0,1 | 0,2 | 0,15 | 0 | 1,00 | 2,55 | 22,9 | 555/1543 | 374/885 | 2,7 | 1,68 | 汤。 |
| 汤 tāng (lolos) | asli | 1 | 0,36 | 30 | 0,00 | +0,2 +0,2 -0,2 -0,0 -0,1 +0,5 | 1,0 | 0,35 | 0 | 0,32 | 2,50 | 29,3 | 540/1203 | 318/1187 | 4,3 | - | - |
| 糖 táng (lolos) | lama | 1 | 0,33 | 30 | 0,00 | +1,1 -0,6 -1,5 -0,6 +2,5 +5,2 | 6,8 | 0,69 | 0 | 1,06 | 4,90 | 20,8 | 484/1125 | 343/815 | 3,1 | 1,82 | 疼。 / x3: 糖。糖。糖。 |
| 糖 táng (lolos) | R1 | 1 | 0,32 | 30 | 0,00 | -2,0 -2,3 -1,6 +1,6 +5,0 +7,0 | 9,3 | 0,67 | 0 | 1,10 | 4,27 | 20,2 | 500/1097 | 370/831 | 2,0 | 1,72 | 疼。 / x3: 糖。糖。糖。 |
| 糖 táng (lolos) | asli | 1 | 0,32 | 20 | 0,00 | -0,1 -1,4 -0,9 +0,7 +2,8 +4,4 | 6,4 | 0,86 | 0 | 0,64 | 3,96 | 22,0 | 700/1179 | 280/1411 | 3,8 | - | - |
| 躺 tǎng (lolos) | lama | 2 | 0,39 | 10 | 0,00 | +3,2 +0,3 -1,5 -1,4 +0,4 +3,0 | 4,8 | 1,01 | 0 | 1,07 | 4,80 | 14,6 | 818/1480 | 473/1097 | 4,3 | 3,47 | 一行。 / x3: 一汤。一汤。一汤。 |
| 躺 tǎng (lolos) | R1 | 2 | 0,39 | 10 | 0,00 | +6,2 +3,9 -1,1 -2,2 -1,2 +2,6 | 8,5 | 1,05 | 0 | 1,07 | 5,70 | 14,2 | 818/1478 | 500/1135 | 3,5 | 3,48 | 一行。 / x3: 一行。一行。一行。 // prompt 0b: 一行。 / x3: 一行。一行。一行。 // tanpa prompt: 伊唐 |
| 躺 tǎng (lolos) | asli | 1 | 0,19 | 50 | 0,00 | -2,5 -1,1 -0,3 +0,3 +0,5 +0,7 | 3,4 | 0,58 | 0 | 1,40 | 6,09 | 19,1 | 460/1981 | 199/1699 | 3,7 | - | - |
| 烫 tàng (lolos) | lama | 1 | 0,23 | 20 | 0,00 | +5,4 +4,8 +1,9 -1,4 -2,6 -2,7 | 8,3 | 0,89 | 0 | 1,38 | 3,36 | 18,0 | 473/990 | 397/2319 | 3,2 | 4,27 | 烫。 |
| 烫 tàng (lolos) | R1 | 1 | 0,24 | 20 | 0,00 | +5,0 +3,6 +1,2 -1,1 -3,3 -5,4 | 10,3 | 0,62 | 0 | 1,19 | 3,24 | 19,6 | 484/932 | 361/2008 | 2,8 | 4,36 | 烫。 |
| 烫 tàng (lolos) | asli | 1 | 0,21 | 20 | 0,00 | +4,7 +2,9 +1,0 -1,1 -2,7 -2,5 | 8,2 | 1,01 | 0 | 1,22 | 9,75 | 13,4 | 981/1295 | 342/1209 | 0,0 | - | - |

z dan pembanding (bunyi huruf yang lolos telinga):

| File | Suku kata | Bersuara (s) | Desis/hembusan (ms) | Bagian "i/e" sebelum z (s) | Jitter % | HNR dB | F1/F2 tengah | Whisper |
|---|---|---|---|---|---|---|---|---|
| `py-i-z` (lama) | 2 | 0,22 | 129 | 0,15 | 0,89 | 17,1 | 590/1598 | 字幕由 Amara.org 社群 / x3: 字、字、字 |
| `py-r-z` (R1) | 1 | 0,76 | 8 | 0,34 | 0,57 | 22,9 | 382/1410 | 音乐。 / x3: 变多变多变多 // prompt 0b: 叮咚。 / x3: 拼音四声练习。 // tanpa prompt: 叮咚 / x3: 叮噹 叮噹 叮噹 |
| audio-cmn zi1 | 1 | 0,28 | 104 | - | 1,55 | 20,9 | 348/1641 | - |
| `py-r-zh` | 1 | 0,64 | -3 | - | 1,05 | 21,5 | 383/2179 | 音乐。 / x3: 音质。音质。音质。 |
| `py-r-c` | 1 | 0,50 | 90 | - | 0,53 | 25,1 | 542/1604 | 词。 |
| `py-r-s` | 1 | 0,77 | 85 | - | 1,09 | 25,2 | 578/1496 | 嘶。 |
| `py-r-b` | 1 | 0,63 | 6 | - | 0,89 | 22,5 | 581/1183 | 播。 |
| `py-r-y` | 1 | 0,52 | 8 | - | 0,56 | 23,5 | 489/3181 | 词曲 李宗盛 / x3: 唯一唯一唯一 |
| `py-r-j` | 1 | 0,73 | 0 | - | 1,05 | 22,7 | 523/2991 |  / x3: 录音。 // prompt 0b: 五声练习。 / x3: 呼吸。呼吸。呼吸。 // tanpa prompt: 明镜需要您的支持 / x3: 喂喂喂 |
| `py-r-r` | 1 | 0,65 | 18 | - | 0,91 | 24,2 | 490/1086 |  / x3:  // prompt 0b: 拼音四声练习。 / x3: 咦?咦?咦? // tanpa prompt: 耶 / x3: 耶!耶!耶! |

## 2. Yang diubah di jalur suara (berdasar diagnosa)

Jalur sama (`scripts/tts-basics/basics.py` + `basics-audio.yml`), modul baru `round2.py` (perbaikan) dan `quality.py` (ukur):

1. **Dasar P3 dibersihkan dulu** (`round2.clean`): b → semua getaran sebelum letupan dibuang (file mulai dari letupan, seperti rekaman asli); m → bunyi m dipendekkan ke ≤ 0,07 s dengan awal yang naik pelan; ekor vokal yang berubah warna (> 1,2 Bark dari tengah vokal) atau melemah (< −15 dB) dipotong dengan fade 40 ms. Vokal lalu diregang sedikit (paling banyak ×1,5) supaya bagian bersuara mendekati 0,40 s (guru ±0,42 s).
2. **Kontur nada halus** (`round2.teach2_contour`): kurva PCHIP tanpa sudut mengikuti bentuk rekaman asli + guru, rentang ±9 st (ronde 1: 10–11,5 st), dipasang hanya di vokal (m / letupan memegang nada awal), gerak nada selesai 30 ms sebelum akhir supaya tidak hilang di fade. Kekuatan 1,0 / 0,9 / 0,8 / 1,1 dicoba; yang lebih ringan dipakai bila suara jadi kasar.
3. **Banyak dasar P3**: file lama yang lolos + sintesis baru (huruf, bingkai "X，X。", fonem misaki bernada speed 1,0 / 0,9, bingkai tengah, teks + "。" speed 0,85). Semua kandidat diukur objektif dulu (urutan: jumlah cek lolos, lalu vokal paling dekat rekaman asli — untuk i: F1 paling rendah = i paling sempit —, lalu setelan paling ringan, lalu HNR); Whisper hanya untuk 12 terbaik.
4. **z**: getaran sebelum desis dibuang, desis ts disyaratkan 25–110 ms, lalu hanya vokal setelah desis yang diregang ke 0,76 s (target guru), nada 1 didatarkan bila perlu.
5. **Cek baru per file** (semua harus lolos): Whisper (+ nada F0), bentuk nada (syarat ronde 1), satu suku kata, tanpa klik, HNR tidak turun > 1,5 dB dan jitter tidak naik > 0,5 poin dibanding dasar P3 tanpa setelan, kontur halus (lompatan ≤ 1,5 st per 10 ms, tanpa retak), ekor vokal ≤ 1,2 Bark, tanpa dengung (b, z), vokal tidak lebih jauh dari rekaman asli dibanding dasar P3 (+0,3 Bark); contoh nada: bagian bersuara 0,28–0,55 s (versi pertama ronde 2 tanpa cek ini sempat memilih 八 0,17 s, 爸 0,19 s, 骂 0,22 s — terlalu terpotong); z: panjang ±0,06 s dari target dan desis 25–110 ms.
6. Persetujuan pemilik: `py-r-j` dan `py-r-r` diberi `ownerApproved: 2026-12-02` di manifest (cek mesin tetap tercatat gagal); situs memutar file yang lolos cek ATAU disetujui pemilik. z di situs tetap contoh kata saja. 12 contoh nada di situs tidak berubah (汤 tetap `tn2-*`).

## 3. Hasil sesudah (file baru)

| File | 1 suku kata | Tanpa klik | HNR | Jitter | Kontur halus | Ekor vokal | Bentuk nada | Panjang | Vokal ~ asli | Whisper | Tanpa dengung | Desis z | Nada 1 | Lolos semua |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tn3-ma1` 妈 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | - | ya |
| `tn3-ma2` 麻 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | - | ya |
| `tn3-ma3` 马 | ya | ya | ya | ya | ya | ya | ya | ya | - | ya | - | - | - | ya |
| `tn3-ma4` 骂 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | - | ya |
| `tn3-ba1` 八 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | ya |
| `tn3-ba2` 拔 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | ya |
| `tn3-ba3` 把 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | ya |
| `tn3-ba4` 爸 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | ya |
| `tn3-yi1` 衣 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | - | ya |
| `tn3-yi2` 姨 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | - | ya |
| `tn3-yi3` 椅 | ya | ya | ya | ya | ya | ya | ya | ya | - | **tidak** | - | - | - | **tidak** |
| `tn3-yi4` 意 | ya | ya | ya | ya | ya | ya | ya | ya | ya | ya | - | - | - | ya |
| `py-r2-z` z | ya | ya | ya | ya | ya | ya | - | ya | ya | ya | ya | ya | ya | ya |

Angka sebelum → sesudah (lama `tn-*`/`py-i-z` → ronde 1 → ronde 2):

| File | Dasar + setelan | Suku kata | Dengung (ms) | m (s) | Bersuara (s) | Kontur R2 (st) | Rentang | Lompatan | Jitter % | HNR dB | Ekor (Bark) | Jarak ke asli (Bark) | Bentuk | Whisper R2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tn3-ma1` 妈 mā | file lama tn-ma1 (妈), x1.0 | 1 → 1 → 1 | 0 → 0 → 0 | 0,13 → 0,13 → 0,07 | 0,32 → 0,32 → 0,32 | -0,0 -0,0 +0,0 +0,0 -0,0 -0,0 | 0,6 → 0,1 → 0,1 | 0,06 | 0,97 → 1,21 → 0,82 | 20,1 → 20,6 → 20,1 | 1,2 → 0,9 → 0,4 | 0,98 → 1,33 → 1,07 | datar: rentang 0.07 st (<= 1,5) | 嘛。 |
| `tn3-ma2` 麻 má | file lama tn-ma2 (麻), x0.9 | 1 → 1 → 1 | 0 → 0 → 0 | 0,09 → 0,09 → 0,07 | 0,39 → 0,39 → 0,39 | -0,1 -0,1 -0,5 +1,1 +5,5 +8,0 | 5,9 → 10,2 → 8,6 | 0,63 | 0,91 → 1,08 → 0,96 | 17,6 → 16,6 → 17,9 | 2,1 → 2,4 → 0,8 | 2,29 → 2,02 → 1,61 | naik 8.19 st (>= 8), turun awal 0.36 st (<= 1,5) | 吗? |
| `tn3-ma3` 马 mǎ | file lama tn-ma3 (马), x0.9 | 1 → 1 → 1 | 0 → 0 → 0 | 0,12 → 0,12 → 0,07 | 0,37 → 0,37 → 0,38 | +3,4 +3,0 -0,3 -2,8 -2,0 +0,8 | 6,2 → 8,3 → 6,3 | 0,72 | 0,71 → 1,11 → 0,93 | 17,6 → 15,7 → 16,8 | 1,8 → 0,9 → 0,7 | - → - → - | turun 6.3 st (>= 6), tertahan rendah 42%, naik lagi 3.26 st (>= 2) | 吗? |
| `tn3-ma4` 骂 mà | huruf, speed 1.0, x0.9 | 1 → 1 → 1 | 0 → 0 → 0 | 0,10 → 0,11 → 0,07 | 0,32 → 0,32 → 0,30 | +2,6 +2,5 +1,3 -1,4 -4,3 -6,1 | 6,1 → 11,6 → 8,7 | 0,59 | 1,56 → 0,99 → 1,07 | 14,5 → 15,1 → 16,0 | 2,8 → 0,0 → 0,9 | 0,41 → 0,28 → 0,31 | turun 8.56 st (>= 8), puncak di 11% awal (<= 15 %) | 嘛。 |
| `tn3-ba1` 八 bā | teks + 。, speed 0.85, x1.0 | 2 → 2 → 1 | 130 → 140 → 0 | 0,00 → 0,00 → 0,00 | 0,39 → 0,40 → 0,29 | +0,2 +0,0 -0,0 +0,0 -0,0 -0,2 | 3,4 → 0,7 → 0,4 | 0,17 | 1,21 → 1,13 → 1,17 | 16,5 → 17,6 → 17,8 | 0,5 → 0,5 → 0,3 | 0,91 → 0,57 → 0,92 | datar: rentang 0.07 st (<= 1,5) | 吧。 |
| `tn3-ba2` 拔 bá | teks + 。, speed 0.85, x1.0 | 2 → 2 → 1 | 80 → 90 → 0 | 0,00 → 0,00 → 0,00 | 0,33 → 0,31 → 0,33 | -1,4 -1,8 -1,1 +1,9 +5,8 +7,8 | 4,6 → 10,5 → 9,6 | 0,75 | 1,15 → 1,13 → 1,20 | 16,4 → 15,6 → 16,2 | 1,5 → 1,5 → 0,7 | 1,02 → 0,98 → 0,62 | naik 9.6 st (>= 8), turun awal 0.21 st (<= 1,5) | 吧。 |
| `tn3-ba3` 把 bǎ | teks + 。, speed 0.85, x1.0 | 2 → 2 → 1 | 120 → 120 → 0 | 0,00 → 0,00 → 0,00 | 0,43 → 0,42 → 0,35 | +3,3 +2,6 -1,6 -2,6 -1,0 +1,4 | 5,2 → 9,5 → 6,7 | 0,71 | 1,04 → 1,10 → 1,13 | 14,6 → 14,2 → 14,6 | 1,5 → 0,6 → 0,7 | 0,28 → 0,34 → 0,44 | turun 6.65 st (>= 6), tertahan rendah 46%, naik lagi 4.12 st (>= 2) | 吧。 |
| `tn3-ba4` 爸 bà | teks + 。, speed 0.85, x0.9 | 2 → 2 → 1 | 160 → 180 → 10 | 0,00 → 0,00 → 0,00 | 0,42 → 0,42 → 0,32 | +6,6 +4,9 +1,7 -1,9 -2,0 -1,8 | 8,9 → 10,1 → 8,6 | 0,79 | 0,83 → 1,27 → 1,31 | 16,8 → 16,5 → 13,9 | 1,5 → 1,3 → 0,4 | 0,75 → 0,63 → 0,12 | turun 8.55 st (>= 8), puncak di 0% awal (<= 15 %) | 吧。 |
| `tn3-yi1` 衣 yī | teks + 。, speed 0.85, x1.1 | 1 → 1 → 1 | 0 → 0 → 0 | 0,00 → 0,00 → 0,00 | 0,35 → 0,36 → 0,41 | +1,3 +0,0 +0,0 -0,0 -0,0 -0,0 | 4,8 → 0,1 → 1,3 | 1,08 | 0,61 → 0,81 → 0,94 | 20,8 → 20,6 → 22,1 | 1,9 → 2,4 → 1,0 | 0,98 → 1,07 → 1,00 | datar: rentang 0.1 st (<= 1,5) |  / x3:  // prompt 0b: 拼音四声练习。 / x3: 三声练习。 // tanpa prompt: 咦? |
| `tn3-yi2` 姨 yí | file lama tn-yi2 (姨), x1.0 | 1 → 1 → 1 | 0 → 0 → 0 | 0,00 → 0,00 → 0,00 | 0,41 → 0,41 → 0,42 | -1,6 -1,6 -1,0 +1,8 +5,8 +7,9 | 6,6 → 10,5 → 9,6 | 0,67 | 0,90 → 1,11 → 0,94 | 19,4 → 18,2 → 19,8 | 2,0 → 2,1 → 0,7 | 2,11 → 1,97 → 1,83 | naik 9.47 st (>= 8), turun awal 0.23 st (<= 1,5) | 语音。 / x3: 你?你?你? // prompt 0b: 一。 |
| `tn3-yi3` 椅 yǐ | teks + 。, speed 0.85, x1.0 | 1 → 1 → 1 | 0 → 0 → 0 | 0,00 → 0,00 → 0,00 | 0,38 → 0,38 → 0,40 | +4,6 +2,5 -1,4 -1,9 -0,4 +2,2 | 2,9 → 10,1 → 6,6 | 0,63 | 0,83 → 1,34 → 1,01 | 20,6 → 17,4 → 19,0 | 0,8 → 0,8 → 0,7 | - → - → - | turun 6.09 st (>= 6), tertahan rendah 48%, naik lagi 3.75 st (>= 2) | 误音。 / x3: 误音误音误音 // prompt 0b: 五声练习。 / x3: 五音五音五音 // tanpa prompt: 哦耶 / x3: 哦耶哦耶哦耶 |
| `tn3-yi4` 意 yì | teks + 。, speed 0.85, x0.9 | 1 → 1 → 1 | 0 → 0 → 0 | 0,00 → 0,00 → 0,00 | 0,36 → 0,34 → 0,40 | +3,5 +3,0 +1,0 -1,1 -3,6 -5,0 | 8,7 → 10,3 → 8,7 | 0,46 | 1,26 → 0,92 → 0,96 | 18,0 → 18,1 → 20,0 | 2,2 → 2,5 → 1,0 | 1,21 → 1,20 → 0,79 | turun 8.39 st (>= 8), puncak di 0% awal (<= 15 %) |  / x3: 语言。语言。语言。 // prompt 0b: 音乐。 / x3: 一一一一 |
| `py-r2-z` z zī | bingkai 资，资。 -> pertama, datar | 2 → 1 → 1 | 90 → 0 → 0 | 0,00 → 0,00 → 0,00 | 0,22 → 0,76 → 0,76 | +0,2 -0,0 +0,0 +0,0 +0,0 -0,1 | 1,2 → 0,2 → 0,2 | 0,15 | 0,89 → 0,57 → 0,81 | 17,1 → 22,9 → 25,9 | 1,0 → 2,9 → 0,5 | 2,14 → 1,07 → 2,09 | datar: rentang 0.1 st (<= 1,5) |  / x3: 字。字。字。字。 |

## 4. Yang gagal atau diragukan mesin

- Lolos Whisper tetapi **lemah** (suku kata baru terdengar benar setelah diulang 3×, dengan kalimat petunjuk, atau tanpa petunjuk saja; transkrip pertama salah). `sound+f0` = huruf yang ditulis Whisper beda (mis. 吧/嘛) tetapi suku katanya benar dan nadanya dicek dari F0 — itu tidak dihitung lemah: `tn3-yi1` 衣 (sound+f0(tanpa prompt):  / x3:  // prompt 0b: 拼音四声练习。 / x3: 三声练习。 // tanpa prompt: 咦?); `tn3-yi2` 姨 (exact(prompt 0b): 语音。 / x3: 你?你?你? // prompt 0b: 一。); `tn3-yi4` 意 (exact(x3)(prompt 0b):  / x3: 语言。语言。语言。 // prompt 0b: 音乐。 / x3: 一一一一); `py-r2-z` z (sound(x3)+f0:  / x3: 字。字。字。字。).
- Vokal i (衣 姨 椅 意): F1 tengah ronde 2 375–477 Hz (lama 417–567 Hz, asli 279–323 Hz). Ekor tidak lagi bergeser ke e (ekor 0,7–1,0 Bark, lama 0,8–2,2 Bark), tetapi i P3 tetap lebih terbuka dari i asli: tidak ada dasar P3 dengan i sesempit rekaman asli; yang paling sempit di antara kandidat yang lolos dipilih.
- `tn3-yi3` 椅 yǐ: gagal **Whisper**. Whisper: 误音。 / x3: 误音误音误音 // prompt 0b: 五声练习。 / x3: 五音五音五音 // tanpa prompt: 哦耶 / x3: 哦耶哦耶哦耶. Tetap ditampilkan di halaman uji dengar dengan tanda "mesin pengecek ragu".

## Butuh pemilik

Dengarkan `samples-tone.html` bagian **6. Tahap 0b ronde 2**: per butir tiga versi (lama, ronde 1, ronde 2), pilih "Ronde 2 lebih baik / Ronde 1 / Lama / Masih aneh", lalu salin hasilnya ke Claude. Sampai itu situs tidak berubah (kecuali bunyi huruf j dan r yang sudah disetujui).
