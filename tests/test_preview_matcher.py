#!/usr/bin/env python3
"""Regression tests for strict Apple Music BWV matching."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import _best_exact_bwv_candidate, _bwv_ids_in_text, _normalise_bwv_id


def track(name: str, album: str = "Bach Works", artist: str = "Test Artist") -> dict:
    return {
        "trackName": name,
        "collectionName": album,
        "artistName": artist,
        "previewUrl": "https://example.test/preview.m4a",
    }


def main() -> None:
    assert _normalise_bwv_id("BWV 18") == "18"
    assert _normalise_bwv_id("bwv. 18a") == "18A"
    assert _bwv_ids_in_text("Goldberg Variations, BWV 988: Aria") == {"988"}

    wrong_first = track("Goldberg Variations, BWV 988: Aria")
    exact_second = track("Gleichwie der Regen und Schnee vom Himmel fällt, BWV 18")
    assert _best_exact_bwv_candidate([wrong_first, exact_second], "18") == exact_second
    assert _best_exact_bwv_candidate([wrong_first], "18") is None

    album_only = track("No. 1, Aria", "Bach Cantatas: BWV 18")
    assert _best_exact_bwv_candidate([album_only], "18") == album_only

    print("Strict Apple preview matcher regression tests passed.")


if __name__ == "__main__":
    main()
