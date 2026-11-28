import os
import shlex
from pathlib import Path

from fastapi import FastAPI, HTTPException, Path as ApiPath
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl

from sshpuppet import database
from sshpuppet.ssh import Ssh

app = FastAPI()

PACKAGE_DIR = Path(__file__).parent
STATIC_DIR = PACKAGE_DIR / "static"
TEMPLATES_DIR = PACKAGE_DIR / "templates"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class OpenUrlRequest(BaseModel):
    url: HttpUrl


@app.get("/", response_class=FileResponse)
async def dashboard() -> FileResponse:
    return FileResponse(TEMPLATES_DIR / "dashboard.html")


@app.get("/shortcuts")
def get_shortcuts() -> dict[str, list[dict[str, int | str]]]:
    return {"shortcuts": database.get_shortcuts()}


@app.put("/shortcuts/{slot}")
def save_shortcut(
    payload: OpenUrlRequest,
    slot: int = ApiPath(ge=1, le=4),
) -> dict[str, int | str]:
    target_url = str(payload.url)
    database.save_shortcut(slot, target_url)
    return {"slot": slot, "url": target_url}


@app.delete("/shortcuts/{slot}")
def delete_shortcut(slot: int = ApiPath(ge=1, le=4)) -> dict[str, int | str]:
    database.delete_shortcut(slot)
    return {"status": "deleted", "slot": slot}


@app.post("/open-url")
async def open_url(payload: OpenUrlRequest) -> dict[str, str]:
    target_url = str(payload.url)
    try:
        desktop_variables = (
            "DISPLAY",
            "WAYLAND_DISPLAY",
            "XDG_SESSION_TYPE",
            "XDG_RUNTIME_DIR",
            "DBUS_SESSION_BUS_ADDRESS",
        )
        desktop_environment = " ".join(
            f"{name}={shlex.quote(value)}"
            for name in desktop_variables
            if (value := os.getenv(name))
        )
        if not any(os.getenv(name) for name in ("DISPLAY", "WAYLAND_DISPLAY")):
            raise RuntimeError("No graphical desktop session is available")

        command = f"env {desktop_environment} xdg-open {shlex.quote(target_url)}"
        Ssh().run_ssh(command)
        print(f"URL recebida no FastAPI: {target_url}")
        return {"status": "success", "url": target_url}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
