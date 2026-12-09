# Rekomendasi Ronde 4 (53 pasangan "Sekarang / Baru") — pemeriksa independen

Dibuat 2026-12-09. Hanya membaca dan mengukur; repo tidak diubah. Claude **tidak bisa mendengar**: semua di bawah dari alat ukur. Tidak ada suara/video ChineseFor.Us yang disalin (hanya angka di `data/reference/chinesefor-us.json`).

## Ringkasan

| Keputusan | Jumlah |
|---|---|
| PASANG BARU (boleh dipasang tanpa didengar) | 5: `py-r3-f-ang`, `py-r3-f-er`, `tn4-ma3`, `tn4-ba1`, `tn4-ba3` |
| TETAP SEKARANG | 40 |
| BUTUH TELINGA | 8: `py-r3-z`, `py-r3-c`, `py-r3-f-i`, `py-r3-f-ong`, `py-r3-f-vn`, `tn4-ba2`, `tn4-tang3`, `tn4-ji1` |

**Intinya:** hampir semua file "Baru" dibuat dengan memanjangkan suara sampai sepanjang ChineseFor.Us, yaitu tempo guru yang sengaja diperlambat. Aturan Anda sekarang: **penutur asli yang menentukan ukuran tengah**, ChineseFor.Us hanya pembanding. Rekaman banyak penutur asli (Lingua Libre dan audio-cmn: 9 orang, sekitar 1.700 kata satu suku kata) jauh lebih pendek. Panjang total (10 %–tengah–90 %) per nada: nada 1 0,36–0,45–0,62 dtk, nada 2 0,44–0,52–0,65, nada 3 0,42–0,60–0,72, nada 4 0,31–0,40–0,51. Sebagian besar file "Baru" berada di atas batas 90 % itu (0,8–1,2 dtk), dan hembusan p/t/k/q/c/ch/x-nya juga sekitar dua kali penutur asli. Karena itu sebagian besar file **tetap**. File "Baru" hanya menang kalau memperbaiki nada yang salah, atau kalau file sekarang memang terlalu pendek dibanding penutur asli.

**Kalau Anda lebih suka tempo guru yang lambat** (seperti keputusan 0b "diperlambat sesuai video"), 33 butir TETAP lainnya, yang bedanya terutama di panjang atau hembusan, bisa dipertimbangkan jadi "Baru". Butir yang **jangan** dibalik apa pun alasannya, karena bentuk nadanya rusak: `tn4-yi3`, `tn4-wu3` (nada 3 jadi terdengar nada 2), `tn4-tang2`, `py-r3-f-v`, `py-r3-f-ie` (ujung nada datar kaku), `py-r3-x`, `py-r3-q` (mesin tidak lagi mengenali bunyinya).

## Lima temuan terpenting
1. **Batas atas yang kaku di file Baru.** Nada 2 di `py-r3-f-ang`, `py-r3-f-vn`, `tn4-ba2`, `tn4-tang2` naik lalu berhenti tepat di +6,0 semiton dan datar 25–50 % sisa suku kata. Di `py-r3-f-ie` dan `py-r3-f-v` ujungnya datar di −1,0. Penutur asli (dan literatur: nada 2 = 35) naik sampai akhir. Penyebabnya kemungkinan setelan `teach0.8`/batas rentang di `round3.py`.
2. **五 dan 椅 yang Baru berubah jadi nada 2.** Lengkung turunnya hilang, dan dua pengenal nada yang berbeda sepakat (`tn4-wu3`, `tn4-yi3`). Ukuran penyetel tidak menangkap ini.
3. **Penyetel mengikuti tempo guru, bukan penutur asli.** Vokal diregang 2–5× (`py-r3-f-ong` 4,9×, 1,19 dtk). Hembusan p 167, t 197, x 288, q 252 ms, padahal penutur asli (diukur dengan alat yang sama): t ±98, q ±189, x ±197, c/ch ±143 ms. Untuk p, literatur ±80–100 ms.
4. **Ada perbaikan nyata yang dipasang.** 忙 sekarang terdengar nada 3 (`py-f-ang`: kedua pengenal menilai nada 3), sedangkan yang baru nada 2. Nada 3 马/把 sekarang lebih pendek dari nada 2 (melanggar aturan "nada 3 paling panjang"), yang baru pas. 八 sekarang 0,29 dtk (di bawah semua penutur asli).
5. **`tn4-ji1` (机 Baru) hampir identik dengan `py-r-j`** (huruf j yang Anda setujui di 0b): desisnya 7 ms (penutur asli j ±80 ms). Desis zh di `py-r-zh` dan `py-r3-zh` juga hanya 9–13 ms (penutur asli ±64 ms). Keduanya lemah di desis j/zh, dan perlu perbaikan terpisah, bukan memilih salah satu dari pasangan ini.

