#!/usr/bin/env python3
"""Audio Tahap 0 (task 0) dengan suara P3. Dijalankan oleh .github/workflows/basics-audio.yml.

    python scripts/tts-basics/basics.py [--out public/audio/basics] [--force] [--recheck]

- Item bersuara = setiap objek di data/basics/basics.json yang punya `audioId` (+ `hanzi`, `pinyin`).
- Suara: P3 dari scripts/tts/voices.json (Kokoro-82M v1.1-zh, zf_001, revisi yang dipatok), speed 1.0.
- Format sama dengan contoh suara (fungsi `normalize` dari scripts/tts/make_samples.py dipakai ulang):
  mp3 mono 64 kbps 24 kHz, pangkas sunyi, -16 LUFS, jeda 0,15 dtk.
- Cek (ronde 2, CHECK_VERSION 4): faster-whisper large-v3 (CPU int8, language="zh", beam 5,
  condition_on_previous_text=False, initial_prompt netral berhuruf sederhana yang tidak memuat huruf
  target -- lihat PROMPTS) + opencc t2s.
  * Kata/kalimat (>= 2 huruf): transkrip tanpa tanda baca = hanzi (angka Arab dibaca sebagai hanzi).
    Nada ringan di dalam kata tidak dicek F0.
  * Suku kata tunggal, dua bagian terpisah:
    (a) bunyi: transkrip 1-3 huruf, semuanya Han, dan minimal satu huruf punya bacaan (pypinyin
        heteronym, tanpa nada) = suku kata target tanpa nada (huruf lain yang bunyinya sama lolos).
        Bila tidak cocok, file yang SAMA diulang 3x lalu ditranskrip (<= 8 huruf; minimal 2 huruf
        dan minimal separuhnya berbunyi target).
    (b) nada: kontur F0 (praat-parselmouth) diklasifikasi ke nada 1-4 dengan aturan di
        tonecheck.py (dinormalkan ke rentang penutur = persentil 5-95 F0 semua suku kata tunggal).
    Lolos bila (a) dan (b) lolos, ATAU transkrip cocok persis dengan pinyin bernada: 1-3 huruf yang
    semuanya punya bacaan bernada = `pinyin` target (mis. 酒酒 untuk jiǔ), atau versi x3 (file yang
    sama diulang 3x; dicoba bila belum lolos) 2-8 huruf yang semuanya begitu.
  * Kata: transkrip berhuruf Latin (mis. "Baba") lolos bila hurufnya = pinyin tanpa nada.
  CHECK_VERSION 4 = versi 3 + dua tambahan di atas (lebih longgar hanya di situ), jadi file yang lolos di
  versi 3 tidak dicek ulang; yang gagal setelah 3 percobaan hanya dicek ulang (tanpa sintesis).
  Manifest per file: transkrip, hasil bunyi, nada target/terdeteksi (+ fitur F0), alasan gagal.
- Gagal -> buat ulang dengan variasi (maksimal MAX_ATTEMPTS = 6 percobaan; 4-6 ditambah di ronde 2):
    1. teks apa adanya, speed 1.0
    2. suku kata tunggal: "X，X，X。" lalu potong suku kata tengah di titik energi terendah
       (nada sitasi lebih jelas); kata: teks + "。", speed 0.9
    3. teks + "。", speed 0.85
    4. bingkai "X，X。" -> ujaran pertama (dipotong di jeda koma, fade 10/30 ms), speed 1.0
    5. bingkai "X，X，X。" -> ujaran pertama, speed 0.9
    6. suku kata tunggal: bingkai "X，X。" -> ujaran pertama, speed 0.85;
       kata: teks + "？" (bila berakhir 吗) atau "！", speed 0.9
    Alasan 4-6: G2P misaki benar (鸡 -> "ㄐㄧ1"), tetapi P3 sering membaca suku kata di AKHIR ujaran
    dengan nada turun; di awal ujaran (diikuti koma) nadanya lebih utuh.
    File yang sudah lolos tidak disentuh; item gagal dengan percobaan < 6 dilanjutkan (--recheck).
  Tetap gagal -> file terbaik disimpan (ok: false) dan dicatat di data/basics/audio-issues.json.
- Item yang hanzi/pinyin-nya tidak berubah, filenya ada dan sudah dicek dengan CHECK_VERSION ini
  tidak disentuh (kecuali --force), supaya push berikutnya tidak mengubah mp3 yang sudah ada.
- Item gagal yang hanzi + pinyin-nya sama dengan item lain yang lolos memakai salinan file itu
  (dicek lagi; bukan percobaan sintesis baru).
- --recheck: file yang teksnya tidak berubah tetapi dicek dengan versi cek lama TIDAK disintesis
  ulang, hanya dicek ulang. Yang tetap gagal dihitung sebagai percobaan 1 lalu disintesis ulang
  dengan variasi 2 dan 3 (maksimal 3 percobaan). Tanpa --recheck file seperti itu dibuat ulang.
- Ronde 3, metode A (PITCH_VERSION 1, scripts/tts-basics/pitch.py): item 1 suku kata yang masih GAGAL
  setelah semua percobaan (dicek dengan CHECK_VERSION ini) diluruskan nadanya: suara tetap P3, kontur F0
  diganti kontur rekaman asli suku kata bernada yang sama dari hugolpz/audio-cmn (Chen Wang, CC BY-SA;
  hanya contoh nada, diunduh di Actions, tidak di-commit/diputar), dipetakan ke rentang F0 P3 dan
  direntangkan ke durasi P3, lewat PSOLA praat-parselmouth. Dasar P3 yang dicoba berurutan: file yang
  ada, lalu sintesis ulang variasi 1, 4, 5, 2, 3, 6 (lihat make_raw). Semua dicek ulang PENUH dengan cek
  yang sama (Whisper + bunyi + nada F0, tidak dilonggarkan); dipakai yang pertama lolos. Suku kata yang
  tidak ada di audio-cmn, atau yang hasil kontur audio-cmn-nya tetap gagal di semua dasar, dicoba dengan
  kontur baku nada target (cara task 4b). Manifest per file: `pitchSource` = "audio-cmn" | "standard" |
  null (tidak diubah). Tidak ada yang lolos -> file lama tidak diubah (tetap gagal, tidak diputar).
  Item yang sudah lolos tidak disentuh (byte mp3 sama). Rentang F0 P3 (dan rentang cek nada) dihitung
  hanya dari suku kata tunggal yang nadanya TIDAK diubah, supaya stabil antar jalan.
- Task 0b (READ_VERSION / TEACH_VERSION, scripts/tts-basics/shape.py), dua jenis item baru dengan jalur sendiri:
  * `py-r-<huruf>` = bunyi huruf awal (bō pō mō fō ...), semua nada 1. Dasar P3 dicoba berurutan:
    fonem misaki langsung bernada 1 (mis. "ㄈㄛ1"; untuk fō dē tē nē lē rī tidak ada huruf umum bernada 1),
    huruf bernada 1 bila G2P-nya sama (玻 嘚 肋 ...), lalu bingkai "X, X." (ujaran pertama) untuk keduanya.
    Tiap dasar: vokal SAJA diregang (PSOLA, konsonan disalin persis) sampai panjang bagian bersuara =
    target guru per huruf (0,50-0,85 s), tinggi nada tetap; bila nada 1 tidak datar -> metode A
    (nada didatarkan, suara tetap P3). Cek: Whisper + nada 1 (cek yang sama), panjang +-0,06 s, satu suku
    kata, tanpa klik, hembusan (VOT) p/t/k/q/c/ch > 30 ms, b/d/g/j/z/zh <= 30 ms tanpa getaran sebelum
    letupan. Dipakai dasar pertama yang lolos semua; bila tidak ada, yang terbaik disimpan (ok: false).
  * `tn2-<set><nada>` = contoh nada mengajar: file `tn-<set><nada>` yang sudah lolos diberi kontur nada
    yang diperjelas (shape.TEACH_SHAPES), panjang tetap; cek Whisper + nada + syarat bentuk.
  File lama (`py-i-*`, `tn-*`) tidak disentuh.
- Batas waktu (--budget-min): item yang belum sempat dibuat ditandai `pending` di manifest
  (`complete: false`); workflow lalu menjalankan dirinya lagi untuk melanjutkan.
"""
from __future__ import annotations

import argparse
import datetime as dt
import itertools
import hashlib
import json
import re
import subprocess
import sys
import time
import traceback
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "tts"))

import make_samples as ms  # noqa: E402  (fungsi format & normalisasi task 4a)
import tonecheck as tc  # noqa: E402
import pitch as pm  # noqa: E402
import shape as sh  # noqa: E402
import quality as qa  # noqa: E402
import round2 as r2  # noqa: E402
import round3 as r3  # noqa: E402
import syllables as syl  # noqa: E402
import checkers as ck  # noqa: E402
import measure_b2 as mb  # noqa: E402
import b2 as b2m  # noqa: E402

DATA = ROOT / "data" / "basics" / "basics.json"
ISSUES = ROOT / "data" / "basics" / "audio-issues.json"
VOICE_CODE = "P3"
SCRIPT_VERSION = 5
PITCH_VERSION = 1
# Urutan dasar P3 untuk metode A: file yang ada (0), lalu variasi sintesis make_raw.
PITCH_BASES = [0, 1, 4, 5, 2, 3, 6]
MAX_ATTEMPTS = 6
# Task 0b: bunyi huruf awal dan contoh nada mengajar (lihat docstring).
READ_PREFIX = "py-r-"
TEACH_PREFIX = "tn2-"
TEACH_SOURCE_PREFIX = "tn-"
# Versi jalur 0b. Bunyi huruf: 2 = lembah kenyaringan vokal diratakan, dasar tambahan dari file P3 lama yang lolos,
# cek Whisper kedua dengan prompt latihan pinyin. Contoh nada: 2 = cek Whisper kedua saja (file versi 1 yang
# sudah lolos tetap; yang gagal dibuat ulang).
# 3 = dasar tambahan (fonem speed 0,85; bingkai "X，X，X。" suku kata tengah), lembah tidak diratakan bila menimbulkan
# klik; contoh nada juga dicoba pada file P3 lama lain yang suku kata + nadanya sama. File versi lama yang sudah
# lolos tetap (tidak dibuat ulang).
# 4 = bunyi huruf: bagian vokal yang berdesis/melembah dimampatkan (shape.noisy_spans; P3 mengucapkan jī/zī dengan
# desis di tengah vokal -> terdengar dua suku kata), huruf lain bernada 1 dengan G2P sama sebagai dasar tambahan
# (ALT_HANZI), dan bila tidak ada yang lolos semua dipilih yang gagal HANYA di Whisper (ukuran lain lolos).
# Contoh nada: kekuatan kontur 0,95 dan 1,1 sebagai percobaan tambahan.
# 5 = percobaan Whisper tambahan untuk yang hanya gagal di Whisper: dasar fonem speed 1,1 dan fonem + titik,
# cek Whisper ketiga tanpa initial_prompt (prompt latihan kadang diulang Whisper sebagai transkrip); contoh nada
# kekuatan 0,85 / 0,8 / 1,2.
READ_VERSION = 5
TEACH_VERSION = 5
# Task 0b ronde 2 (scripts/tts-basics/round2.py): 12 contoh nada baru `tn3-*` (妈麻马骂 八拔把爸 衣姨椅意) dan bunyi huruf z
# baru `py-r2-z`. File ronde 1 (`tn2-*`, `py-r-*`) dan yang lebih lama tidak disentuh.
R2_TONE_PREFIX = "tn3-"
R2_READ_PREFIX = "py-r2-"
R2_PREFIXES = (R2_TONE_PREFIX, R2_READ_PREFIX)
# 2: cek panjang contoh nada (round2.TONE_VOICED; versi 1 memilih 八 0,17 s, 爸 0,19 s, 骂 0,22 s) dan urutan kandidat
#    mengutamakan vokal yang lebih dekat rekaman asli (i: F1 paling rendah = i lebih sempit, bukan "ie/ye").
R2_VERSION = 2
# 2: cek "vokal ~ asli" dilewati bila formant rekaman asli tidak andal (versi 1 menggagalkan 马 dan 椅 karena itu).
R2_CHECK_VERSION = 2
# Task 0c stage B (scripts/tts-basics/round3.py): file baru yang mengikuti angka rujukan ChineseFor.Us: `py-r3-*` (bunyi huruf,
# `py-r3-f-*` bunyi akhir) dan `tn4-*` (contoh nada, 五 wǔ, 机 jī). Hanya muncul di halaman uji dengar (review.round3 di
# basics.json) sampai pemilik mendengar; file yang disetujui (py-r-*, py-r2-*, tn-*, tn2-*, tn3-*) tidak ditimpa.
R3_PREFIXES = r3.R3_PREFIXES
R3_VERSION = 1
R3_CHECK_VERSION = 3   # 2: bunyi akhir bernada 2-4 dijaga nadanya (jangan didatarkan), rentang nada lantai 1,5 st, variasi lebih pendek
R3_VOICED_TOL = 0.07  # detik (paling kecil; 15 % sasaran bila lebih besar): panjang bersuara jadi sasaran +-
R3_MAX_WHISPER = 8   # kandidat paling banyak yang dicek Whisper per item
R3_VARIANTS = ((1.0, 1.0), (0.94, 0.85), (1.06, 1.15), (0.85, 0.7))
# Percobaan ulang bunyi huruf (z, t, r, c, x ...) yang gagal Whisper: variasi lebih banyak (Whisper tidak stabil pada bunyi tunggal).
R3_VARIANTS_WIDE = tuple((kv, kn) for kv in (1.0, 0.95, 1.06, 0.9, 1.12) for kn in (1.0, 0.85, 1.15))
R3_WHISPER_WIDE = 12
R3_WHISPER_Z = 18      # z: 6 kandidat terbaik per tingkat pelemahan desis (R3_Z_DECAYS)
R3_Z_DECAYS = (0, 6, 10)  # dB desis z dilemahkan berangsur (round3.decay_noise); desis datar terdengar seperti s/sh di Whisper  # (faktor panjang bersuara, faktor panjang derau)
# Task 0c stage C: tabel suku kata (data/basics/syllables.json, dibuat scripts/tts-basics/syllables.py) dibaca nada 1 dari fonem
# misaki (`py-s-<suku kata>`, ü -> v) + 5 bunyi akhir baru bernada 1 (ua uan iang uang iong; uai dan üan memakai huruf
# bernada 4/2 lewat jalur biasa). Panjang bersuara = angka rujukan ChineseFor.Us (suku kata nada 1) bila ada, selain itu 0,62 s.
SYLL_PREFIX = "py-s-"
SYLLABLES = ROOT / "data" / "basics" / "syllables.json"
# Putaran perbaikan: uai dan üan juga dibaca nada 1 (hurufnya 快 kuài / 元 yuán tetap tampil; yang dicek dan disintesis kuai1 / yuan1).
SYLL_FINALS = {"py-f-ua", "py-f-uan", "py-f-iang", "py-f-uang", "py-f-iong", "py-f-uai", "py-f-van"}
SYLL_VERSION = 1
SYLL_CHECK = 9         # naik bila aturan cek berubah (file gagal dengan versi cek lama dicoba lagi)
# 9: aturan dua pengecek (Whisper ATAU Paraformer lolos; keduanya gagal -> suspect / checkerWeak, lihat checkers.py);
#    SYLL_REDO_NO_SPLICE dan semua file suspect dibuat ulang tanpa dasar sambungan
# 8: dasar dari kata dua huruf (syll_word_bases), sambungan untuk m n l r
# 7: dasar sambungan (syll_splice_bases: konsonan / akhiran dari suku kata P3 lain yang lolos) + awal vokal dipotong (tanpa awalan)
# 6: dasar tambahan (syll_new_bases: nada 2/4 lalu didatarkan, akhiran gabungan terurai), waktu per item lebih panjang
# 5: variasi kandidat baru (ekor vokal dipotong / tidak diregang, konsonan desis dikeraskan) + pilihan paksa Whisper (gate "forced")
# 12 suku kata yang kedua pengecek dengar sebagai bunyi lain (task 0c stage C ronde 2): dibuat ulang TANPA dasar sambungan
SYLL_REDO_NO_SPLICE = {f"{SYLL_PREFIX}{s}" for s in "kei ken chua qia huang qun cuan lo she sen cou kua".split()}
SYLL_DEFAULT_VOICED = 0.62  # detik, tanpa rujukan (total file ~0,55-0,8 dtk)
SYLL_MAX_WHISPER = 20  # kandidat paling banyak yang dicek Whisper per item
SYLL_ITEM_SEC = 720    # batas waktu per item (detik) untuk transkripsi bebas; setelah itu kandidat terbaik dipakai
# Variasi kandidat versi 5 (dicoba lebih dulu daripada regangan lama):
SYLL_MONO_END = {"a", "o", "e", "i", "u", "ü", "er", "ia", "ua", "uo", "ie", "üe"}  # vokal akhir tunggal: ekor luncuran dipotong
SYLL_FRIC = {"c", "ch", "q", "s", "sh", "x", "z", "zh", "j"}  # konsonan desis/afrikat: dikeraskan SYLL_BOOST_DB
SYLL_BOOST_DB = 6.0
SYLL_HOLD = 0.06        # detik ekor bagian bersuara yang tidak diregang (sh.stretch_vowel hold)
SYLL_HOLD_NASAL = 0.09  # untuk akhiran -n / -ng (bunyi sengau akhir + peralihannya tetap sepanjang aslinya)
SYLL_TRIM_KEEP = 0.8    # fraksi bagian bersuara yang disimpan bila sh.drift_keep tidak menemukan luncuran
# Pilihan paksa Whisper (ForcedChoice): hanya setelah transkripsi bebas semua kandidat gagal.
SYLL_FORCED_MAX = 16    # kandidat (lolos ukur, gagal transkripsi bebas) paling banyak yang dinilai
SYLL_FORCED_SEC = 150   # batas waktu tahap pilihan paksa per item (detik)
SYLL_FORCED_CHARS = 3   # huruf wakil per suku kata (paling umum menurut jieba)
SYLL_ALT_CHARS = 8     # huruf lain bernada 1 (G2P sama dengan fonem) sebagai dasar tambahan
# Task 0c stage B2 (scripts/tts-basics/b2.py + measure_b2.py): file baru `b2-<id lama>` untuk suara Tahap 0 yang angkanya SALAH
# (bunyi tambahan sebelum konsonan, dengung sebelum b/d, desis/hembusan lemah, nada lemah). Gerbang baru: jumlah huruf Han
# transkrip Whisper = jumlah suku kata, tanpa bunyi bersuara >= 60 ms sebelum konsonan, status alat ukur LOLOS.
# B2_CHECK naik bila aturan berubah (file b2 gagal dengan aturan lama dicoba lagi); file lain tidak disentuh.
B2_PREFIX = b2m.B2_PREFIX
B2_VERSION = 1
B2_CHECK = 2
B2_MAX_WHISPER = 8    # kandidat paling banyak yang dicek Whisper per tahap
B2_FRESH = ((1, "plain"), (4, "frame"), (5, "frame lambat"))  # percobaan make_raw sebagai dasar baru (tahap 2)
ZB_PREFIXES = (READ_PREFIX, TEACH_PREFIX) + R2_PREFIXES + R3_PREFIXES + (SYLL_PREFIX, B2_PREFIX)
# Disetujui telinga pemilik walau Whisper gagal (py-r-j/py-r-r: hasil dengar samples-tone.html bagian 5; tn3-*: bagian 6,
# 2026-12-02): situs memutar file ini (manifest: `ownerApproved`; `ok` tetap hasil cek mesin). z tidak termasuk (pemilik: belum pas).
OWNER_APPROVED = {"py-r-j": "2026-12-02", "py-r-r": "2026-12-02",
                  **{f"tn3-{s}{n}": "2026-12-02" for s in ("ma", "ba", "yi") for n in (1, 2, 3, 4)}}
READ_COMPATIBLE = {2, 3, 4}
TEACH_COMPATIBLE = {1, 2, 3, 4}
# Huruf lain bernada 1 (dipakai hanya bila G2P misaki-nya = fonem target).
ALT_HANZI = {"b": "波拨剥", "d": "得", "f": "", "j": "鸡机积激", "r": "", "z": "姿滋兹", "w": "屋污呜"}
PROMPT_0B = "拼音四声练习。"
CHECK_VERSION = 4
# Versi cek lama yang aturannya himpunan bagian dari versi ini: file yang lolos di sana pasti lolos di
# sini (tidak dicek ulang); yang gagal setelah 3 percobaan hanya dicek ulang, tidak disintesis lagi.
COMPATIBLE_CHECKS = {3}
WHISPER_MODEL = "large-v3"
# initial_prompt netral (huruf sederhana); dipilih yang pertama tanpa huruf target.
PROMPTS = ["普通话录音。", "汉语录音。"]
HAN = re.compile(r"[\u3400-\u9fff]")
DIGITS = {"0": "零", "1": "一", "2": "二", "3": "三", "4": "四", "5": "五", "6": "六", "7": "七", "8": "八", "9": "九"}

log = ms.log


def audio_items(node, out=None):
    """Semua objek ber-audioId, urut kemunculan."""
    if out is None:
        out = []
    if isinstance(node, dict):
        if "audioId" in node:
            out.append({"audioId": node["audioId"], "hanzi": node["hanzi"], "pinyin": node["pinyin"]})
        for v in node.values():
            audio_items(v, out)
    elif isinstance(node, list):
        for v in node:
            audio_items(v, out)
    return out


