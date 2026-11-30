# Task 11 · Pelajaran kecil + ujian acak + kelulusan level (v1, sebelum rilis)

Model: Opus (rancang, kerjakan lewat subagent, periksa), Sonnet (pemeriksa bank soal). Cabang: `task-11`. Disetujui pemilik 2026-11-30 17:08 WIB ("kerjakan dulu semuanya sebelum rilis"). Rilis v1.0.0 (task 10) menunggu task ini. Sumber ide: `docs/IDEAS.md` (versi campur: ujian acak + nilai lulus milik pemilik, pelajaran kecil + unit emas ala Duolingo, tanpa hati/energi).

## Tujuan
Belajar dalam potongan kecil (±5 menit) yang menyenangkan; tiap unit ditutup ujian dengan soal diacak yang berbeda tiap kali; ada nilai lulus; belum lulus → belajar lagi → ujian ulang; ada kelulusan level (Tahap 0, HSK 1). Semua tanpa login, progres di perangkat.

## Yang dipakai ulang (jangan tulis ulang)
Data unit/kata/kalimat/dialog/adegan/suara; `src/lib/quiz.ts` (jenis soal `hanzi-meaning`, `meaning-hanzi`, `audio-hanzi`, `tone`; `mulberry32`/`shuffle`); `src/lib/progress.ts` (bintang, `SKIP_PASS` 0,8, `recordUnitResult`, `recordSkipResult`, kunci unit); layar `MapScreen`, `UnitScreen`, `WordScreen` (kenalan kata + adegan), `PracticeScreen`, `QuizRunner`, `ResultScreen`, `SkipScreen`; game di `src/games` + `src/pages/learn/games`; Tahap 0 (`basics`); `lessons.ts`.

## Scope
### Stage A — model pelajaran kecil + data
- Skrip `scripts/build-mini-lessons` → `data/hsk1/mini-lessons.json`: tiap unit dipecah deterministik jadi 3–5 pelajaran berisi 3–4 kata (urutan kata unit tetap; kata kembar/berpasangan satu pelajaran; ukuran seimbang). Pemilik boleh mengubah tangan; skrip tidak menimpa tanpa tanda.
- Progres versi 2 (`xue.progress.v2`, atau `version: 2` di kunci yang sama): bintang 0–3 per pelajaran, hasil ujian unit terakhir, daftar id soal ujian terakhir, status emas. **Migrasi dari v1**: unit yang sudah selesai di v1 → semua pelajarannya dianggap selesai (bintang dari nilai lama), tidak ada kemajuan yang hilang; `backup.ts` (ekspor/impor) ikut format baru dan tetap bisa membaca file cadangan lama.
### Stage B — alur satu pelajaran (±5 menit, 8–10 langkah)
Kenalan kata (adegan kalimat/dialog dari 6c) → latihan campur yang diselang-seling: tebak gambar (adegan), dengar-lalu-pilih (`audio-hanzi`), pasang pasangan, tulis huruf (Hanzi Writer, bila datanya ada; yang tidak ada dilewati, jangan gagal), susun kalimat (pakai `games/sentence`), mini dialog (pilih jawaban yang pas) → soal yang salah muncul lagi di akhir → ringkasan + bintang 1–3 (≥ 90 %=3, ≥ 70 %=2, selesai=1) + tokoh keluarga Xiǎo menyemangati (suara/animasi kecil; hormati `prefers-reduced-motion`). Salah tidak menghukum; tidak ada hati/energi; boleh ulang bebas.
### Stage C — bank soal + ujian acak
- Skrip `build-question-bank` → `data/hsk1/question-bank.json` (dan Tahap 0): otomatis dari data (kata, kalimat, dialog, adegan, nada), **minimal 40 soal per unit**, tiap soal punya id stabil, jenis, jawaban benar unik, pengecoh yang masuk akal (kelas kata/nada/unit yang mirip; tidak ada pilihan kembar; tidak membocorkan jawaban di soal). Pemeriksa Sonnet menilai sampel ≥ 10 % per unit; cek otomatis di `check:data`.
- **Ujian unit:** 15 soal diambil acak dari bank unit itu (dan sedikit dari unit sebelumnya untuk pengulangan, ≤ 20 %); tiap ujian berbeda: soal yang muncul di ujian terakhir dihindari sebisanya (target ≥ 70 % soal baru bila bank cukup); benih acak dari waktu; jumlah jenis soal seimbang. Lulus **≥ 80 %** (`SKIP_PASS`).
- **Belum lulus:** layar hasil menampilkan kata/soal yang salah + tombol "Belajar lagi" (ke pelajaran yang memuat kata itu) + "Ujian ulang" (soal lain). Tidak ada batas percobaan.
- Lulus: unit berikut terbuka; **100 %** → unit emas ⭐. Latihan 12 soal lama (`PracticeScreen`) diganti/dilebur ke alur ini tanpa menghapus game.
- "Tes loncat" (`SkipScreen`) tetap, kini juga memakai bank soal acak.
### Stage D — peta + navigasi
- `MapScreen` jadi jalur berliku: tiap unit = titik-titik pelajaran + titik ujian; titik aktif menonjol; tombol besar "Lanjut belajar" selalu ke langkah berikut; aturan kunci: pelajaran berurutan → ujian terbuka setelah semua pelajaran → lulus ujian membuka unit berikut (atau Tes loncat). Game muncul sebagai hadiah di akhir pelajaran (hub game tetap ada). Tampilan lega di 1100–2560 px, tetap terbaca di 375 px.
### Stage E — kelulusan level
- **Ujian level Tahap 0** dan **HSK 1** (40 soal acak lintas unit/bagian; lulus ≥ 80 %). Lulus → layar "Lulus Tahap 0 / HSK 1" + lencana + tanggal, disimpan di perangkat (tanpa data pribadi, tanpa PDF rumit). Belum lulus → daftar unit yang perlu diulang + ujian ulang. Halaman Progres menampilkan lencana, unit emas, hasil ujian.
- Ujian level terbuka setelah semua unit level itu lulus (atau lewat tes loncat ke level).

