"""Tes aturan dua pengecek (checkers.py): bunyi yang didengar, transkrip panjang diabaikan, suspect vs checkerWeak.

    python scripts/tts-basics/test_checkers.py      (atau: pytest scripts/tts-basics)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkers as C  # noqa: E402

MANIFEST = Path(__file__).resolve().parent.parent.parent / "public" / "audio" / "basics" / "manifest.json"
# transkrip Whisper nyata py-s-kei (manifest versi 15), tanpa catatan "pilihan paksa"
KEI = "嘿。 | x3: 黑。黑。黑。 || prompt 0b: 嘿! | x3: 黑 黑 黑 || tanpa prompt: 嘿 | x3: 嘿嘿嘿"


def test_heard_syllables_basic():
    assert C.heard_syllables("嘿") == {"hei", "mo", "mu"}
    assert C.heard_syllables("擦") >= {"ca"}
    assert C.heard_syllables("") == set() and C.heard_syllables("Face.Face.Face.") == set()


def test_labels_and_segments():
    assert "hei" in C.heard_syllables(KEI)
    assert C.heard_syllables("a | x3: 黑黑黑 || prompt 0b: Face") == {"hei"}


def test_long_transcripts_ignored():
    assert C.heard_syllables("请不吝点赞 订") == set()  # > 3 huruf Han
    assert C.heard_syllables("三五。三五。三五。") == set()  # 6 huruf Han
    assert C.heard_syllables("三五") >= {"san", "wu"}  # 2 huruf: dihitung
    assert C.heard_syllables("请不吝点赞", max_han=5) != set()


def test_suspect_when_both_hear_same_other_syllable():
    v, w, p = C.classify("kei", KEI, "黑")
    assert v == "suspect" and "hei" in w and "hei" in p


def test_checker_weak_when_no_common_other_syllable():
    # Whisper: kalimat acak (diabaikan); Paraformer: kata lain -> tidak sepakat
    v, w, p = C.classify("ei", "请不吝点赞 订 | x3: Face.Face.Face. || prompt 0b: 脸颊。脸颊。脸颊。", "嘿")
    assert v == "checkerWeak" and "hei" in p
    # sepakat hanya pada bunyi yang justru target -> bukan suspect
    v, _, _ = C.classify("hei", "嘿", "黑")
    assert v == "checkerWeak"
    # satu pengecek tidak mendengar apa pun
    assert C.classify("ei", "Face", "嘿")[0] == "checkerWeak"
    assert C.classify("ei", "嘿", "")[0] == "checkerWeak"


def test_target_with_umlaut_and_heteronym():
    # 女 dibaca nü atau ru (heteronim ikut): target nü + keduanya juga dengar ru -> suspect; target lü -> suspect (nü, ru)
    assert C.classify("nü", "女", "女")[0] == "suspect"
    assert C.classify("nü", "女", "绿")[0] == "checkerWeak"  # 绿 = lü / lu, tidak ada yang sama selain target di Whisper


def test_real_manifest_verdicts_match_stored_checkers():
    """Tiap entri manifest dengan `checkers`: verdict tersimpan = hasil classify dari transkrip Whisper + teks Paraformer."""
    if not MANIFEST.exists():
        return
    n = 0
    for aid, f in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"].items():
        if not f.get("checkers") or not f.get("verdict") or f["verdict"] == "ok":
            continue
        free = f["transcript"].split(" || pilihan paksa")[0].split(" || paraformer:")[0]
        pf = f["checkers"]["paraformer"]
        want = f["syllable"]["syllable"] if "syllable" in f else aid[5:]
        v, _, _ = C.classify(want, free, pf)
        if aid in C.OWNER_LISTED and v == "checkerWeak":
            v = "suspect"  # daftar pemilik (enforce_owner_list)
        assert v == f["verdict"], (aid, v, f["verdict"])
        n += 1
    assert n >= 0


def test_owner_list_checker_weak_becomes_suspect():
    weak = {"ok": False, "verdict": "checkerWeak", "checkerWeak": True, "reason": "x", "checkers": {"whisper": [], "paraformer": ""}}
    e = C.enforce_owner_list("py-s-kei", weak)
    assert e["verdict"] == "suspect" and "checkerWeak" not in e and "wajib lolos pengecek" in e["reason"]
    assert C.enforce_owner_list("py-s-ei", weak) is weak  # tidak di daftar
    ok = {"ok": True, "verdict": "ok"}
    assert C.enforce_owner_list("py-s-qia", ok) is ok  # lolos gerbang: tetap
    assert len(C.OWNER_LISTED) == 12


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
