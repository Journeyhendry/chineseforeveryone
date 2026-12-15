# HANDOFF — Xué Mandarin (ditulis 2026-12-15, untuk agen berikutnya)

Pemilik minta seluruh sesi dipadatkan supaya bisa dilanjutkan agen lain. Baca urutan ini: `CLAUDE.md` → file ini → `docs/BUILD_PLAN.md` → `docs/PROGRESS.md` → `docs/tasks/task-0c.md` (+ `task-0c-cek-opus-semua.md`). Kalau file ini bertentangan dengan PROGRESS.md, PROGRESS.md (dan git log) yang benar; periksa dulu.

## 1. Proyek
Website gratis belajar Mandarin (Tahap 0 + HSK 1), penjelasan Indonesia + Inggris. Repo `Journeyhendry/chineseforeveryone` (publik), situs https://journeyhendry.github.io/chineseforeveryone/ (GitHub Pages, deploy lewat Actions dari `main`). Stack: Vite + React + TypeScript, hash router, progres di localStorage. Semua harus selesai sebelum rilis **v1.0.0 (task 10)**.

## 2. Pemilik & cara kerja (WAJIB)
- Pemilik menulis Indonesia, tulisannya sering berantakan: tebak maksudnya, jangan koreksi gaya tulis.
- Jawaban: singkat ("caveman"), jawaban dulu, tanpa istilah teknis (kalau terpaksa jelaskan 1 kalimat awam).
- Peran Claude = perencana + pemeriksa, BUKAN penulis kode. Tulis PRD per task (tujuan, scope, out-of-scope, kriteria lolos, file terkait), delegasikan ke subagen Haiku (gagal → Sonnet effort medium → Opus; Opus gagal 2× → berhenti, catat di "Butuh pemilik"), lalu periksa hasil terhadap PRD dan lapor: lolos / tidak lolos / temuan.
- Permintaan kabur → wawancara 1 pertanyaan sekali. Ide baru di tengah jalan → jawab "dicatat", taruh di `docs/IDEAS.md` "Ide parkir", lanjut tugas; tawarkan daftarnya setelah tugas selesai.
- 2026-12-09: pemilik menghentikan SEMUA tugas terjadwal; lanjutan dikerjakan di sesi interaktif. Jangan menyalakan jadwal lagi tanpa diminta.
- Pemilik tidak sanggup memeriksa semuanya: pakai agen Opus untuk cek silang; telinga pemilik hanya untuk daftar pendek (maks ±10 butir) lewat halaman `public/samples-tone.html`.
- Commit diakhiri atribusi: `Co-Authored-By: <model> <noreply@anthropic.com>` + `Claude-Session: <url sesi>`.

## 3. Akses & data (tanpa rahasia)
- Perlu: push ke repo di atas (GitHub, `gh` CLI), menjalankan workflow Actions (`build-audio.yml`, `tone-score.yml`, `tone-fix.yml`, `basics-audio.yml` + `scripts/tts-basics/*`, `native-audio.yml`, `fetch-tatoeba.yml`). Tidak ada kunci/sandi di repo; jangan menulis rahasia ke repo, jangan force-push.
- Sandbox Claude memblokir hampir semua situs luar; kerja audio berat jalan di GitHub Actions.
- **Video referensi (ChineseFor.Us 11 video, Little Fox 12, AliMiMi 14) hanya ada di pemilik/sesi lama, TIDAK tersedia.** Yang tersisa hanya angka: `data/reference/chinesefor-us.json` (1.524 bunyi). Jangan minta videonya kembali kecuali pemilik menawarkan.
- Izin ChineseFor.Us (2026-12-02): boleh ikut nada, durasi, tempo, materi; **suara aslinya tidak boleh dipakai di mana pun** (repo, public/, artifact Actions); suara akhir selalu **P3** (perempuan; L3 untuk laki-laki); tanpa kredit. Catatan: `docs/IZIN-CHINESEFOR-US.md`. Little Fox & AliMiMi bukan sumber yang boleh dipakai.
- Tugas terjadwal `trig_01EiL1Zdw2qXfeCw3MXPZz2w` (hourly :40) sekarang **nonaktif** (run terakhir gagal karena batas pemakaian 2026-12-09 06:03 UTC). `trig_019EkBXcsWdtvARGnArtB5s4` juga nonaktif.

## 4. Urutan kepercayaan rujukan suara (disetujui pemilik 2026-12-07)
1. Literatur fonetik menentukan bentuk & rentang nada (1=55, 2=35, 3=214, 4=51).
2. Banyak penutur asli (Lingua Libre + audio-cmn) menentukan nilai tengah: durasi satu suku kata nada1 ≈0,45 s, nada2 ≈0,52, nada3 ≈0,60, nada4 ≈0,40; hembusan t≈98 ms, c/ch≈143, q≈189, x≈197, p≈80–100.
3. ChineseFor.Us & AliMiMi hanya pembanding.
4. Kalau 1–3 beda: telinga pemilik memutuskan.
Pelajaran: meteran mesin hanya cocok ±60 % dengan telinga pemilik → tandai "pasti salah angka" vs "perlu telinga"; jangan klaim bagus hanya dari angka. Gerbang: Whisper ≥ 96,3 %, −16 LUFS.

