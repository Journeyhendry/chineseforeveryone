# Task 4c · hasil ukur dan penyetelan nada

Dibuat otomatis oleh `scripts/tts-hsk1/tone_report_md.py` dari `data/hsk1/{tone-refs,tone-templates,audio-tone-report,audio-tone-report-after,tone-fix-log}.json`. Angka dari pengukur otomatis; Claude tidak bisa mendengar, jadi ini proksi. Penentu akhir: telinga pemilik (`public/samples-tone.html`).

## 1. Rujukan penutur asli (A)

| Sumber | Rekaman terukur | Penutur | Lisensi |
|---|---|---|---|
| audio-cmn-syl | 1660 | Chen Wang | CC BY-SA |
| audio-cmn-hsk | 6151 | Yue Tan | CC BY-SA |
| lingualibre | 2759 | banyak penutur (lihat per rekaman) | CC0 / CC BY / CC BY-SA (per rekaman) |
| tatoeba | 0 | per rekaman | hanya CC0/CC BY/CC BY-SA |

Total 10570 rekaman, 19 penutur; 9 penutur punya cukup suku kata bernada (>= 25) untuk median yang andal dan dipakai di templat/pengenal.

Cek sumber lain:

- **Tatoeba** (cek segar ekspor resmi): {"cmnSentencesWithAudio": 5825, "licenses": {"(kosong)": 5741, "CC BY-NC 4.0": 84}, "usable": 0}
- **Common Voice zh-CN**: Common Voice zh-CN tidak diunduh. Halaman web situsnya terbuka (HTTP 200, lihat probes), tetapi berkas data audio dibagikan lewat Mozilla Data Collective yang memerlukan akun + persetujuan syarat (dan salinan Hugging Face-nya gated: login). Tidak dicoba mengunduh data: membuat akun adalah urusan pemilik; dilewati. Cek akses: {"commonvoice.mozilla.org": "HTTP 200", "datacollective.mozillafoundation.org": "HTTP 200", "huggingface.co/mozilla-foundation/common_voice_17_0": "HTTP 200"}
- **Tone Perfect**: tidak dipakai (belum ada izin MSU).

## 2. Metode (B, ronde 2)

- F0: Praat (praat-parselmouth 0.4.7) dua lintasan (60-500 Hz lalu sekitar median), perbaikan lompatan oktaf, semitone terhadap 100 Hz, relatif median tiap penutur.
- Pemotongan suku kata: penyelarasan paksa (torchaudio MMS_FA; 7026 rekaman multi-suku-kata) **dan** pemotongan DP lembah intensitas; pengenal melihat kedua kontur ("dua pemotongan"). Suku kata tunggal: bagian bersuara terbesar.
- Nada diharapkan: data kata/ungkapan (`pinyinNumbered`, 不/一 resmi 2025), kalimat/dialog dari pypinyin + aturan 不/一; 3+3 -> 2+3; erhua 儿 tidak dihitung; nada ringan tidak masuk akurasi 1-4.
- Pengenal nada (1b): gradient boosting (scikit-learn HistGradientBoosting) dengan fitur kontur + konteks tri-tone (nada dan kontur tetangga kiri/kanan, posisi), durasi, intensitas, HNR/derit, bagian bersuara, kontur DP; dites silang antar penutur (leave-one-speaker-out; penutur kecil digabung per lipatan). Suara kita dinilai dengan model yang dilatih pada SEMUA rujukan.
- Verifikasi (1c): skor GOP-gaya log(P(nada diharapkan) / P(nada lain)); ambang = persentil-10 skor rujukan asli (lintas penutur).
- Kelas panjang: `syl` = daftar suku kata audio-cmn (dibaca lambat), `single` = kata 1 suku kata, `word` = 2-4, `sent` = >= 5.

## 3. Pengukur nada pada rujukan asli (1b, batas atas)

Akurasi lintas penutur **91.2%** pada 17600 suku kata (>= 90 %: standar 1b tercapai untuk keseluruhan).