def syllable_items() -> list[dict]:
    """Item tabel suku kata: nada 1, `hanzi` = huruf contoh (boleh kosong; hanya keterangan)."""
    if not SYLLABLES.exists():
        return []
    rows = json.loads(SYLLABLES.read_text(encoding="utf-8"))["syllables"]
    return [{"audioId": r["audioId"], "hanzi": r["hanzi"], "pinyin": syl.with_tone(r["syllable"], 1), "syllable": r["syllable"],
             "initial": r["initial"], "final": r["final"]} for r in rows]


def skip_ref(aid: str) -> bool:
    """Item suku kata/bunyi akhir task 0c stage C: tidak dipakai sebagai rujukan rentang penutur atau file kembar."""
    return aid.startswith(ZB_PREFIXES) or aid in SYLL_FINALS


# --------------------------------------------------------------------------
# Sintesis
# --------------------------------------------------------------------------

class Kokoro:
    def __init__(self, voice: dict):
        import torch
        from huggingface_hub import hf_hub_download
        from kokoro import KModel, KPipeline

        log(f"[kokoro] torch {torch.__version__}")
        repo, sha = voice["repoId"], voice["modelRevision"]
        ms.hf_snapshot_info(repo, sha)
        cfg = hf_hub_download(repo, "config.json", revision=sha)
        ckpt = hf_hub_download(repo, "kokoro-v1_1-zh.pth", revision=sha)
        model = KModel(repo_id=repo, config=cfg, model=ckpt).eval()
        self.pipe = KPipeline(lang_code="z", repo_id=repo, model=model)
        self.pack = hf_hub_download(repo, f"voices/{voice['voiceId']}.pt", revision=sha)

    def synth(self, text: str, speed: float, wav: Path):
        import numpy as np

        chunks = []
        for res in self.pipe(text, voice=self.pack, speed=speed, split_pattern=None):
            if res.audio is not None:
                chunks.append(res.audio.numpy())
        if not chunks:
            raise RuntimeError(f"tidak ada audio untuk {text!r}")
        ms.write_wav(wav, np.concatenate(chunks), ms.SAMPLE_RATE)

    def synth_ps(self, ps: str, speed: float, wav: Path):
        """Task 0b: fonem misaki langsung (mis. "ㄈㄛ1"), tanpa G2P."""
        import numpy as np

        chunks = []
        for res in self.pipe.generate_from_tokens(ps, voice=self.pack, speed=speed):
            if res.audio is not None:
                chunks.append(res.audio.numpy())
        if not chunks:
            raise RuntimeError(f"tidak ada audio untuk fonem {ps!r}")
        ms.write_wav(wav, np.concatenate(chunks), ms.SAMPLE_RATE)

    def g2p(self, text: str) -> str:
        return self.pipe.g2p(text)[0].strip()


