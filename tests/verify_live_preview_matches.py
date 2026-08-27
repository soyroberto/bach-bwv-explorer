#!/usr/bin/env python3
"""Verify Apple API results do not cross-match a selected BWV to another BWV."""
from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import _itunes_preview

CASES = [
    ("18", "Gleichwie der Regen und Schnee vom Himmel fällt"),
    ("899", "Prelude and Fugue in D minor"),
    ("988", "Goldberg Variations"),
    ("846", "Prelude and Fugue in C major"),
    ("565", "Toccata and Fugue in D minor"),
]


def main() -> None:
    for bwv, title in CASES:
        result = _itunes_preview(bwv, title)
        if result.get("found"):
            assert result["matched_bwv"] == bwv, result
            print(f"BWV {bwv}: EXACT → {result['trackName']} — {result['artistName']}")
        else:
            print(f"BWV {bwv}: NO EXACT PREVIEW → {result.get('reason')}")


if __name__ == "__main__":
    main()