| Langkah (ablasi) | semua | kata 2-4 | nada 3 |
|---|---|---|---|
| ronde 1: MLP, 26 fitur kontur | 85.4% | 83.7% | 67.2% |
| GBM, 26 fitur kontur | 85.3% | 83.1% | 65.7% |
| + konteks (nada tetangga, kontur tetangga, posisi, durasi, ringkasan ujaran) | 87.8% | 85.8% | 67.5% |
| + fitur ronde 2 (bersuara per bagian, intensitas, HNR/derit, awal-akhir bersuara) | 90.3% | 89.0% | 79.3% |
| + dua pemotongan (kontur DP lembah intensitas di samping kontur penyelarasan paksa) | 91.2% | 90.0% | 80.9% |

| Nada | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| akurasi | 95.3% | 91.6% | 80.9% | 93.2% |

| Kelas | n | akurasi | >= 90 %? |
|---|---|---|---|
| syl | 1660 | 97.9% | ya |
| single | 1678 | 94.8% | ya |
| word | 14186 | 90.0% | ya |
| sent | 76 | 82.9% | tidak |

Matriks kekeliruan (baris = nada sebenarnya, kolom = dikenali 1-4):

|  | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | 3685 | 71 | 48 | 62 |
| 2 | 132 | 3909 | 155 | 73 |
| 3 | 25 | 351 | 2412 | 192 |
| 4 | 65 | 132 | 244 | 6044 |

| Penutur (disisihkan saat dilatih) | n | akurasi |
|---|---|---|
| yue-tan | 11426 | 92.8% |
| chen-wang | 1660 | 97.9% |
| ll:fake-estate | 1524 | 82.9% |
| ll:canonni | 1147 | 79.2% |
| ll:luilui6666 | 837 | 91.2% |
| ll:jouketou | 655 | 88.4% |
| ll:levi-highway | 208 | 92.8% |
| ll:雲角 | 109 | 78.9% |
| ll:vickylin77amis | 34 | 70.6% |

Nada 3 dipecah: penuh (suku kata terakhir): 74.8% (n=1790); setengah-3 (bukan terakhir): 90.2% (n=1190); nada 2 sebelum nada 3 (umumnya hasil sandhi 3+3): 95.6% (n=495).

Penyelarasan paksa vs DP saja (GBM konteks, rekaman sama): DP 89.4% (kata 87.9%), penyelarasan 87.8% (kata 85.8%). Penyelarasan sendirian TIDAK lebih baik; gabungan keduanya (baris terakhir ablasi) yang terbaik, jadi itu yang dipakai.

Verifikasi 1c: ambang = 0.102 (persentil-10 rujukan asli); lolos pada rujukan per kelas: syl 97.5%, single 94.3%, word 88.7%, sent 82.9%.

**Keputusan 1b:** keseluruhan, `syl`, `single` dan `word` >= 90 % pada rujukan asli. `sent` di bawah 90 % tetapi rujukannya hanya 76 suku kata (Tatoeba bebas = 0 rekaman); untuk kalimat dipakai cadangan yang disetujui: target suara kita = >= 90 % dari angka rujukan asli (kolom "lolos relatif" di bawah). Alasan: tidak ada rekaman kalimat berlisensi bebas yang cukup.

## 4. Templat (rata-rata kontur 10 titik, semitone relatif median penutur)

| Nada | n | t1 | t2 | t3 | t4 | t5 | t6 | t7 | t8 | t9 | t10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3866 | 3.51 | 3.49 | 3.48 | 3.48 | 3.48 | 3.52 | 3.56 | 3.59 | 3.55 | 3.45 |
| 2 | 4269 | -0.92 | -1.92 | -2.47 | -2.65 | -2.47 | -1.87 | -0.83 | 0.54 | 1.69 | 2.03 |
| 3 | 2980 | -0.69 | -1.83 | -2.78 | -3.53 | -4.04 | -4.21 | -4.16 | -3.8 | -3.17 | -2.73 |
| 4 | 6485 | 3.56 | 3.52 | 3.17 | 2.27 | 0.86 | -0.62 | -1.74 | -2.36 | -2.68 | -2.74 |

Durasi dan rentang per kelas/nada (detik; semitone, p95-p5 per suku kata):

