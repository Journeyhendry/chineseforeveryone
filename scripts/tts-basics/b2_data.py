#!/usr/bin/env python3
"""Task 0c stage B2: tulis `review.b2` di data/basics/basics.json dari b2.SPECS (daftar butir stage B2).

Tiap butir = file baru `b2-<id lama>` (huruf + pinyin disalin dari butir lama di basics.json). Butir yang LOLOS dipasang
dengan mengganti audioId di tempatnya (lihat `--install`); butir Ronde 6 tidak pernah dipasang.

    python scripts/tts-basics/b2_data.py            tulis review.b2 (bisa diulang, hasil sama)
    python scripts/tts-basics/b2_data.py --install ID [ID ...]   pasang b2-ID: audioId lama -> baru di semua tempat
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tts"))

import b2  # noqa: E402

DATA = HERE.parent.parent / "data" / "basics" / "basics.json"


def nodes(node, found: dict | None = None, skip_review: bool = True):
    found = {} if found is None else found
    if isinstance(node, dict):
        if "audioId" in node:
            found.setdefault(node["audioId"], []).append(node)
        for k, v in node.items():
            if k == "review" and skip_review:
                continue
            nodes(v, found, skip_review)
    elif isinstance(node, list):
        for v in node:
            nodes(v, found, skip_review)
    return found


def build(d: dict) -> list[dict]:
    site = nodes(d)
    prev = {e["audioId"]: e for e in d.get("review", {}).get("b2", [])}
    out = []
    for aid, spec in b2.SPECS.items():
        # sesudah --install, id lama sudah tidak ada di situs: pakai huruf + pinyin dari catatan sebelumnya
        n = (site.get(spec["old"]) or site.get(aid) or [prev.get(aid)])[0]
        out.append({"audioId": aid, "hanzi": n["hanzi"], "pinyin": n["pinyin"], "replaces": spec["old"], "group": spec["group"],
                    "kind": spec["role"], "note": spec["note"]})
    return out


def main(argv: list[str]) -> int:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    if argv[:1] == ["--install"]:
        site = nodes(d)
        for aid in argv[1:]:
            spec = b2.SPECS[aid]
            for n in site[spec["old"]]:
                n["audioId"] = aid
            # butir yang berbagi file (mis. 八 di huruf awal dan angka 8) ikut
            for other in spec["bases"][1:]:
                if other in site and other in ("ph-n8",):
                    for n in site[other]:
                        n["audioId"] = aid
            print(f"dipasang {aid} (menggantikan {spec['old']})")
    d.setdefault("review", {})["b2"] = build(d)
    DATA.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
