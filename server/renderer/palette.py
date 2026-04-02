from PIL import Image

# Palette 7 couleurs ACeP Waveshare 7.3"
COLORS = {
    "black":  (0, 0, 0),
    "white":  (255, 255, 255),
    "green":  (0, 255, 0),
    "blue":   (0, 0, 255),
    "red":    (255, 0, 0),
    "yellow": (255, 255, 0),
    "orange": (255, 128, 0),
}

BLACK = COLORS["black"]
WHITE = COLORS["white"]
GREEN = COLORS["green"]
BLUE = COLORS["blue"]
RED = COLORS["red"]
YELLOW = COLORS["yellow"]
ORANGE = COLORS["orange"]


def _make_palette_image() -> Image.Image:
    """Create a 1-pixel-per-color palette image for quantization."""
    palette_img = Image.new("P", (1, 1))
    palette_data = []
    for color in COLORS.values():
        palette_data.extend(color)
    # Pad to 256 colors (768 bytes required)
    palette_data.extend([0] * (768 - len(palette_data)))
    palette_img.putpalette(palette_data)
    return palette_img


_PALETTE_IMAGE = _make_palette_image()


def quantize(img: Image.Image, dither: bool = True) -> Image.Image:
    """Quantize an RGB image to the 7-color e-ink palette.

    Returns an RGB image (not palette mode) for easy compositing.
    """
    if img.mode != "RGB":
        img = img.convert("RGB")

    quantized = img.quantize(
        colors=len(COLORS),
        palette=_PALETTE_IMAGE,
        dither=Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE,
    )
    return quantized.convert("RGB")
