"""Aturan dua pengecek untuk suku kata tabel (task 0c stage C ronde 2). Fungsi murni, tanpa model.

Bila Whisper DAN Paraformer sama-sama gagal mengenali suku kata target, dihitung bunyi yang didengar tiap pengecek
(bacaan tanpa nada semua huruf Han di transkripnya, heteronim ikut):
  - ada bunyi lain (bukan target) yang didengar KEDUA pengecek -> "suspect" (kemungkinan salah ucap; tidak diputar);
  - selain itu -> "checkerWeak" (kelemahan pengecek; tetap diputar, diberi tanda).
Transkrip dengan lebih dari MAX_HAN huruf Han (kalimat acak, mis. "请不吝点赞") diabaikan.
"""
from __future__ import annotations

import re
import unicodedata

HAN = re.compile(r"[㐀-鿿]")
MAX_HAN = 3
_LABEL = re.compile(r"^\s*(?:x3|prompt 0b|tanpa prompt|paraformer)\s*:\s*")
_SPLIT = re.compile(r"\s*\|\|?\s*")


def char_syllables(ch: str) -> set[str]:
    """Semua bacaan tanpa nada huruf `ch` menurut pypinyin.pinyin_dict (sumber yang sama dengan syllables.py)."""
    from pypinyin.pinyin_dict import pinyin_dict

    return {_toneless(r) for r in pinyin_dict.get(ord(ch), "").split(",") if r}


def _toneless(py: str) -> str:
    d = "".join(c for c in unicodedata.normalize("NFD", py.lower()) if unicodedata.category(c) != "Mn" or c == "̈")
    return unicodedata.normalize("NFC", d).replace("v", "ü")


def heard_syllables(transcript: str, max_han: int = MAX_HAN) -> set[str]:
    """Bunyi yang didengar dari satu transkrip pengecek. Transkrip Whisper bisa gabungan beberapa bagian
    ("a | x3: b || prompt 0b: c ..."); tiap bagian dinilai sendiri, bagian dengan > max_han huruf Han diabaikan."""
    out: set[str] = set()
    for seg in _SPLIT.split(transcript or ""):
        seg = _LABEL.sub("", seg)
        han = HAN.findall(seg)
        if not han or len(han) > max_han:
            continue
        for ch in han:
            out |= char_syllables(ch)
    return out


def classify(target: str, whisper_transcript: str, paraformer_text: str) -> tuple[str, list[str], list[str]]:
    """(verdict, bunyi Whisper, bunyi Paraformer); verdict "suspect" | "checkerWeak". Dipanggil setelah keduanya gagal."""
    t = unicodedata.normalize("NFC", target.lower()).replace("v", "ü")
    w, p = heard_syllables(whisper_transcript), heard_syllables(paraformer_text)
    verdict = "suspect" if (w & p) - {t} else "checkerWeak"
    return verdict, sorted(w), sorted(p)


# Keputusan pemilik 2026-12-09: 12 suku kata yang kedua pengecek dengar sebagai bunyi lain. Untuk ini checkerWeak TIDAK
# boleh: hanya diputar bila lolos satu gerbang (whisper / latin / paraformer / forced); selain itu suspect (disembunyikan).
OWNER_LISTED = {f"py-s-{s}" for s in "kei ken chua qia huang qun cuan lo she sen cou kua".split()}
OWNER_REASON = "daftar pemilik 2026-12-09: wajib lolos pengecek"


def enforce_owner_list(audio_id: str, entry: dict) -> dict:
    """Entri manifest `checkerWeak` untuk suku kata daftar pemilik -> `suspect` (tanpa checkerWeak). Selain itu tak berubah."""
    if audio_id not in OWNER_LISTED or not (entry.get("checkerWeak") or entry.get("verdict") == "checkerWeak") or entry.get("ok"):
        return entry
    out = {k: v for k, v in entry.items() if k != "checkerWeak"}
    out["verdict"] = "suspect"
    out["reason"] = f"{OWNER_REASON}; {entry.get('reason') or ''}".strip("; ")
    return out