def voiced_segments(wav: Path) -> list[tuple[float, float]]:
    """Bagian bersuara (detik) menurut silencedetect."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "silencedetect=noise=-38dB:d=0.07",
                        "-f", "null", "-"], capture_output=True, text=True, check=True)
    total = float(ms.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(wav)]).stdout.strip())
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
    silences = list(zip(starts, ends + [total] * (len(starts) - len(ends))))
    segs, cur = [], 0.0
    for s, e in silences:
        if s - cur > 0.05:
            segs.append((cur, s))
        cur = e
    if total - cur > 0.05:
        segs.append((cur, total))
    return segs


def cut(src: Path, dst: Path, start: float, end: float):
    a, b = max(0.0, start - 0.03), end + 0.05
    ms.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", f"atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS",
            str(dst)])


def middle_by_valleys(src: Path, dst: Path):
    """Potong suku kata tengah dari rekaman "X，X，X。": cari 2 titik energi terendah (jendela 10 ms)
    di sekitar 1/3 dan 2/3 bagian bersuara."""
    import numpy as np
    import soundfile as sf

    x, sr = sf.read(str(src), dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    hop = sr // 100
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    voiced = np.where(rms > rms.max() * 0.05)[0]
    if len(voiced) < 30:
        raise RuntimeError("bingkai terlalu pendek")
    a, b = voiced[0], voiced[-1]
    span = b - a
    def valley(lo, hi):
        lo, hi = a + int(span * lo), a + int(span * hi)
        return lo + int(np.argmin(rms[lo:hi]))
    v1, v2 = valley(0.2, 0.47), valley(0.53, 0.8)
    if v2 - v1 < 15:
        raise RuntimeError("bingkai: suku kata tengah terlalu pendek")
    sf.write(str(dst), x[v1 * hop:v2 * hop], sr)


def make_raw(tts: Kokoro, item: dict, attempt: int, wav: Path) -> str:
    """Buat wav mentah untuk percobaan ke-n; kembalikan keterangan variasi."""
    h = item["hanzi"]
    single = len(HAN.findall(h)) == 1
    if attempt == 1:
        tts.synth(h, 1.0, wav)
        return "plain, speed 1.0"
    if attempt == 2 and single:
        frame = wav.with_suffix(".frame.wav")
        tts.synth(f"{h}，{h}，{h}。", 1.0, frame)
        middle_by_valleys(frame, wav)
        return "frame X，X，X。 -> middle syllable"
    if attempt == 2:
        tts.synth(h + "。", 0.9, wav)
        return "text + 。, speed 0.9"
    if attempt == 3:
        tts.synth(h + "。", 0.85, wav)
        return "text + 。, speed 0.85"
    # Ronde 2, percobaan 4-6 (hanya untuk item yang masih gagal): bingkai pembawa lalu potong.
    # G2P misaki sudah benar (mis. 鸡 -> "ㄐㄧ1"); yang salah adalah realisasi nada model untuk suku kata
    # di akhir ujaran (nada 1 sering turun). Maka target diletakkan di AWAL ujaran, diikuti jeda koma.
    frame = wav.with_suffix(".frame.wav")
    if attempt == 4:
        tts.synth(f"{h}，{h}。", 1.0, frame)
        first_segment(frame, wav)
        return "frame X，X。 -> first, speed 1.0"
    if attempt == 5:
        tts.synth(f"{h}，{h}，{h}。", 0.9, frame)
        first_segment(frame, wav)
        return "frame X，X，X。 -> first, speed 0.9"
    if single:
        tts.synth(f"{h}，{h}。", 0.85, frame)
        first_segment(frame, wav)
        return "frame X，X。 -> first, speed 0.85"
    end = "？" if h.endswith("吗") else "！"
    tts.synth(h + end, 0.9, wav)
    return f"text + {end}, speed 0.9"


def first_segment(src: Path, dst: Path):
    """Ambil ujaran pertama dari bingkai "X，X。": bagian bersuara pertama menurut silencedetect (jeda koma);
    bila tidak ada jeda, potong di energi terendah antara 30-70 % bagian bersuara. Fade 10/30 ms."""
    import numpy as np
    import soundfile as sf

    segs = voiced_segments(src)
    x, sr = sf.read(str(src), dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    if len(segs) >= 2:
        a, b = max(0.0, segs[0][0] - 0.03), min(segs[0][1] + 0.05, (segs[0][1] + segs[1][0]) / 2)
        y = x[int(a * sr):int(b * sr)]
    else:
        hop = sr // 100
        rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
        voiced = np.where(rms > rms.max() * 0.05)[0]
        if len(voiced) < 20:
            raise RuntimeError("bingkai terlalu pendek")
        lo, hi = voiced[0], voiced[-1]
        v = lo + int((hi - lo) * 0.3) + int(np.argmin(rms[lo + int((hi - lo) * 0.3):lo + int((hi - lo) * 0.7)]))
        y = x[:v * hop]
    n_in, n_out = int(0.01 * sr), int(0.03 * sr)
    if len(y) < sr * 0.12:
        raise RuntimeError("potongan terlalu pendek")
    y = y.copy()
    y[:n_in] *= np.linspace(0, 1, n_in)
    y[-n_out:] *= np.linspace(1, 0, n_out)
    sf.write(str(dst), y, sr)


# --------------------------------------------------------------------------
# Cek
# --------------------------------------------------------------------------

TONE_MARKS = {"\u0304": 1, "\u0301": 2, "\u030c": 3, "\u0300": 4}


def target_tone(py: str) -> int:
    for c in unicodedata.normalize("NFD", py):
        if c in TONE_MARKS:
            return TONE_MARKS[c]
    return 5


def toneless(py: str) -> str:
    """'nǚ' -> 'nü', 'Mā' -> 'ma' (tanda nada dibuang, titik dua ü tetap)."""
    d = "".join(c for c in unicodedata.normalize("NFD", py.lower()) if c not in TONE_MARKS)
    return unicodedata.normalize("NFC", d)


def prompt_for(hanzi: str) -> str:
    return next(p for p in PROMPTS if not set(p) & set(hanzi))


class Checker:
    def __init__(self):
        import os

        from faster_whisper import WhisperModel
        from opencc import OpenCC
        from pypinyin import Style, pinyin

        self.model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8",
                                  cpu_threads=os.cpu_count() or 4)
        self.t2s = OpenCC("t2s")
        self.readings = lambda ch: set(pinyin(ch, style=Style.TONE, heteronym=True)[0])
        self.sounds = lambda ch: {toneless(r) for r in self.readings(ch)}
        self.ref = tc.DEFAULT_REF

    def set_speaker_ref(self, mp3s: list[Path]):
        contours = []
        for p in mp3s:
            try:
                contours.append(tc.clean_semitones(tc.extract_f0(p)))
            except Exception as e:  # noqa: BLE001
                log(f"[f0] {p.name}: {e}")
        self.ref = tc.speaker_ref(contours)
        lo, hi = self.ref
        log(f"[f0] rentang penutur dari {len(contours)} file: {2 ** (lo / 12):.0f}-{2 ** (hi / 12):.0f} Hz "
            f"({hi - lo:.1f} semiton)")

    def norm(self, text: str) -> str:
        text = unicodedata.normalize("NFKC", text)
        text = text.replace("10", "十")
        text = "".join(DIGITS.get(c, c) for c in text)
        text = "".join(c for c in text if unicodedata.category(c)[0] not in "PZSC")
        return self.t2s.convert(text)

    def transcribe(self, path: Path, hanzi: str, max_tokens: int, prompt: str | None = None) -> str:
        # max_new_tokens: klip sangat pendek kadang memancing halusinasi panjang; dipotong supaya cepat
        # (transkrip panjang tetap gagal).
        segs, _ = self.model.transcribe(str(path), language="zh", beam_size=5, vad_filter=False,
                                        condition_on_previous_text=False,
                                        initial_prompt=None if prompt == "" else (prompt or prompt_for(hanzi)),
                                        without_timestamps=True, max_new_tokens=max_tokens)
        return "".join(s.text for s in segs).strip()

    def sound_hits(self, got: str, target: str) -> int:
        syl = toneless(target)
        return sum(1 for c in got if HAN.match(c) and syl in self.sounds(c))

    def sound_ok(self, got: str, target: str) -> bool:
        """Bagian (a), transkrip langsung: 1-3 huruf, semuanya Han, minimal satu berbunyi = target."""
        return 1 <= len(got) <= 3 and all(HAN.match(c) for c in got) and self.sound_hits(got, target) >= 1

    def sound_ok_x3(self, got: str, target: str) -> bool:
        """Bagian (a), file diulang 3x: maksimal 8 huruf, >= 2 dan >= separuhnya berbunyi = target."""
        hits = self.sound_hits(got, target)
        return 2 <= len(got) <= 8 and hits >= 2 and 2 * hits >= len(got)

    @staticmethod
    def latin_ok(got: str, target: str, repeat: bool = False) -> bool:
        """Task 0b: transkrip Latin = pinyin tanpa nada (1x, atau 2-3x untuk file yang diulang 3x)."""
        syl = re.sub(r"[^a-z]", "", toneless(target).replace("ü", "v"))
        g = got.lower()
        if not g or not g.isascii() or not g.isalpha() or not syl:
            return False
        return g == syl or (repeat and g in (syl * 2, syl * 3))

    def exact_ok(self, got: str, target: str, lo: int = 1, hi: int = 3) -> bool:
        """Transkrip = pinyin bernada persis: lo..hi huruf Han, SEMUANYA punya bacaan bernada = target
        (Whisper kadang menulis suku kata yang sama dua kali, mis. 酒酒 untuk jiǔ)."""
        t = unicodedata.normalize("NFC", target.lower())
        return lo <= len(got) <= hi and all(HAN.match(c) and t in self.readings(c) for c in got)

    def check(self, mp3: Path, item: dict, tmp: Path, prompt: str | None = None, latin: bool = False) -> dict:
        """Hasil cek satu file mp3: ok, transcript, check, sound, toneTarget, toneDetected, f0, reason.
        Task 0b (hanya untuk py-r-*/tn2-*): `prompt` = initial_prompt lain, `latin` = transkrip huruf Latin yang sama
        dengan pinyin tanpa nada (mis. "Bo", "Ke") juga dihitung berbunyi benar."""
        h, py = item["hanzi"], item["pinyin"]
        transcript = self.transcribe(mp3, h, 2 * len(h) + 8, prompt)
        got = self.norm(transcript)
        if len(HAN.findall(h)) != 1:
            ok = got == self.norm(h)
            how = "text"
            # Whisper kadang menulis kata dalam huruf Latin ("Baba"): lolos bila hurufnya = pinyin tanpa nada.
            if not ok and got.isascii() and got.isalpha():
                ok = got.lower() == re.sub(r"[^a-zü]", "", toneless(py))
                how = "text(latin)"
            return {"ok": ok, "transcript": transcript, "check": how if ok else "none", "sound": None,
                    "toneTarget": None,
                    "toneDetected": None, "f0": None,
                    "reason": None if ok else f"transkrip '{got}' != '{self.norm(h)}'"}
        notes = [transcript]
        exact = self.exact_ok(got, py)
        sound = exact or self.sound_ok(got, py) or (latin and self.latin_ok(got, py))
        how = "exact" if exact else "sound+f0"
        want = target_tone(py)
        try:
            detected, feats = tc.classify(tc.clean_semitones(tc.extract_f0(mp3)), self.ref)
        except Exception as e:  # noqa: BLE001
            log(f"[f0] {mp3}: {e}")
            detected, feats = 0, None
        tone_ok = want == 5 or detected == want
        if not exact and not (sound and tone_ok):
            rep = tmp / "repeat.wav"
            ms.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-filter_complex",
                    "[0:a]apad=pad_dur=0.6,asplit=3[a][b][c];[a][b][c]concat=n=3:v=0:a=1", str(rep)])
            t2 = self.transcribe(rep, h, 24, prompt)
            notes.append(f"x3: {t2}")
            g2 = self.norm(t2)
            if self.exact_ok(g2, py, 2, 8):
                exact, sound, how = True, True, "exact(x3)"
            elif not sound and self.sound_ok_x3(g2, py):
                sound, how = True, "sound(x3)+f0"
            elif not sound and latin and self.latin_ok(g2, py, repeat=True):
                sound, how = True, "latin(x3)+f0"
        ok = exact or (sound and tone_ok)
        reasons = []
        if not ok:
            if not sound:
                reasons.append(f"bunyi: transkrip tidak berbunyi '{toneless(py)}'")
            if not tone_ok:
                reasons.append(f"nada: F0 terdeteksi {'tidak jelas' if detected == 0 else f'nada {detected}'}"
                               f", target nada {want}")
        return {"ok": ok, "transcript": " | ".join(notes), "check": how if ok else "none", "sound": bool(sound),
                "toneTarget": want, "toneDetected": detected, "f0": tc.round_features(feats),
                "reason": "; ".join(reasons) or None}


def score(res: dict) -> int:
    if res["ok"]:
        return 10
    s = 0
    if res["sound"]:
        s += 2
    if res["toneTarget"] is not None and res["toneDetected"] == res["toneTarget"]:
        s += 1
    return s


# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "public" / "audio" / "basics"))
    ap.add_argument("--work", default=str(ROOT / ".basics-work"))
    ap.add_argument("--force", action="store_true", help="buat ulang semua file")
    ap.add_argument("--recheck", action="store_true",
                    help="file yang teksnya tidak berubah hanya dicek ulang (sintesis ulang hanya bila gagal)")
    ap.add_argument("--budget-min", type=float, default=38.0)
    ap.add_argument("--shard", type=int, default=0, help="kerjakan item ke-i dengan i %% shards == shard")
    ap.add_argument("--shards", type=int, default=1)
    ap.add_argument("--part-dir", help="(dengan --shards > 1) tulis mp3 + part-<shard>.json ke sini")
    ap.add_argument("--no-pitch", action="store_true", help="jangan jalankan metode A (pelurus nada)")
    ap.add_argument("--merge", help="gabungkan hasil shard (folder berisi part-*.json + mp3) lalu tulis manifest")
    args = ap.parse_args()
    out, work = Path(args.out), Path(args.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)

    items = audio_items(json.loads(DATA.read_text(encoding="utf-8"))) + syllable_items()
    # Butir ronde 4 yang sudah dipasang (task 0c ronde 5) muncul dua kali di basics.json (bagian pemasangan + review.round3):
    # sama audioId, sama huruf dan pinyin -> satu item (yang pertama).
    firsts: dict[str, dict] = {}
    for i in items:
        if i["audioId"] in firsts:
            a = firsts[i["audioId"]]
            # kata (2+ huruf) boleh dipakai dua tempat dengan pinyin tertulis beda (nǐ hǎo di Salam, ní hǎo di perubahan nada)
            same_word = a["hanzi"] == i["hanzi"] and len(HAN.findall(i["hanzi"])) > 1
            if (a["hanzi"], a["pinyin"]) != (i["hanzi"], i["pinyin"]) and not same_word:
                sys.exit(f"audioId sama dengan teks beda: {i['audioId']}")
        firsts.setdefault(i["audioId"], i)
    items = list(firsts.values())
    ids = [i["audioId"] for i in items]
    if len(set(ids)) != len(ids):
        sys.exit("audioId ganda di basics.json / syllables.json")
    voice = next(v for v in json.loads((ROOT / "scripts" / "tts" / "voices.json").read_text())["voices"]
                 if v["code"] == VOICE_CODE)

    manifest_path = out / "manifest.json"
    old = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else None
    old_files = (old or {}).get("files", {})

    def same_text(it):
        f = old_files.get(it["audioId"])
        # suku kata tabel: huruf contoh hanya keterangan (suaranya dari fonem), jadi hanya pinyin yang dibandingkan
        return (f is not None and (f.get("hanzi") == it["hanzi"] or it["audioId"].startswith(SYLL_PREFIX))
                and f.get("pinyin") == it["pinyin"] and (out / f["path"]).exists())

    def mode(it):
        aid = it["audioId"]
        if aid.startswith(SYLL_PREFIX) or aid in SYLL_FINALS:
            f = old_files.get(aid)
            if (not args.force and same_text(it) and f.get("syllVersion") == SYLL_VERSION
                    and (f.get("ok") or f.get("syllCheck") == SYLL_CHECK)):
                return "keep"
            return "syll"
        if aid.startswith(B2_PREFIX):
            f = old_files.get(aid)
            if (not args.force and same_text(it) and f.get("shapeVersion") == B2_VERSION and f.get("b2Check") == B2_CHECK):
                return "keep"
            return "b2"
        if aid.startswith(R3_PREFIXES):
            f = old_files.get(aid)
            # 五 椅 机: satu percobaan saja (rencana 0c); yang sudah dicoba tidak diulang.
            once = aid in r3.BANDEL or aid == "tn4-yi3"
            if (not args.force and same_text(it) and f.get("shapeVersion") == R3_VERSION
                    and (f.get("ok") or once or f.get("r3Check") == R3_CHECK_VERSION)):
                return "keep"
            return "round3"
        if aid.startswith(R2_PREFIXES):
            f = old_files.get(aid)
            # File gagal yang dibuat sebelum aturan cek R2_CHECK_VERSION dibuat ulang; yang lolos (atau gagal dengan aturan
            # yang sama) dipakai lagi.
            if (not args.force and same_text(it) and f.get("shapeVersion") == R2_VERSION
                    and (f.get("ok") or f.get("r2Check") == R2_CHECK_VERSION)):
                return "keep"
            return "round2"
        if aid.startswith(ZB_PREFIXES):
            f = old_files.get(aid)
            reading = aid.startswith(READ_PREFIX)
            want = READ_VERSION if reading else TEACH_VERSION
            if args.force or not same_text(it):
                return "reading" if reading else "teach"
            v = f.get("shapeVersion")
            if v == want or (v in (READ_COMPATIBLE if reading else TEACH_COMPATIBLE) and f.get("ok")):
                return "keep"
            return "reading" if reading else "teach"
        if args.force or not same_text(it):
            return "synth"
        f = old_files[it["audioId"]]
        cv = f.get("checkVersion")
        if (cv == CHECK_VERSION and not f.get("ok") and not args.no_pitch and f.get("pitchVersion") != PITCH_VERSION
                and len(HAN.findall(it["hanzi"])) == 1 and target_tone(it["pinyin"]) != 5
                and f.get("attempts", 0) >= MAX_ATTEMPTS):
            return "pitch"
        if cv == CHECK_VERSION and not f.get("ok") and f.get("attempts", 0) < MAX_ATTEMPTS and args.recheck:
            return "extend"
        if cv == CHECK_VERSION or (cv in COMPATIBLE_CHECKS and f.get("ok")):
            return "keep"
        if cv in COMPATIBLE_CHECKS and f.get("attempts", 0) >= 3 and args.recheck:
            return "checkonly"
        return "recheck" if args.recheck else "synth"

    if args.merge:
        return finalize(args, items, voice, old, merge_parts(Path(args.merge), out, items, old_files))
    # Item 0b dibagi rata ke shard menurut urutannya sendiri (bila ikut urutan semua item, bunyi huruf yang selalu
    # berada di indeks ganjil hanya jatuh ke separuh shard); item lama tetap di shard yang sama seperti sebelumnya.
    zb = [it for it in items if it["audioId"].startswith(ZB_PREFIXES)]
    rest = [it for it in items if not it["audioId"].startswith(ZB_PREFIXES)]
    mine = ({it["audioId"] for k, it in enumerate(rest) if k % args.shards == args.shard}
            | {it["audioId"] for k, it in enumerate(zb) if k % args.shards == args.shard})
    # Suku kata tabel yang perlu dibuat (ulang) dibagi rata sendiri (urutan tetap, sama di semua shard karena hanya bergantung
    # pada manifest lama): putaran perbaikan hanya berisi puluhan item gagal yang menumpuk di beberapa shard.
    syll_todo = [it["audioId"] for it in zb if (it["audioId"].startswith(SYLL_PREFIX) or it["audioId"] in SYLL_FINALS)
                 and mode(it) == "syll"]
    mine = (mine - set(syll_todo)) | {a for j, a in enumerate(syll_todo) if j % args.shards == args.shard}
    modes = {it["audioId"]: (mode(it) if it["audioId"] in mine else "other") for it in items}
    # Item gagal yang teksnya (hanzi + pinyin) sama dengan item lain yang sudah lolos: file yang lolos
    # itu disalin lalu dicek lagi (tidak dihitung sebagai percobaan sintesis baru).
    twins: dict[str, str] = {}
    for it in items:
        aid = it["audioId"]
        if (modes[aid] not in ("keep", "checkonly", "extend") or old_files[aid].get("ok")
                or skip_ref(aid)):
            continue
        for other in items:
            o = old_files.get(other["audioId"])
            if skip_ref(other["audioId"]):
                continue
            if (other["audioId"] != aid and o and o.get("ok")
                    and (o.get("checkVersion") == CHECK_VERSION or o.get("checkVersion") in COMPATIBLE_CHECKS)
                    and same_text(other) and other["hanzi"] == it["hanzi"] and other["pinyin"] == it["pinyin"]):
                twins[aid] = other["audioId"]
                modes[aid] = "twin"
                break
    n_keep = sum(m == "keep" for m in modes.values())
    if twins:
        log(f"[basics] salin file lolos dari item kembar: {twins}")
    n_re = sum(m in ("recheck", "checkonly", "twin", "extend") for m in modes.values())
    n_pitch = sum(m == "pitch" for m in modes.values())
    n_0b = sum(m in ("reading", "teach", "round2", "round3", "syll", "b2") for m in modes.values())
    n_mine = len(mine)
    log(f"[basics] shard {args.shard}/{args.shards}: {n_mine} item: {n_keep} tetap, {n_re} dicek ulang, "
        f"{n_pitch} diluruskan nadanya (metode A), {n_0b} task 0b, {n_mine - n_keep - n_re - n_pitch - n_0b} dibuat")
    work_needed = n_keep < n_mine
    checker = Checker() if work_needed else None
    tts_box: list[Kokoro] = []

    def tts() -> Kokoro:
        if not tts_box:
            tts_box.append(Kokoro(voice))
        return tts_box[0]

    if checker:
        singles = [out / old_files[it["audioId"]]["path"] for it in items
                   if len(HAN.findall(it["hanzi"])) == 1 and same_text(it)
                   and not old_files[it["audioId"]].get("pitchSource")
                   and not skip_ref(it["audioId"])]
        checker.set_speaker_ref(singles)
        # Task 0b: rentang penutur untuk cek nada dipatok ke angka manifest (bila ada), supaya hasil cek item baru
        # tidak bergeser karena file lama pernah disetel ulang (4c) setelah rentang itu dihitung.
        pinned = (old or {}).get("toneCheck", {}).get("refSemitones")
        if pinned and any(m in ("reading", "teach", "round2", "round3", "syll", "b2") for m in modes.values()):
            checker.ref = (float(pinned[0]), float(pinned[1]))
            log(f"[f0] rentang penutur dipatok ke manifest: {pinned}")

    # Metode A: kontur rekaman asli (audio-cmn) untuk item yang akan diluruskan di shard ini.
    natives: dict[str, object] = {}
    native_ref = None
    pitch_ref: dict | None = None
    pitch_items = [it for it in items if modes[it["audioId"]] == "pitch"]
    if pitch_items:
        try:
            cmn = pm.AudioCmn(pm.cache_dir(), log=log)
            keys = [pm.syllable_key(it["pinyin"]) for it in pitch_items]
            natives, native_ref = pm.native_contours(cmn, [k for k in keys if k], work / "audio-cmn", log=log)
            pitch_ref = {**pm.AUDIO_CMN, "commit": cmn.commit, "nativeRefHz": [round(2 ** (x / 12)) for x in native_ref]}
            log(f"[pitch] audio-cmn punya {len(natives)}/{len(keys)} suku kata: "
                f"tidak ada {[k for k in keys if k not in natives]}")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            log(f"[pitch] audio-cmn tidak bisa dipakai ({type(e).__name__}: {e}); semua memakai kontur baku")
            pitch_ref = {**pm.AUDIO_CMN, "commit": None, "error": f"{type(e).__name__}: {e}"}

    # Ronde 2: rekaman asli audio-cmn suku kata yang sama hanya untuk patokan ukur (formant vokal), tidak di-commit.
    cmn_refs: dict[str, dict] = {}
    r2_items = [it for it in items if modes[it["audioId"]] == "round2"]
    if r2_items:
        try:
            cmn = pm.AudioCmn(pm.cache_dir(), log=log)
            keys = sorted({pm.syllable_key(it["pinyin"]) for it in r2_items} - {None})
            for k, p in cmn.fetch(keys).items():
                v = r2.vowel_of(next(it["pinyin"] for it in r2_items if pm.syllable_key(it["pinyin"]) == k))
                cmn_refs[k] = qa.analyse(sh.load_mono(p), vowel=v)
            log(f"[r2] audio-cmn (patokan ukur): {sorted(cmn_refs)}")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            log(f"[r2] audio-cmn tidak bisa dipakai ({type(e).__name__}: {e}); cek vokal dilewati")

    def entry(res: dict, mp3_rel: str, attempts: int, variant: str, it: dict) -> dict:
        return {
            "path": mp3_rel, "durationSec": ms.duration(out / mp3_rel), "transcript": res["transcript"],
            "ok": bool(res["ok"]), "attempts": attempts, "check": res["check"], "variant": variant,
            "hanzi": it["hanzi"], "pinyin": it["pinyin"], "checkVersion": CHECK_VERSION,
            "sound": res["sound"], "toneTarget": res["toneTarget"], "toneDetected": res["toneDetected"],
            "f0": res["f0"], "reason": res["reason"], "pitchSource": None,
        }

    def log_res(aid, it, label, res):
        log(f"[basics] {aid} {it['hanzi']} {it['pinyin']} {label}: {'OK' if res['ok'] else 'BEDA'} "
            f"'{res['transcript']}' [{res['check']}] bunyi={res['sound']} nada={res['toneDetected']}"
            f"/{res['toneTarget']} f0={res['f0']} {res['reason'] or ''}")

    files: dict[str, dict] = {}
    pending: list[str] = []
    t0 = time.monotonic()
    for it in items:
        aid = it["audioId"]
        m = modes[aid]
        if m == "other":
            continue
        if m == "keep":
            files[aid] = {"pitchSource": None, **old_files[aid], "checkVersion": CHECK_VERSION}
            continue
        if time.monotonic() - t0 > args.budget_min * 60:
            pending.append(aid)
            if aid in old_files and (out / old_files[aid]["path"]).exists():
                files[aid] = old_files[aid]
            continue
        started = time.monotonic()
        tmp = work / aid
        if m == "twin":
            tmp.mkdir(parents=True, exist_ok=True)
            src = twins[aid]
            cur = tmp / "twin.mp3"
            cur.write_bytes((out / old_files[src]["path"]).read_bytes())
            res = checker.check(cur, it, tmp)
            log_res(aid, it, f"salinan {src}", res)
            if res["ok"]:
                rel = f"{aid}.mp3"
                (out / rel).write_bytes(cur.read_bytes())
                files[aid] = entry(res, rel, old_files[aid]["attempts"], f"copy of {src}", it)
                continue
            m = "extend" if old_files[aid].get("attempts", 0) < MAX_ATTEMPTS else "checkonly"
        if m == "syll":
            tmp.mkdir(parents=True, exist_ok=True)
            ref = tuple((old or {}).get("toneCheck", {}).get("refSemitones") or checker.ref)
            e = None
            f_old, redo = old_files.get(aid), aid in SYLL_REDO_NO_SPLICE
            old_e = None
            if f_old and not f_old.get("ok") and (out / f_old["path"]).exists():
                # 1) file yang ADA dicek ulang dengan aturan dua pengecek; yang lolos / checkerWeak dipakai apa adanya
                #    (file tidak diubah), kecuali daftar SYLL_REDO_NO_SPLICE; suspect dibuat ulang tanpa sambungan.
                old_bytes = (out / f_old["path"]).read_bytes()
                try:
                    old_e = recheck_syllable(it, out, tmp, checker, f_old, log_res)
                except Exception as ex:  # noqa: BLE001
                    traceback.print_exc()
                    log(f"[syll] {aid} cek ulang gagal: {type(ex).__name__}: {ex}")
                log(f"[syll] {aid}: file lama -> {('ok' if old_e.get('ok') else old_e.get('verdict')) if old_e else 'tidak bisa dicek'} "
                    f"(Whisper dengar {((old_e or {}).get('checkers') or {}).get('whisper')}, "
                    f"Paraformer dengar {((old_e or {}).get('checkers') or {}).get('paraformerSyllables')})")
                if old_e and not redo and verdict_rank(old_e) >= 2:
                    files[aid] = old_e
                    log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
                    continue
            # 2) dibuat ulang TANPA dasar sambungan: daftar 12, file lama suspect, atau file lama tidak bisa diputuskan
            no_splice = redo or (old_e is not None and old_e.get("verdict") == "suspect")
            try:
                e = make_syllable(it, out, tmp, checker, tts, ref, entry, log_res, no_splice=no_splice)
            except Exception as ex:  # noqa: BLE001
                traceback.print_exc()
                log(f"[syll] {aid} gagal: {type(ex).__name__}: {ex}")
                e = None
            if old_e is not None:
                # hasil baru dipakai bila tidak lebih buruk (atau bila file lama berasal dari sambungan dan ini daftar 12)
                if e is None or (verdict_rank(e) < verdict_rank(old_e)
                                 and not (redo and str(f_old.get("variant", "")).startswith("sambungan"))):
                    (out / f_old["path"]).write_bytes(old_bytes)
                    log(f"[syll] {aid}: hasil baru lebih buruk ({verdict_rank(e)} < {verdict_rank(old_e)}), file lama dipakai")
                    e = old_e
            if e is None and f_old and (out / f_old["path"]).exists():
                e = f_old
            if e is not None:
                files[aid] = e
            log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
            continue
        if m == "b2":
            tmp.mkdir(parents=True, exist_ok=True)
            ref = tuple((old or {}).get("toneCheck", {}).get("refSemitones") or checker.ref)
            try:
                e = make_b2(it, out, tmp, checker, tts, old_files, ref, entry, log_res)
            except Exception as ex:  # noqa: BLE001
                traceback.print_exc()
                log(f"[b2] {aid} gagal: {type(ex).__name__}: {ex}")
                e = None
            if e is not None:
                files[aid] = e
            elif aid in old_files and (out / old_files[aid]["path"]).exists():
                files[aid] = old_files[aid]
            log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
            continue
        if m == "round3":
            tmp.mkdir(parents=True, exist_ok=True)
            ref = tuple((old or {}).get("toneCheck", {}).get("refSemitones") or checker.ref)
            try:
                e = make_round3(it, out, tmp, checker, tts, old_files, ref, entry, log_res)
            except Exception as ex:  # noqa: BLE001
                traceback.print_exc()
                log(f"[r3] {aid} gagal: {type(ex).__name__}: {ex}")
                e = None
            if e is not None:
                files[aid] = e
            log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
            continue
        if m == "round2":
            tmp.mkdir(parents=True, exist_ok=True)
            ref = tuple((old or {}).get("toneCheck", {}).get("refSemitones") or checker.ref)
            try:
                e = make_round2(it, out, tmp, checker, tts, old_files, ref, cmn_refs, entry, log_res)
            except Exception as ex:  # noqa: BLE001
                traceback.print_exc()
                log(f"[r2] {aid} gagal: {type(ex).__name__}: {ex}")
                e = None
            if e is not None:
                files[aid] = e
            log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
            continue
        if m in ("reading", "teach"):
            tmp.mkdir(parents=True, exist_ok=True)
            try:
                if m == "reading":
                    e = make_reading(it, out, tmp, checker, tts, entry, log_res, old_files)
                else:
                    ref = tuple((old or {}).get("toneCheck", {}).get("refSemitones") or checker.ref)
                    e = make_teach(it, out, tmp, checker, old_files, ref, entry, log_res)
            except Exception as ex:  # noqa: BLE001
                traceback.print_exc()
                log(f"[0b] {aid} gagal: {type(ex).__name__}: {ex}")
                e = None
            if e is not None:
                files[aid] = e
            log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
            continue
        if m == "pitch":
            tmp.mkdir(parents=True, exist_ok=True)
            files[aid] = fix_pitch(it, old_files[aid], out, tmp, checker, tts, natives, native_ref, entry, log_res)
            log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
            continue
        if m == "checkonly":
            tmp.mkdir(parents=True, exist_ok=True)
            f = old_files[aid]
            cur = tmp / "existing.mp3"
            cur.write_bytes((out / f["path"]).read_bytes())
            res = checker.check(cur, it, tmp)
            log_res(aid, it, "cek ulang (tanpa sintesis)", res)
            files[aid] = entry(res, f["path"], f["attempts"], f.get("variant", ""), it)
            continue
        tmp.mkdir(parents=True, exist_ok=True)
        best = None
        attempts = 0
        variants = list(range(1, MAX_ATTEMPTS + 1))
        if m == "extend":
            f = old_files[aid]
            cur = tmp / "existing.mp3"
            cur.write_bytes((out / f["path"]).read_bytes())
            attempts = f["attempts"]
            best = {"score": score(f), "mp3": cur, "res": f, "variant": f.get("variant", "")}
            variants = list(range(attempts + 1, MAX_ATTEMPTS + 1))
            log(f"[basics] {aid}: lanjut percobaan {variants}")
        if m == "recheck":
            f = old_files[aid]
            cur = tmp / "existing.mp3"
            cur.write_bytes((out / f["path"]).read_bytes())
            try:
                res = checker.check(cur, it, tmp)
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                log(f"[basics] {aid} cek ulang gagal: {type(e).__name__}: {e}")
                res = None
            if res is not None:
                log_res(aid, it, "cek ulang", res)
                attempts = 1
                best = {"score": score(res), "mp3": cur, "res": res, "variant": f.get("variant", "plain, speed 1.0")}
                # File lama = percobaan 1; sisa variasi yang belum dipakai (maksimal 3 percobaan).
                v = best["variant"]
                used = 2 if ("frame" in v or v.endswith("0.9")) else 3 if v.endswith("0.85") else 1
                variants = [v for v in range(1, MAX_ATTEMPTS + 1) if v != used][:MAX_ATTEMPTS - 1]
        if best is None or not best["res"]["ok"]:
            for attempt in variants:
                attempts += 1
                raw, mp3 = tmp / f"raw{attempt}.wav", tmp / f"try{attempt}.mp3"
                try:
                    variant = make_raw(tts(), it, attempt, raw)
                    ms.normalize(raw, mp3, tmp)
                    res = checker.check(mp3, it, tmp)
                except Exception as e:  # noqa: BLE001
                    traceback.print_exc()
                    log(f"[basics] {aid} variasi {attempt} gagal: {type(e).__name__}: {e}")
                    continue
                log_res(aid, it, f"#{attempts} ({variant})", res)
                s = score(res)
                if best is None or s > best["score"]:
                    best = {"score": s, "mp3": mp3, "res": res, "variant": variant}
                if res["ok"]:
                    break
        if best is None:
            log(f"[basics] {aid}: semua percobaan gagal, tidak ada file")
            continue
        log(f"[basics] {aid}: {time.monotonic() - started:.1f}s")
        rel = f"{aid}.mp3"
        if best["mp3"] != out / rel:
            data = best["mp3"].read_bytes()
            if not (out / rel).exists() or (out / rel).read_bytes() != data:
                (out / rel).write_bytes(data)
        files[aid] = entry(best["res"], rel, attempts, best["variant"], it)

    ref = checker.ref if checker else None
    if args.shards > 1:
        part = Path(args.part_dir)
        part.mkdir(parents=True, exist_ok=True)
        for f in files.values():
            (part / f["path"]).write_bytes((out / f["path"]).read_bytes())
        (part / f"part-{args.shard}.json").write_text(json.dumps(
            {"shard": args.shard, "files": files, "pending": pending, "ref": ref, "pitchRef": pitch_ref},
            ensure_ascii=False),
            encoding="utf-8")
        log(f"[basics] shard {args.shard}: {sum(f['ok'] for f in files.values())}/{len(files)} lolos, "
            f"{len(pending)} tertunda")
        return
    finalize(args, items, voice, old, (files, pending, ref, pitch_ref))


def fix_pitch(it, old_entry, out, tmp, checker, tts, natives, native_ref, entry, log_res) -> dict:
    """Metode A untuk satu item (lihat docstring modul). Mengembalikan entri manifest."""
    aid, py = it["audioId"], it["pinyin"]
    tone = target_tone(py)
    key = pm.syllable_key(py)
    p3_ref = checker.ref
    sources = []
    if key in natives:
        sources.append(("audio-cmn", pm.map_shape(natives[key], native_ref, p3_ref)))
    sources.append(("standard", pm.standard_shape(tone, p3_ref)))
    tried = []
    bases: dict[int, Path] = {}

    def base(n: int) -> Path | None:
        if n in bases:
            return bases[n]
        if n == 0:
            p = tmp / "existing.mp3"
            p.write_bytes((out / old_entry["path"]).read_bytes())
        else:
            raw, p = tmp / f"pbase{n}.wav", tmp / f"pbase{n}.mp3"
            try:
                make_raw(tts(), it, n, raw)
                ms.normalize(raw, p, tmp)
            except Exception as e:  # noqa: BLE001
                log(f"[pitch] {aid} dasar variasi {n} gagal: {type(e).__name__}: {e}")
                p = None
        bases[n] = p
        return p

    for source, contour in sources:
        for n in PITCH_BASES:
            b = base(n)
            if b is None:
                continue
            wav, mp3 = tmp / f"pitch-{source}-{n}.wav", tmp / f"pitch-{source}-{n}.mp3"
            try:
                pm.apply_contour(b, wav, contour, tmp / "pitch-t.wav")
                ms.normalize(wav, mp3, tmp)
                res = checker.check(mp3, it, tmp)
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                log(f"[pitch] {aid} {source} dasar {n} gagal: {type(e).__name__}: {e}")
                continue
            label = "file lama" if n == 0 else f"variasi {n}"
            log_res(aid, it, f"metode A {source}, dasar {label}", res)
            tried.append(f"{source}/{n}: {res['reason'] or 'ok'}")
            if res["ok"]:
                rel = f"{aid}.mp3"
                (out / rel).write_bytes(mp3.read_bytes())
                variant = f"pitch {source} on " + ("existing file" if n == 0 else f"variant {n}")
                e = entry(res, rel, old_entry.get("attempts", 0) + len(tried), variant, it)
                return {**e, "pitchSource": source, "pitchVersion": PITCH_VERSION, "pitchTried": len(tried)}
    note = f"metode A gagal ({len(tried)} percobaan): " + "; ".join(tried[:4])
    log(f"[pitch] {aid}: {note}")
    return {"pitchSource": None, **old_entry, "pitchVersion": PITCH_VERSION, "pitchTried": len(tried),
            "pitchNote": note}


# --------------------------------------------------------------------------
# Task 0b
# --------------------------------------------------------------------------

def reading_bases(tts, it: dict, out: Path | None = None, old_files: dict | None = None) -> list[tuple[str, object]]:
    """Dasar P3 untuk bunyi huruf, berurutan: (keterangan, fungsi(wav))."""
    h, py = it["hanzi"], it["pinyin"]
    ps = sh.misaki_phonemes(py)
    try:
        g = tts().g2p(h)
    except Exception as e:  # noqa: BLE001
        log(f"[0b] g2p {h}: {e}")
        g = None
    hanzi_ok = g == ps
    log(f"[0b] {it['audioId']}: fonem target {ps}; G2P {h} -> {g!r} ({'dipakai' if hanzi_ok else 'tidak dipakai'})")

    def frame_ps(wav: Path):
        f = wav.with_suffix(".frame.wav")
        tts().synth_ps(f"{ps}, {ps}.", 1.0, f)
        first_segment(f, wav)

    def frame_h(wav: Path):
        f = wav.with_suffix(".frame.wav")
        tts().synth(f"{h}，{h}。", 1.0, f)
        first_segment(f, wav)

    bases: list[tuple[str, object]] = [(f"fonem {ps}, speed 1.0", lambda w: tts().synth_ps(ps, 1.0, w))]
    if hanzi_ok:
        bases.append((f"huruf {h}, speed 1.0", lambda w: tts().synth(h, 1.0, w)))
    for alt in ALT_HANZI.get(it["audioId"][len(READ_PREFIX):], ""):
        try:
            ga = tts().g2p(alt)
        except Exception:  # noqa: BLE001
            ga = None
        log(f"[0b] {it['audioId']}: huruf lain {alt} -> {ga!r} ({'dipakai' if ga == ps else 'tidak dipakai'})")
        if ga == ps:
            bases.append((f"huruf lain {alt}, speed 1.0", lambda w, alt=alt: tts().synth(alt, 1.0, w)))
    bases.append((f"bingkai fonem '{ps}, {ps}.' -> pertama", frame_ps))

    def slow_ps(wav: Path):
        tts().synth_ps(ps, 0.85, wav)

    def middle_ps(wav: Path):
        f = wav.with_suffix(".frame.wav")
        tts().synth_ps(f"{ps}, {ps}, {ps}.", 1.0, f)
        middle_by_valleys(f, wav)

    bases.append((f"fonem {ps}, speed 0.85", slow_ps))
    bases.append((f"bingkai fonem '{ps}, {ps}, {ps}.' -> tengah", middle_ps))
    if hanzi_ok:
        bases.append((f"bingkai {h}，{h}。 -> pertama", frame_h))
    bases.append((f"fonem {ps}, speed 1.1", lambda w: tts().synth_ps(ps, 1.1, w)))
    bases.append((f"fonem '{ps}.'", lambda w: tts().synth_ps(f"{ps}.", 1.0, w)))
    # File P3 lama yang sudah lolos dengan suku kata + nada yang sama (mis. 哥 gē, 衣 yī), satu suku kata saja.
    for oid, f in sorted((old_files or {}).items()):
        if (oid.startswith(ZB_PREFIXES) or not f.get("ok") or f.get("pinyin") != py
                or len(HAN.findall(f.get("hanzi", ""))) != 1 or not (out / f["path"]).exists()):
            continue
        try:
            if not sh.single_syllable(sh.measure(sh.load_mono(out / f["path"]))):
                continue
        except Exception:  # noqa: BLE001
            continue
        src = out / f["path"]
        bases.append((f"file lama {oid} ({f['hanzi']})",
                      lambda w, src=src: ms.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1", str(w)])))
    return bases


def check0b(checker, mp3: Path, it: dict, tmp: Path) -> dict:
    """Cek Whisper + nada untuk item 0b: cek biasa (huruf Latin = pinyin tanpa nada juga dihitung), lalu bila
    bunyinya belum terdengar benar, sekali lagi dengan initial_prompt latihan pinyin (PROMPT_0B), lalu tanpa prompt."""
    res = checker.check(mp3, it, tmp, latin=True)
    if res["ok"] or res["sound"]:
        return res
    res2 = checker.check(mp3, it, tmp, prompt=PROMPT_0B, latin=True)
    res2["transcript"] = f"{res['transcript']} || prompt 0b: {res2['transcript']}"
    if res2["ok"] or res2["sound"]:
        res2["check"] = f"{res2['check']}(prompt 0b)" if res2["ok"] else res2["check"]
        return res2
    # ketiga (versi 5): tanpa initial_prompt sama sekali
    res3 = checker.check(mp3, it, tmp, prompt="", latin=True)
    res3["transcript"] = f"{res2['transcript']} || tanpa prompt: {res3['transcript']}"
    if res3["ok"] or res3["sound"]:
        res3["check"] = f"{res3['check']}(tanpa prompt)" if res3["ok"] else res3["check"]
        return res3
    res["transcript"] = res3["transcript"]
    return res


MIN_BASE_VOICED = 0.12  # dasar dengan bagian bersuara lebih pendek tidak diregang (faktor > ~6)


def make_reading(it, out, tmp, checker, tts, entry, log_res, old_files=None) -> dict | None:
    """Bunyi huruf awal (py-r-*): lihat docstring modul."""
    aid = it["audioId"]
    ini = aid[len(READ_PREFIX):]
    target = sh.target_sec(ini)
    flat_st = checker.ref[1] - 0.5  # tinggi nada 1 P3 (dekat persentil 95 rentang penutur)
    best = None
    n_checks = 0
    for n, (label, make) in enumerate(reading_bases(tts, it, out, old_files), start=1):
        raw, base = tmp / f"rbase{n}.wav", tmp / f"rbase{n}.mp3"
        try:
            make(raw)
            ms.normalize(raw, base, tmp)
            x = sh.load_mono(base)
            m0 = sh.measure(x)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            log(f"[0b] {aid} dasar {label} gagal: {type(e).__name__}: {e}")
            continue
        if m0.get("voicedSec", 0) < MIN_BASE_VOICED:
            log(f"[0b] {aid} dasar {label}: bagian bersuara {m0.get('voicedSec')} s terlalu pendek untuk diregang")
            continue
        try:
            has_spans = bool(sh.vowel_spans(x, sh.SR, ini))
        except Exception:  # noqa: BLE001
            has_spans = False
        tried: dict[tuple[bool, bool], dict] = {}
        for flat, squeeze in ((False, False), (True, False), (False, True), (True, True)):
            # metode A hanya bila versi tanpa datar gagal nada 1; squeeze hanya bila vokal dasar punya bagian
            # berdesis/melembah dan versi tanpa squeeze gagal satu-suku-kata atau Whisper.
            if flat and (tried.get((False, squeeze)) or {}).get("tone1", False):
                continue
            if squeeze and (not has_spans or not any(not c["single"] or not c["whisper"] for c in tried.values())):
                continue
            tag = f"{'f' if flat else ''}{'s' if squeeze else ''}"
            wav, mp3 = tmp / f"r{n}{tag}.wav", tmp / f"r{n}{tag}.mp3"
            try:
                y, info = sh.stretch_vowel(x, sh.SR, ini, target, flat_st if flat else None, squeeze=squeeze)
                sh.write_wav(wav, y)
                ms.normalize(wav, mp3, tmp)
                res = check0b(checker, mp3, it, tmp)
                z = sh.load_mono(mp3)
                mm = sh.measure(z)
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                log(f"[0b] {aid} {label} (datar={flat}) gagal: {type(e).__name__}: {e}")
                continue
            n_checks += 1
            vot = sh.vot_ok(ini, mm)
            checks = {"whisper": bool(res["sound"]), "tone1": res["toneDetected"] == 1,
                      "duration": sh.duration_ok(ini, mm["voicedSec"]), "single": sh.single_syllable(mm),
                      "noClick": not sh.clicks(z), "vot": vot is not False}
            tried[(flat, squeeze)] = checks
            passed = sum(checks.values())
            v = (f"{label}{' + metode A (nada 1 didatarkan)' if flat else ''}"
                 f"{' + desis tengah vokal dimampatkan' if squeeze else ''}")
            log_res(aid, it, f"0b {v}", res)
            log(f"[0b] {aid} {v}: {checks} bersuara {m0.get('voicedSec')} -> {mm.get('voicedSec')} s (target {target}), "
                f"faktor {info['factor']}, VOT {mm.get('vot')} s, pre-voicing {mm.get('prevoiced')}, "
                f"bagian bersuara {mm.get('voicedRuns')}, puncak {mm.get('peaks')}, rentang F0 {mm.get('rangeSt')} st")
            # sama banyak lolos -> utamakan yang gagal hanya di Whisper (ukuran objektif lolos semua)
            objective = all(val for key, val in checks.items() if key != "whisper")
            cand = {"score": (passed, objective, -abs(info["factor"] - 1), not flat), "mp3": mp3, "res": res, "variant": v,
                    "checks": checks, "m": mm, "m0": m0, "info": info, "flat": flat}
            if best is None or cand["score"] > best["score"]:
                best = cand
            if passed == len(checks):
                break
        if best and all(best["checks"].values()):
            break
    if best is None:
        log(f"[0b] {aid}: tidak ada dasar yang bisa dibuat")
        return None
    rel = f"{aid}.mp3"
    (out / rel).write_bytes(best["mp3"].read_bytes())
    ok = all(best["checks"].values())
    e = entry(best["res"], rel, n_checks, best["variant"], it)
    failed = [k for k, v in best["checks"].items() if not v]
    mm, m0 = best["m"], best["m0"]
    e.update({
        "ok": ok, "shapeVersion": READ_VERSION, "pitchSource": "standard" if best["flat"] else None,
        "reason": None if ok else ("; ".join([best["res"]["reason"] or ""] + [f"cek 0b gagal: {', '.join(failed)}"])).strip("; "),
        "reading": {
            "initial": ini, "targetSec": target, "voicedSec": mm.get("voicedSec"), "baseVoicedSec": m0.get("voicedSec"),
            "stretch": best["info"]["factor"], "protectSec": best["info"]["protectSec"],
            "squeezedSec": best["info"].get("squeezedSec"),
            "dipFillDb": best["info"].get("dipFillDb"),
            "vot": mm.get("vot"), "baseVot": m0.get("vot"), "prevoiced": mm.get("prevoiced"),
            "voicedRuns": mm.get("voicedRuns"), "peaks": mm.get("peaks"), "f0Hz": mm.get("f0Hz"),
            "rangeSt": mm.get("rangeSt"), "checks": best["checks"],
        },
    })
    log(f"[0b] {aid}: dipilih {best['variant']} ({'LOLOS' if ok else 'gagal: ' + ', '.join(failed)})")
    return e


def make_teach(it, out, tmp, checker, old_files, ref, entry, log_res) -> dict | None:
    """Contoh nada mengajar (tn2-*): kontur file tn-* yang lolos diperjelas; panjang tetap."""
    aid = it["audioId"]
    src_id = TEACH_SOURCE_PREFIX + aid[len(TEACH_PREFIX):]
    src = old_files.get(src_id)
    if not src or not src.get("ok") or not (out / src["path"]).exists():
        log(f"[0b] {aid}: sumber {src_id} tidak ada / belum lolos")
        return None
    tone = target_tone(it["pinyin"])
    x0 = sh.load_mono(out / src["path"])
    before = sh.shape_metrics(sh.contour_st(x0))
    # Dasar: file tn-* itu sendiri, lalu file P3 lama lain yang lolos dengan huruf tunggal berbunyi + bernada sama.
    sources = [(src_id, x0)]
    for oid, f in sorted(old_files.items()):
        if (oid == src_id or oid.startswith(ZB_PREFIXES) or not f.get("ok")
                or f.get("pinyin") != it["pinyin"] or len(HAN.findall(f.get("hanzi", ""))) != 1
                or not (out / f["path"]).exists()):
            continue
        sources.append((oid, sh.load_mono(out / f["path"])))
    best = None
    n_checks = 0
    for (sid, x), strength in [(s_, k) for s_ in sources for k in (1.0, 0.9, 0.95, 1.1, 0.85, 0.8, 1.2)]:
        wav, mp3 = tmp / f"t-{sid}-{strength}.wav", tmp / f"t-{sid}-{strength}.mp3"
        try:
            y, info = sh.reshape_tone(x, sh.SR, tone, ref, strength)
            sh.write_wav(wav, y)
            ms.normalize(wav, mp3, tmp)
            res = check0b(checker, mp3, it, tmp)
            z = sh.load_mono(mp3)
            after = sh.shape_metrics(sh.contour_st(z))
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            log(f"[0b] {aid} kekuatan {strength} gagal: {type(e).__name__}: {e}")
            continue
        n_checks += 1
        shape_ok, why = sh.shape_ok(tone, after)
        checks = {"whisper": bool(res["ok"]), "shape": shape_ok, "noClick": not sh.clicks(z)}
        log_res(aid, it, f"0b kontur mengajar x{strength}", res)
        log(f"[0b] {aid} {sid} x{strength}: {checks}; {why}; sebelum rentang {before['span']} st")
        cand = {"score": (sum(checks.values()), sid == src_id, strength), "mp3": mp3, "res": res, "checks": checks,
                "after": after, "why": why, "strength": strength, "sid": sid}
        if best is None or cand["score"] > best["score"]:
            best = cand
        if all(checks.values()):
            break
    if best is None:
        return None
    rel = f"{aid}.mp3"
    (out / rel).write_bytes(best["mp3"].read_bytes())
    ok = all(best["checks"].values())
    e = entry(best["res"], rel, n_checks, f"kontur mengajar x{best['strength']} pada {best['sid']}", it)
    failed = [k for k, v in best["checks"].items() if not v]
    e.update({
        "ok": ok, "shapeVersion": TEACH_VERSION, "pitchSource": "teach",
        "reason": None if ok else ("; ".join([best["res"]["reason"] or ""] + [f"cek 0b gagal: {', '.join(failed)}"])).strip("; "),
        "teach": {"source": best["sid"], "tone": tone, "strength": best["strength"], "sourceSec": src.get("durationSec"),
                  "before": before, "after": best["after"], "shapeOk": best["checks"]["shape"], "why": best["why"]},
    })
    return e


# --------------------------------------------------------------------------
# Task 0b ronde 2 (round2.py): tn3-* dan py-r2-z
# --------------------------------------------------------------------------

R2_MAX_WHISPER = 12  # kandidat paling banyak yang dicek Whisper per item (urut skor ukuran objektif)


def r2_bases(it: dict, out: Path, tmp: Path, tts, old_files: dict) -> list[tuple[str, Path]]:
    """Dasar P3 ronde 2 (mp3 ternormal): file P3 lama yang lolos dengan suku kata + nada sama (tn-* dulu), lalu
    sintesis baru: huruf apa adanya, bingkai "X，X。" -> pertama, fonem misaki bernada (speed 1,0 dan 0,9),
    bingkai "X，X，X。" -> tengah, teks + "。" speed 0,85. Untuk z: dasar bunyi huruf ronde 1 (reading_bases)."""
    aid, py = it["audioId"], it["pinyin"]
    found: list[tuple[str, Path]] = []
    if aid.startswith(R2_READ_PREFIX):
        r1 = {**it, "audioId": READ_PREFIX + aid[len(R2_READ_PREFIX):]}
        makers = reading_bases(tts, r1, out, old_files)
    else:
        src_id = TEACH_SOURCE_PREFIX + aid[len(R2_TONE_PREFIX):]
        olds = sorted(((oid, f) for oid, f in old_files.items()
                       if not oid.startswith(ZB_PREFIXES) and f.get("ok") and f.get("pinyin") == py
                       and len(HAN.findall(f.get("hanzi", ""))) == 1 and (out / f["path"]).exists()),
                      key=lambda kv: (kv[0] != src_id, kv[0]))
        for oid, f in olds:
            found.append((f"file lama {oid} ({f['hanzi']})", out / f["path"]))
        ps = sh.misaki_phonemes(py)
        makers = [
            ("huruf, speed 1.0", lambda w: make_raw(tts(), it, 1, w)),
            ("bingkai X，X。 -> pertama", lambda w: make_raw(tts(), it, 4, w)),
            (f"fonem {ps}, speed 1.0", lambda w: tts().synth_ps(ps, 1.0, w)),
            (f"fonem {ps}, speed 0.9", lambda w: tts().synth_ps(ps, 0.9, w)),
            ("bingkai X，X，X。 -> tengah", lambda w: make_raw(tts(), it, 2, w)),
            ("teks + 。, speed 0.85", lambda w: make_raw(tts(), it, 3, w)),
        ]
    for n, (label, make) in enumerate(makers, start=1):
        if label.startswith("file lama"):
            continue  # reading_bases: file lama disalin lewat ffmpeg (tetap dipakai di bawah)
        raw, mp3 = tmp / f"r2base{n}.wav", tmp / f"r2base{n}.mp3"
        try:
            make(raw)
            ms.normalize(raw, mp3, tmp)
            found.append((label, mp3))
        except Exception as e:  # noqa: BLE001
            log(f"[r2] {aid} dasar {label} gagal: {type(e).__name__}: {e}")
    if aid.startswith(R2_READ_PREFIX):
        for oid, f in sorted(old_files.items()):
            if (not oid.startswith(ZB_PREFIXES) and f.get("ok") and f.get("pinyin") == py
                    and len(HAN.findall(f.get("hanzi", ""))) == 1 and (out / f["path"]).exists()):
                found.append((f"file lama {oid} ({f['hanzi']})", out / f["path"]))
    return found


def r2_measure(x, vowel: str, initial: str) -> dict:
    a = qa.analyse(x, vowel=vowel)
    try:
        a["seg"] = r2.segment(x, initial, vowel)
    except Exception as e:  # noqa: BLE001
        a["seg"] = {"error": str(e)}
    return a


def make_round2(it, out, tmp, checker, tts, old_files, ref, cmn_refs, entry, log_res) -> dict | None:
    """Satu file ronde 2. Tiap dasar: bersihkan (round2.clean), setel (contoh nada: kontur halus round2.retune dengan
    kekuatan 1,0 / 0,9 / 0,8 / 1,1; z: regang vokal setelah desis + nada 1 datar bila perlu), ukur objektif dulu, lalu
    Whisper hanya untuk kandidat terbaik (paling banyak R2_MAX_WHISPER). Dipakai kandidat pertama yang lolos semua;
    bila tidak ada, yang terbaik disimpan dengan ok: false (alasan dicatat)."""
    aid, py = it["audioId"], it["pinyin"]
    reading = aid.startswith(R2_READ_PREFIX)
    ini, _, _ = sh.split_pinyin(py)
    vowel = r2.vowel_of(py)
    tone = target_tone(py)
    key = pm.syllable_key(py)
    cmn = cmn_refs.get(key)
    flat_st = checker.ref[1] - 0.5
    cands = []
    for label, path in r2_bases(it, out, tmp, tts, old_files):
        try:
            x = sh.load_mono(path)
            base = r2_measure(x, vowel, ini)
            y, cinfo = r2.clean(x, ini, vowel)
        except Exception as e:  # noqa: BLE001
            log(f"[r2] {aid} {label}: tidak bisa dibersihkan ({type(e).__name__}: {e})")
            continue
        variants = ((None, False), (None, True)) if reading else tuple((k, None) for k in r2.STRENGTHS + (1.1,))
        for strength, flat in variants:
            tag = f"{len(cands)}"
            wav, mp3 = tmp / f"c{tag}.wav", tmp / f"c{tag}.mp3"
            try:
                if reading:
                    z, info = sh.stretch_vowel(y, sh.SR, ini, sh.target_sec(ini), flat_st if flat else None)
                else:
                    z, info = r2.retune(y, ini, vowel, tone, ref, strength)
                sh.write_wav(wav, z)
                ms.normalize(wav, mp3, tmp)
                zz = sh.load_mono(mp3)
                a = r2_measure(zz, vowel, ini)
            except Exception as e:  # noqa: BLE001
                log(f"[r2] {aid} {label} {strength or flat}: gagal ({type(e).__name__}: {e})")
                continue
            checks = r2.natural_checks(a, base, ini)
            if reading:
                mm = sh.measure(zz)
                checks.update({"duration": sh.duration_ok(ini, mm["voicedSec"]),
                               "affricate": r2.Z_FRIC[0] <= (mm.get("vot") or 0) <= r2.Z_FRIC[1]})
                shape_why = f"VOT/desis {round(1000 * (mm.get('vot') or 0))} ms, bersuara {mm.get('voicedSec')} s"
                a["measure"] = mm
            else:
                shape_ok, shape_why, _ = r2.tone_shape_ok(tone, sh.contour_st(zz))
                checks["shape"] = shape_ok
                checks["duration"] = r2.tone_duration_ok(a.get("voicedSec"))
            if cmn and cmn.get("formants") and a.get("formants") and base.get("formants"):
                dn = qa.formant_distance(a["formants"], cmn["formants"])
                db = qa.formant_distance(base["formants"], cmn["formants"])
                a["cmnBark"], base["cmnBark"] = dn, db
                # Rekaman asli yang formant-nya tidak andal (serak/lemah: ma3 F1 ~1400 Hz, yi3 F1 ~2900 Hz) tidak bisa jadi
                # patokan: cek vokal dilewati (bukan dianggap gagal).
                if qa.formant_distance(cmn["formants"], cmn["formants"]) is not None:
                    checks["vowel"] = dn is not None and db is not None and dn <= db + 0.3
            objective = sum(bool(v) for v in checks.values())
            hnr = (a.get("quality") or {}).get("hnr") or 0
            cands.append({"label": label, "strength": strength, "flat": flat, "mp3": mp3, "a": a, "base": base,
                          "clean": cinfo, "info": info, "checks": checks, "why": shape_why,
                          "rank": (objective, r2.vowel_rank(vowel, a, cmn), -abs((strength or 1.0) - 1.0), hnr)})
            log(f"[r2] {aid} {label} {'datar' if flat else strength}: {checks} {shape_why} HNR {hnr} "
                f"seg {a.get('seg')}")
    if not cands:
        log(f"[r2] {aid}: tidak ada kandidat")
        return None
    cands.sort(key=lambda c: c["rank"], reverse=True)
    best = None
    for c in cands[:R2_MAX_WHISPER]:
        res = check0b(checker, c["mp3"], it, tmp)
        c["res"] = res
        c["checks"]["whisper"] = bool(res["ok"]) if not reading else bool(res["sound"])
        if reading:
            c["checks"]["tone1"] = res["toneDetected"] == 1
        log_res(aid, it, f"r2 {c['label']} {c['strength'] or ('datar' if c['flat'] else '')}", res)
        score = (all(c["checks"].values()), sum(bool(v) for v in c["checks"].values()), c["rank"])
        if best is None or score > best[0]:
            best = (score, c)
        if all(c["checks"].values()):
            break
    c = best[1]
    rel = f"{aid}.mp3"
    (out / rel).write_bytes(c["mp3"].read_bytes())
    ok = all(c["checks"].values())
    failed = [k for k, v in c["checks"].items() if not v]
    variant = f"ronde 2: {c['label']}, " + (("nada 1 didatarkan" if c["flat"] else "nada asli") if reading
                                            else f"kontur halus x{c['strength']}")
    e = entry(c["res"], rel, len(cands), variant, it)
    e.update({
        "ok": ok, "shapeVersion": R2_VERSION, "r2Check": R2_CHECK_VERSION, "pitchSource": "teach2" if not reading else ("standard" if c["flat"] else None),
        "reason": None if ok else ("; ".join([c["res"]["reason"] or ""] + [f"cek ronde 2 gagal: {', '.join(failed)}"])).strip("; "),
        "round2": {"base": c["label"], "strength": c["strength"], "flat": c["flat"], "checks": c["checks"], "why": c["why"],
                   "clean": c["clean"], "after": c["a"], "baseMeasure": c["base"],
                   "cmn": {"key": key, "measure": cmn} if cmn else None, "candidates": len(cands)},
    })
    log(f"[r2] {aid}: dipilih {variant} ({'LOLOS' if ok else 'gagal: ' + ', '.join(failed)})")
    return json.loads(json.dumps(e, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


# --------------------------------------------------------------------------
# Task 0c stage B (round3.py): py-r3-*, py-r3-f-*, tn4-*
# --------------------------------------------------------------------------

def r3_bases(it: dict, plan: dict, out: Path, tmp: Path, tts, old_files: dict) -> list[tuple[str, Path, bool]]:
    """Dasar P3 ronde 4: file yang sudah ada (plan["bases"], suara P3 yang sama) dan, khusus z, sintesis baru ala ronde 2
    (perlu dibersihkan dulu). Hasil: (keterangan, mp3, baru)."""
    found: list[tuple[str, Path, bool]] = []
    for bid in plan["bases"]:
        f = old_files.get(bid)
        if f and (out / f["path"]).exists():
            found.append((f"file {bid}", out / f["path"], False))
    if it["audioId"] == "py-r3-z" and tts is not None:
        for label, path in r2_bases({**it, "audioId": "py-r2-z"}, out, tmp, tts, old_files):
            found.append((label, path, True))
    return found


def r3_pitch_options(plan: dict) -> list[tuple[str, float]]:
    """Pilihan nada kandidat (mode, kekuatan): keep = nada dasar; flat = nada 1 didatarkan (bunyi huruf/akhiran);
    teach = kontur mengajar ronde 2 lebih ringan (contoh nada 2-4 yang rentangnya melewati batas 1,3x);
    refshape = bentuk kontur rujukan (五, 椅)."""
    if plan["kind"] == "final" and plan["tone"] != 1:
        return [("keep", 1.0), ("teach", 0.8)]
    if plan["kind"] in ("letter", "final"):
        return [("keep", 1.0), ("flat", 1.0)]
    if plan.get("bandel") and plan.get("shape"):
        return [("refshape", 1.0), ("refshape", 0.85), ("teach", 1.0)]
    if plan["tone"] in (2, 3, 4):
        return [("keep", 1.0), ("teach", 0.8), ("teach", 0.7)]
    return [("keep", 1.0)]


def make_round3(it, out, tmp, checker, tts, old_files, spk_ref, entry, log_res) -> dict | None:
    """Satu file ronde 4: dasar P3 -> (z: dibersihkan) -> panjang bersuara + derau (hembusan/desis) ke angka rujukan
    (round3.retime_syllable; 五/椅: lalu kontur nada rujukan lewat round2.retune) -> ukur -> Whisper pada kandidat terbaik.
    Gerbang: satu suku kata, tanpa klik, rentang nada <= 1,3x rujukan, -16 LUFS +-1, panjang bersuara +-0,06 s dari sasaran,
    tanpa beda nyata lagi terhadap rujukan, (z: desis 74-117 ms; huruf b d g j z zh: tanpa dengung), Whisper."""
    aid, py = it["audioId"], it["pinyin"]
    spec = r3.load_ref()
    plan = r3.plan_item(aid, it["hanzi"], py, spec, old_files)
    kind, ini, tone, summ = plan["kind"], plan["initial"], plan["tone"], plan["ref"]
    if not summ or not plan["targetVoiced"]:
        log(f"[r3] {aid}: tidak ada angka rujukan")
        return None
    vowel = r2.vowel_of(py)
    cands = []
    prev = old_files.get(aid)
    once = aid in r3.BANDEL or aid == "tn4-yi3"
    wide = bool(prev and not prev.get("ok") and not once)
    variants = R3_VARIANTS_WIDE if wide else R3_VARIANTS
    decays = R3_Z_DECAYS if aid == "py-r3-z" else (0,)
    if aid == "py-r3-z":
        variants = tuple((kv, kn) for kv in (1.0, 0.95) for kn in (1.0, 0.85, 1.15))
    max_whisper = R3_WHISPER_Z if aid == "py-r3-z" else R3_WHISPER_WIDE if wide else R3_MAX_WHISPER
    bases = r3_bases(it, plan, out, tmp, tts, old_files)
    if not bases:
        log(f"[r3] {aid}: tidak ada dasar ({plan['bases']})")
        return None
    for label, path, fresh in bases:
        try:
            x = sh.load_mono(path)
            base = r3.measure3(x)
            y, _ = r2.clean(x, ini, vowel) if fresh else (x, None)
        except Exception as e:  # noqa: BLE001
            log(f"[r3] {aid} {label}: tidak bisa dibaca/dibersihkan ({type(e).__name__}: {e})")
            continue
        squeezes = (False, True) if (plan.get("squeeze") or not base.get("single")) else (False,)
        for (kv, kn), (pmode, pstr), squeeze, decay in itertools.product(variants, r3_pitch_options(plan), squeezes, decays):
            tag = f"{len(cands)}"
            wav, mp3 = tmp / f"r3c{tag}.wav", tmp / f"r3c{tag}.mp3"
            tv = plan["targetVoiced"] * kv
            tn = plan["targetNoise"] * kn if plan["targetNoise"] else None
            popt = f"{pmode}{pstr}" + ("+squeeze" if squeeze else "") + (f"+susut{decay}dB" if decay else "")
            try:
                z, info = r3.retime_syllable(y, ini, vowel, tv, tn, flat_st=(spk_ref[1] - 0.5) if pmode == "flat" else None,
                                             squeeze=squeeze)
                if decay:
                    z = r3.decay_noise(z, decay)
                    info["decayDb"] = decay
                if pmode in ("teach", "refshape"):
                    # target_voiced=0: retune hanya memasang kontur, panjang sudah diatur retime_syllable
                    if pmode == "refshape":
                        with r3.shape_override(tone, plan["shape"]):
                            z, cinfo = r2.retune(z, ini, vowel, tone, spk_ref, pstr, target_voiced=0.0)
                    else:
                        z, cinfo = r2.retune(z, ini, vowel, tone, spk_ref, pstr, target_voiced=0.0)
                    info["contour"] = cinfo
                sh.write_wav(wav, z)
                ms.normalize(wav, mp3, tmp)
                m = r3.measure3(sh.load_mono(mp3))
                lufs = ms.file_lufs(mp3)
            except Exception as e:  # noqa: BLE001
                log(f"[r3] {aid} {label} x{kv}/{kn} {popt}: gagal ({type(e).__name__}: {e})")
                continue
            # arah nada hanya untuk contoh nada (bunyi akhir = kata contoh bernada sendiri; rujukan akhiran hanya nada 1)
            diff = r3.real_difference(m, summ, ini if kind == "letter" else None, tone if kind == "tone" else None,
                                      m.get("contourSt") if kind == "tone" else None)
            checks = {
                "single": bool(m.get("single")), "noClick": not m.get("click"),
                "range": r3.range_ok(m.get("rangeSt"), plan.get("rangeRef") if plan.get("rangeRef") is not None else summ.get("range_st")),
                "lufs": r3.lufs_ok(lufs),
                "voiced": abs((m.get("voicedSec") or 0) - plan["targetVoiced"]) <= max(R3_VOICED_TOL, 0.15 * plan["targetVoiced"]),
                "refMatch": not diff["real"],
            }
            if aid == "py-r3-z":
                checks["fric"] = r3.Z_BAND[0] <= (m.get("vot") or 0) <= r3.Z_BAND[1]
            if kind == "letter" and ini in sh.UNASPIRATED:
                checks["noPrevoice"] = not m.get("prevoiced")
            objective = sum(bool(v) for v in checks.values())
            cands.append({"label": label, "kv": kv, "kn": kn, "popt": popt, "decay": decay, "mp3": mp3, "m": m, "base": base, "info": info,
                          "diff": diff, "checks": checks, "lufs": lufs,
                          "rank": (objective, -abs((m.get("voicedSec") or 0) - plan["targetVoiced"]),
                                   -abs(kv - 1) - (0.5 if pmode != "keep" else 0) - (0.3 if squeeze else 0))})
            log(f"[r3] {aid} {label} x{kv}/{kn} {popt}: {checks} bersuara {m.get('voicedSec')} total {m.get('total')} "
                f"vot {m.get('vot')} rentang {m.get('rangeSt')} LUFS {lufs}")
    if not cands:
        log(f"[r3] {aid}: tidak ada kandidat")
        return None
    cands.sort(key=lambda c: c["rank"], reverse=True)
    if aid == "py-r3-z":  # beragam: 6 terbaik per tingkat pelemahan desis
        picked = [c for d in decays for c in [x for x in cands if x["decay"] == d][:max_whisper // len(decays)]]
        picked.sort(key=lambda c: c["rank"], reverse=True)
    else:
        picked = cands[:max_whisper]
    best = None
    for c in picked:
        res = check0b(checker, c["mp3"], it, tmp)
        c["res"] = res
        if kind == "tone":
            c["checks"]["whisper"] = bool(res["ok"])
        else:
            c["checks"]["whisper"] = bool(res["sound"])
            c["checks"]["tone"] = res["toneDetected"] == res["toneTarget"]
        log_res(aid, it, f"r3 {c['label']} x{c['kv']}/{c['kn']} {c['popt']}", res)
        score = (all(c["checks"].values()), sum(bool(v) for v in c["checks"].values()), c["rank"])
        if best is None or score > best[0]:
            best = (score, c)
        if all(c["checks"].values()):
            break
    c = best[1]
    rel = f"{aid}.mp3"
    (out / rel).write_bytes(c["mp3"].read_bytes())
    ok = all(c["checks"].values())
    failed = [k for k, v in c["checks"].items() if not v]
    variant = f"ronde 4 (ChineseFor.Us): {c['label']}, bersuara x{c['kv']}, derau x{c['kn']}, nada {c['popt']}"
    e = entry(c["res"], rel, len(cands), variant, it)
    e.update({
        "ok": ok, "shapeVersion": R3_VERSION, "r3Check": R3_CHECK_VERSION, "pitchSource": None,
        "reason": None if ok else ("; ".join([c["res"]["reason"] or ""] + [f"cek ronde 4 gagal: {', '.join(failed)}"])).strip("; "),
        "round3": {"kind": kind, "base": c["label"], "checks": c["checks"], "info": c["info"], "diff": c["diff"],
                   "lufs": round(c["lufs"], 2) if c["lufs"] is not None else None,
                   "targets": {"voiced": plan["targetVoiced"], "noise": plan["targetNoise"], "tone": tone},
                   "ref": {k: summ.get(k) for k in ("n", "dur", "voiced", "vot", "range_st", "videos")},
                   "after": {k: v for k, v in c["m"].items() if k != "contourSt"}, "contourSt": c["m"].get("contourSt"),
                   "before": {k: v for k, v in c["base"].items() if k != "contourSt"}, "candidates": len(cands)},
    })
    log(f"[r3] {aid}: dipilih {variant} ({'LOLOS' if ok else 'gagal: ' + ', '.join(failed)})")
    return json.loads(json.dumps(e, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


# --------------------------------------------------------------------------
# Task 0c stage B2: file baru b2-<id lama> (lihat b2.py / measure_b2.py)
# --------------------------------------------------------------------------

def han_gate(checker, res: dict, n: int, reading: bool = False) -> bool:
    """Gerbang baru (a): jumlah huruf Han di transkrip Whisper sekali-putar = jumlah suku kata (file diulang 3x: 3x jumlah).
    Cara baca huruf boleh berhuruf Latin (pinyin) dan tidak dihitung."""
    if str(res.get("check", "")).startswith("text"):
        return True
    last = str(res.get("transcript", "")).split(" || ")[-1]
    parts = last.split(" | ")
    first = checker.norm(parts[0].split(": ", 1)[-1] if parts[0].startswith(("prompt", "tanpa")) else parts[0])
    if str(res.get("check", "")).endswith("(x3)") or "(x3)" in str(res.get("check", "")):
        x3 = next((p for p in parts if p.startswith("x3:")), "")
        return len(HAN.findall(checker.norm(x3[3:]))) == 3 * n
    if reading and first and first.isascii():
        return True
    return len(HAN.findall(first)) == n


def b2_word_checks(word: str, m: dict) -> dict:
    """Syarat bentuk per suku kata (perkiraan dari lembah kenyaringan; measure_b2.word_contours)."""
    syl = m.get("syllables") or []
    n = len(b2m.WORD_EDITS[word])
    if len(syl) != n or any(not s.get("voiced") for s in syl):
        return {"syllables": False}
    out = {"syllables": True}
    mean_all = sum(float(s["mean"]) for s in syl) / len(syl)
    if word == "nimenhao":
        out["ringanPendek"] = syl[1]["voiced"] <= 0.14
        out["hao3Utuh"] = syl[2]["voiced"] >= 0.12
    elif word == "zaoshanghao":
        out["zaoRendah"] = syl[0]["mean"] <= mean_all - 0.2
    elif word == "haoma":
        out["maRingan"] = syl[1]["voiced"] <= 0.14 and syl[1].get("rise", 9) <= 2.0
    elif word == "buyao":
        out["buNaik"] = syl[0].get("rise", 0) >= 4.0
        out["yaoTurun"] = syl[1].get("dropToEnd", 0) >= 4.0
    elif word == "yinian":
        out["nianNaik"] = syl[1].get("rise", 0) >= 4.0
    return out


def b2_eval(mp3: Path, it: dict, spec: dict, ini: str, tone: int | None, lufs: float | None = None) -> dict:
    """Ukuran + status + cek objektif (tanpa Whisper) untuk satu kandidat mp3."""
    n = len(HAN.findall(it["hanzi"]))
    reading = spec["role"] == "reading"
    mspec = {"n": n, "initial": ini, "tone": tone}
    m = mb.measure(sh.load_mono(mp3), mspec)
    if lufs is None:
        lufs = ms.file_lufs(mp3)
    m["lufs"] = round(lufs, 2)
    st, why = mb.status(m, mspec, reading)
    checks: dict[str, bool] = {"lufs": abs(lufs - mb.LUFS_TARGET) <= mb.LUFS_TOL}
    if n == 1:
        checks["noExtra"] = m.get("extra", 0) < mb.EXTRA_FAIL_MS
        checks["single"] = bool(m.get("single"))
        checks["noClick"] = not m.get("click")
        if ini in ("b", "d", "g"):
            checks["noPrevoice"] = m.get("prevoice", 0) <= mb.PREVOICE_OK_MS and m.get("extra", 0) <= mb.PREVOICE_OK_MS
        if ini in mb.FRIC_TARGET:
            lo, hi = mb.FRIC_TARGET[ini]
            if spec.get("goal"):
                lo, hi = spec["goal"] * 0.8, spec["goal"] * 1.25
            checks["fricGoal"] = lo <= m.get("fric", 0) <= hi
        checks["status"] = st == mb.LOLOS
    else:
        for k, v in b2_word_checks(spec["word"], m).items():
            checks[k] = bool(v)
    return {"m": m, "status": st, "why": why, "checks": checks, "lufs": lufs}


def b2_strict(checker, mp3: Path, it: dict, tmp: Path, reading: bool) -> dict:
    """Gerbang ketat B2 (koreksi koordinator 2026-12-09): file diputar sekali DAN diulang 3x, keduanya selalu dijalankan
    (prompt standar). Syarat: jumlah huruf Han sekali-putar = jumlah suku kata DAN x3 = 3x; suku kata target (tanpa nada)
    terdengar di sekali-putar ATAU di x3 (satu aturan untuk semua). Cara baca huruf (reading) boleh ditulis Latin = pinyin."""
    h, py = it["hanzi"], it["pinyin"]
    n = len(HAN.findall(h))
    x1 = checker.transcribe(mp3, h, 2 * len(h) + 8, None)
    rep = tmp / "b2-repeat.wav"
    ms.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-filter_complex",
            "[0:a]apad=pad_dur=0.6,asplit=3[a][b][c];[a][b][c]concat=n=3:v=0:a=1", str(rep)])
    x3 = checker.transcribe(rep, h, 24, None)
    g1, g3 = checker.norm(x1), checker.norm(x3)
    han1, han3 = len(HAN.findall(g1)), len(HAN.findall(g3))
    lat1 = n == 1 and reading and checker.latin_ok(g1, py)
    lat3 = n == 1 and reading and checker.latin_ok(g3, py, repeat=True)
    han_ok = (han1 == n or lat1) and (han3 == 3 * n or lat3)
    if n == 1:
        sound = (checker.exact_ok(g1, py) or checker.sound_ok(g1, py) or checker.latin_ok(g1, py)
                 or checker.exact_ok(g3, py, 2, 8) or checker.sound_ok_x3(g3, py) or lat3)
    else:
        want = checker.norm(h)
        sound = g1 == want or g3 == want * 3
    return {"x1": x1, "x3": x3, "han1": han1, "han3": han3, "hanOk": bool(han_ok), "sound": bool(sound)}


def b2_whisper(checker, c: dict, it: dict, tmp: Path, reading: bool) -> dict:
    """Cek Whisper + nada pada kandidat c (diisi: res, checks.whisper/han/tone, strict)."""
    res = check0b(checker, c["mp3"], it, tmp)
    n = len(HAN.findall(it["hanzi"]))
    st = b2_strict(checker, c["mp3"], it, tmp, reading)
    c["res"] = res
    c["strict"] = st
    c["checks"]["whisper"] = st["sound"]
    c["checks"]["han"] = st["hanOk"]
    if n == 1 and res["toneTarget"] in (1, 2, 3, 4):
        c["checks"]["tone"] = res["toneDetected"] == res["toneTarget"]
    return res


def b2_fresh_bases(tts, it: dict, spec: dict, ini: str, tmp: Path, pinyin: str) -> list[tuple[str, Path]]:
    """Dasar baru dari Kokoro (tahap 2): make_raw (plain, bingkai) dan fonem langsung (hanya satu suku kata)."""
    found: list[tuple[str, Path]] = []
    n = len(HAN.findall(it["hanzi"]))
    for attempt, name in B2_FRESH:
        raw, mp3 = tmp / f"fr{attempt}.wav", tmp / f"fr{attempt}.mp3"
        try:
            v = make_raw(tts(), it, attempt, raw)
            ms.normalize(raw, mp3, tmp)
            found.append((f"baru {name} ({v})", mp3))
        except Exception as e:  # noqa: BLE001
            log(f"[b2] {it['audioId']} dasar baru {name} gagal: {type(e).__name__}: {e}")
    if n == 1 and spec["role"] != "word":
        try:
            ps = sh.misaki_phonemes(pinyin)
            for sp in (1.0, 0.9):
                raw, mp3 = tmp / f"ps{sp}.wav", tmp / f"ps{sp}.mp3"
                tts().synth_ps(ps, sp, raw)
                ms.normalize(raw, mp3, tmp)
                found.append((f"baru fonem {ps} x{sp}", mp3))
        except Exception as e:  # noqa: BLE001
            log(f"[b2] {it['audioId']} dasar fonem gagal: {type(e).__name__}: {e}")
    return found


def make_b2(it, out, tmp, checker, tts, old_files, ref, entry, log_res) -> dict | None:
    """Satu file stage B2: dasar = file P3 yang ada (spec["bases"]; tahap 2: sintesis baru) -> variasi (b2.mono_variants /
    b2.edit_word) -> ukur (b2_eval) -> kandidat terbaik dicek Whisper (check0b) -> gerbang baru. Tidak pernah menyentuh file lama."""
    aid = it["audioId"]
    spec = b2m.SPECS[aid]
    n = len(HAN.findall(it["hanzi"]))
    reading = spec["role"] == "reading"
    old_id = spec["old"]
    ini, tone = "", None
    if n == 1:
        ini, _, t = sh.split_pinyin(it["pinyin"])
        tone = t if t in (1, 2, 3, 4) else None
    before = None
    of = old_files.get(old_id)
    if of and (out / of["path"]).exists():
        try:
            before = b2_eval(out / of["path"], {**it, "audioId": old_id}, spec, ini, tone)
        except Exception as e:  # noqa: BLE001
            log(f"[b2] {aid} ukuran file lama gagal: {type(e).__name__}: {e}")
    donors = {d: sh.load_mono(out / old_files[d]["path"]) for d in b2m.DONORS.get(ini, [])
              if d in old_files and (out / old_files[d]["path"]).exists()} if n == 1 else {}
    best = None
    all_cands: list[dict] = []
    seen: set[str] = set()
    t_start = time.monotonic()
    stages = ["lama", "baru"]
    # Ronde koreksi (B2_CHECK 2): file b2 yang sudah ada dinilai ulang dengan gerbang ketat; yang lolos dipertahankan
    # (byte sama), selain itu dicari ulang seperti biasa.
    prev = old_files.get(aid)
    if prev and (out / prev["path"]).exists() and (prev.get("b2") or {}).get("info") is not None:
        pm = out / prev["path"]
        try:
            pev = b2_eval(pm, it, spec, ini, tone)
            pc = {"label": (prev["b2"].get("base") or "file lama"), "mp3": pm, "ev": pev, "checks": dict(pev["checks"]),
                  "info": prev["b2"].get("info"), "rank": (0,), "stage": prev["b2"].get("stage", "lama")}
            if all(pc["checks"].values()):
                res = b2_whisper(checker, pc, it, tmp, reading)
                log_res(aid, it, "b2 nilai ulang file yang ada", res)
                log(f"[b2] {aid}: nilai ulang ketat {pc['strict']} {pc['checks']}")
                if all(pc["checks"].values()):
                    best = ((True, len(pc["checks"]), (0,)), pc)
                    all_cands.append(pc)
        except Exception as e:  # noqa: BLE001
            log(f"[b2] {aid} nilai ulang gagal: {type(e).__name__}: {e}")
    if best is not None:
        stages = []
    for stage in stages:
        bases: list[tuple[str, Path]] = []
        if stage == "lama":
            for bid in spec["bases"]:
                f = old_files.get(bid)
                if f and (out / f["path"]).exists():
                    bases.append((f"file {bid}", out / f["path"]))
        else:
            if tts is None or time.monotonic() - t_start > 20 * 60:
                break  # (tts = fungsi pemuat Kokoro; None bila tidak tersedia)
            bases = b2_fresh_bases(tts, it, spec, ini, tmp, it["pinyin"])
        if not bases:
            continue
        cands: list[dict] = []
        for label, path in bases:
            try:
                x = sh.load_mono(path)
                if n == 1:
                    gen = b2m.mono_variants(x, ini, tone, spec["role"], spec["tone_fix"], donors, ref, spec.get("goal"))
                else:
                    gen = ((f"edit kata {'panjang' if L else 'tanpa panjang'} x{sp}", *b2m.edit_word(x, spec["word"], ref, sp, L))
                           for L in (True, False) for sp in (1.0, 0.8))
            except Exception as e:  # noqa: BLE001
                log(f"[b2] {aid} {label}: tidak bisa dibaca ({type(e).__name__}: {e})")
                continue
            it_gen = iter(gen)
            while True:
                try:
                    vlabel, y, info = next(it_gen)
                except StopIteration:
                    break
                except Exception as e:  # noqa: BLE001
                    log(f"[b2] {aid} {label}: variasi gagal ({type(e).__name__}: {e})")
                    continue
                k = len(all_cands) + len(cands)
                wav, mp3 = tmp / f"b2c{k}.wav", tmp / f"b2c{k}.mp3"
                try:
                    sh.write_wav(wav, y)
                    ms.normalize(wav, mp3, tmp)
                    ev = b2_eval(mp3, it, spec, ini, tone)
                except Exception as e:  # noqa: BLE001
                    log(f"[b2] {aid} {label} {vlabel}: gagal ukur ({type(e).__name__}: {e})")
                    continue
                goal = b2m.fric_goal(ini)
                tt = b2m.total_target(tone, spec["role"]) if n == 1 else None
                rank = (sum(bool(v) for v in ev["checks"].values()), -mb._RANK[ev["status"]], -len(ev["why"]),
                        -abs(ev["m"].get("fric", 0) - goal) if goal and n == 1 else 0,
                        -abs((ev["m"].get("total") or 0) - tt) if tt else 0)
                digest = hashlib.sha1(mp3.read_bytes()).hexdigest()
                if digest in seen:  # dasar kembar (mis. py-i-j dan rd-ji1-673a) menghasilkan kandidat yang sama
                    continue
                seen.add(digest)
                cands.append({"label": f"{label} / {vlabel}", "mp3": mp3, "ev": ev, "checks": dict(ev["checks"]), "info": info,
                              "rank": rank, "stage": stage})
        cands.sort(key=lambda c: c["rank"], reverse=True)
        for c in cands[:6]:
            m = c["ev"]["m"]
            log(f"[b2] {aid} {c['label']}: {c['ev']['status']} {c['checks']} extra {m.get('extra')} fric {m.get('fric')} "
                f"total {m.get('total')} {c['ev']['why']}")
        all_cands += cands
        for c in cands[:B2_MAX_WHISPER]:
            if not all(c["checks"].values()):
                continue  # Whisper hanya untuk kandidat yang lolos ukuran
            res = b2_whisper(checker, c, it, tmp, reading)
            log_res(aid, it, f"b2 {c['label']}", res)
            score = (all(c["checks"].values()), sum(bool(v) for v in c["checks"].values()), c["rank"])
            if best is None or score > best[0]:
                best = (score, c)
            if score[0]:
                break
        if best is not None and best[0][0]:
            break
        if best is None:  # tidak ada yang lolos ukuran: cek Whisper pada yang terbaik supaya ada catatan alasan
            for c in cands[:2]:
                res = b2_whisper(checker, c, it, tmp, reading)
                log_res(aid, it, f"b2 (gagal ukuran) {c['label']}", res)
                score = (all(c["checks"].values()), sum(bool(v) for v in c["checks"].values()), c["rank"])
                if best is None or score > best[0]:
                    best = (score, c)
    if best is None:
        log(f"[b2] {aid}: tidak ada kandidat")
        return None
    c = best[1]
    rel = f"{aid}.mp3"
    (out / rel).write_bytes(c["mp3"].read_bytes())
    ok = all(c["checks"].values())
    failed = [k for k, v in c["checks"].items() if not v]
    variant = f"stage B2: {c['label']}"
    e = entry(c["res"], rel, len(all_cands), variant, it)
    m = c["ev"]["m"]
    keep = ("extra", "fric", "total", "voiced", "prevoice", "lufs", "c_range", "c_fall", "c_rise", "c_dropToEnd", "c_earlyRise")
    e.update({
        "ok": ok, "shapeVersion": B2_VERSION, "b2Check": B2_CHECK, "pitchSource": None,
        "reason": None if ok else ("; ".join([c["res"]["reason"] or ""] + [f"cek B2 gagal: {', '.join(failed)}"])).strip("; "),
        "b2": {"old": old_id, "group": spec["group"], "status": c["ev"]["status"], "why": c["ev"]["why"], "checks": c["checks"],
               "after": {k: m.get(k) for k in keep if k in m} | ({"syllables": m.get("syllables")} if n != 1 else {}),
               "contour": m.get("contour"), "info": c["info"], "base": c["label"], "stage": c["stage"], "strict": c.get("strict"),
               "before": None if before is None else {"status": before["status"], "why": before["why"],
                                                        **{k: before["m"].get(k) for k in keep if k in before["m"]}},
               "candidates": len(all_cands)},
    })
    log(f"[b2] {aid}: dipilih {variant} ({'LOLOS' if ok else 'gagal: ' + ', '.join(failed)}; status {c['ev']['status']})")
    return json.loads(json.dumps(e, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


_SYLL_EX: list = []


def syll_examples() -> "syl.Examples":
    if not _SYLL_EX:
        _SYLL_EX.append(syl.Examples())
    return _SYLL_EX[0]


LATIN_PROMPT_SYLLABLES = ["ma", "ba", "na", "la", "ga", "pa", "ta", "fa"]
SYLL_LATIN_MAX = 0  # pencocokan huruf Latin paling banyak untuk berapa kandidat per item


def latin_syllable_ok(checker, mp3: Path, item: dict, tmp: Path) -> tuple[bool, str]:
    """Cek Whisper tambahan untuk suku kata nada 1 yang gagal cek biasa: initial_prompt berisi suku kata pinyin LAIN (bukan
    target) sehingga Whisper menulis bunyi sebagai pinyin Latin; lolos hanya bila tulisannya persis suku kata target
    (tanda nada diabaikan; 1x, atau 2-3x untuk file yang diulang 3x). Prompt tidak memuat target, jadi tidak bisa menyalin."""
    syl_target = re.sub(r"[^a-zü]", "", toneless(item["pinyin"]))
    notes = []
    for k, base in enumerate((["pinyin:"], [])):
        pool = [s for s in LATIN_PROMPT_SYLLABLES if s != syl_target]
        prompt = " ".join(base + [s + "," for s in pool[:5]])[:-1] + "." if base else " ".join(pool[:8]) + "."
        for repeat in (False, True):
            f = mp3
            if repeat:
                f = tmp / "latin-repeat.wav"
                ms.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-filter_complex",
                        "[0:a]apad=pad_dur=0.6,asplit=3[a][b][c];[a][b][c]concat=n=3:v=0:a=1", str(f)])
            got = checker.transcribe(f, item["hanzi"], 24 if repeat else 16, prompt)
            notes.append(f"latin{k}{'x3' if repeat else ''}: {got}")
            g = re.sub(r"[^a-zü]", "", toneless(unicodedata.normalize("NFKC", got)))
            if g and (g == syl_target or (repeat and g in (syl_target * 2, syl_target * 3))):
                return True, " | ".join(notes)
    return False, " | ".join(notes)


class Paraformer:
    """Pengecek kedua (sherpa-onnx paraformer-zh-small, hanya untuk keputusan tambahan; lihat check_syllable)."""

    def __init__(self, model_dir: str):
        import sherpa_onnx

        d = Path(model_dir)
        self.rec = sherpa_onnx.OfflineRecognizer.from_paraformer(
            paraformer=str(d / "model.int8.onnx"), tokens=str(d / "tokens.txt"), num_threads=2, sample_rate=16000,
            feature_dim=80, decoding_method="greedy_search")

    def text(self, mp3: Path, tmp: Path) -> str:
        import soundfile as sf

        wav = tmp / "pf.wav"
        ms.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ar", "16000", "-ac", "1", str(wav)])
        x, sr = sf.read(str(wav), dtype="float32")
        s = self.rec.create_stream()
        s.accept_waveform(sr, x)
        self.rec.decode_stream(s)
        return s.result.text.strip()


_PF: list = []


def paraformer():
    """Satu pengecek per proses; None bila model tidak ada (env PARAFORMER_DIR) atau tidak bisa dimuat."""
    if not _PF:
        import os

        d = os.environ.get("PARAFORMER_DIR")
        try:
            _PF.append(Paraformer(d) if d and (Path(d) / "model.int8.onnx").exists() else None)
        except Exception as e:  # noqa: BLE001
            log(f"[paraformer] tidak bisa dimuat: {type(e).__name__}: {e}")
            _PF.append(None)
    return _PF[0]


def char_syllables(ch: str) -> set[str]:
    """Semua bacaan tanpa nada huruf `ch` menurut pypinyin.pinyin_dict (sumber yang sama dengan syllables.py)."""
    from pypinyin.pinyin_dict import pinyin_dict

    return {syl.split_tone(r)[0] for r in pinyin_dict.get(ord(ch), "").split(",") if r}


class ForcedChoice:
    """Pilihan paksa Whisper large-v3 (model yang sama dengan Checker; task 0c stage C, gate "forced").

    Dipakai HANYA setelah transkripsi bebas (check0b, dan paraformer bila berlaku) gagal pada semua kandidat. Tiap suku kata
    dari 411 suku kata tabel diwakili SYLL_FORCED_CHARS huruf (paling umum, aturan sama untuk semua). Untuk tiap huruf
    dihitung log-probabilitas Whisper bahwa transkripsi file = huruf itu saja (jumlah log-prob token, decoder dipaksa
    mengikuti token huruf; tanpa initial_prompt; softmax atas token teks). Lolos hanya bila skor terbaik huruf yang
    bacaannya HANYA suku kata target lebih tinggi dari skor SEMUA huruf lain (termasuk huruf yang bacaannya target dan suku
    kata lain: seri = gagal). Pencarian cabang-batas: awalan token yang log-prob-nya sudah <= skor target tidak dilanjutkan
    (log-prob tidak bisa naik), jadi keputusannya sama dengan menilai semua huruf."""

    MAX_CALLS = 100

    def __init__(self, checker, syllables: list[str]):
        import ctranslate2
        from faster_whisper.audio import pad_or_trim
        from faster_whisper.tokenizer import Tokenizer

        wm = checker.model
        self.wm, self.pad_or_trim = wm, pad_or_trim
        self.tok = Tokenizer(wm.hf_tokenizer, wm.model.is_multilingual, task="transcribe", language="zh")
        self.start = list(self.tok.sot_sequence) + [self.tok.no_timestamps]
        self.eot = self.tok.eot
        ex = syll_examples()
        allsyl = set(syllables)
        sylls_of = {c: char_syllables(c) & allsyl for s_ in syllables for c in ex.readings.get(s_, [])}

        def top(cs: list[str]) -> list[str]:
            cs = list(dict.fromkeys(cs))
            pool = [c for c in cs if syl.common_char(c)] or [c for c in cs if ex.freq.get(c, 0) > 0] or cs
            return sorted(pool, key=lambda c: (-ex.freq.get(c, 0), ord(c)))[:SYLL_FORCED_CHARS]

        # Wakil tiap suku kata (aturan sama untuk semua): huruf paling umum yang berbunyi suku kata itu (boleh juga berbunyi
        # suku kata lain) + huruf paling umum yang bacaannya HANYA suku kata itu.
        self.reps: dict[str, list[str]] = {}
        for s_ in syllables:
            cs = ex.readings.get(s_, [])
            self.reps[s_] = list(dict.fromkeys(top(cs) + top([c for c in cs if sylls_of[c] == {s_}])))
        chars = sorted({c for v in self.reps.values() for c in v})
        self.syls = {c: sylls_of[c] for c in chars}
        self.seq = {c: self.tok.encode(c) for c in chars}
        log(f"[forced] ctranslate2 {ctranslate2.__version__}: {len(chars)} huruf wakil untuk {len(syllables)} suku kata")

    def decide(self, mp3: Path, target: str) -> tuple[bool, str]:
        import numpy as np

        own = [c for c in self.reps.get(target, []) if self.syls[c] == {target}]
        if not own:
            return False, f"tidak ada huruf wakil yang bacaannya hanya '{target}' ({''.join(self.reps.get(target, []))})"
        import soundfile as sf

        wav = mp3.with_suffix(".fc16k.wav")
        ms.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ar", str(self.wm.feature_extractor.sampling_rate), "-ac", "1",
                str(wav)])
        audio, _ = sf.read(str(wav), dtype="float32")
        feats = self.pad_or_trim(self.wm.feature_extractor(audio))
        enc = self.wm.encode(feats)
        cache: dict[tuple, np.ndarray] = {}
        calls = [0]

        def fill(prefix: tuple):
            """Satu panggilan decoder dengan awalan dipaksa: distribusi token berikut di SETIAP posisi awalan."""
            if prefix in cache:
                return
            calls[0] += 1
            if calls[0] > self.MAX_CALLS:
                raise RuntimeError("terlalu banyak panggilan decoder")
            p_ = self.start + list(prefix)
            # logits[0] = distribusi tiap langkah dekode, termasuk langkah awalan yang dipaksa (langkah i = setelah
            # start + prefix[:i]). Jumlah langkah yang dikembalikan tidak persis max_length - len(prompt) (ctranslate2 4.x),
            # jadi max_length dibuat longgar lalu dicek.
            r = self.wm.model.generate(enc, [p_], max_length=min(448, 2 * len(p_) + 2), beam_size=1,
                                       return_logits_vocab=True, suppress_blank=False, suppress_tokens=[])
            steps = r[0].logits[0]
            if len(steps) <= len(prefix):
                raise RuntimeError(f"logits {len(steps)} langkah < {len(prefix) + 1}")
            for i in range(len(prefix) + 1):
                a = np.asarray(steps[i], dtype=np.float64)[: self.eot]
                mx = a.max()
                cache.setdefault(tuple(prefix[:i]), a - (mx + np.log(np.exp(a - mx).sum())))

        def score(c: str, bound: float | None = None) -> float:
            seq = self.seq[c]
            if not seq or any(t >= self.eot for t in seq):
                return float("-inf")
            s_, i = 0.0, 0
            while i < len(seq):
                pre = tuple(seq[:i])
                if pre not in cache:
                    fill(tuple(seq[:-1]))
                s_ += float(cache[pre][seq[i]])
                i += 1
                if bound is not None and s_ <= bound:
                    return s_  # batas atas sudah <= skor target: tidak mungkin menang
            return s_

        try:
            fill(())
            t_scores = {c: score(c) for c in own}
            best_t = max(t_scores, key=t_scores.get)
            tb = t_scores[best_t]
            first = cache[()]
            others = sorted((c for c in self.syls if c not in own and self.seq[c] and all(t < self.eot for t in self.seq[c])),
                            key=lambda c: -first[self.seq[c][0]])
            beaten, top_other = None, (others[0], float(first[self.seq[others[0]][0]]))  # (huruf, skor / batas atas)
            for c in others:
                if first[self.seq[c][0]] <= tb:
                    break  # urut menurun: semua huruf sisanya sudah <= target
                v = score(c, bound=tb)
                if v > tb:
                    beaten = (c, v)
                    break
                if v >= tb:  # seri = gagal
                    beaten = (c, v)
                    break
        except Exception as e:  # noqa: BLE001
            return False, f"galat: {type(e).__name__}: {e}"
        if beaten:
            oc, ov = beaten
            return False, (f"target {best_t} ({target}) {tb:.2f} kalah/seri: {oc} ({'/'.join(sorted(self.syls[oc]))}) {ov:.2f}; "
                           f"{calls[0]} panggilan decoder")
        oc, ov = top_other
        return True, (f"target {best_t} ({target}) {tb:.2f} nomor 1 dari {len(self.syls)} huruf wakil; lawan terdekat {oc} "
                      f"({'/'.join(sorted(self.syls[oc]))}) <= {ov:.2f}; {calls[0]} panggilan decoder")


_FC: list = []


def forced_choice(checker):
    """Satu ForcedChoice per proses (None bila tidak bisa dibuat; dicatat di log)."""
    if not _FC:
        try:
            _FC.append(ForcedChoice(checker, [r["syllable"] for r in json.loads(SYLLABLES.read_text(encoding="utf-8"))["syllables"]]))
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            log(f"[forced] tidak bisa dibuat: {type(e).__name__}: {e}")
            _FC.append(None)
    return _FC[0]


def forced_check(checker, mp3: Path, res: dict, target: str) -> dict:
    """Pilihan paksa (ForcedChoice) untuk kandidat yang gagal transkripsi bebas; `res` = hasil check_syllable kandidat itu.
    Lolos -> sound True, gate "forced" (nada tetap harus nada 1 menurut F0)."""
    fc = forced_choice(checker)
    if fc is None:
        return res
    ok, note = fc.decide(mp3, target)
    log(f"[forced] {mp3.name} {target}: {'LOLOS' if ok else 'gagal'}: {note}")
    out = {**res, "transcript": f"{res['transcript']} || pilihan paksa: {note}"}
    if ok:
        out.update({"sound": True, "ok": res["toneDetected"] == res["toneTarget"], "check": "forced-choice+f0",
                    "gate": "forced"})
        out["reason"] = None if out["ok"] else res["reason"]
    return out


VERDICT_RANK = {"checkerWeak": 2, "suspect": 1}


def check_syllable(checker, mp3: Path, item: dict, tmp: Path, allow_latin: bool) -> dict:
    """check0b, lalu (bila bunyi belum terdengar benar dan allow_latin) pencocokan huruf Latin (latin_syllable_ok)."""
    res = check0b(checker, mp3, item, tmp)
    if res["sound"]:
        res["gate"] = "whisper"
        return res
    # Pengecek kedua (Paraformer) dijalankan setiap kali Whisper gagal. Lolos bila ADA huruf keluaran paraformer yang bacaan
    # tanpa nada-nya (pypinyin, heteronim) = suku kata target. Bila keduanya gagal: verdict (checkers.classify).
    whisper_text = res["transcript"]
    pf = paraformer()
    if pf is not None:
        try:
            txt = pf.text(mp3, tmp)
        except Exception as e:  # noqa: BLE001
            log(f"[paraformer] gagal: {type(e).__name__}: {e}")
            txt = None
        if txt is not None:
            res["transcript"] = f"{whisper_text} || paraformer: {txt}"
            if checker.sound_hits(txt, item["pinyin"]) >= 1:
                res["sound"] = True
                res["ok"] = res["toneDetected"] == res["toneTarget"]
                res["check"] = "paraformer+f0"
                res["reason"] = None if res["ok"] else res["reason"]
                res["gate"] = "paraformer"
                return res
            verdict, w, p = ck.classify(toneless(item["pinyin"]), whisper_text, txt)
            res["verdict"] = verdict
            res["checkers"] = {"whisper": w, "paraformer": txt, "paraformerSyllables": p}
    res["gate"] = None
    if not allow_latin:
        return res
    ok, notes = latin_syllable_ok(checker, mp3, item, tmp)
    res["transcript"] = f"{res['transcript']} || {notes}"
    if ok:
        want = res["toneTarget"]
        res["sound"] = True
        res["ok"] = want == 5 or res["toneDetected"] == want
        res["check"] = "latin(prompt pinyin)+f0"
        res["reason"] = None if res["ok"] else res["reason"]
    return res


def syll_target(syllable: str, final: str, tone: int) -> tuple[float, dict | None]:
    """Panjang bagian bersuara (detik): median rujukan ChineseFor.Us suku kata nada 1 (bunyi akhir tanpa awalan: rujukan
    akhiran), dibatasi 0,50-0,85; tanpa rujukan SYLL_DEFAULT_VOICED."""
    try:
        spec = r3.load_ref()
        s = r3.ref_syllable(spec, syllable, 1) or r3.ref_syllable(spec, syllable.replace("ü", "v"), 1)
        if s is None and syllable == final:
            s = r3.ref_final(spec, final)
    except Exception as e:  # noqa: BLE001
        log(f"[syll] rujukan tidak terbaca: {e}")
        s = None
    if s and s.get("voiced"):
        return min(sh.TARGET_MAX, max(sh.TARGET_MIN, float(s["voiced"]))), {"n": s["n"], "voiced": s["voiced"], "dur": s["dur"]}
    return SYLL_DEFAULT_VOICED, None


# Lambang akhiran gabungan misaki (satu lambang) -> urutan bopomofo terurai (variasi dasar SYLL_CHECK 6).
SYLL_DECOMP = {"压": "ㄧㄚ", "言": "ㄧㄢ", "阳": "ㄧㄤ", "要": "ㄧㄠ", "阴": "ㄧㄣ", "应": "ㄧㄥ", "用": "ㄩㄥ", "又": "ㄧㄡ",
               "中": "ㄨㄥ", "穵": "ㄨㄚ", "外": "ㄨㄞ", "万": "ㄨㄢ", "王": "ㄨㄤ", "为": "ㄨㄟ", "文": "ㄨㄣ", "瓮": "ㄨㄥ",
               "我": "ㄨㄛ", "元": "ㄩㄢ", "云": "ㄩㄣ", "月": "ㄩㄝ"}


def syll_new_bases(tts, it: dict, base_syllable: str) -> list[tuple[str, object]]:
    """Dasar tambahan (SYLL_CHECK 6, dicoba lebih dulu untuk item yang gagal): P3 mengucapkan suku kata yang sama dengan
    nada lain (huruf contoh paling umum bernada 2/4 bila G2P-nya = fonem suku kata itu, lalu fonem nada 4 / nada 2) --
    nadanya kemudian didatarkan ke nada 1 (metode A), warna bunyinya dari ucapan yang lebih wajar; dan akhiran gabungan
    misaki yang ditulis terurai (mis. ㄏ王 -> ㄏㄨㄤ)."""
    ps = syl.misaki_phonemes(base_syllable, 1)
    seg = ps[:-1]
    out: list[tuple[str, object]] = []
    chars = [c for c in [it["hanzi"]] if c]
    try:
        chars += [c for c in syll_examples().ranked(base_syllable) if c not in chars]
    except Exception as e:  # noqa: BLE001
        log(f"[syll] huruf untuk {base_syllable} tidak terbaca: {e}")
    used = 0
    for ch in chars[:6]:
        t = syl.reading_tone(ch, base_syllable)
        if t not in (2, 4) or used >= 2:
            continue
        try:
            g = tts().g2p(ch)
        except Exception:  # noqa: BLE001
            g = None
        log(f"[syll] {it['audioId']}: huruf {ch} (nada {t}) -> {g!r} ({'dipakai' if g == f'{seg}{t}' else 'tidak dipakai'})")
        if g == f"{seg}{t}":
            out.append((f"huruf {ch} (nada {t}), speed 1.0", lambda w, ch=ch: tts().synth(ch, 1.0, w)))
            used += 1
    out.append((f"fonem {seg}4, speed 1.0", lambda w: tts().synth_ps(f"{seg}4", 1.0, w)))
    dec = "".join(SYLL_DECOMP.get(c, c) for c in seg)
    if dec != seg:
        out.append((f"fonem terurai {dec}1, speed 1.0", lambda w: tts().synth_ps(f"{dec}1", 1.0, w)))
        out.append((f"fonem terurai {dec}4, speed 1.0", lambda w: tts().synth_ps(f"{dec}4", 1.0, w)))
    out.append((f"fonem {seg}2, speed 1.0", lambda w: tts().synth_ps(f"{seg}2", 1.0, w)))
    return out


SYLL_OBSTRUENT = {"b", "p", "f", "d", "t", "g", "k", "h", "j", "q", "x", "zh", "ch", "sh", "z", "c", "s"}
SYLL_PLACE = [{"b", "p", "f"}, {"d", "t"}, {"g", "k", "h"}, {"j", "q", "x"}, {"zh", "ch", "sh"}, {"z", "c", "s"}]
SYLL_SPLICE_DONORS = 2  # donor paling banyak per jenis sambungan
SYLL_SONORANT = {"m", "n", "l", "r"}
SYLL_SONORANT_DONORS = {"m": {"n", "l"}, "n": {"m", "l"}, "l": {"n", "m"}, "r": {"zh", "sh", "ch"}}
_OLD_MANIFEST: list = []


def syll_free_passed(out: Path) -> dict[str, dict]:
    """Suku kata tabel di manifest LAMA (folder keluaran) yang lolos transkripsi bebas Whisper (bukan paraformer/pilihan
    paksa) dan filenya ada: suku kata -> entri. Dipakai sebagai donor sambungan (syll_splice_bases)."""
    if not _OLD_MANIFEST:
        try:
            files = json.loads((out / "manifest.json").read_text(encoding="utf-8")).get("files", {})
        except Exception:  # noqa: BLE001
            files = {}
        donors = {}
        for a, f in files.items():
            c = str(f.get("check"))
            if (a.startswith(SYLL_PREFIX) and f.get("ok") and "paraformer" not in c and "forced" not in c
                    and (out / f["path"]).exists() and f.get("syllable", {}).get("syllable")):
                donors[f["syllable"]["syllable"]] = f
        _OLD_MANIFEST.append(donors)
    return _OLD_MANIFEST[0]


def syll_splice_bases(tts, it: dict, base_syllable: str, ini: str, fin: str, out: Path, tmp: Path) -> list[tuple[str, object]]:
    """Dasar sambungan (SYLL_CHECK 7), hanya untuk awalan letupan/desis (bagian konsonan terpisah dari bagian bersuara):
    (1) konsonan P3 suku kata ini + bagian bersuara (akhiran) suku kata lain berakhiran sama dan awalan setempat
        (mis. huang = h + "uang" dari guang) yang lolos transkripsi bebas Whisper;
    (2) konsonan dari suku kata lain berawalan sama yang lolos (mis. c dari cuo) + bagian bersuara P3 suku kata ini.
    Semua bagian suara P3 (Kokoro) yang sama; dasar P3 = fonem misaki nada 1, dinormalkan dulu supaya kenyaringan setara."""
    if ini not in SYLL_OBSTRUENT and ini not in SYLL_SONORANT:
        return []
    donors = syll_free_passed(out)
    ps = syl.misaki_phonemes(base_syllable, 1)
    place = next((g for g in SYLL_PLACE if ini in g), {ini})

    def own_base():
        raw, mp3 = tmp / "splice-own.wav", tmp / "splice-own.mp3"
        if not mp3.exists():
            tts().synth_ps(ps, 1.0, raw)
            ms.normalize(raw, mp3, tmp)
        return sh.load_mono(mp3)

    if ini in SYLL_SONORANT:
        # m n l r: bunyi awal bersuara -> batas ke vokal dicari (sh.sonorant_boundary); hanya akhiran yang diganti
        pool = SYLL_SONORANT_DONORS[ini]
        rh = sorted(d for d, f in donors.items() if f["syllable"].get("final") == fin and d != base_syllable
                    and f["syllable"].get("initial") in pool)[:SYLL_SPLICE_DONORS]
        outs: list[tuple[str, object]] = []
        for d in rh:
            def mk(w: Path, d=d):
                own = own_base()
                dx = sh.load_mono(out / donors[d]["path"])
                tv = (sh.sonorant_boundary(dx) if donors[d]["syllable"]["initial"] in SYLL_SONORANT
                      else sh.measure(dx)["voicedStart"] + 0.02)
                sh.write_wav(w, sh.splice_at(own, sh.sonorant_boundary(own), dx, tv))
            outs.append((f"sambungan: awal {ini} P3 ({ps}) + akhiran dari {d} (lolos Whisper)", mk))
        return outs
    rounded = lambda f: f[0] in "uoü" or f in ("ong", "iong")  # noqa: E731
    rhyme = sorted((d for d, f in donors.items() if f["syllable"].get("final") == fin and d != base_syllable
                    and f["syllable"].get("initial") in place - {ini}), key=lambda d: (d,))
    rhyme = rhyme[:SYLL_SPLICE_DONORS]
    onset = [d for d, f in donors.items() if f["syllable"].get("initial") == ini and d != base_syllable]
    onset.sort(key=lambda d: (donors[d]["syllable"]["final"][:1] != fin[:1], rounded(donors[d]["syllable"]["final"]) != rounded(fin), d))
    onset = onset[:SYLL_SPLICE_DONORS]
    outl: list[tuple[str, object]] = []
    for d in rhyme:
        def mk(w: Path, d=d):
            sh.write_wav(w, sh.splice_cv(own_base(), sh.load_mono(out / donors[d]["path"])))
        outl.append((f"sambungan: konsonan {ini} P3 ({ps}) + akhiran dari {d} (lolos Whisper)", mk))
    for d in onset:
        def mk(w: Path, d=d):
            sh.write_wav(w, sh.splice_cv(sh.load_mono(out / donors[d]["path"]), own_base()))
        outl.append((f"sambungan: konsonan {ini} dari {d} (lolos Whisper) + akhiran P3 ({ps})", mk))
    return outl


_WORDS: list = []
SYLL_WORDS = 2  # kata paling banyak per posisi


def syll_word_list() -> list[tuple[int, str]]:
    """Kata dua huruf dari kamus jieba (frekuensi terbesar dulu, 80 000 teratas)."""
    if not _WORDS:
        import jieba

        ws = []
        with open(Path(jieba.__file__).parent / "dict.txt", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 2 and len(parts[0]) == 2 and all("\u4e00" <= c <= "\u9fff" for c in parts[0]):
                    ws.append((int(parts[1]), parts[0]))
        ws.sort(key=lambda t: (-t[0], t[1]))
        _WORDS.append(ws[:80000])
    return _WORDS[0]


def syll_word_bases(tts, it: dict, base_syllable: str, ini: str) -> list[tuple[str, object]]:
    """Dasar dari kata dua huruf (SYLL_CHECK 8): P3 mengucapkan kata umum yang memuat suku kata ini (bacaan dalam kata
    menurut pypinyin; nada 3 hanya bila kurang), lalu suku kata itu dipotong di celah tak bersuara antar-suku kata
    (sh.cut_word): posisi 1 bila suku kata ke-2 berawalan letupan/desis, posisi 2 bila suku kata ini berawalan
    letupan/desis. Dalam kata, P3 mengucapkan bunyi lebih wajar daripada suku kata tunggal; nadanya lalu didatarkan."""
    from pypinyin import Style, pinyin

    ps = syl.misaki_phonemes(base_syllable, 1)
    seg = ps[:-1]
    found: dict[int, list] = {0: [], 1: []}
    for f, w in syll_word_list():
        if all(len(v) >= SYLL_WORDS for v in found.values()):
            break
        if not any(base_syllable in char_syllables(c) for c in w):
            continue
        try:
            r = [syl.split_tone(x[0]) for x in pinyin(w, style=Style.TONE)]
        except Exception:  # noqa: BLE001
            continue
        for pos in (0, 1):
            s_, t = r[pos]
            if s_ != base_syllable or len(found[pos]) >= 2 * SYLL_WORDS:
                continue
            d = syl.decompose(r[1][0]) if pos == 0 else (ini, "")
            if d is None or d[0] not in SYLL_OBSTRUENT:
                continue
            found[pos].append((t == 3, -f, w, t))
    out: list[tuple[str, object]] = []
    for pos in (1, 0):
        n_ok = 0
        for _, _, w, t in sorted(found[pos]):
            if n_ok >= SYLL_WORDS:
                break
            try:
                g = re.sub(r"\s", "", tts().g2p(w))
            except Exception:  # noqa: BLE001
                g = ""
            ok = bool(re.match(re.escape(seg) + r"\d", g)) if pos == 0 else bool(re.search(re.escape(seg) + r"\d$", g))
            log(f"[syll] {it['audioId']}: kata {w} (suku kata {pos + 1}, nada {t}) -> {g!r} ({'dipakai' if ok else 'tidak dipakai'})")
            if not ok:
                continue
            n_ok += 1

            def mk(wav: Path, w=w, pos=pos):
                r_ = wav.with_suffix(".word.wav")
                tts().synth(w, 1.0, r_)
                sh.write_wav(wav, sh.cut_word(sh.load_mono(r_), sh.SR, pos))
            out.append((f"kata {w} -> suku kata {pos + 1} (nada {t})", mk))
    return out


def syll_head_bases(tts, it: dict, base_syllable: str, ini: str) -> list[tuple[str, object]]:
    """Suku kata tanpa awalan (a, o, e, en, ...): awal bagian bersuara (40 ms) dibuang (sh.trim_head), karena P3 kadang
    memulai vokal dengan luncuran yang terdengar seperti w/l (a -> lai, en -> wen)."""
    if ini != "":
        return []
    ps = syl.misaki_phonemes(base_syllable, 1)
    outl: list[tuple[str, object]] = []
    for p_ in (ps, ps[:-1] + "4"):
        def mk(w: Path, p_=p_):
            r = w.with_suffix(".head.wav")
            tts().synth_ps(p_, 1.0, r)
            sh.write_wav(w, sh.trim_head(sh.load_mono(r), sh.SR))
        outl.append((f"fonem {p_}, speed 1.0 + awal vokal dipotong 40 ms", mk))
    return outl


def syll_bases(tts, it: dict, base_syllable: str) -> list[tuple[str, object]]:
    """Dasar P3 nada 1 untuk satu suku kata: fonem misaki langsung, huruf bernada 1 (G2P = fonem), bingkai, kecepatan lain."""
    ps = syl.misaki_phonemes(base_syllable, 1)
    chars = [c for c in [it["hanzi"]] if c and syl.reading_tone(c, base_syllable) == 1]
    try:
        chars += [c for c in syll_examples().ranked(base_syllable, tone=1) if c not in chars][:SYLL_ALT_CHARS]
    except Exception as e:  # noqa: BLE001
        log(f"[syll] huruf bernada 1 untuk {base_syllable} tidak terbaca: {e}")

    def frame_ps(wav: Path):
        f = wav.with_suffix(".frame.wav")
        tts().synth_ps(f"{ps}, {ps}.", 1.0, f)
        first_segment(f, wav)

    def middle_ps(wav: Path):
        f = wav.with_suffix(".frame.wav")
        tts().synth_ps(f"{ps}, {ps}, {ps}.", 1.0, f)
        middle_by_valleys(f, wav)

    bases: list[tuple[str, object]] = [(f"fonem {ps}, speed 1.0", lambda w: tts().synth_ps(ps, 1.0, w))]
    for ch in chars:
        try:
            g = tts().g2p(ch)
        except Exception:  # noqa: BLE001
            g = None
        log(f"[syll] {it['audioId']}: huruf {ch} -> {g!r} ({'dipakai' if g == ps else 'tidak dipakai'}; fonem {ps})")
        if g == ps:
            bases.append((f"huruf {ch}, speed 1.0", lambda w, ch=ch: tts().synth(ch, 1.0, w)))
    for ch in chars:  # bingkai huruf bernada 1 (G2P sama dengan fonem): "X，X。" -> pertama, "X，X，X。" -> tengah
        if (f"huruf {ch}, speed 1.0", None) and any(b[0] == f"huruf {ch}, speed 1.0" for b in bases):
            def frame_h(wav: Path, ch=ch):
                f = wav.with_suffix(".frame.wav")
                tts().synth(f"{ch}，{ch}。", 1.0, f)
                first_segment(f, wav)

            def mid_h(wav: Path, ch=ch):
                f = wav.with_suffix(".frame.wav")
                tts().synth(f"{ch}，{ch}，{ch}。", 1.0, f)
                middle_by_valleys(f, wav)

            bases += [(f"bingkai {ch}，{ch}。 -> pertama", frame_h), (f"bingkai {ch}，{ch}，{ch}。 -> tengah", mid_h)]
    bases += [(f"fonem {ps}, speed 0.95", lambda w: tts().synth_ps(ps, 0.95, w)),
              (f"bingkai fonem '{ps}, {ps}.' -> pertama", frame_ps),
              (f"fonem {ps}, speed 0.85", lambda w: tts().synth_ps(ps, 0.85, w)),
              (f"bingkai fonem '{ps}, {ps}, {ps}.' -> tengah", middle_ps),
              (f"fonem {ps}, speed 1.1", lambda w: tts().synth_ps(ps, 1.1, w)),
              (f"fonem '{ps}.'", lambda w: tts().synth_ps(f"{ps}.", 1.0, w)),
              (f"fonem {ps}, speed 1.25", lambda w: tts().synth_ps(ps, 1.25, w)),
              (f"fonem {ps}, speed 0.7", lambda w: tts().synth_ps(ps, 0.7, w))]
    return bases


def verdict_fields(res: dict, ok: bool, checks: dict) -> dict:
    """Kolom manifest aturan dua pengecek. verdict hanya bila file lolos ukur (nada 1, LUFS, tanpa klik) dan hanya Whisper
    + Paraformer (+ pilihan paksa) yang gagal; checkerWeak = diputar situs dengan tanda."""
    out: dict = {}
    if res.get("checkers"):
        out["checkers"] = res["checkers"]
    only_checkers = not ok and all(v for k, v in checks.items() if k != "whisper")
    if ok:
        out["verdict"] = "ok"
    elif only_checkers and res.get("verdict"):
        out["verdict"] = res["verdict"]
        if res["verdict"] == "checkerWeak":
            out["checkerWeak"] = True
    return out


def make_syllable(it, out, tmp, checker, tts, spk_ref, entry, log_res, no_splice: bool = False) -> dict | None:
    """Suku kata nada 1 (py-s-*, dan bunyi akhir SYLL_FINALS): lihat SYLL_PREFIX. Dasar P3 -> (bagian bersuara diatur ke
    sasaran dengan shape.stretch_vowel; nada didatarkan bila nada 1 tidak datar, metode A) -> ukur (satu suku kata, tanpa klik,
    nada 1 datar menurut tonecheck, -16 LUFS +-1) -> Whisper hanya untuk yang lolos ukur. Dipakai kandidat pertama yang lolos
    semua; bila tidak ada, yang terbaik disimpan (ok: false -> audio-issues.json). no_splice: tanpa dasar sambungan."""
    aid = it["audioId"]
    base_syllable = it.get("syllable") or syl.split_tone(it["pinyin"])[0]
    ini = it.get("initial") if it.get("initial") is not None else (syl.decompose(base_syllable) or ("", ""))[0]
    fin = it.get("final") or (syl.decompose(base_syllable) or ("", ""))[1]
    target, ref = syll_target(base_syllable, fin, 1)
    check_item = {"audioId": aid, "hanzi": it["hanzi"] or "字", "pinyin": syl.with_tone(base_syllable, 1)}
    flat_st = spk_ref[1] - 0.5
    t0 = time.monotonic()
    best, n_cands, n_whisper = None, 0, 0
    all_cands: list[dict] = []

    def evaluate(label: str, mp3: Path, flat: bool, stretched: bool, info: dict | None, m0: dict) -> dict | None:
        nonlocal n_whisper, n_cands
        z = sh.load_mono(mp3)
        mm = sh.measure(z)
        lufs = ms.file_lufs(mp3)
        try:
            detected, _ = tc.classify(tc.clean_semitones(tc.extract_f0(mp3)), checker.ref)
        except Exception:  # noqa: BLE001
            detected = 0
        n_cands += 1
        # Gerbang keras: nada 1 datar, -16 LUFS +-1, tanpa klik, Whisper. "single" (satu puncak kenyaringan) hanya penentu urutan:
        # letupan b p d t g k sering terhitung dua puncak walau bunyinya satu suku kata.
        checks = {"noClick": not sh.clicks(z), "tone1": detected == 1, "lufs": abs(lufs - ms.LUFS) <= 1.0}
        cand = {"label": label, "mp3": mp3, "m": mm, "m0": m0, "info": info, "flat": flat, "stretched": stretched,
                "checks": checks, "lufs": lufs, "res": None, "single": sh.single_syllable(mm),
                "durOk": abs((mm.get("voicedSec") or 0) - target) <= sh.TARGET_TOL}
        log(f"[syll] {aid} {label}: {checks} bersuara {mm.get('voicedSec')} s (target {target}), total {mm.get('fileSec')}, "
            f"LUFS {lufs:.1f}, satu suku kata {cand['single']} (puncak {mm.get('peaks')}), rentang F0 {mm.get('rangeSt')} st")
        if all(checks.values()) and n_whisper < SYLL_MAX_WHISPER and time.monotonic() - t0 < SYLL_ITEM_SEC:
            n_whisper += 1
            res = check_syllable(checker, mp3, check_item, tmp, n_whisper <= SYLL_LATIN_MAX)
            cand["res"] = res
            cand["checks"] = {**checks, "whisper": bool(res["sound"])}
            log_res(aid, check_item, label, res)
        all_cands.append(cand)
        return cand

    def rank(c: dict) -> tuple:
        ch = c["checks"]
        return (all(ch.values()) and "whisper" in ch, VERDICT_RANK.get((c["res"] or {}).get("verdict"), 0),
                sum(bool(v) for v in ch.values()), c["single"], c["durOk"], not c["flat"],
                c["stretched"])

    def done() -> bool:
        return bool(best and best["checks"].get("whisper") and all(best["checks"].values()))

    new_bases = []
    for fn in (lambda: syll_word_bases(tts, it, base_syllable, ini),
               lambda: [] if no_splice else syll_splice_bases(tts, it, base_syllable, ini, fin, out, tmp),
               lambda: syll_head_bases(tts, it, base_syllable, ini), lambda: syll_new_bases(tts, it, base_syllable)):
        try:
            new_bases += fn()
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            log(f"[syll] {aid}: dasar tambahan gagal: {type(e).__name__}: {e}")
    if no_splice:  # tanpa dasar sambungan (juga yang berlabel "sambungan" dari jalur lain)
        new_bases = [b for b in new_bases if not b[0].startswith("sambungan")]
    n_new = len(new_bases)
    all_bases = new_bases + syll_bases(tts, it, base_syllable)
    if no_splice:
        all_bases = [b for b in all_bases if not b[0].startswith("sambungan")]
    for n, (label, make) in enumerate(all_bases, start=1):
        if done() or n_whisper >= SYLL_MAX_WHISPER or time.monotonic() - t0 > SYLL_ITEM_SEC:
            break
        raw, base = tmp / f"sbase{n}.wav", tmp / f"sbase{n}.mp3"
        try:
            make(raw)
            ms.normalize(raw, base, tmp)
            x = sh.load_mono(base)
            m0 = sh.measure(x)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            log(f"[syll] {aid} dasar {label} gagal: {type(e).__name__}: {e}")
            continue
        if m0.get("voicedSec", 0) < MIN_BASE_VOICED:
            log(f"[syll] {aid} dasar {label}: bagian bersuara {m0.get('voicedSec')} s terlalu pendek")
            continue
        # Variasi (versi 5, dicoba lebih dulu): vokal akhir tunggal -> ekor luncuran dipotong (sh.drift_keep / trim_tail);
        # konsonan desis/afrikat -> dikeraskan; semua -> regangan tanpa ekor (hold). Lalu cara lama: panjang bersuara
        # sasaran penuh, alami (tanpa diregang), setengah jalan (regangan besar bisa membuat Whisper salah dengar, mis.
        # n -> ng). Tiap variasi: nada asli dulu, nada 1 didatarkan (metode A) bila bukan nada 1.
        mono, fric = fin in SYLL_MONO_END, ini in SYLL_FRIC
        hold = SYLL_HOLD_NASAL if fin.endswith(("n", "ng")) else SYLL_HOLD
        keep = None
        if mono:
            try:
                keep = sh.drift_keep(x, sh.SR)
            except Exception as e:  # noqa: BLE001
                log(f"[syll] {aid} {label}: drift_keep gagal: {type(e).__name__}: {e}")
            keep = round(keep or SYLL_TRIM_KEEP, 2)
        # (jenis, panjang bersuara sasaran | None = alami, fraksi simpan, hold, keraskan konsonan, keterangan)
        variants: list[tuple] = []
        if mono:
            variants.append(("t", target, keep, SYLL_HOLD, False, f" + ekor vokal dipotong ({keep}) + vokal diregang tanpa ekor"))
        if mono and fric:
            variants.append(("tb", target, keep, SYLL_HOLD, True,
                             f" + konsonan dikeraskan {SYLL_BOOST_DB:g} dB + ekor vokal dipotong ({keep}) + vokal diregang tanpa ekor"))
        if fric:
            variants.append(("b", target, None, hold, True, f" + konsonan dikeraskan {SYLL_BOOST_DB:g} dB + vokal diregang tanpa ekor"))
        variants.append(("g", target, None, hold, False, " + vokal diregang tanpa ekor"))
        variants += [("s", target, None, 0.0, False, " + panjang bersuara diatur"), ("n", None, None, 0.0, False, ""),
                     ("h", (m0["voicedSec"] + target) / 2, None, 0.0, False, " + panjang bersuara setengah jalan")]
        if label.startswith("sambungan"):  # akhiran/konsonan dari file yang lolos: sambungan apa adanya dulu
            variants = [v for v in variants if v[0] == "n"] + [v for v in variants if v[0] in ("s", "g")]
        elif n <= n_new:  # dasar tambahan: variasi utama (pertama) + regangan biasa + alami saja (waktu Whisper terbatas)
            variants = [variants[0]] + [v for v in variants[1:] if v[0] in ("s", "n")]
        for kind, tgt, vkeep, vhold, boost, suffix in variants:
            if kind == "h" and (abs(tgt - target) <= 0.03 or abs(tgt - m0["voicedSec"]) <= 0.05):
                continue
            if kind == "n" and abs(m0["voicedSec"] - target) <= 0.03:
                continue
            tone_ok_plain = None
            for flat in (False, True):
                if done() or n_whisper >= SYLL_MAX_WHISPER or time.monotonic() - t0 > SYLL_ITEM_SEC:
                    break
                if flat and tone_ok_plain is not False:
                    continue  # metode A hanya bila versi tanpa datar bukan nada 1
                tag = f"{kind}{'f' if flat else ''}"
                mp3, info = base, None
                if kind != "n" or flat:
                    wav, mp3 = tmp / f"s{n}{tag}.wav", tmp / f"s{n}{tag}.mp3"
                    try:
                        y0 = x
                        if vkeep is not None:
                            y0 = sh.trim_tail(y0, sh.SR, vkeep)
                        if boost:
                            y0 = sh.boost_consonant(y0, sh.SR, SYLL_BOOST_DB)
                        want = tgt if tgt is not None else m0["voicedSec"]
                        y, info = sh.stretch_vowel(y0, sh.SR, ini, want, flat_st if flat else None, hold=vhold)
                        sh.write_wav(wav, y)
                        ms.normalize(wav, mp3, tmp)
                    except Exception as e:  # noqa: BLE001
                        log(f"[syll] {aid} {label} ({tag}) gagal diatur: {type(e).__name__}: {e}")
                        tone_ok_plain = tone_ok_plain if flat else None
                        continue
                v = f"{label}{suffix}{' + metode A (nada 1 didatarkan)' if flat else ''}"
                try:
                    cand = evaluate(v, mp3, flat, kind != "n", info, m0)
                except Exception as e:  # noqa: BLE001
                    traceback.print_exc()
                    log(f"[syll] {aid} {v} gagal dicek: {type(e).__name__}: {e}")
                    continue
                if not flat:
                    tone_ok_plain = cand["checks"]["tone1"]
                if best is None or rank(cand) > rank(best):
                    best = cand
    # Pilihan paksa Whisper (gate "forced"): hanya bila transkripsi bebas gagal pada SEMUA kandidat; dinilai kandidat yang
    # lolos ukur (nada 1, LUFS, tanpa klik) dan sudah gagal transkripsi bebas, urut seperti dibuat.
    if not done():
        pool = [c for c in all_cands if c["res"] is not None and not c["res"]["sound"]
                and all(v for k, v in c["checks"].items() if k != "whisper")]
        t1 = time.monotonic()
        for c in pool[:SYLL_FORCED_MAX]:
            if time.monotonic() - t1 > SYLL_FORCED_SEC:
                log(f"[forced] {aid}: batas waktu tahap pilihan paksa")
                break
            try:
                r = forced_check(checker, c["mp3"], c["res"], base_syllable)
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                log(f"[forced] {aid} {c['label']} gagal: {type(e).__name__}: {e}")
                continue
            c["res"] = r
            if r.get("gate") == "forced":
                c["checks"] = {**c["checks"], "whisper": True}
                log_res(aid, check_item, c["label"] + " (pilihan paksa)", r)
                best = c
                break
    if best is None:
        log(f"[syll] {aid}: tidak ada dasar yang bisa dibuat")
        return None
    if best["res"] is None:  # tidak ada yang lolos ukur: Whisper hanya untuk mencatat alasan pada yang terbaik
        res = check_syllable(checker, best["mp3"], check_item, tmp, True)
        best["res"] = res
        best["checks"] = {**best["checks"], "whisper": bool(res["sound"])}
        log_res(aid, check_item, best["label"], res)
    rel = f"{aid}.mp3"
    (out / rel).write_bytes(best["mp3"].read_bytes())
    ok = all(best["checks"].values())
    failed = [k for k, v in best["checks"].items() if not v]
    e = entry(best["res"], rel, n_cands, best["label"], check_item)
    e.update(verdict_fields(best["res"], ok, best["checks"]))
    mm, m0 = best["m"], best["m0"]
    e.update({
        "hanzi": it["hanzi"], "pinyin": it["pinyin"], "ok": ok, "syllVersion": SYLL_VERSION, "syllCheck": SYLL_CHECK,
        "pitchSource": "standard" if best["flat"] else None, "toneTarget": 1,
        "gate": best["res"].get("gate") or ("latin" if "latin(" in str(best["res"].get("check")) else None),
        "reason": None if ok else ("; ".join([best["res"]["reason"] or ""] + [f"cek suku kata gagal: {', '.join(failed)}"])).strip("; "),
        "syllable": {
            "syllable": base_syllable, "initial": ini, "final": fin, "targetVoiced": round(target, 3), "ref": ref,
            "singleSyllable": best["single"],
            "voicedSec": mm.get("voicedSec"), "baseVoicedSec": m0.get("voicedSec"), "durationOk": best["durOk"],
            "lufs": round(best["lufs"], 2), "checks": best["checks"], "peaks": mm.get("peaks"), "rangeSt": mm.get("rangeSt"),
            "candidates": n_cands, "whisperChecks": n_whisper,
        },
    })
    log(f"[syll] {aid}: dipilih {best['label']} ({'LOLOS' if ok else 'gagal: ' + ', '.join(failed)})")
    return json.loads(json.dumps(e, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def verdict_rank(e: dict | None) -> int:
    """ok 3 > checkerWeak 2 > suspect 1 > selain itu (gagal ukur / tidak ada) 0."""
    if not e:
        return 0
    return 3 if e.get("ok") else VERDICT_RANK.get(e.get("verdict"), 0)


def recheck_syllable(it: dict, out: Path, tmp: Path, checker, f: dict, log_res) -> dict:
    """Cek ulang file suku kata yang ADA (tanpa sintesis, file tidak diubah) dengan aturan dua pengecek (SYLL_CHECK 9).
    Mengembalikan entri manifest baru: ok bila Whisper/Paraformer lolos; selain itu verdict suspect / checkerWeak."""
    base = it.get("syllable") or syl.split_tone(it["pinyin"])[0]
    check_item = {"audioId": it["audioId"], "hanzi": it["hanzi"] or "字", "pinyin": syl.with_tone(base, 1)}
    cur = tmp / "existing.mp3"
    cur.write_bytes((out / f["path"]).read_bytes())
    res = check_syllable(checker, cur, check_item, tmp, False)
    log_res(it["audioId"], check_item, "cek ulang (aturan dua pengecek)", res)
    checks = dict((f.get("syllable") or {}).get("checks") or {})
    others_ok = bool(checks) and all(v for k, v in checks.items() if k != "whisper")
    e = {**f, "syllCheck": SYLL_CHECK, "transcript": res["transcript"]}
    e.pop("checkerWeak", None)
    e.pop("verdict", None)
    e.pop("checkers", None)
    ok = bool(others_ok and res["sound"] and res["ok"])
    if res["sound"] and others_ok:
        checks["whisper"] = True
        e["syllable"] = {**(e.get("syllable") or {}), "checks": checks}
        e.update({"sound": True, "ok": ok, "check": res["check"], "gate": res.get("gate"),
                  "reason": None if ok else res["reason"]})
    e.update(verdict_fields(res, ok, checks))
    return e


def merge_parts(part_dir: Path, out: Path, items: list[dict], old_files: dict):
    """Gabungkan part-*.json dari semua shard; mp3 shard disalin ke folder keluaran."""
    files: dict[str, dict] = {}
    pending: list[str] = []
    ref = None
    pitch_ref = None
    parts = sorted(part_dir.glob("part-*.json"))
    for p in parts:
        doc = json.loads(p.read_text(encoding="utf-8"))
        for aid, f in doc["files"].items():
            src = part_dir / f["path"]
            if src.exists() and (not (out / f["path"]).exists() or (out / f["path"]).read_bytes() != src.read_bytes()):
                (out / f["path"]).write_bytes(src.read_bytes())
            files[aid] = f
        pending += doc["pending"]
        ref = ref or doc.get("ref")
        if doc.get("pitchRef") and not (pitch_ref and pitch_ref.get("commit")):
            pitch_ref = doc["pitchRef"]
    log(f"[basics] gabung {len(parts)} shard: {len(files)} file, {len(pending)} tertunda")
    for it in items:  # item tanpa hasil shard (mis. shard gagal) -> tetap file lama, dicoba lagi nanti
        aid = it["audioId"]
        if aid not in files and aid not in pending:
            pending.append(aid)
            if aid in old_files and (out / old_files[aid]["path"]).exists():
                files[aid] = old_files[aid]
    order = [it["audioId"] for it in items]
    files = {aid: files[aid] for aid in order if aid in files}
    pending = [aid for aid in order if aid in pending]
    return files, pending, (tuple(ref) if ref else None), pitch_ref


def pitch_summary(files: dict, pitch_ref: dict | None, old: dict | None) -> dict:
    """Ringkasan metode A di manifest: sumber kontur nada + jumlah file per pitchSource."""
    ref = pitch_ref or (old or {}).get("reference")
    counts = {"audio-cmn": 0, "standard": 0}
    for f in files.values():
        if f.get("pitchSource") in counts:
            counts[f["pitchSource"]] += 1
    return {"method": ("metode A: kontur F0 rekaman asli (audio-cmn) atau kontur baku, dipetakan ke rentang F0 P3, "
                       "durasi P3 tetap; PSOLA praat-parselmouth 0.4.5 (scripts/tts-basics/pitch.py)"),
            "pitchVersion": PITCH_VERSION, "reference": ref, "counts": counts,
            "notFixed": sum(1 for f in files.values() if f.get("pitchVersion") and not f.get("ok"))}


def syll_gate_summary(files: dict) -> dict:
    """Stage C: file baru (py-s-* + 7 bunyi akhir) per cara lolos. freeWhisper = transkripsi bebas Whisper (check0b);
    latin = transkripsi bebas Whisper berhuruf Latin dengan prompt pinyin lain (latin_syllable_ok, putaran awal);
    paraformer = pengecek kedua (setiap kali Whisper gagal; keduanya gagal -> checkerWeak / suspect, checkers.py); forced = pilihan paksa Whisper
    (ForcedChoice, hanya setelah transkripsi bebas gagal)."""
    new = {a: f for a, f in files.items() if a.startswith(SYLL_PREFIX) or a in SYLL_FINALS}
    ok = [f for f in new.values() if f.get("ok")]
    for f in ok:  # file lolos dari putaran sebelum ada kolom gate: cara lolos dari kolom check
        if not f.get("gate"):
            c = str(f.get("check"))
            f["gate"] = ("paraformer" if "paraformer" in c else "forced" if "forced" in c else "latin" if "latin(" in c
                         else "whisper")
    by = {g: sum(1 for f in ok if f.get("gate") == g) for g in ("whisper", "latin", "paraformer", "forced")}
    by["other"] = len(ok) - sum(by.values())
    return {"total": len(new), "passed": len(ok), "freeWhisper": by["whisper"] + by["latin"], "byGate": by,
            "checkerWeak": sorted(a for a, f in new.items() if f.get("checkerWeak")),
            "suspect": sorted(a for a, f in new.items() if f.get("verdict") == "suspect" and not f.get("ok")),
            "failed": sorted(a for a, f in new.items() if not f.get("ok"))}


def finalize(args, items, voice, old, result):
    files, pending, ref, pitch_ref = result
    out = Path(args.out)
    manifest_path = out / "manifest.json"
    # Item yang tidak ada lagi di daftar (mis. file lama sebelum pemasangan ronde 5; masih dirujuk halaman uji dengar):
    # entri dan filenya dipertahankan, tidak dihapus (bukan item: tidak masuk audio-issues.json).
    item_ids = {i["audioId"] for i in items}
    for aid, f in (old or {}).get("files", {}).items():
        if aid not in files and aid not in item_ids and aid not in pending and (out / f["path"]).exists():
            files[aid] = f
    keep = {f["path"] for f in files.values()} | {"manifest.json"}
    for p in out.iterdir():
        if p.name not in keep:
            p.unlink()

    files = {aid: ck.enforce_owner_list(aid, f) for aid, f in files.items()}  # daftar pemilik: checkerWeak tidak boleh
    for aid, day in OWNER_APPROVED.items():  # persetujuan telinga pemilik (lihat OWNER_APPROVED)
        if aid in files:
            files[aid] = {**files[aid], "ownerApproved": day}
    passed = sum(1 for a, f in files.items() if f["ok"] and a in item_ids)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    unchanged = (old is not None and old.get("files") == files and old.get("scriptVersion") == SCRIPT_VERSION
                 and old.get("pending", []) == pending)
    lo, hi = ref or tuple((old or {}).get("toneCheck", {}).get("refSemitones", tc.DEFAULT_REF))
    # kunci tingkat atas dari alat lain (mis. "tuning" dari tone-fix.yml 4c) dan versinya dipertahankan
    extra = {k: v for k, v in (old or {}).items() if k not in (
        "version", "scriptVersion", "checkVersion", "generatedAt", "voice", "format", "whisper", "toneCheck",
        "pitch", "complete", "pending", "files")}
    # Versi manifest naik bila ada file ronde 4 (task 0c) yang baru masuk (cache-busting klien).
    new_r3 = (any(a.startswith(R3_PREFIXES) and a not in (old or {}).get("files", {}) for a in files)
              or any(a.startswith(B2_PREFIX) and (old or {}).get("files", {}).get(a) != f for a, f in files.items()))
    syll_summary = syll_gate_summary(files)  # juga mengisi kolom gate file lama yang lolos
    # stage C: file suku kata yang dibuat ulang (putaran perbaikan) juga menaikkan versi
    new_syll = any((a.startswith(SYLL_PREFIX) or a in SYLL_FINALS) and (old or {}).get("files", {}).get(a) != f
                   for a, f in files.items())
    manifest = {
        "version": (old or {}).get("version", 1) + (1 if (new_r3 or new_syll) else 0),
        "scriptVersion": SCRIPT_VERSION,
        "checkVersion": CHECK_VERSION,
        "generatedAt": old["generatedAt"] if unchanged else now,
        "voice": {"code": VOICE_CODE, "model": voice["model"], "repoId": voice["repoId"],
                  "modelRevision": voice["modelRevision"], "voiceId": voice["voiceId"], "speed": 1.0,
                  "license": voice["license"]},
        "format": {"codec": "mp3", "channels": 1, "bitrate": ms.BITRATE, "sampleRate": ms.SAMPLE_RATE,
                   "loudnessLUFS": ms.LUFS},
        "whisper": {"model": f"faster-whisper {WHISPER_MODEL}", "passed": passed, "total": len(items),
                    "syllables": syll_summary},
        "toneCheck": {"method": "praat-parselmouth F0, aturan di scripts/tts-basics/tonecheck.py",
                      "refSemitones": [round(lo, 2), round(hi, 2)],
                      "refHz": [round(2 ** (lo / 12)), round(2 ** (hi / 12))]},
        "pitch": pitch_summary(files, pitch_ref, (old or {}).get("pitch")),
        "complete": not pending,
        "pending": pending,
        **extra,
        "files": files,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    by_id = {i["audioId"]: i for i in items}
    issues = [{"audioId": aid, "hanzi": by_id[aid]["hanzi"], "pinyin": by_id[aid]["pinyin"],
               "transcript": f["transcript"], "sound": f.get("sound"), "toneTarget": f.get("toneTarget"),
               "toneDetected": f.get("toneDetected"), "reason": f.get("reason"), "attempts": f["attempts"],
               "pitchNote": f.get("pitchNote"), "file": f["path"],
               **{k: f[k] for k in ("verdict", "checkerWeak", "checkers") if k in f}}
              for aid, f in files.items() if not f["ok"] and aid not in pending and aid in by_id]
    issues += [{"audioId": i["audioId"], "hanzi": i["hanzi"], "pinyin": i["pinyin"], "transcript": None,
                "sound": None, "toneTarget": None, "toneDetected": None, "reason": "tidak ada file (sintesis gagal)",
                "attempts": 3, "file": None}
               for i in items if i["audioId"] not in files and i["audioId"] not in pending]
    issues_doc = {
        "version": 1,
        "note": ("Dibuat oleh scripts/tts-basics/basics.py. File tetap dipakai situs (suara terbaik dari 3 "
                 "percobaan), tetapi belum lolos cek otomatis (Whisper + nada F0); alasan per item."),
        "whisper": manifest["whisper"],
        "pending": pending,
        "items": issues,
    }
    ISSUES.write_text(json.dumps(issues_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log(f"[basics] selesai: lolos {passed}/{len(items)}; {len(issues)} tercatat di audio-issues.json; "
        f"{len(pending)} belum dibuat (batas waktu)")
    gh_out = __import__("os").environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as fh:
            fh.write(f"complete={'true' if not pending else 'false'}\n")


if __name__ == "__main__":
    sys.exit(main())
