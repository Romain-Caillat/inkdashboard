"""Serveur FastAPI — ink-dashboard."""

import json
from pathlib import Path

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import Response, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from server.config import BASE_DIR, PHOTOS_DIR
from server.renderer.dashboard import render_dashboard
from server.renderer.photo import convert_photo_from_bytes, get_random_photo
from server.sources.weather import fetch_weather
from server.sources.transport import fetch_transport
from server.sources.calendar import fetch_events

app = FastAPI(title="ink-dashboard")

# Config persistée dans un fichier JSON
CONFIG_PATH = BASE_DIR / "dashboard_config.json"

DEFAULT_CONFIG = {
    "mode": "dashboard",  # "dashboard" ou "photo"
}


def _load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text())
    return DEFAULT_CONFIG.copy()


def _save_config(config: dict):
    CONFIG_PATH.write_text(json.dumps(config, indent=2))


# ── API routes ──


@app.get("/api/dashboard", response_class=Response)
async def api_dashboard():
    """Render and return the dashboard image as PNG."""
    weather = await fetch_weather()
    transport = await fetch_transport()
    events = await fetch_events()

    png = render_dashboard(weather, transport, events)
    return Response(content=png, media_type="image/png")


@app.get("/api/photo", response_class=Response)
async def api_photo():
    """Return a random photo converted to 7 colors."""
    png = get_random_photo()
    if png is None:
        return JSONResponse(
            {"error": "Aucune photo disponible"},
            status_code=404,
        )
    return Response(content=png, media_type="image/png")


@app.get("/api/image", response_class=Response)
async def api_image():
    """Return the current image based on config mode."""
    config = _load_config()
    if config["mode"] == "photo":
        png = get_random_photo()
        if png is not None:
            return Response(content=png, media_type="image/png")
    # Fallback to dashboard
    return await api_dashboard()


@app.post("/api/photos")
async def upload_photo(file: UploadFile = File(...)):
    """Upload a photo."""
    data = await file.read()
    # Validate it's an image
    try:
        convert_photo_from_bytes(data, dither=False)
    except Exception:
        return JSONResponse({"error": "Format image invalide"}, status_code=400)

    dest = PHOTOS_DIR / file.filename
    dest.write_bytes(data)
    return {"status": "ok", "filename": file.filename}


@app.delete("/api/photos/{filename}")
async def delete_photo(filename: str):
    """Delete a photo."""
    path = PHOTOS_DIR / filename
    if not path.exists() or not path.is_relative_to(PHOTOS_DIR):
        return JSONResponse({"error": "Photo non trouvée"}, status_code=404)
    path.unlink()
    return {"status": "ok"}


@app.get("/api/photos")
async def list_photos():
    """List uploaded photos."""
    photos = sorted(PHOTOS_DIR.glob("*"))
    return [
        {"filename": p.name, "size": p.stat().st_size}
        for p in photos
        if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    ]


@app.get("/api/preview/{filename}", response_class=Response)
async def preview_photo(filename: str):
    """Preview a photo converted to 7 colors."""
    path = PHOTOS_DIR / filename
    if not path.exists() or not path.is_relative_to(PHOTOS_DIR):
        return JSONResponse({"error": "Photo non trouvée"}, status_code=404)
    from server.renderer.photo import convert_photo
    png = convert_photo(path)
    return Response(content=png, media_type="image/png")


@app.get("/api/config")
async def get_config():
    return _load_config()


@app.put("/api/config")
async def update_config(config: dict):
    current = _load_config()
    current.update(config)
    _save_config(current)
    return current


# ── Frontend ──

STATIC_DIR = BASE_DIR / "static"

@app.get("/", response_class=HTMLResponse)
async def index():
    return (STATIC_DIR / "index.html").read_text()


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