## 5. Status per 2026-12-15 (periksa `git log` + `gh run list`)
Selesai & tayang di `main` (HEAD saat ditulis `ba95119`): task 1–9, 11, 2b, 3b–3d, 5b–5c, 6c, 0, 0b, 0b ronde 2, 4c; 0c stage A, B (ronde 4), ronde 5 (6 suara dipasang: 资 雌 衣 中 云 拔; 五 tetap lama; 躺 机 椅 tidak dipilih = tetap suara sekarang), stage C (35 bunyi akhir, `data/basics/syllables.json` 411 suku kata, 408/418 dipakai: 9 "pengecek ragu" ditandai, 10 disembunyikan: den kei ken chua cuan lo she sen cou kua).

**0c stage B2 — TERPUTUS, BELUM MASUK `main`.** Dikerjakan di cabang `task-0c` (HEAD `d10c76a`), terputus oleh batas pemakaian 2026-12-09. Isi cabang: mode b2 + `measure_b2`, perbaikan nada 2, 13 file lolos terpasang + 4 penukaran file, gerbang ketat (jumlah huruf Han Whisper ×1 dan ×3 = suku kata target), catatan konsep, halaman "Ronde 6" (`samples-tone.html` bagian 9; DIPASANG di cabang, **belum tayang** karena deploy hanya dari `main`). Kunci "SEDANG DIKERJAKAN" B2 di PROGRESS.md sudah basi (>3 jam) → boleh diambil. Cabang `task-0c` belum digabung dengan `main` terbaru (main memuat stage C) → perlu merge/rebase hati-hati (konflik di `basics.json`, `question-bank.json`, `manifest.json`, `basics.test.ts`; file lolos/dipilih pemilik tidak boleh ditimpa).

Sisa pekerjaan, berurutan:
1. **B2:** periksa isi cabang `task-0c` terhadap `docs/tasks/task-0c.md` (PRD B2 + "Daftar kerja dari cek Opus"), selesaikan, gabungkan ke `main`, pastikan deploy sukses.
2. **Daftar kerja dari cek Opus** (`docs/tasks/task-0c-cek-opus-semua.md`; 201 file diperiksa: 121 lolos / 49 perlu telinga / 31 salah angka): (1) 11 file ber-bunyi tambahan sebelum konsonan (鸡/机 西 诗 很 新 吃 茶 汉 姐 怎) + 你好 di Salam (你 harus naik) + 你们好 (durasi 们/好); (2) dengung sebelum b/d (八 把 爸 道 di soal `tn-*`); (3) desis/hembusan j/zh/z (资 知 找 `py-r-zh` `py-r-j`), 躺 & 机 butuh versi ketiga, 七 (q); (4) 骂 男 国 摸 dibuat ulang (骂 turun ±7–9 st), 衣/一 datar, 椅 turun-naik; (5) perbaiki teks konsep b d g / j zh z (beda hembusan, bukan getar; q bukan "c di cium"; penjelasan nada 1–4, nada ringan, 3+3/不/一 sudah benar, jangan diubah); (6) gerbang baru: jumlah huruf Whisper = jumlah suku kata.
3. **Stage D:** UI latihan — 7 final baru + ueng, tabel suku kata (~400), latihan "dengar & ulangi", pasangan minimal (ba/pa, kao/kou, hembusan b/p), pasangan nada 2 suku kata, z/zh, -n/-ng, letak tanda nada, 儿化, konsep "vokal utama" (ui=uei, iu=iou, un=uen), SVG bentuk mulut ü; tampilkan tanda "pengecek ragu" di tombol, sembunyikan 10 suspect, tambah `syllables.json` ke subset font; i18n ID/EN; axe 0; tanpa scroll samping di 375 px.
4. **Stage E:** periksa + uji dengar. Kirim halaman **Ronde 6** ke pemilik (10 butir: 早上好, 一/衣, 椅 di soal, 好吗, 不要, 拔 di soal, 忙 di radikal, 一年, nada 4 naik-dulu 月 谢 住 汉, desis pendek 思 诗 四 说). Pasang hanya yang pemilik pilih "Baru"; file lama tidak dihapus.
5. **Task 10:** cek akhir (jalankan axe sungguhan — belum pernah jalan), lalu rilis v1.0.0. Boleh diambil hanya setelah 0c selesai dan pemilik menjawab uji dengar.

## 6. Keputusan pemilik yang berlaku
- Suara tetap P3/L3; 3 suku kata bandel (五 椅 机/鸡) tetap P3 bila cangkok nada gagal (2026-11-30).
- 4c ronde 3 tidak lolos → suara HSK 1 yang tayang dipakai apa adanya (2026-12-01); jangan dikerjakan ulang.
- 0c: "kecepatan guru" tetap; aturan dua pengecek untuk stage C; 5 suara dipasang, 40 dipertahankan; ronde 5 dijawab 2026-12-09 (di atas).
- Ide parkir (JANGAN dikerjakan): login Google/sinkron, tampilan HP + tulis dengan jari, HSK 2+, relawan penutur asli (kandidat untuk 躺 机 椅), "alat kerja" (skill terbaik, agen khusus proyek, kenapa sesi tak bisa dimasukkan ke Project).

## 7. Risiko yang diketahui
- 资 sebelumnya diputar lewat suara perangkat (file lama gagal cek, tak disetujui); sekarang `py-r3-z`. `py-r3-z` & `py-r3-f-vn` gagal Whisper tapi diberi `ownerApproved: 2026-12-09` di manifest (sama seperti `py-r-j`) — itu keputusan telinga pemilik.
- Mesin tidak bisa menilai suara terdengar robot/serak; lambat-diperpanjang mungkin tidak cocok untuk pelajar.
- Bot Tatoeba bisa mengubah kalimat dan membuat CI gagal sampai `audio-items.json` dibuat ulang (lihat PROGRESS "Catatan & temuan").
