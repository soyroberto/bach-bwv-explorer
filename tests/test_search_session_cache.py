#!/usr/bin/env python3
"""Verify mobile Search & Detail normalisation and in-session result reuse."""
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
import sys
sys.path.insert(0, str(APP_PATH.parent))
from app import _run_catalog_search, load_data


class EmptyMusicResponse:
    status_code = 200

    @staticmethod
    def json() -> dict:
        return {"results": []}


def text_values(app: AppTest) -> list[str]:
    return [str(getattr(item, "value", "")) for item in app.markdown]


def main() -> None:
    data = load_data()
    for query in ("BWV 18", "18"):
        direct_result = _run_catalog_search(data, query, "All fields", "BWV")
        assert direct_result["bwv"].tolist() == ["18"], f"{query} returned {direct_result['bwv'].tolist()}"

    with patch("requests.get", return_value=EmptyMusicResponse()):
        app = AppTest.from_file(str(APP_PATH))
        app.run(timeout=90)
        assert not app.exception, app.exception

        query = next(widget for widget in app.text_input if widget.label == "Search the catalog")
        query.set_value("BWV 899")
        submit = next(widget for widget in app.button if widget.label == "🔎 Search catalog")
        submit.click()
        app.run(timeout=90)
        assert not app.exception, app.exception
        assert any("1 works found" in text for text in text_values(app)), "BWV-prefixed search did not resolve."

        # The rerun triggered by selecting or saving details must reuse the stored result IDs.
        app.run(timeout=90)
        assert not app.exception, app.exception
        captions = [str(getattr(item, "value", "")) for item in app.caption]
        assert any("Reused this session’s saved search result" in text for text in captions), "Session cache was not reused."

    print("Search normalisation and session-cache regression tests passed.")


if __name__ == "__main__":
    main()