| kelas/nada | n | durasi p5 | p10 | p50 | p90 | rentang p10 | p50 |
|---|---|---|---|---|---|---|---|
| single/1 | 429 | 0.34 | 0.36 | 0.45 | 0.622 | 0.56 | 1.02 |
| single/2 | 334 | 0.42 | 0.443 | 0.52 | 0.647 | 5.24 | 6.805 |
| single/3 | 334 | 0.37 | 0.42 | 0.6 | 0.72 | 4.228 | 5.9 |
| single/4 | 581 | 0.29 | 0.31 | 0.4 | 0.51 | 6.68 | 9.59 |
| syl/1 | 415 | 0.27 | 0.3 | 0.42 | 0.526 | 0.514 | 1.16 |
| syl/2 | 415 | 0.28 | 0.31 | 0.43 | 0.56 | 5.734 | 7.76 |
| syl/3 | 415 | 0.48 | 0.52 | 0.68 | 0.84 | 4.83 | 6.04 |
| syl/4 | 415 | 0.247 | 0.27 | 0.37 | 0.48 | 5.744 | 7.39 |
| word/0 | 263 | 0.16 | 0.17 | 0.23 | 0.368 | 1.248 | 3.565 |
| word/1 | 3011 | 0.23 | 0.26 | 0.36 | 0.44 | 0.51 | 1.03 |
| word/2 | 3518 | 0.21 | 0.25 | 0.38 | 0.49 | 2.235 | 5.62 |
| word/3 | 2275 | 0.2 | 0.24 | 0.36 | 0.49 | 2.23 | 4.67 |
| word/4 | 5483 | 0.22 | 0.25 | 0.34 | 0.44 | 4.24 | 8.03 |

## 5. Standar 1a-1g: Tahap 0 (public/audio/basics)

Sebelum = audio di commit `936a6e0` (162 file, termasuk 8 yang gagal cek). Sesudah = audio sekarang.

| ukuran | rujukan asli | sebelum | sesudah | lolos (sesudah) | butir |
|---|---|---|---|---|---|
| 1a Whisper large-v3 (lolos cek) | - | 154/162 (95.1%) | 162/162 (100.0%) | ya | 162 |
| 1a pengenal kedua Whisper medium | - | 89/162 (54.9%), CER 580.9% | 90/162 (55.6%), CER 373.9% | info | 162 |
| 1b nada benar (semua) | 91.2% | 63.6% | 90.4% | ya (relatif) | 187 |
| 1c verifikasi di atas ambang (semua) | 90.0% | 62.6% | 89.3% | tidak | 187 |
| 1d jarak kontur DTW median (semua; batas 2.903) | 1.073 | 1.49 | 0.6 | ya | 187 |
| 1e rentang nada / rujukan, median (semua) | 1.00 | 0.72 | 0.85 | ya | 187 |
| 1f suku kata di bawah p5 rujukan (semua) | 3.8% | 31.2% | 9.6% | tidak | 187 |
| 1g teknis (-16 LUFS +-1, puncak <= -1.5 dBTP, tanpa klik/potong) | - | 159/162 | 158/162 | tidak | 162 |
| 1b nada benar (1 suku kata) | 94.8% | 60.3% | 90.8% | ya (relatif) | 131 |
| 1c verifikasi di atas ambang (1 suku kata) | 94.3% | 58.8% | 90.8% | ya | 131 |
| 1d jarak kontur DTW median (1 suku kata; batas 2.721) | 1.108 | 1.6 | 0.67 | ya | 131 |
| 1e rentang nada / rujukan, median (1 suku kata) | 1.00 | 0.72 | 0.82 | tidak | 131 |
| 1f suku kata di bawah p5 rujukan (1 suku kata) | 4.3% | 36.6% | 10.7% | tidak | 131 |
| 1b nada benar (kata 2-4) | 90.0% | 71.4% | 89.3% | ya (relatif) | 56 |
| 1c verifikasi di atas ambang (kata 2-4) | 88.7% | 71.4% | 85.7% | tidak | 56 |
| 1d jarak kontur DTW median (kata 2-4; batas 2.903) | 1.073 | 1.055 | 0.515 | ya | 56 |
| 1e rentang nada / rujukan, median (kata 2-4) | 1.00 | 0.72 | 0.92 | ya | 56 |
| 1f suku kata di bawah p5 rujukan (kata 2-4) | 3.8% | 20.6% | 7.3% | tidak | 56 |