## Tabel 53 butir
Angka: sekarang→baru; "asli" = tengah banyak penutur asli (total per nada; hembusan dari kata Lingua Libre). Angka lengkap (kontur 10 titik, Paraformer, Whisper, pengenal nada kedua, audio-cmn) ada di `rekomendasi-ronde4.json`.

| File baru (vs sekarang) | Bunyi | Keputusan | Yakin | Alasan | Angka kunci |
|---|---|---|---|---|---|
| `py-r3-c` (vs `py-r-c`) | 雌 cī | **BUTUH TELINGA** | rendah | Hembusan c: yang sekarang agak pendek, yang baru agak panjang; penutur asli di tengah-tengah dan sumber saling bertentangan, jadi telinga yang memutuskan. | total 0.6→0.83 dtk (asli 0.45); hembusan 97→204 ms (asli 143); rentang 1.5→1.4 st |
| `py-r3-ch` (vs `py-r-ch`) | 吃 chī | **TETAP SEKARANG** | sedang | Hembusan yang sekarang (98 ms) lebih dekat ke penutur asli (±143 ms) daripada yang baru (223 ms), dan sudah disetujui telinga Anda. | total 0.59→1.09 dtk (asli 0.45); hembusan 98→223 ms (asli 143); rentang 0.0→0.1 st |
| `py-r3-f` (vs `py-r-f`) | 佛 fō | **TETAP SEKARANG** | tinggi | Yang baru hanya lebih panjang; panjang sekarang lebih dekat ke penutur asli dan sudah disetujui. | total 0.58→0.77 dtk (asli 0.45); hembusan 89→89 ms (asli 24); rentang 0.1→0.1 st |
| `py-r3-g` (vs `py-r-g`) | 哥 gē | **TETAP SEKARANG** | tinggi | Hanya beda panjang; yang sekarang lebih dekat ke penutur asli dan sudah disetujui. | total 0.58→0.7 dtk (asli 0.45); hembusan 27→27 ms (asli 24); rentang 0.1→0.1 st |
| `py-r3-k` (vs `py-r-k`) | 科 kē | **TETAP SEKARANG** | sedang | Hembusan keduanya masih wajar; yang sekarang sudah disetujui, tidak ada bukti yang baru lebih benar. | total 0.93→0.88 dtk (asli 0.45); hembusan 92→153 ms (asli 123); rentang 0.1→0.1 st |
| `py-r3-l` (vs `py-r-l`) | 乐 lē | **TETAP SEKARANG** | tinggi | Hanya beda panjang; yang baru jauh lebih panjang dari penutur asli. | total 0.68→0.92 dtk (asli 0.45); hembusan 12→12 ms (asli 7); rentang 0.0→0.1 st |
| `py-r3-p` (vs `py-r-p`) | 坡 pō | **TETAP SEKARANG** | tinggi | Hembusan sekarang (88 ms) sesuai literatur dan penutur asli (±80–100 ms); yang baru 167 ms berlebihan. | total 0.58→0.89 dtk (asli 0.45); rentang 0.1→0.0 st |
| `py-r3-q` (vs `py-r-q`) | 七 qī | **TETAP SEKARANG** | sedang | Hembusan keduanya sama jauh dari penutur asli, tapi dua mesin pendengar mengenali yang sekarang sebagai 七 dan tidak mengenali yang baru. | total 0.82→0.96 dtk (asli 0.45); hembusan 133→252 ms (asli 189); rentang 0.1→0.1 st |
| `py-r3-r` (vs `py-r-r`) | 日 rī | **TETAP SEKARANG** | sedang | Yang baru sama persis kecuali lebih panjang, dan panjangnya jauh dari penutur asli; yang sekarang sudah disetujui. | total 0.67→0.9 dtk (asli 0.45); hembusan 23→24 ms (asli 0); rentang 0.0→0.0 st |
| `py-r3-t` (vs `py-r-t`) | 特 tē | **TETAP SEKARANG** | sedang | Hembusan sekarang 59 ms sedikit pendek, tapi yang baru 197 ms dua kali lipat penutur asli (±98 ms). | total 0.66→0.92 dtk (asli 0.45); hembusan 59→197 ms (asli 98); rentang 0.1→0.1 st |
| `py-r3-x` (vs `py-r-x`) | 西 xī | **TETAP SEKARANG** | sedang | Desis sekarang lebih dekat ke penutur asli, dan dua mesin pendengar mendengar yang baru sebagai "si"/lainnya. | total 0.73→1.04 dtk (asli 0.45); hembusan 147→288 ms (asli 197); rentang 0.1→0.1 st |
| `py-r3-y` (vs `py-r-y`) | 衣 yī | **TETAP SEKARANG** | sedang | Naik-turun kecil di yang sekarang (1,9 semiton) masih dalam batas penutur asli; yang baru lebih panjang dari penutur asli. | total 0.55→0.82 dtk (asli 0.45); hembusan 18→18 ms (asli 9); rentang 1.9→0.0 st |
| `py-r3-zh` (vs `py-r-zh`) | 知 zhī | **TETAP SEKARANG** | tinggi | Keduanya sama-sama hampir tanpa desis zh; yang baru hanya lebih panjang. | total 0.65→0.75 dtk (asli 0.45); hembusan 9→13 ms (asli 65); rentang 0.1→0.1 st |
| `py-r3-z` (vs `py-r2-z`) | 资 zī | **BUTUH TELINGA** | rendah | Yang sekarang dikenali mesin sebagai "zi" tetapi menurut Anda aneh; yang baru desisnya pas tapi mesin mendengarnya "si"/"san". | total 0.8→0.71 dtk (asli 0.45); hembusan 48→93 ms (asli 64); rentang 0.1→0.1 st |
| `py-r3-f-a` (vs `py-f-a`) | 阿 ā | **TETAP SEKARANG** | sedang | Hanya beda panjang; yang sekarang (0,39 dtk) di tengah penutur asli, yang baru (0,90) jauh lebih panjang. | total 0.39→0.9 dtk (asli 0.45); rentang 0.3→0.3 st |
| `py-r3-f-an` (vs `py-f-an`) | 三 sān | **TETAP SEKARANG** | sedang | Hanya beda panjang; yang sekarang sesuai penutur asli. | total 0.38→0.89 dtk (asli 0.45); rentang 0.6→0.6 st |
| `py-r3-f-ang` (vs `py-f-ang`) | 忙 máng | **PASANG BARU** | sedang | Yang sekarang terdengar seperti nada 3 (tidak naik); yang baru naik jelas seperti nada 2 dan panjangnya pas, walau ujungnya agak datar. | total 0.34→0.56 dtk (asli 0.52); rentang 2.6→7.7 st |
| `py-r3-f-ao` (vs `py-f-ao`) | 好 hǎo | **TETAP SEKARANG** | sedang | Bentuk nada sama; yang baru jauh lebih panjang dari penutur asli. | total 0.42→0.92 dtk (asli 0.6); rentang 3.2→3.0 st |
| `py-r3-f-e` (vs `py-f-e`) | 鹅 é | **TETAP SEKARANG** | rendah | Bentuk nada sama, panjang sama-sama di pinggir batas penutur asli; tidak ada bukti yang baru lebih benar. | total 0.41→0.66 dtk (asli 0.52); rentang 5.6→5.3 st |
| `py-r3-f-ei` (vs `py-f-ei`) | 杯 bēi | **TETAP SEKARANG** | rendah | Bentuk nada sama; yang sekarang sedikit pendek, yang baru jauh lebih panjang. | total 0.3→0.81 dtk (asli 0.45); rentang 0.8→0.8 st |
| `py-r3-f-en` (vs `py-f-en`) | 很 hěn | **TETAP SEKARANG** | sedang | Ditandai ragu; yang baru hanya lebih panjang dan jauh dari penutur asli. | total 0.46→1.04 dtk (asli 0.6); rentang 2.5→2.2 st |
| `py-r3-f-eng` (vs `py-f-eng`) | 冷 lěng | **TETAP SEKARANG** | sedang | Hanya beda panjang; yang sekarang sesuai penutur asli. | total 0.44→0.89 dtk (asli 0.6); rentang 3.2→3.1 st |
| `py-r3-f-er` (vs `py-f-er`) | 二 èr | **PASANG BARU** | sedang | Bentuk nada 4 sama; yang baru (0,45 dtk) tepat di tengah penutur asli, yang sekarang (0,30) sedikit terlalu pendek. | total 0.3→0.45 dtk (asli 0.4); rentang 7.7→7.5 st |
| `py-r3-f-i` (vs `py-f-i`) | 衣 yī | **BUTUH TELINGA** | rendah | Yang sekarang naik-turun 4 semiton (terdengar seperti nada 4); yang baru datar dengan benar tetapi dua kali lebih panjang dari penutur asli. | total 0.38→0.83 dtk (asli 0.45); rentang 4.3→0.1 st |
| `py-r3-f-ia` (vs `py-f-ia`) | 家 jiā | **TETAP SEKARANG** | sedang | Ditandai ragu; yang baru hanya lebih panjang dan keluar dari batas penutur asli. | total 0.36→0.77 dtk (asli 0.45); rentang 0.2→0.1 st |
| `py-r3-f-ian` (vs `py-f-ian`) | 天 tiān | **TETAP SEKARANG** | sedang | Hanya beda panjang; yang sekarang lebih dekat ke penutur asli. | total 0.34→0.89 dtk (asli 0.45); rentang 0.8→0.6 st |
| `py-r3-f-iao` (vs `py-f-iao`) | 小 xiǎo | **TETAP SEKARANG** | sedang | Hanya beda panjang; yang baru jauh lebih panjang dari penutur asli. | total 0.42→0.91 dtk (asli 0.6); rentang 3.1→2.9 st |
| `py-r3-f-ie` (vs `py-f-ie`) | 写 xiě | **TETAP SEKARANG** | sedang | Yang baru punya ujung nada yang datar kaku; bentuk yang sekarang mirip penutur asli. | total 0.36→0.9 dtk (asli 0.6); rentang 1.9→3.3 st |
| `py-r3-f-in` (vs `py-f-in`) | 新 xīn | **TETAP SEKARANG** | sedang | Ditandai ragu; yang baru hanya lebih panjang dan jauh dari penutur asli. | total 0.47→1.01 dtk (asli 0.45); rentang 0.3→0.3 st |
| `py-r3-f-ing` (vs `py-f-ing`) | 星 xīng | **TETAP SEKARANG** | sedang | Dua mesin pendengar mengenali yang sekarang sebagai 星, yang baru tidak; yang baru juga terlalu panjang. | total 0.32→1.0 dtk (asli 0.45); rentang 1.0→0.1 st |
| `py-r3-f-iu` (vs `py-f-iu`) | 六 liù | **TETAP SEKARANG** | rendah | Keduanya masih dalam batas penutur asli; tidak ada yang jelas lebih baik. | total 0.31→0.5 dtk (asli 0.4); rentang 7.7→7.6 st |
| `py-r3-f-o` (vs `py-f-o`) | 波 bō | **TETAP SEKARANG** | sedang | Hanya beda panjang; Whisper mengenali yang sekarang (播), tidak yang baru. | total 0.34→0.78 dtk (asli 0.45); rentang 0.2→0.2 st |
| `py-r3-f-ong` (vs `py-f-ong`) | 中 zhōng | **BUTUH TELINGA** | rendah | Yang sekarang sedikit turun-naik (mesin menilai nada 2); yang baru datar dengan benar tetapi 1,2 dtk, hampir dua kali penutur asli. | total 0.37→1.19 dtk (asli 0.45); rentang 2.5→0.1 st |
| `py-r3-f-ou` (vs `py-f-ou`) | 狗 gǒu | **TETAP SEKARANG** | rendah | Bentuk nada sama; jarak ke penutur asli sama besar, jadi tetap. | total 0.38→0.82 dtk (asli 0.6); rentang 2.6→2.1 st |
| `py-r3-f-u` (vs `py-f-u`) | 五 wǔ | **TETAP SEKARANG** | sedang | 五: bentuk sama, yang baru jauh lebih panjang dan kurang dikenali mesin. | total 0.43→0.83 dtk (asli 0.6); rentang 2.9→2.4 st |
| `py-r3-f-ui` (vs `py-f-ui`) | 对 duì | **TETAP SEKARANG** | sedang | Nada 4 seharusnya pendek; yang sekarang sesuai penutur asli, yang baru terlalu panjang. | total 0.37→0.58 dtk (asli 0.4); rentang 7.2→6.8 st |
| `py-r3-f-un` (vs `py-f-un`) | 孙 sūn | **TETAP SEKARANG** | sedang | Ditandai ragu; yang baru hanya lebih panjang dan jauh dari penutur asli. | total 0.37→0.93 dtk (asli 0.45); rentang 0.7→0.1 st |
| `py-r3-f-uo` (vs `py-f-uo`) | 我 wǒ | **TETAP SEKARANG** | sedang | Bentuk nada sama; yang sekarang lebih dekat ke penutur asli. | total 0.41→0.86 dtk (asli 0.6); rentang 3.2→3.0 st |
| `py-r3-f-v` (vs `py-f-v`) | 雨 yǔ | **TETAP SEKARANG** | tinggi | Yang baru kehilangan naikan akhir nada 3 (ujungnya datar kaku) dan gagal Whisper; yang sekarang dikenali 语. | total 0.33→1.03 dtk (asli 0.6); rentang 2.8→3.4 st |
| `py-r3-f-vn` (vs `py-f-vn`) | 云 yún | **BUTUH TELINGA** | rendah | Yang sekarang hampir datar (salah untuk nada 2); yang baru naik tetapi ujungnya datar kaku dan gagal Whisper. | total 0.31→0.66 dtk (asli 0.52); rentang 1.2→7.6 st |
| `tn4-ma1` (vs `tn3-ma1`) | 妈 mā | **TETAP SEKARANG** | sedang | Hanya beda panjang; yang baru melewati batas penutur asli, yang sekarang sudah disetujui. | total 0.32→0.7 dtk (asli 0.45); rentang 0.1→0.0 st |
| `tn4-ma2` (vs `tn3-ma2`) | 麻 má | **TETAP SEKARANG** | rendah | Beda panjang kecil (0,40 vs 0,48 dtk), bentuk sama; yang sekarang sudah disetujui. | total 0.4→0.48 dtk (asli 0.52); rentang 7.2→6.3 st |
| `tn4-ma3` (vs `tn3-ma3`) | 马 mǎ | **PASANG BARU** | sedang | Nada 3 seharusnya paling panjang; yang sekarang (0,38 dtk) lebih pendek dari 麻, yang baru (0,70) pas dengan penutur asli, bentuk sama. | total 0.38→0.7 dtk (asli 0.6); rentang 6.0→5.1 st |
| `tn4-ba1` (vs `tn3-ba1`) | 八 bā | **PASANG BARU** | sedang | Yang sekarang (0,29 dtk) di bawah semua penutur asli, yang baru (0,53) pas; bentuk sama dan Paraformer kini mendengar 八. | total 0.29→0.53 dtk (asli 0.45); rentang 0.1→0.1 st |
| `tn4-ba2` (vs `tn3-ba2`) | 拔 bá | **BUTUH TELINGA** | rendah | Panjang yang baru lebih pas, tetapi naikan nada 2-nya berhenti dan mendatar di akhir; bentuk yang sekarang lebih benar. | total 0.33→0.49 dtk (asli 0.52); rentang 8.9→7.6 st |
| `tn4-ba3` (vs `tn3-ba3`) | 把 bǎ | **PASANG BARU** | sedang | Sama seperti 马: nada 3 yang sekarang terlalu pendek (0,35 dtk), yang baru (0,70) pas, bentuk sama. | total 0.35→0.7 dtk (asli 0.6); rentang 5.5→4.9 st |
| `tn4-yi1` (vs `tn3-yi1`) | 衣 yī | **TETAP SEKARANG** | sedang | Ditandai ragu; yang baru hanya lebih panjang dan melewati batas penutur asli; yang sekarang sudah disetujui. | total 0.43→0.87 dtk (asli 0.45); rentang 0.0→0.0 st |
| `tn4-yi3` (vs `tn3-yi3`) | 椅 yǐ | **TETAP SEKARANG** | tinggi | Yang baru kehilangan lengkung turun nada 3 dan dinilai nada 2 oleh dua pengenal; yang sekarang benar. | total 0.42→0.72 dtk (asli 0.6); rentang 5.0→4.0 st |
| `tn4-tang1` (vs `tn2-tang1`) | 汤 tāng | **TETAP SEKARANG** | sedang | Hanya beda panjang; yang sekarang lebih dekat ke penutur asli dan sudah disetujui. | total 0.29→0.72 dtk (asli 0.45); rentang 0.1→0.1 st |
| `tn4-tang2` (vs `tn2-tang2`) | 糖 táng | **TETAP SEKARANG** | tinggi | Naikan nada 2 yang baru berhenti di tengah lalu datar 40 % (satu pengenal menilai nada 1); yang sekarang naik sampai akhir. | total 0.39→0.55 dtk (asli 0.52); rentang 8.0→7.6 st |
| `tn4-tang3` (vs `tn2-tang3`) | 躺 tǎng | **BUTUH TELINGA** | rendah | Panjang yang baru lebih pas dengan penutur asli, bentuk sama, tetapi ditandai ragu dan yang sekarang sudah disetujui. | total 0.41→0.71 dtk (asli 0.6); rentang 6.6→6.2 st |
| `tn4-wu3` (vs `ph-n5`) | 五 wǔ | **TETAP SEKARANG** | tinggi | 五 yang baru naik di akhir seperti nada 2 (dua pengenal setuju); yang sekarang turun-naik nada 3 dengan benar. | total 0.43→0.93 dtk (asli 0.6); rentang 2.6→6.5 st |
| `tn4-ji1` (vs `rd-ji1-673a`) | 机 jī | **BUTUH TELINGA** | rendah | 机 yang baru = suara huruf j yang Anda setujui, tetapi kedua mesin tidak mendengar "ji"; yang sekarang dikenali tapi desisnya terlalu panjang. | total 0.46→0.76 dtk (asli 0.45); rentang 0.3→0.1 st |

