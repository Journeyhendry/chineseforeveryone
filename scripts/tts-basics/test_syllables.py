"""Tes tabel suku kata (syllables.py): ejaan, penguraian, fonem misaki, tanda nada, dan file di repo = hasil skrip.

    python scripts/tts-basics/test_syllables.py      (atau: pytest scripts/tts-basics)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import syllables as S  # noqa: E402


def test_spelling_rules():
    assert S.spell("y", "i") == "yi" and S.spell("w", "u") == "wu" and S.spell("y", "ü") == "yu"
    assert S.spell("y", "iu") == "you" and S.spell("w", "un") == "wen" and S.spell("w", "ui") == "wei"
    assert S.spell("j", "ü") == "ju" and S.spell("j", "u") is None and S.spell("l", "ü") == "lü"
    assert S.spell("w", "ong") == "weng" and S.spell("d", "ong") == "dong" and S.spell("", "i") is None
    assert S.spell("y", "iong") == "yong" and S.spell("x", "iong") == "xiong" and S.spell("z", "iong") is None


def test_decompose_unique_and_complete():
    initials, finals = S.load_inventory()
    assert len(initials) == 23 and len(finals) == 35
    d = S.Decomposer(initials, finals)  # galat bila dua kombinasi mengeja sama
    for s, (i, f) in d.table.items():
        assert S.spell(i, f) == s
    assert d("you") == ("y", "iu") and d("ju") == ("j", "ü") and d("wen") == ("w", "un") and d("er") == ("", "er")
    assert d("m") is None and d("ng") is None and d("ê") is None and d("yo") is None


def test_with_tone():
    assert S.with_tone("ba", 1) == "bā" and S.with_tone("lüe", 4) == "lüè" and S.with_tone("hou", 3) == "hǒu"
    assert S.with_tone("liu", 1) == "liū" and S.with_tone("dui", 4) == "duì" and S.with_tone("yuan", 2) == "yuán"
    assert S.split_tone("lǜ") == ("lü", 4) and S.split_tone("ba") == ("ba", 5)


def test_misaki_phonemes():
    assert S.misaki_phonemes("ba") == "ㄅㄚ1" and S.misaki_phonemes("zhi") == "ㄓ十1" and S.misaki_phonemes("si") == "ㄙㄭ1"
    assert S.misaki_phonemes("yuan") == "元1" and S.misaki_phonemes("you") == "又1" and S.misaki_phonemes("wei") == "为1"
    assert S.misaki_phonemes("ju") == "ㄐㄩ1" and S.misaki_phonemes("weng") == "瓮1" and S.misaki_phonemes("hua") == "ㄏ穵1"
    assert S.misaki_phonemes("dong") == "ㄉ中1" and S.misaki_phonemes("er") == "ㄦ1" and S.misaki_phonemes("wen") == "文1"
    assert S.audio_id("lüe") == "py-s-lve"


def test_file_matches_generator():
    doc = S.build()
    assert S.MIN_COUNT <= len(doc["syllables"]) <= S.MAX_COUNT
    assert S.dump(doc) == S.OUT.read_text(encoding="utf-8"), "syllables.json tidak sama dengan hasil skrip: jalankan syllables.py"
    assert S.dump(S.build()) == S.dump(doc)  # dua kali jalan = sama
    ids = [r["audioId"] for r in doc["syllables"]]
    assert len(set(ids)) == len(ids)
    assert json.loads(S.OUT.read_text(encoding="utf-8"))["syllables"][0]["syllable"] == "a"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