## 6. Standar 1a-1g: HSK 1 (public/audio/hsk1)

| ukuran | rujukan asli | sebelum | sesudah | lolos (sesudah) | butir |
|---|---|---|---|---|---|
| 1a Whisper large-v3 (lolos cek) | - | 2357/2448 (96.3%) | 2378/2448 (97.1%) | ya | 2448 |
| 1a pengenal kedua Whisper medium | - | 1944/2448 (79.4%), CER 13.2% | 1957/2448 (79.9%), CER 16.5% | info | 2448 |
| 1b nada benar (semua) | 91.2% | 67.7% | 76.0% | tidak (relatif) | 10306 |
| 1c verifikasi di atas ambang (semua) | 90.0% | 64.3% | 72.9% | tidak | 10306 |
| 1d jarak kontur DTW median (semua; batas 2.903) | 1.073 | 1.71 | 1.46 | ya | 10306 |
| 1e rentang nada / rujukan, median (semua) | 1.00 | 0.71 | 0.8 | tidak | 10306 |
| 1f suku kata di bawah p5 rujukan (semua) | 3.8% | 6.2% | 3.9% | ya | 10306 |
| 1g teknis (-16 LUFS +-1, puncak <= -1.5 dBTP, tanpa klik/potong) | - | 1834/2424 | 1845/2424 | tidak | 2424 |
| 1b nada benar (1 suku kata) | 94.8% | 49.5% | 91.1% | ya (relatif) | 291 |
| 1c verifikasi di atas ambang (1 suku kata) | 94.3% | 47.1% | 91.1% | ya | 291 |
| 1d jarak kontur DTW median (1 suku kata; batas 2.721) | 1.108 | 1.86 | 0.79 | ya | 291 |
| 1e rentang nada / rujukan, median (1 suku kata) | 1.00 | 0.74 | 0.82 | tidak | 291 |
| 1f suku kata di bawah p5 rujukan (1 suku kata) | 4.3% | 17.2% | 5.3% | tidak | 291 |
| 1b nada benar (kata 2-4) | 90.0% | 64.5% | 86.0% | ya (relatif) | 2013 |
| 1c verifikasi di atas ambang (kata 2-4) | 88.7% | 62.1% | 84.4% | tidak | 2013 |
| 1d jarak kontur DTW median (kata 2-4; batas 2.903) | 1.073 | 1.67 | 0.82 | ya | 2013 |
| 1e rentang nada / rujukan, median (kata 2-4) | 1.00 | 0.76 | 0.89 | ya | 2013 |
| 1f suku kata di bawah p5 rujukan (kata 2-4) | 3.8% | 20.1% | 10.7% | tidak | 2013 |
| 1b nada benar (kalimat >= 5) | 82.9% | 69.2% | 72.9% | tidak (relatif) | 8002 |
| 1c verifikasi di atas ambang (kalimat >= 5) | 82.9% | 65.5% | 69.4% | tidak | 8002 |
| 1d jarak kontur DTW median (kalimat >= 5; batas 2.458) | 1.327 | 1.71 | 1.64 | ya | 8002 |
| 1e rentang nada / rujukan, median (kalimat >= 5) | 1.00 | 0.7 | 0.75 | tidak | 8002 |
| 1f suku kata di bawah p5 rujukan (kalimat >= 5) | 2.6% | 2.2% | 2.1% | ya | 8002 |

### HSK 1 per jenis, sebelum

| jenis | file | suku kata 1-4 | 1b nada benar | 1c verifikasi | 1d DTW | 1e rentang | 1f pendek | bendera (file) |
|---|---|---|---|---|---|---|---|---|
| word | 300 | 422 | 65.9% | 64.7% | 1.535 | 0.75 | 18.7% | {'terlalu_pendek': 86, 'nada_salah': 132, 'nada_lemah': 75} |
| word-slow | 300 | 422 | 54.5% | 50.7% | 1.865 | 0.75 | 3.8% | {'terlalu_pendek': 18, 'nada_salah': 172, 'nada_lemah': 62} |
| casual | 72 | 136 | 60.3% | 59.6% | 1.57 | 0.77 | 20.9% | {'terlalu_pendek': 28, 'nada_salah': 42, 'nada_lemah': 19} |
| casual-slow | 72 | 136 | 47.1% | 42.6% | 2.015 | 0.795 | 4.6% | {'terlalu_pendek': 7, 'nada_salah': 55, 'nada_lemah': 8} |
| dialog | 125 | 698 | 69.8% | 64.3% | 1.65 | 0.79 | 4.5% | {'terlalu_pendek': 33, 'nada_salah': 76, 'nada_lemah': 17} |
| sentence | 1555 | 8492 | 68.8% | 65.4% | 1.7 | 0.7 | 5.6% | {'terlalu_pendek': 417, 'nada_salah': 1001, 'nada_lemah': 296} |

