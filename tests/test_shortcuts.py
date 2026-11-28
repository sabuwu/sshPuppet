from pathlib import Path

import pytest

from sshpuppet import database
from sshpuppet.app import OpenUrlRequest, delete_shortcut, get_shortcuts, save_shortcut


def test_shortcuts_are_saved_updated_and_removed(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "shortcuts.sqlite3")

    save_shortcut(OpenUrlRequest(url="https://github.com/"), slot=1)
    save_shortcut(OpenUrlRequest(url="https://example.com/"), slot=2)
    assert get_shortcuts() == {
        "shortcuts": [
            {"slot": 1, "url": "https://github.com/"},
            {"slot": 2, "url": "https://example.com/"},
        ]
    }

    save_shortcut(OpenUrlRequest(url="https://python.org/"), slot=1)
    assert get_shortcuts()["shortcuts"][0] == {
        "slot": 1,
        "url": "https://python.org/",
    }

    assert delete_shortcut(slot=2) == {"status": "deleted", "slot": 2}
    assert get_shortcuts()["shortcuts"] == [
        {"slot": 1, "url": "https://python.org/"}
    ]
