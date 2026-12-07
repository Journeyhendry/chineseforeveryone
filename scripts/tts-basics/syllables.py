#!/usr/bin/env python3
"""Task 0c stage C: tabel suku kata baku Hanyu Pinyin -> data/basics/syllables.json.

    python scripts/tts-basics/syllables.py            # tulis data/basics/syllables.json
    python scripts/tts-basics/syllables.py --check    # keluar 1 bila file di repo beda dengan hasil skrip

Daftar bacaan diambil dari pypinyin (`pypinyin.pinyin_dict`, semua bacaan semua huruf, tanda nada dibuang). Tiap bacaan
diurai jadi awalan (23 awalan di basics.json, atau "" bila tanpa awalan) x akhiran (35 akhiran di basics.json) dengan
aturan ejaan Hanyu Pinyin (yi wu yu, you = y+iu, wen = w+un, ju = j+ü, weng = w+ong, ...). Bacaan yang tidak bisa diurai
(seruan m n ng hm hng ê) dan bacaan tak baku dibuang dan dicatat di `excluded`.

Contoh huruf per suku kata: huruf yang bacaan utamanya (pypinyin) suku kata itu dan paling sering menurut kamus jieba
(huruf kata HSK 1 diutamakan; hanya huruf sederhana umum GB 2312 tingkat 1); kosong bila tidak ada huruf yang cukup umum. Hasil tidak memakai waktu/acak: dijalankan dua
kali = byte sama. Versi pypinyin dan jieba dipatok di scripts/tts-basics/requirements.txt dan dicatat di file.

Modul ini juga dipakai scripts/tts-basics/basics.py (audio suku kata nada 1): `decompose`, `misaki_phonemes`, `with_tone`.
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BASICS = ROOT / "data" / "basics" / "basics.json"
WORDS = ROOT / "data" / "hsk1" / "words.json"
OUT = ROOT / "data" / "basics" / "syllables.json"

MIN_COUNT, MAX_COUNT = 395, 415
MIN_FREQ = 100  # huruf contoh harus lebih sering dari ini di kamus jieba (frekuensi mentah)

_NOT_STANDARD = "bacaan tak baku di pypinyin (tidak ada di tabel suku kata baku)"
_INTERJECTION = "seruan (suku kata konsonan tanpa vokal)"
# Bacaan di pypinyin yang bukan suku kata baku.
EXCLUDED_REASON = {
    "m": _INTERJECTION,
    "n": _INTERJECTION,
    "ng": _INTERJECTION,
    "hm": _INTERJECTION,
    "hng": _INTERJECTION,
    "ê": "seruan (akhiran ê berdiri sendiri, bukan salah satu dari 35 akhiran)",
    "yo": "tidak terurai ke 35 akhiran baku (yo = i+o, hanya seruan 哟)",
    "din": _NOT_STANDARD,
    "fiao": _NOT_STANDARD,
    "wong": _NOT_STANDARD,
    "biang": _NOT_STANDARD + " (huruf biáng)",
    "bong": _NOT_STANDARD,
    "nia": _NOT_STANDARD,
    "nun": _NOT_STANDARD,
}

TONE_MARKS = {"̄": 1, "́": 2, "̌": 3, "̀": 4}

# --------------------------------------------------------------------------
# Ejaan: (awalan, akhiran) -> suku kata, atau None bila kombinasi tidak sah
# --------------------------------------------------------------------------

I_FINALS = {"i", "ia", "ie", "iao", "iu", "ian", "in", "iang", "ing", "iong"}
U_FINALS = {"u", "ua", "uo", "uai", "ui", "uan", "un", "uang"}
V_FINALS = {"ü", "üe", "üan", "ün"}
ZERO_FINALS = {"a", "o", "e", "ai", "ei", "ao", "ou", "an", "en", "ang", "eng", "er"}
JQX = {"j", "q", "x"}
Y_SPELL = {"i": "yi", "in": "yin", "ing": "ying", "iu": "you"}


def spell(initial: str, final: str) -> str | None:
    """Ejaan Hanyu Pinyin gabungan awalan + akhiran (ü ditulis u setelah j q x y); None bila tidak sah."""
    if initial == "":
        return final if final in ZERO_FINALS else None
    if initial == "y":
        if final in V_FINALS:
            return "y" + final.replace("ü", "u")
        if final in Y_SPELL:
            return Y_SPELL[final]
        if final in I_FINALS:
            return "y" + final[1:]  # ia ie iao ian iang iong -> ya ye yao yan yang yong
        return None
    if initial == "w":
        if final == "ong":
            return "weng"
        if final == "u":
            return "wu"
        if final == "ui":
            return "wei"
        if final == "un":
            return "wen"
        if final in U_FINALS:
            return "w" + final[1:]  # ua uo uai uan uang -> wa wo wai wan wang
        return None
    if final in V_FINALS:
        if initial in JQX:
            return initial + final.replace("ü", "u")
        if initial in ("n", "l") and final in ("ü", "üe"):
            return initial + final
        return None
    if initial in JQX:
        return initial + final if final in I_FINALS else None
    if final in ("er", "iong"):
        return None  # er hanya tanpa awalan; iong hanya j q x y
    return initial + final


def with_tone(syllable: str, tone: int) -> str:
    """Taruh tanda nada: a atau e bila ada, o di ou, selain itu vokal terakhir (iu -> iū, ui -> uī)."""
    if tone == 5:
        return syllable
    mark = {1: "̄", 2: "́", 3: "̌", 4: "̀"}[tone]
    if "a" in syllable:
        i = syllable.index("a")
    elif "e" in syllable:
        i = syllable.index("e")
    elif "ou" in syllable:
        i = syllable.index("o")
    else:
        i = max(k for k, c in enumerate(syllable) if c in "iouü")
    return unicodedata.normalize("NFC", syllable[:i + 1] + mark + syllable[i + 1:])


def split_tone(pinyin: str) -> tuple[str, int]:
    """'bā' -> ('ba', 1); 'lǜ' -> ('lü', 4); tanpa tanda -> nada 5."""
    tone, out = 5, []
    for c in unicodedata.normalize("NFD", pinyin.strip().lower()):
        if c in TONE_MARKS:
            tone = TONE_MARKS[c]
        else:
            out.append(c)
    return unicodedata.normalize("NFC", "".join(out)), tone


def load_inventory(path: Path = BASICS) -> tuple[list[str], list[str]]:
    d = json.loads(path.read_text(encoding="utf-8"))["pinyin"]
    return [i["sound"] for i in d["initials"]], [f["sound"] for f in d["finals"]]


class Decomposer:
    """Peta suku kata -> (awalan, akhiran) dari semua kombinasi sah; kembar ejaan = galat."""

    def __init__(self, initials: list[str], finals: list[str]):
        self.initials, self.finals = initials, finals
        self.table: dict[str, tuple[str, str]] = {}
        for ini in ["", *initials]:
            for fin in finals:
                s = spell(ini, fin)
                if s is None:
                    continue
                if s in self.table:
                    raise ValueError(f"ejaan kembar {s}: {self.table[s]} dan {(ini, fin)}")
                self.table[s] = (ini, fin)

    def __call__(self, syllable: str) -> tuple[str, str] | None:
        return self.table.get(syllable)


_DEFAULT: Decomposer | None = None


def decompose(syllable: str) -> tuple[str, str] | None:
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = Decomposer(*load_inventory())
    return _DEFAULT(syllable)


# --------------------------------------------------------------------------
# Fonem misaki (masukan suara langsung; bunyi huruf awal ada di shape.misaki_phonemes)
# --------------------------------------------------------------------------

ZH_INITIAL = {"b": "ㄅ", "p": "ㄆ", "m": "ㄇ", "f": "ㄈ", "d": "ㄉ", "t": "ㄊ", "n": "ㄋ", "l": "ㄌ", "g": "ㄍ", "k": "ㄎ",
              "h": "ㄏ", "j": "ㄐ", "q": "ㄑ", "x": "ㄒ", "zh": "ㄓ", "ch": "ㄔ", "sh": "ㄕ", "r": "ㄖ", "z": "ㄗ",
              "c": "ㄘ", "s": "ㄙ", "": "", "y": "", "w": ""}
# misaki.zh_frontend.ZH_MAP (misaki 0.9.4): akhiran gaya pypinyin -> satu lambang
ZH_FINAL = {"a": "ㄚ", "o": "ㄛ", "e": "ㄜ", "ie": "ㄝ", "ai": "ㄞ", "ei": "ㄟ", "ao": "ㄠ", "ou": "ㄡ", "an": "ㄢ",
            "en": "ㄣ", "ang": "ㄤ", "eng": "ㄥ", "er": "ㄦ", "i": "ㄧ", "u": "ㄨ", "v": "ㄩ", "ii": "ㄭ", "iii": "十",
            "ve": "月", "ia": "压", "ian": "言", "iang": "阳", "iao": "要", "in": "阴", "ing": "应", "iong": "用",
            "iou": "又", "ong": "中", "ua": "穵", "uai": "外", "uan": "万", "uang": "王", "uei": "为", "uen": "文",
            "ueng": "瓮", "uo": "我", "van": "元", "vn": "云"}
TO_MISAKI = {"iu": "iou", "ui": "uei", "un": "uen", "ü": "v", "üe": "ve", "ün": "vn", "üan": "van"}


def misaki_phonemes(syllable: str, tone: int = 1) -> str:
    """Suku kata tanpa nada (ü bertitik) -> fonem misaki + nada, mis. 'ba' -> 'ㄅㄚ1', 'yuan' -> '元1', 'zhi' -> '十1'."""
    d = decompose(syllable)
    if d is None:
        raise ValueError(f"suku kata tidak dikenal: {syllable}")
    ini, fin = d
    mf = TO_MISAKI.get(fin, fin)
    if syllable == "weng":
        mf = "ueng"
    if fin == "i" and ini in ("zh", "ch", "sh", "r"):
        mf = "iii"
    elif fin == "i" and ini in ("z", "c", "s"):
        mf = "ii"
    return ZH_INITIAL[ini] + ZH_FINAL[mf] + str(tone)


def audio_id(syllable: str) -> str:
    return "py-s-" + syllable.replace("ü", "v")


# --------------------------------------------------------------------------
# Daftar dari pypinyin + huruf contoh
# --------------------------------------------------------------------------

def all_readings() -> dict[str, list[str]]:
    """Suku kata tanpa nada -> huruf (U+4E00..9FFF) yang punya bacaan itu, urut kode."""
    from pypinyin.pinyin_dict import pinyin_dict

    out: dict[str, list[str]] = {}
    for cp in sorted(pinyin_dict):
        ch = chr(cp)
        if not "一" <= ch <= "鿿":
            continue
        for r in pinyin_dict[cp].split(","):
            out.setdefault(split_tone(r)[0], []).append(ch)
    return out


def primary_reading(ch: str) -> str:
    from pypinyin import Style, pinyin

    return split_tone(pinyin(ch, style=Style.TONE, heteronym=False)[0][0])[0]


def reading_tone(ch: str, syllable: str) -> int | None:
    """Nada huruf `ch` untuk bacaan `syllable` (None bila huruf itu tidak punya bacaan itu)."""
    from pypinyin.pinyin_dict import pinyin_dict

    for r in pinyin_dict.get(ord(ch), "").split(","):
        s, t = split_tone(r)
        if s == syllable:
            return t
    return None


def jieba_freq() -> dict[str, int]:
    """Frekuensi huruf tunggal dari kamus bawaan jieba (dibaca langsung dari berkas, tanpa membuat cache)."""
    import jieba

    freq: dict[str, int] = {}
    with open(Path(jieba.__file__).parent / "dict.txt", encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) >= 2 and len(parts[0]) == 1:
                freq[parts[0]] = int(parts[1])
    return freq


def common_char(ch: str) -> bool:
    """Huruf sederhana yang umum: GB 2312 tingkat 1 (3755 huruf, kode byte pertama 0xB0-0xD7)."""
    try:
        b = ch.encode("gb2312")
    except UnicodeEncodeError:
        return False
    return len(b) == 2 and 0xB0 <= b[0] <= 0xD7


def hsk1_chars() -> set[str]:
    return {c for w in json.loads(WORDS.read_text(encoding="utf-8")) for c in w["hanzi"]}


class Examples:
    def __init__(self):
        self.readings = all_readings()
        self.freq = jieba_freq()
        self.hsk = hsk1_chars()

    def ranked(self, syllable: str, tone: int | None = None) -> list[str]:
        """Huruf berbunyi `syllable`, paling umum dulu (huruf HSK 1 dulu). Tanpa `tone`: hanya yang bacaan utamanya
        suku kata itu; dengan `tone`: yang punya bacaan bernada itu."""
        if tone is None:
            chars = [c for c in self.readings.get(syllable, []) if primary_reading(c) == syllable]
        else:
            chars = [c for c in self.readings.get(syllable, []) if reading_tone(c, syllable) == tone]
        chars = [c for c in chars if common_char(c)]
        return sorted(chars, key=lambda c: (c not in self.hsk, -self.freq.get(c, 0), ord(c)))

    def example(self, syllable: str) -> str:
        c = self.ranked(syllable)
        return c[0] if c and self.freq.get(c[0], 0) >= MIN_FREQ else ""


def build() -> dict:
    import jieba
    import pypinyin

    initials, finals = load_inventory()
    dec = Decomposer(initials, finals)
    ex = Examples()
    kept, excluded = [], []
    for syl in sorted(ex.readings):
        if syl in EXCLUDED_REASON:
            excluded.append({"reading": syl, "reason": EXCLUDED_REASON[syl]})
        elif dec(syl) is None:
            excluded.append({"reading": syl, "reason": "tidak terurai ke awalan x akhiran baku"})
        else:
            kept.append(syl)
    order = {ini: n for n, ini in enumerate(["", *initials])}
    fin_order = {f: n for n, f in enumerate(finals)}
    kept.sort(key=lambda s: (order[dec(s)[0]], fin_order[dec(s)[1]]))
    rows = []
    for syl in kept:
        ini, fin = dec(syl)
        rows.append({"syllable": syl, "initial": ini, "final": fin, "audioId": audio_id(syl), "hanzi": ex.example(syl), "tone": 1})
    return {
        "version": 1,
        "note": ("Dibuat oleh scripts/tts-basics/syllables.py (jangan diubah tangan; jalankan ulang skrip). Tabel suku kata baku "
                 "dari pypinyin: initial x final dari data/basics/basics.json; hanzi = huruf contoh paling umum (nada apa pun, "
                 "boleh kosong); audio (audioId) selalu dibaca nada 1."),
        "source": {"pypinyin": pypinyin.__version__, "jieba": jieba.__version__, "readings": len(ex.readings)},
        "excluded": excluded,
        "syllables": rows,
    }


def dump(doc: dict) -> str:
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="bandingkan dengan file di repo, jangan tulis")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    doc = build()
    n = len(doc["syllables"])
    if not MIN_COUNT <= n <= MAX_COUNT:
        sys.exit(f"jumlah suku kata {n} di luar {MIN_COUNT}-{MAX_COUNT}")
    text = dump(doc)
    out = Path(args.out)
    if args.check:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            print(f"{out} beda dengan hasil skrip", file=sys.stderr)
            return 1
        print(f"OK: {n} suku kata sama dengan hasil skrip")
        return 0
    out.write_text(text, encoding="utf-8")
    print(f"{n} suku kata, {len(doc['excluded'])} bacaan dibuang -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