### HSK 1 per jenis, sesudah

| jenis | file | suku kata 1-4 | 1b nada benar | 1c verifikasi | 1d DTW | 1e rentang | 1f pendek | bendera (file) |
|---|---|---|---|---|---|---|---|---|
| word | 300 | 422 | 93.4% | 93.1% | 0.605 | 0.9 | 2.1% | {'terlalu_pendek': 10, 'nada_salah': 27, 'nada_lemah': 23} |
| word-slow | 300 | 422 | 90.3% | 89.6% | 0.69 | 0.88 | 0.6% | {'terlalu_pendek': 3, 'nada_salah': 37, 'nada_lemah': 22} |
| casual | 72 | 136 | 92.7% | 92.7% | 0.61 | 0.915 | 6.5% | {'terlalu_pendek': 9, 'nada_salah': 9, 'nada_lemah': 5} |
| casual-slow | 72 | 136 | 84.6% | 81.6% | 0.69 | 0.92 | 2.0% | {'terlalu_pendek': 3, 'nada_salah': 15, 'nada_lemah': 6} |
| dialog | 125 | 698 | 79.5% | 75.4% | 1.32 | 0.89 | 2.0% | {'terlalu_pendek': 16, 'nada_salah': 46, 'nada_lemah': 9} |
| sentence | 1555 | 8492 | 73.7% | 70.4% | 1.58 | 0.76 | 4.2% | {'terlalu_pendek': 339, 'nada_salah': 878, 'nada_lemah': 294} |

## 7. Penyetelan (tone-fix.yml)

### Tahap 0: 114 file diganti dari 150 diproses

Sampel kontrol (tidak berbendera, dipilih acak tetap): 20 diproses, 7 diganti (hanya bila skornya naik), 13 dibiarkan; tidak ada file yang diganti dengan skor lebih rendah (aturan `tone_score.better`).

