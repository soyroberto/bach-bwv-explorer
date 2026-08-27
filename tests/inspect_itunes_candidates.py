#!/usr/bin/env python3
"""Print iTunes Search API candidates to diagnose BWV matching quality."""
from __future__ import annotations

import json
import re
import sys

import requests


def bwv_tokens(text: str) -> list[str]:
    """Extract normalized BWV IDs from a record's searchable text."""
    return [m.upper().replace(" ", "") for m in re.findall(r"\bBWV\.?\s*([0-9]+[A-Z]?)\b", text.upper())]


def inspect(bwv: str) -> None:
    response = requests.get(
        "https://itunes.apple.com/search",
        params={
            "term": f"Bach BWV {bwv}",
            "media": "music",
            "entity": "song",
            "limit": 10,
            "country": "US",
        },
        timeout=12,
    )
    response.raise_for_status()
    results = response.json().get("results", [])
    print(f"\nBWV {bwv} | {len(results)} raw candidates")
    for i, track in enumerate(results, start=1):
        text = " | ".join(
            str(track.get(k, "")) for k in ("trackName", "collectionName", "artistName")
        )
        print(json.dumps({
            "rank": i,
            "preview": bool(track.get("previewUrl")),
            "bwvs_seen": bwv_tokens(text),
            "track": track.get("trackName"),
            "artist": track.get("artistName"),
        }, ensure_ascii=False))


if __name__ == "__main__":
    values = sys.argv[1:] or ["18", "899", "988", "846", "565"]
    for value in values:
        inspect(value)
