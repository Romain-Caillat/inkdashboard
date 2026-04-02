"""Conversion de photos en 800x480 7 couleurs pour e-ink."""

from io import BytesIO
from __future__ import annotations

from pathlib import Path

from PIL import Image

from server.config import DISPLAY_WIDTH, DISPLAY_HEIGHT, PHOTOS_DIR
from server.renderer.palette import quantize


def convert_photo(photo_path: Path | str, dither: bool = True) -> bytes:
    """Load a photo, resize to 800x480 (cover crop), quantize to 7 colors."""
    img = Image.open(photo_path).convert("RGB")
    img = _cover_crop(img, DISPLAY_WIDTH, DISPLAY_HEIGHT)
    img = quantize(img, dither=dither)

    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def convert_photo_from_bytes(data: bytes, dither: bool = True) -> bytes:
    """Same as convert_photo but from raw bytes."""
    img = Image.open(BytesIO(data)).convert("RGB")
    img = _cover_crop(img, DISPLAY_WIDTH, DISPLAY_HEIGHT)
    img = quantize(img, dither=dither)

    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def get_random_photo() -> bytes | None:
    """Pick a random photo from the photos directory."""
    photos = list(PHOTOS_DIR.glob("*"))
    photos = [p for p in photos if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    if not photos:
        return None

    import random
    photo = random.choice(photos)
    return convert_photo(photo)


def _cover_crop(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Resize and center-crop to fill target dimensions (cover mode)."""
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        # Image is wider — crop sides
        new_h = src_h
        new_w = int(new_h * target_ratio)
    else:
        # Image is taller — crop top/bottom
        new_w = src_w
        new_h = int(new_w / target_ratio)

    left = (src_w - new_w) // 2
    top = (src_h - new_h) // 2
    img = img.crop((left, top, left + new_w, top + new_h))
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)