| alasan tidak diganti | jumlah |
|---|---|
| tetap (tidak ada kandidat yang lebih baik)) | 8 |
| tetap (0.5: setelah enkode skor tidak lebih baik)) | 2 |
| tetap (1.0: Whisper tidak lolos ('音乐。 | x3: 红颜色。红颜色。红颜色。'); 0.75: W) | 1 |
| tetap (1.0: Whisper tidak lolos ('线。 | x3: 先。先。先。'); 0.5: Whisper t) | 1 |
| tetap (0.5: Whisper tidak lolos ('MuaMua | x3: MuaMuaMua'); 0.75: W) | 1 |
| tetap (1.0: Whisper tidak lolos ('印象。 | x3: 印象。印象。印象。'); 0.75: Whis) | 1 |
| tetap (0.5: Whisper tidak lolos ('太明镜需要您的支持 欢迎 | x3: 中文字幕志愿者 杨茜茜'))) | 1 |
| tetap (0.75: volume/puncak/klik tidak lolos ({'lufs': -16.1, 'tp': ) | 1 |

Rata-rata file yang diganti (pengukur ronde 2): skor 0.616 -> 0.922, nada benar 58.5% -> 97.8%, rentang 1.18 -> 0.91.

### HSK 1: 904 file diganti dari 1169 diproses

Sampel kontrol (tidak berbendera, dipilih acak tetap): 77 diproses, 43 diganti (hanya bila skornya naik), 34 dibiarkan; tidak ada file yang diganti dengan skor lebih rendah (aturan `tone_score.better`).

| alasan tidak diganti | jumlah |
|---|---|
| tetap (tidak ada kandidat yang lebih baik)) | 124 |
| tetap (1.0: setelah enkode skor tidak lebih baik)) | 11 |
| tetap (1.0: setelah enkode skor tidak lebih baik; 0.75: setelah enk) | 7 |
| tetap (1.0: volume/puncak/klik tidak lolos ({'lufs': -16.2, 'tp': -) | 5 |
| tetap (1.0: volume/puncak/klik tidak lolos ({'lufs': -16.1, 'tp': -) | 5 |
| tetap (0.5: setelah enkode skor tidak lebih baik)) | 5 |
| tetap (0.75: volume/puncak/klik tidak lolos ({'lufs': -16.1, 'tp': ) | 4 |
| tetap (0.75: setelah enkode skor tidak lebih baik; 1.0: setelah enk) | 4 |

Rata-rata file yang diganti (pengukur ronde 2): skor 0.596 -> 0.893, nada benar 50.2% -> 90.7%, rentang 1.15 -> 0.96.

Whisper medium pada 904 file yang diganti: lolos sebelum 593 -> sesudah 602.

## 8. Delapan item Tahap 0 yang dulu gagal

| audioId lama | huruf lama | tindakan | cek Whisper sekarang | transkrip |
|---|---|---|---|---|
| ph-n5 | 五 wǔ | disetel nadanya (tone-fix) | lolos | 无。 |
| py-f-ai | 爱 ài | huruf diganti 爱 -> 菜 cài | lolos | 塞。 | x3: 彩。彩。彩。 |
| py-f-u | 五 wǔ | disetel nadanya (tone-fix) | lolos | 无。 |
| py-i-w | 乌 wū | huruf diganti 乌 -> 问 wèn | lolos | 问。 |
| rd-ji1-673a | 机 jī | disetel nadanya (tone-fix) | lolos | 5G。 | x3: 无稽。无稽。无稽。 |
| rd-shei2-8c01 | 谁 shéi | huruf diganti 谁 -> 谢 xiè | lolos | 接。 |
| tn-n-mama | 妈妈 māma | huruf diganti 妈妈 -> 哥哥 gēge | lolos | 哥哥。 |
| tn-yi3 | 椅 yǐ | tidak berubah | lolos | 红叶。 | x3: 同意。同意。同意。 |

## 9. Catatan penting (jujur)

- **Masalah proksi:** pengukur nada dilatih pada rekaman penutur asli lalu dipakai untuk MENYETEL dan MENILAI suara TTS. Sebagian kenaikan angka 1b-1e adalah penyesuaian ke pengukur yang sama (penyetelan mendorong kontur ke templat yang juga dipakai pengukur). Pemeriksa yang tidak dipakai saat menyetel: Whisper large-v3 (wajib lolos), Whisper medium (1a, informasi) dan telinga pemilik (`public/samples-tone.html`: uji A/B buta + uji tebak nada dengan jangkar rekaman asli). Hanya lapis 3 yang menentukan.
- Claude tidak bisa mendengar; tidak ada klaim "terdengar bagus" di dokumen ini.
- **Satu jalur audio, bisa dipakai ulang** (mis. task 6c stage 3 untuk kalimat/dialog baru): (1) `build-audio.yml` membuat mp3 baru + cek Whisper seperti biasa; (2) `tone-score.yml` (label `before`) mengukur semua file -> `audio-tone-report.json`; (3) `tone-fix.yml` (`collection=hsk1`, atau `basics` untuk Tahap 0) memproses file berbendera yang belum ber-`tuning` dan hanya mengganti bila skor naik + Whisper lolos + volume/puncak lolos; (4) `tone-score.yml` (label `after`) dan `tone_report_md.py` menulis ulang dokumen ini. File yang sudah disetel (`tuning` di manifest) dilewati, jadi menjalankan ulang aman.
- Menjalankan ulang `build-audio.yml` dengan `retry_failed`/`recheck`, atau `basics-audio.yml`, dapat membuat ulang file yang GAGAL cek Whisper (file yang lolos tidak disentuh). Setelah itu jalankan langkah (2)-(4) lagi.
- `manifest.version` dinaikkan tiap ada penggantian; `index.json` HSK 1 ikut (`v`).