## Cara kerja (bukti berlapis)
- **Ukur ulang sendiri** 106 mp3 + 53 rekaman audio-cmn suku kata yang sama (Praat: panjang, bagian bersuara, hembusan dari energi frekuensi tinggi, kontur 20 titik, HNR, jitter, lompatan spektrum, formant; LUFS lewat ffmpeg). Angka cocok dengan laporan 0c (mis. `py-r3-c` hembusan 204 vs laporan 199 ms).
- **Pelacak nada kedua** (Harvest/WORLD, bukan Praat) dan **pengenal nada kedua** yang dilatih di audio-cmn (1.706 suku kata) + Lingua Libre. Fiturnya tinggi relatif register penutur + bentuk, tanpa durasi, dan tidak memakai templat ChineseFor.Us. Akurasi lintas penutur pada kata asli: **84,8 %** (nada 1 86 %, nada 2 hanya 60 %, nada 3 82 %, nada 4 95 %). Ini lebih lemah dari pengenal 4c (91,2 %), jadi hanya dipakai bila hasilnya tegas dan kedua model (HGB + regresi logistik) sepakat.
- **Pendengar mesin kedua:** Paraformer-zh (beda keluarga dari Whisper), satu kali dan diulang 3×. Pada rekaman asli audio-cmn bunyinya hanya benar 62 %, jadi hanya dipakai sebagai petunjuk tambahan.
- **Rujukan bertingkat (aturan pemilik):** (1) literatur untuk bentuk & rentang; (2) banyak penutur asli untuk ukuran tengah (`data/hsk1/tone-templates.json` stats "single", 9 penutur; hembusan diukur sendiri dari 172 kata satu suku kata Lingua Libre); (3) ChineseFor.Us/AliMiMi hanya pembanding. Tafsiran aturan (4): "tidak sepakat" = sumber 1–2 memenangkan file berbeda di sisi yang sama-sama besar (mis. bentuk nada vs panjang) → BUTUH TELINGA. Bila hanya ChineseFor.Us yang berbeda, itu tidak memicu BUTUH TELINGA.
- File yang disetujui telinga Anda (`py-r-*`, `tn3-*`, `tn2-tang*`) hanya diganti bila dua sumber sepakat dan tidak ada ukuran yang memburuk. Bunyi akhir `py-f-*`, `ph-n5`, `rd-ji1-673a` belum pernah Anda setujui secara khusus.
- File "mesin pengecek ragu" (13) masuk TETAP bila jelas lebih buruk atau hanya lebih panjang tanpa perbaikan lain (`py-r3-r`, `f-en`, `f-ia`, `f-in`, `f-un`, `f-v`, `tn4-yi1`, `tn4-yi3`, `tn4-wu3`). Sisanya BUTUH TELINGA (`py-r3-z`, `f-vn`, `tn4-tang3`, `tn4-ji1`).

