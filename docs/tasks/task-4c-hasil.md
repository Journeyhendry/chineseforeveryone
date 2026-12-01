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
| 1a pengenal kedua Whisper medium | - | 89/162 (54.9%), CER 580.9% | 89/162 (54.9%), CER 252.3% | info | 162 |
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
| 1a Whisper large-v3 (lolos cek) | - | 2357/2448 (96.3%) | 2381/2448 (97.3%) | ya | 2448 |
| 1a pengenal kedua Whisper medium | - | 1944/2448 (79.4%), CER 13.2% | 1966/2448 (80.3%), CER 16.5% | info | 2448 |
| 1b nada benar (semua) | 91.2% | 67.7% | 80.0% | tidak (relatif) | 10304 |
| 1c verifikasi di atas ambang (semua) | 90.0% | 64.3% | 77.4% | tidak | 10304 |
| 1d jarak kontur DTW median (semua; batas 2.903) | 1.073 | 1.71 | 1.31 | ya | 10304 |
| 1e rentang nada / rujukan, median (semua) | 1.00 | 0.71 | 0.85 | ya | 10304 |
| 1f suku kata di bawah p5 rujukan (semua) | 3.8% | 6.2% | 2.7% | ya | 10304 |
| 1g teknis (-16 LUFS +-1, puncak <= -1.5 dBTP, tanpa klik/potong) | - | 1834/2424 | 1856/2424 | tidak | 2424 |
| 1b nada benar (1 suku kata) | 94.8% | 49.5% | 91.1% | ya (relatif) | 291 |
| 1c verifikasi di atas ambang (1 suku kata) | 94.3% | 47.1% | 91.1% | ya | 291 |
| 1d jarak kontur DTW median (1 suku kata; batas 2.721) | 1.108 | 1.86 | 0.74 | ya | 291 |
| 1e rentang nada / rujukan, median (1 suku kata) | 1.00 | 0.74 | 0.82 | tidak | 291 |
| 1f suku kata di bawah p5 rujukan (1 suku kata) | 4.3% | 17.2% | 5.0% | ya | 291 |
| 1b nada benar (kata 2-4) | 90.0% | 64.5% | 90.6% | ya (relatif) | 2013 |
| 1c verifikasi di atas ambang (kata 2-4) | 88.7% | 62.1% | 89.4% | tidak | 2013 |
| 1d jarak kontur DTW median (kata 2-4; batas 2.903) | 1.073 | 1.67 | 0.62 | ya | 2013 |
| 1e rentang nada / rujukan, median (kata 2-4) | 1.00 | 0.76 | 0.91 | ya | 2013 |
| 1f suku kata di bawah p5 rujukan (kata 2-4) | 3.8% | 20.1% | 5.7% | tidak | 2013 |
| 1b nada benar (kalimat >= 5) | 82.9% | 69.2% | 77.0% | ya (relatif) | 8000 |
| 1c verifikasi di atas ambang (kalimat >= 5) | 82.9% | 65.5% | 73.9% | tidak | 8000 |
| 1d jarak kontur DTW median (kalimat >= 5; batas 2.458) | 1.327 | 1.71 | 1.55 | ya | 8000 |
| 1e rentang nada / rujukan, median (kalimat >= 5) | 1.00 | 0.7 | 0.83 | tidak | 8000 |
| 1f suku kata di bawah p5 rujukan (kalimat >= 5) | 2.6% | 2.2% | 1.8% | ya | 8000 |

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
| word | 300 | 422 | 93.4% | 92.9% | 0.605 | 0.9 | 2.1% | {'terlalu_pendek': 10, 'nada_salah': 27, 'nada_lemah': 23} |
| word-slow | 300 | 422 | 91.0% | 90.3% | 0.67 | 0.88 | 0.6% | {'terlalu_pendek': 3, 'nada_salah': 35, 'nada_lemah': 21} |
| casual | 72 | 136 | 92.7% | 91.9% | 0.6 | 0.91 | 5.2% | {'terlalu_pendek': 8, 'nada_salah': 9, 'nada_lemah': 4} |
| casual-slow | 72 | 136 | 84.6% | 83.8% | 0.66 | 0.92 | 1.3% | {'terlalu_pendek': 2, 'nada_salah': 15, 'nada_lemah': 5} |
| dialog | 125 | 698 | 79.1% | 75.4% | 1.295 | 0.89 | 2.0% | {'terlalu_pendek': 16, 'nada_salah': 46, 'nada_lemah': 9} |
| sentence | 1555 | 8490 | 78.6% | 75.8% | 1.42 | 0.84 | 2.9% | {'terlalu_pendek': 247, 'nada_salah': 643, 'nada_lemah': 206} |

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

