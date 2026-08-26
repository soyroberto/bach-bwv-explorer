#!/usr/bin/env python3
"""Verify where Apple Music previews are rendered in the Streamlit interface."""

from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
PREVIEW_SELECTOR = "Select a work to preview"


class EmptyMusicResponse:
    status_code = 200

    @staticmethod
    def json() -> dict:
        return {"results": []}


def has_preview_selector(app: AppTest) -> bool:
    return any(widget.label == PREVIEW_SELECTOR for widget in app.selectbox)


def select_section(app: AppTest, section: str) -> None:
    # The compact selectbox replaces the former horizontal radio navigator.
    navigator = next(widget for widget in app.selectbox if widget.label == "Explore the catalog")
    navigator.set_value(section)
    app.run(timeout=90)
    assert not app.exception, f"Unexpected Streamlit error in {section}: {app.exception}"


def main() -> None:
    with patch("requests.get", return_value=EmptyMusicResponse()):
        app = AppTest.from_file(str(APP_PATH))
        app.run(timeout=90)
        assert not app.exception, f"Unexpected Streamlit error in Search & Detail: {app.exception}"
        assert not has_preview_selector(app), "Search & Detail must keep its record-card preview, not a drill selector."

        for section in ["📊 Interactive Charts", "🔀 Pivot Table", "📑 Cross Report"]:
            select_section(app, section)
            assert has_preview_selector(app), f"Apple Music preview selector missing from {section}."

        select_section(app, "🎧 Listening Tracker")
        assert not has_preview_selector(app), "Listening Tracker must not render an Apple Music preview."

    print("Apple Music preview section coverage passed.")


if __name__ == "__main__":
    main()
