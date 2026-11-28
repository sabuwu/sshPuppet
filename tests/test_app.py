import asyncio
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from sshpuppet.app import OpenUrlRequest, open_url


def test_open_url_runs_xdg_open_with_desktop_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DISPLAY", ":0")
    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")
    monkeypatch.setenv("XDG_SESSION_TYPE", "wayland")
    monkeypatch.setenv("XDG_RUNTIME_DIR", "/run/user/1000")
    monkeypatch.setenv("DBUS_SESSION_BUS_ADDRESS", "unix:path=/run/user/1000/bus")
    ssh = Mock()
    monkeypatch.setattr("sshpuppet.app.Ssh", Mock(return_value=ssh))

    response = asyncio.run(open_url(OpenUrlRequest(url="https://github.com/")))

    assert response == {"status": "success", "url": "https://github.com/"}
    ssh.run_ssh.assert_called_once_with(
        "env DISPLAY=:0 WAYLAND_DISPLAY=wayland-0 XDG_SESSION_TYPE=wayland "
        "XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus "
        "xdg-open https://github.com/"
    )


def test_open_url_reports_missing_desktop_session(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)

    with pytest.raises(HTTPException, match="No graphical desktop session is available"):
        asyncio.run(open_url(OpenUrlRequest(url="https://github.com/")))