### HSK 1: 426 file diganti dari 1173 diproses

Sampel kontrol (tidak berbendera, dipilih acak tetap): 0 diproses, 0 diganti (hanya bila skornya naik), 0 dibiarkan; tidak ada file yang diganti dengan skor lebih rendah (aturan `tone_score.better`).

| alasan tidak diganti | jumlah |
|---|---|
| tetap (tidak ada kandidat yang lebih baik)) | 549 |
| tetap (1.0: setelah enkode skor tidak lebih baik)) | 30 |
| tetap (1.0: volume/puncak/klik tidak lolos ({'lufs': -16.1, 'tp': -) | 12 |
| tetap (0.5: setelah enkode skor tidak lebih baik)) | 12 |
| tetap (0.75: setelah enkode skor tidak lebih baik; 1.0: setelah enk) | 8 |
| tetap (1.0: setelah enkode skor tidak lebih baik; 0.75: setelah enk) | 8 |
| tetap (0.75: setelah enkode skor tidak lebih baik)) | 8 |
| tetap (0.75: volume/puncak/klik tidak lolos ({'lufs': -16.1, 'tp': ) | 8 |

Rata-rata file yang diganti (pengukur ronde 2): skor 0.707 -> 0.881, nada benar 69.8% -> 90.5%, rentang 0.75 -> 0.89.

Whisper medium pada 426 file yang diganti: lolos sebelum 405 -> sesudah 412.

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

<!-- ronde3:mulai -->

## Ronde 3 (uji A/B pemilik 60 % → nada ringan, batas rentang, pengukur kedua)

Dibuat oleh `scripts/tts-hsk1/tone_report_r3.py` dari `data/hsk1/4c-r3/`. Claude tidak bisa mendengar; semua angka dari pengukur otomatis. Penentu akhir tetap telinga pemilik (bagian 4 `public/samples-tone.html`).

**Ringkasan ronde 3 (jujur, 2026-11-30):**

- **Langkah 1 nada ringan: dikerjakan.** Modul terpisah `tone_neutral.py`; penyetel tidak lagi meregangkan suku kata ringan dan tidak memakai templat nada 1-4 untuknya. HSK 1: suku kata ringan ≥ ambang 69,3 % → 79,6 % (rujukan asli: 90 % menurut definisi ambang). Tabel R3.1.
- **Langkah 2 batas rentang: dikerjakan, sebagian.** 歌: rentang 1,59× → 0,84×, jarak kontur 1,58 → 0,82. 它: 4,0× → 1,76× (jarak 1,29 → 0,63) — **masih di atas 1,3×**: file TTS aslinya sudah 9,9× dan tidak ada kandidat yang turun sampai 1,3× (terbaik 1,58× saat disetel); gerbang menerimanya karena rentang turun jauh dan kedua pengukur tidak turun. 课: tidak diubah di ronde 3 (rentang 0,87×, sudah di bawah batas; jarak kontur tetap 1,42).
- **Langkah 3 pengukur kedua (M2): dikerjakan, kesepakatan dengan telinga pemilik lemah.** Sendiri-sendiri, M2 GOP nada searah dengan pemilik 11/18 (61 %) dan UTMOS hanya 7/19 (37 %); pengukur lama malah 15/19 (79 %). Gabungan sebagai gerbang (semua pengukur tidak turun + M2 atau nada ringan membaik) cocok 17/25 (68 %) dan dari 9 pasangan yang diterima gerbang 8 dipilih "sesudah" oleh pemilik (89 %), tetapi toleransi dipilih memakai 25 vonis yang sama, jadi angka ini optimis. Gerbang ini dipakai di `tone-fix.yml` ronde 3 sebelum uji telinga.
- **Langkah 4 tiga suku kata bandel: pindah kontur dicoba, GAGAL untuk ketiganya.** 五 wǔ: kandidat pindah kontur kalah dari PSOLA biasa (yang dipilih: PSOLA 1,0 dari file sebelum 4c, suara P3; M2 kini mengenali nada 3: 0,25 → 0,70). 椅 yǐ: semua kandidat (termasuk pindah kontur) ditolak gerbang → **tetap file P3 apa adanya** (pengukur lama 0 % nada benar, M2 juga salah). 机/鸡 jī: semua kandidat ditolak → **tetap file P3 apa adanya** (kedua pengukur menilai nada 1 sudah benar; pemilik memilih "sebelum" untuk 机 di uji ronde 2, jadi perlu didengar lagi). Rekaman asli TIDAK dipakai sebagai suara akhir di mana pun; hanya bentuk nadanya yang dicoba dipindah.
- **Whisper** HSK 1 97,5 %, Tahap 0 100 % (syarat ≥ 96,3 %: lolos). **Volume**: semua file −16 ± 1 LUFS, puncak ≤ −1,5 dBTP (file ronde 3: −16,2 s.d. −15,9 LUFS). **Versi manifest** dinaikkan: HSK 1 6 → 9, Tahap 0 3 → 5.
- **Belum diketahui:** apakah telinga pemilik setuju. Bar uji ronde 3 (bagian 4 `samples-tone.html`, 29 pasangan): "sesudah" ≥ 70 % DAN kelompok nada ringan ≥ 60 %. Status 4c tetap "menunggu telinga pemilik".

### R3.1 Modul nada ringan (`tone_neutral.py`)

Nada ringan diukur TERPISAH dari nada 1-4 (tidak masuk akurasi/skor S lama): rasio durasi terhadap suku kata sebelumnya, selisih puncak energi (dB), tinggi rata-rata dan kemiringan kontur relatif akhir suku kata sebelumnya; templat per nada suku kata sebelumnya dari rekaman asli. Skor 0-1 per suku kata; ambang = persentil-10 skor rujukan asli (**0.837**; rata-rata rujukan 0.954, n = 264). Penyetel tidak lagi meregangkan suku kata ringan (hanya boleh memendekkan) dan tidak memakai templat nada 1-4 untuknya.

| rujukan asli | n | rasio durasi (median) | energi dB (median) | tinggi st (median) | kemiringan st (median) |
|---|---|---|---|---|---|
| sesudah nada 1 | 52 | 0.73 | -7.0 | -4.6 | -3.5 |
| sesudah nada 2 | 68 | 0.70 | -3.0 | -4.8 | -3.8 |
| sesudah nada 3 | 60 | 0.78 | -4.0 | 2.7 | 3.0 |
| sesudah nada 4 | 84 | 0.61 | -12.0 | 0.5 | -0.1 |

| kumpulan | suku kata ringan | skor sebelum r3 | skor sesudah r3 | >= ambang sebelum | >= ambang sesudah | file `ringan_janggal` sebelum | sesudah |
|---|---|---|---|---|---|---|---|
| HSK 1 | 1302 | 0.864 | 0.902 | 69.3% | 79.6% | 387 | 256 |
| Tahap 0 | 12 | 0.927 | 0.957 | 83.3% | 91.7% | 2 | 1 |

Per jenis (HSK 1):

| jenis | suku kata ringan | skor sebelum | sesudah | >= ambang sebelum | sesudah |
|---|---|---|---|---|---|
| word | 47 | 0.936 | 0.956 | 83.0% | 89.4% |
| word-slow | 47 | 0.934 | 0.950 | 83.0% | 89.4% |
| casual | 17 | 0.936 | 0.962 | 82.4% | 88.2% |
| casual-slow | 17 | 0.939 | 0.953 | 82.4% | 88.2% |
| dialog | 84 | 0.899 | 0.935 | 77.4% | 84.5% |
| scene | 156 | 0.883 | 0.913 | 75.0% | 84.0% |
| sentence | 934 | 0.848 | 0.890 | 65.7% | 77.2% |

### R3.2 Batas rentang nada

Koreksi tidak boleh melebihi 1,3 × median rentang rujukan asli untuk kelas/nada itu (penyetel memakai 1,1 × sebagai cadangan galat PSOLA; gerbang menolak hasil > 1,3 × kecuali sumbernya sendiri sudah lebih lebar dan tidak bertambah).

| kasus | rentang/rujukan sebelum r3 | sesudah | jarak kontur DTW sebelum | sesudah | skor S sebelum | sesudah | metode sekarang |
|---|---|---|---|---|---|---|---|
| 它 (dialog) | 4.00 | 1.76 | 1.29 | 0.63 | 0.961 | 0.989 | psola-tone-4c-r3 |
| 歌 (kata) | 1.59 | 0.84 | 1.58 | 0.82 | 0.974 | 0.954 | psola-tone-4c-r3 |
| 课 (kata) | 0.87 | 0.87 | 1.42 | 1.42 | 0.944 | 0.944 | psola-tone-4c |

Suku kata nada 1-4 dengan rentang > 1,3 × rujukan (HSK 1, semua file): sebelum r3 1670, sesudah 1572 (dari 11812; termasuk file yang tidak pernah disetel, yaitu rentang bawaan TTS). Di file yang disetel: sebelum 447, sesudah 349.

### R3.3 Pengukur kedua M2 (`tone_m2.py`) dan kesepakatan dengan 25 vonis pemilik

M2 tidak memakai kontur F0 atau templat penyetel. Dua bagian, keduanya model terlatih yang diunduh di GitHub Actions:

1. **GOP nada dari pengenal huruf**: wav2vec2 XLSR-53 zh-CN (`jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn`, CTC ~3.500 huruf). Teks diselaraskan paksa; untuk tiap huruf, massa peluang huruf-huruf bersuku kata sama dikelompokkan per nada; skor = porsi nada yang benar.
2. **Kealamian (UTMOS22, `tarepan/SpeechMOS`)**: penduga MOS terlatih. Ditambahkan karena GOP nada saja tidak cocok dengan telinga pemilik (lihat tabel).

| pengukur (selisih sesudah - sebelum) | arah benar (butir sebelum/sesudah) | 3 arah (pita 'sama') |
|---|---|---|
| pengukur lama (skor S, templat penyetel) | 15/19 (78.9%) | 15/25 (60.0%) |
| M2 GOP nada | 11/18 (61.1%) | 10/24 (41.7%) |
| M2 kealamian UTMOS | 7/19 (36.8%) | 7/25 (28.0%) |
| modul nada ringan (7 butir bernada ringan) | 1/4 | 4/7 |

**Gerbang ronde 3 diterapkan pada 25 pasangan pemilik** (pengukur lama tidak turun, M2 tidak turun [GOP nada turun ≤ 0,02 dan UTMOS turun ≤ 0,3], dan M2 membaik [GOP nada +0,03 atau UTMOS +0,2] atau nada ringan +0,05): lolos 9 pasangan, 8 di antaranya dipilih "sesudah" oleh pemilik (88.9%; dasar tanpa gerbang 15/25 = 60 %). Pasangan yang pemilik pilih "sebelum": 3 dari 4 ditolak gerbang. Kesepakatan gerbang (terima = sesudah) dengan vonis pemilik: 17/25 (68.0%).

Pilihan toleransi UTMOS (M2 'tidak lebih buruk'):

| toleransi | diterima | pemilik: sesudah | sebelum | sama |
|---|---|---|---|---|
| 0.3 | 10 | 9 | 1 | 0 |
| 0.5 | 14 | 9 | 2 | 3 |
| 0.7 | 15 | 9 | 3 | 3 |

Catatan jujur: toleransi 0,3 dipilih dari 3 nilai memakai 25 vonis yang sama (hanya 4 vonis "sebelum"), jadi angka kesepakatan di atas optimis untuk butir baru; uji ronde 3 pemilik adalah pemeriksaan sesungguhnya.

| kumpulan | file | M2 GOP sebelum r3 | sesudah | nada benar M2 sebelum | sesudah | GOP ringan sebelum | sesudah | UTMOS sebelum | sesudah |
|---|---|---|---|---|---|---|---|---|---|
| hsk1 | 2756 | 0.884 | 0.888 | 94.2% | 94.4% | 0.920 | 0.932 | 3.22 (n=2297) | 3.23 (n=2756) |
| basics | 162 | 0.697 | 0.701 | 77.2% | 78.1% | 0.921 | 0.926 | 2.43 (n=162) | 2.43 (n=162) |

### R3.4 Penyetelan ronde 3 (`tone-fix.yml`, `round=3`)

Sumber kandidat = file SEBELUM penyetelan 4c (dari git) bila file pernah disetel. Kandidat: PSOLA kekuatan 0,5/0,75/1,0 × nada ringan `rel` (ikut geseran akhir suku kata sebelumnya) / `tpl` (templat nada ringan), plus kembali ke file 4b (khusus butir bernada ringan), plus (Tahap 0, 五/椅/机鸡) pindah kontur rekaman asli audio-cmn ke suara P3. Pembanding gerbang = file SEKARANG.

**HSK 1**: 397 file diganti dari 984 diproses.

| jenis | diproses | diganti |
|---|---|---|
| casual | 29 | 17 |
| casual-slow | 29 | 7 |
| dialog | 56 | 28 |
| scene | 99 | 43 |
| sentence | 596 | 236 |
| word | 91 | 36 |
| word-slow | 84 | 30 |

| kandidat terpilih | jumlah |
|---|---|
| psola/rel | 135 |
| psola/tpl | 128 |
| psola | 91 |
| kembali | 43 |

| alasan tidak diganti (teratas) | jumlah |
|---|---|
| M2 turun / tak terukur | 193 |
| tidak ada yang membaik (M2 / nada ringan) | 65 |
| pengukur lama turun | 59 |
| semua kandidat menurunkan pengukur lama | 52 |
| tidak ada yang membaik (M2 / nada ringan / rentang) | 34 |
| nada ringan turun | 28 |
| M2 turun | 22 |
| kealamian tidak naik cukup | 12 |

Rata-rata file yang diganti: skor S lama 0.862 → 0.857; nada ringan 0.801 → 0.961; M2 GOP 0.902 → 0.939; UTMOS 3.03 → 3.13.

**Tahap 0**: 13 file diganti dari 30 diproses.

| jenis | diproses | diganti |
|---|---|---|
| basics-ph | 10 | 3 |
| basics-py | 6 | 3 |
| basics-rd | 4 | 1 |
| basics-sd | 3 | 1 |
| basics-tn | 7 | 5 |

| kandidat terpilih | jumlah |
|---|---|
| psola | 7 |
| psola/rel | 4 |
| psola/tpl | 1 |
| kembali | 1 |

| alasan tidak diganti (teratas) | jumlah |
|---|---|
| tidak ada yang membaik (M2 / nada ringan) | 4 |
| M2 turun / tak terukur | 3 |
| M2 turun | 2 |
| tidak ada yang membaik (M2 / nada ringan / rentang) | 2 |
| pengukur lama turun | 2 |
| kealamian tidak naik cukup | 1 |
| rentang 1.98 > 1.30 x rujukan | 1 |
| semua kandidat menurunkan pengukur lama | 1 |

Rata-rata file yang diganti: skor S lama 0.914 → 0.958; nada ringan 0.929 → 0.989; M2 GOP 0.656 → 0.789; UTMOS 2.57 → 2.56.

### R3.5 Tiga suku kata Tahap 0 yang bandel (五 wǔ, 椅 yǐ, 机/鸡 jī)

| file | huruf | S sebelum r3 | nada benar sebelum | kandidat pindah kontur (pengukur lama) | keputusan | S sesudah | nada benar sesudah | Whisper |
|---|---|---|---|---|---|---|---|---|
| ph-n5 | 五 wǔ | 0.88 | 100.0% | transplant-sekarang: S 0.41, nada benar 0.0%; transplant-sumber: S 0.82, nada benar 100.0% | ganti | 0.89 | 100.0% | lolos |
| py-f-u | 五 wǔ | 0.88 | 100.0% | transplant-sekarang: S 0.41, nada benar 0.0%; transplant-sumber: S 0.81, nada benar 100.0% | ganti | 0.92 | 100.0% | lolos |
| tn-yi3 | 椅 yǐ | 0.29 | 0.0% | transplant-sekarang: S 0.37, nada benar 0.0% | tetap (psola-1.0: tidak ada yang membaik (M2 / nada ringan); psola-0.75: tidak ada yang me | 0.29 | 0.0% | lolos |
| rd-yi3-6905 | 椅 yǐ | 0.29 | 0.0% | transplant-sekarang: S 0.37, nada benar 0.0% | tetap (psola-1.0: tidak ada yang membaik (M2 / nada ringan); psola-0.75: tidak ada yang me | 0.29 | 0.0% | lolos |
| rd-ji1-673a | 机 jī | 0.88 | 100.0% | transplant-sekarang: S 0.84, nada benar 100.0% | tetap (psola-0.5: tidak ada yang membaik (M2 / nada ringan); psola-1.0: tidak ada yang mem | 0.88 | 100.0% | lolos |
| py-i-j | 鸡 jī | 0.88 | 100.0% | transplant-sekarang: S 0.84, nada benar 100.0%; transplant-sumber: S 0.85, nada benar 100.0% | tetap (psola-1.0: tidak ada yang membaik (M2 / nada ringan); psola-0.5: tidak ada yang mem | 0.88 | 100.0% | lolos |

### R3.6 Standar teknis dan Whisper

| Whisper large-v3 (manifest) | lolos | syarat | lolos? |
|---|---|---|---|
| HSK 1 | 2688/2756 (97.5%) | ≥ 96,3 % | ya |
| Tahap 0 | 162/162 (100.0%) | ≥ 96,3 % | ya |

| kumpulan | nada benar 1-4 (pengukur lama) sebelum r3 | sesudah | nada 3 sebelum | sesudah | file di luar -16±1 LUFS / puncak > -1,5 dBTP sebelum | sesudah |
|---|---|---|---|---|---|---|
| HSK 1 | 79.6% | 79.4% | 49.3% | 49.2% | 0/0 | 0/0 |
| Tahap 0 | 90.4% | 90.9% | 75.0% | 75.0% | 0/0 | 0/0 |

File yang diganti di ronde 3 (397): LUFS -16.2 s.d. -15.9, puncak tertinggi -2.0 dBTP.

### R3.7 Uji ulang terarah (samples-tone.html bagian 4)

29 pasangan, kelompok: ringan 14, nada3 8, rentang 2, kontrol 5. Sebelum = file asli sebelum penyetelan 4c; sesudah = file sekarang. Syarat: sesudah ≥ 70 % DAN kelompok nada ringan ≥ 60 %.

`word-L1-0245` (ringan), `word-L1-0118` (ringan), `sentence-4956714` (ringan), `tn-n-gege` (ringan), `casual-c-u20-07` (ringan), `casual-slow-c-u15-05` (ringan), `dialog-n-u02-02` (ringan), `scene-L1-0526-s` (ringan), `sentence-420108` (ringan), `word-L1-0515` (ringan), `word-slow-L1-0187` (ringan), `sd-yige` (ringan), `casual-c-u09-04` (ringan), `casual-slow-c-u09-01` (ringan), `py-f-u` (nada3), `ph-n5` (nada3), `casual-c-u17-03` (nada3), `casual-slow-c-u07-01` (nada3), `dialog-n-u18-08` (nada3), `scene-L1-0269-d02` (nada3), `sentence-2299585` (nada3), `word-L1-0275` (nada3), `dialog-n-u05-05` (rentang), `word-L1-0119` (rentang), `rd-bian1-8fb9` (kontrol), `casual-c-u07-07` (kontrol), `word-L1-0325` (kontrol), `py-f-e` (kontrol), `py-i-g` (kontrol)

<!-- ronde3:selesai -->

### Hasil uji A/B pemilik ronde 3 (2026-12-01) — TIDAK LOLOS

| Kelompok | sesudah | sebelum | sama |
|---|---|---|---|
| Semua (29) | 10 (34 %) | 9 | 10 |
| Nada ringan (14) | 4 (29 %) | 4 | 6 |
| Nada 3 (8) | 2 (25 %) | 4 | 2 |
| Rentang dibatasi (2) | 1 | 0 | 1 |
| Kontrol (5) | 3 (60 %) | 1 | 1 |

Rinci: py-f-e=sesudah, casual-slow-c-u15-05=sebelum, casual-c-u17-03=sesudah, rd-bian1-8fb9=sebelum, py-i-g=sama, dialog-n-u02-02=sama, casual-c-u07-07=sesudah, word-L1-0275=sama, casual-slow-c-u07-01=sesudah, casual-c-u09-04=sama, word-L1-0325=sesudah, casual-slow-c-u09-01=sesudah, scene-L1-0269-d02=sebelum, word-L1-0118=sama, ph-n5=sebelum, sentence-2299585=sebelum, casual-c-u20-07=sebelum, word-slow-L1-0187=sama, scene-L1-0526-s=sebelum, dialog-n-u05-05=sama, word-L1-0245=sesudah, word-L1-0515=sama, dialog-n-u18-08=sama, sd-yige=sama, py-f-u=sebelum, word-L1-0119=sesudah, tn-n-gege=sesudah, sentence-4956714=sesudah, sentence-420108=sebelum

Arti: pada file sulit ini telinga pemilik hampir tidak membedakan versi asli dan versi setelan (10 lawan 9, 10 sama). Nada 3 cenderung lebih disukai versi asli (4 lawan 2). Sesuai keputusan pemilik, 4c tidak dikerjakan ulang otomatis; langkah berikut menunggu keputusan pemilik.