## Di luar scope
Hati/energi/batas percobaan; login/sinkron perangkat; papan peringkat; HSK 2+; pelajaran Tahap 0 dipecah lagi (Tahap 0 cukup memakai ujian acak + kelulusan level); mengubah materi/suara/adegan.

## Kriteria lolos
- Migrasi: progres v1 contoh (fixture) terbaca tanpa kehilangan; cadangan lama bisa diimpor; tes otomatis.
- Pelajaran: tiap unit 3–5 pelajaran, tiap pelajaran 3–4 kata, semua 300 kata (dan semua bagian Tahap 0) tercakup tepat sekali; satu pelajaran dapat diselesaikan ≤ ±6 menit (hitung langkah).
- Bank soal: ≥ 40 soal/unit, 0 soal jawaban ganda, 0 pilihan kembar, 0 kebocoran jawaban (cek otomatis); sampel Sonnet ≥ 10 %/unit lolos.
- Ujian acak: dua ujian berurutan pada unit yang sama berbagi ≤ 30 % soal (tes dengan benih berbeda); lulus 80 % membuka unit; 100 % = emas; gagal → layar belajar ulang menautkan ke pelajaran yang benar; ujian ulang berbeda.
- Ujian level: tersedia dan berfungsi untuk Tahap 0 dan HSK 1; lencana tersimpan; tidak ada data pribadi.
- Semua layar baru: keyboard penuh, `prefers-reduced-motion`, axe 0 pelanggaran terang & gelap, tanpa scroll samping di 375 dan 1920 px, tidak ada ruang kosong besar di layar lebar (task 5c).
- typecheck, lint, tes, `check:data`, build, deploy lolos; atribusi/CREDITS tidak berubah kecuali ada data baru.
- Dikerjakan per stage (push ke `task-11` tiap ≤ 45 menit); tiap stage dicentang di PROGRESS dengan ringkasan dan temuan terlemah.