## Konsep nada yang paling benar
1. Nada 1 = 55: tinggi dan datar. Penutur asli bergeser ±1 semiton (90 % < 2,2 st). Naik-turun ≥ 3 st sudah terdengar nada lain.
2. Nada 2 = 35: mulai sedang, sedikit turun/datar dulu, lalu **naik sampai akhir**, ±5–8 st. Titik terendah di sepertiga awal. Naik lalu mendatar terdengar seperti nada 2 + nada 1.
3. Nada 3 = 214 bila diucapkan sendiri atau di akhir frasa: turun ke dasar register (sering berderit), bertahan, lalu naik (±4–9 st). Di depan nada lain jadi "setengah ketiga" 21 (rendah turun, tanpa naik). Titik terendahnya lebih lambat dari nada 2.
4. Nada 4 = 51: mulai paling tinggi, jatuh cepat sampai bawah, ±7–12 st, paling pendek.
5. Urutan panjang suku kata tunggal: nada 3 > nada 2 > nada 1 > nada 4 (penutur asli: 0,60 / 0,52 / 0,45 / 0,40 dtk).
6. Nada ringan: pendek dan lemah, tingginya mengikuti nada sebelumnya (setelah 1 → agak rendah, setelah 2 → tengah, setelah 3 → agak tinggi, setelah 4 → paling rendah).
7. Sandhi: 3+3 → 2+3 (你好 ní hǎo). 不 bù → bú di depan nada 4. 一 yī → yí di depan nada 4, yì di depan nada 1/2/3; tetap yī saat berhitung/urutan/di akhir.
8. Hembusan (VOT): b d g ±10–30 ms (tanpa getar sebelum letupan). p t k ±70–110 ms. Desis z zh j ±40–80 ms, c ch q ±110–190 ms (penutur asli diukur: z/zh 64, j 80, c/ch 143, q 189 ms). Desis f s sh x h ±150–250 ms bila diucapkan sendiri.
9. Contoh di kelas (guru) boleh lebih lambat dan hembusan lebih tegas, tetapi bentuk nada tetap sama. Memanjangkan tidak boleh mengubah bentuk.
Sumber: Chao (huruf nada 55/35/214/51; [Tone letter](https://www.wikipedia.org/wiki/%CB%A7)); Xu 1997 tentang variasi kontur ([Xu_JP97](https://www.homepages.ucl.ac.uk/%7Euclyyix/yispapers/Xu_JP97.pdf)); Kuo, Rosen & Faulkner 2008 ([UCL](https://discovery-pp.ucl.ac.uk/19330/2/Kuo%20Rosen%20Faulkner%202008.pdf)); Li 2025 tentang VOT (PMC12024102, sudah dikutip di `task-0b-rujukan.md`); ukuran penutur asli di repo. **Catatan jujur:** halaman sumber tidak bisa dibuka di sesi ini (izin akses web tidak dijawab), jadi rentang literatur di atas berasal dari pengetahuan umum fonetik, bukan kutipan yang baru dicek. Angka penutur asli diukur sendiri.

## Batas analisis ini
- Kealamian (bunyi robot, "berdengung", desis kasar akibat peregangan 2–5×) **tidak terbukti** dengan angka. Ukuran HNR, jitter, dan lompatan spektrum tidak menunjukkan kerusakan, tetapi alat-alat ini lemah untuk hal itu.
- Apakah tempo lambat "lebih enak untuk murid Indonesia" adalah selera mengajar, bukan fakta fonetik. Rekomendasi ini mengikuti aturan Anda (penutur asli = tengah).
- Pengenal nada kedua lemah di nada 2 (60 %). Paraformer dan Whisper sering gagal pada suku kata tunggal, bahkan pada penutur asli.
- Hembusan untuk p (tidak ada kata Lingua Libre) dan c (2 rekaman) hanya bertumpu pada literatur + audio-cmn. Kualitas vokal (mis. ü, e, desis apikal z/c/s) hanya dicek lewat formant kasar.
- Butir BUTUH TELINGA bergantung pada telinga Anda, dan untuk `py-r3-z` sebaiknya juga telinga penutur asli.

## Tambahan: Whisper 394/418 (94,3 %) di tahap C (cabang `task-0c`, bagian 6)
Diperiksa dari file di cabang (dibaca saja, tidak di-checkout). Pengecek kedua Paraformer dikalibrasi dulu pada rekaman asli audio-cmn suku kata nada 1: bunyinya hanya dikenali **256/410 (62 %)**. Pada 24 suku kata yang sama, rekaman asli hanya dikenali **10/24**. Jadi suku kata langka yang diucapkan sendiri memang sulit dikenali mesin, bahkan dari penutur asli. Paraformer mengenali 179/387 file P3 yang lolos Whisper, dan hanya 2/24 file yang gagal (`ca` → 擦, `cang` → 仓/苍, keduanya benar).

**Kemungkinan kelemahan pengecek (12):** `ca`, `cang` (Paraformer benar); `tei` ("today/stay"), `nou` ("No") yang bunyinya sama dalam ejaan Inggris; `o`, `ei`, `en`, `eng`, `miu` (→妙), `den` (→灯), `rua` (→软), `seng` (→生). Semuanya suku kata tanpa kata umum, dan mesin menebak kata terdekat yang umum.

**Kemungkinan salah ucap sungguhan (12; kedua mesin sepakat mendengar bunyi lain yang sama):** `kei` → hei (k hilang), `ken` → heng/hen, `chua` → zhua/zhuan (hembusan ch lemah), `qia` → jie, `huang` → huan/hun (ng hilang), `qun` → quan, `cuan` → zuo/cui, `lo` → mo, `she` → shu/shi (vokal e), `sen` → zhen/zheng, `cou` → zao/san, `kua` → ku/kong. Tujuh di antaranya file **sambungan** (awal dari satu suku kata + akhir dari suku kata lain). Sambungan tampaknya sumber masalah.

**Rekomendasi ambang:** jangan turunkan 96,3 % secara umum (tetap untuk kata/kalimat HSK). Untuk suku kata Tahap 0 yang langka, pakai aturan dua pengecek:
- Lolos bila Whisper **atau** Paraformer mengenali bunyinya.
- Bila keduanya gagal tetapi tidak sepakat pada bunyi lain yang sama, anggap kelemahan pengecek (diberi tanda).
- Bila keduanya sepakat mendengar bunyi lain yang sama, anggap kemungkinan salah ucap. Sembunyikan dulu dan buat ulang tanpa sambungan (atau didengar).

Dengan aturan ini, 406/418 (97,1 %) bisa dipakai dan 12 file perlu dibuat ulang/didengar. Catatan: angka Whisper pada rekaman asli tidak bisa diukur di sini (model Whisper besar tidak tersedia di sesi ini).
