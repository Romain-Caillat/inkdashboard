"""Rendu du dashboard matin — 800x480 — style minimaliste."""

from datetime import datetime
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

from server.config import DISPLAY_WIDTH, DISPLAY_HEIGHT, FONTS_DIR
from server.renderer.palette import BLACK, WHITE, RED, BLUE, ORANGE, GREEN, YELLOW, quantize
from server.sources.weather import Weather
from server.sources.transport import TransportInfo
from server.sources.calendar import Event

# Fonts
FONT_PATH = str(FONTS_DIR / "DejaVuSans.ttf")
FONT_BOLD_PATH = str(FONTS_DIR / "DejaVuSans-Bold.ttf")


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD_PATH if bold else FONT_PATH
    return ImageFont.truetype(path, size)


# Couleurs de statut transport
TRANSPORT_STATUS_COLORS = {
    "OK": GREEN,
    "Perturbé": ORANGE,
    "Interrompu": RED,
    "?": YELLOW,
}

# Couleur par ligne
LINE_COLORS = {
    "RER A": RED,
    "Ligne 14": (128, 0, 128),  # Violet → sera quantizé vers le plus proche
}


def render_dashboard(
    weather: Weather,
    transport: TransportInfo,
    events: list[Event],
) -> bytes:
    """Render the dashboard as a PNG image."""
    img = Image.new("RGB", (DISPLAY_WIDTH, DISPLAY_HEIGHT), WHITE)
    draw = ImageDraw.Draw(img)

    now = datetime.now()

    # ── Layout ──
    # Top: heure + date
    # Middle-left: météo
    # Middle-right: transports
    # Bottom: événements calendrier

    _draw_header(draw, now)
    _draw_separator(draw, y=95)
    _draw_weather(draw, weather)
    _draw_transport(draw, transport)
    _draw_separator(draw, y=330)
    _draw_events(draw, events)

    # Quantize vers palette 7 couleurs
    img = quantize(img, dither=False)

    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _draw_header(draw: ImageDraw.ImageDraw, now: datetime):
    """Heure et date en haut."""
    time_str = now.strftime("%H:%M")
    draw.text((30, 15), time_str, font=_font(56, bold=True), fill=BLACK)

    date_str = now.strftime("%A %d %B %Y").capitalize()
    draw.text((30, 70), date_str, font=_font(18), fill=BLACK)


def _draw_separator(draw: ImageDraw.ImageDraw, y: int):
    draw.line([(20, y), (DISPLAY_WIDTH - 20, y)], fill=BLACK, width=1)


def _draw_weather(draw: ImageDraw.ImageDraw, weather: Weather):
    """Bloc météo — côté gauche."""
    x, y = 30, 110

    # Icône + température actuelle
    draw.text((x, y), weather.icon, font=_font(40), fill=BLACK)
    draw.text(
        (x + 60, y),
        f"{weather.temperature:.0f}°C",
        font=_font(44, bold=True),
        fill=BLACK,
    )

    # Condition
    draw.text((x, y + 60), weather.condition, font=_font(18), fill=BLACK)

    # Min / Max
    draw.text(
        (x, y + 90),
        f"↓ {weather.temp_min:.0f}°  ↑ {weather.temp_max:.0f}°",
        font=_font(18),
        fill=BLUE,
    )

    # Lever / Coucher
    draw.text(
        (x, y + 120),
        f"☀ {weather.sunrise} — {weather.sunset}",
        font=_font(16),
        fill=ORANGE,
    )


def _draw_transport(draw: ImageDraw.ImageDraw, transport: TransportInfo):
    """Bloc transports — côté droit."""
    x, y = 430, 110

    draw.text((x, y), "Transports", font=_font(20, bold=True), fill=BLACK)

    for i, line in enumerate(transport.lines):
        ly = y + 40 + i * 80

        # Pastille ligne
        line_color = LINE_COLORS.get(line.line, BLACK)
        draw.rounded_rectangle(
            [(x, ly), (x + 120, ly + 30)],
            radius=6,
            fill=line_color,
        )
        draw.text(
            (x + 10, ly + 3),
            line.line,
            font=_font(16, bold=True),
            fill=WHITE,
        )

        # Statut
        status_color = TRANSPORT_STATUS_COLORS.get(line.status, BLACK)
        draw.text(
            (x + 130, ly + 3),
            line.status,
            font=_font(16, bold=True),
            fill=status_color,
        )

        # Message perturbation
        if line.message:
            draw.text(
                (x, ly + 35),
                line.message,
                font=_font(13),
                fill=BLACK,
            )


def _draw_events(draw: ImageDraw.ImageDraw, events: list[Event]):
    """Bloc événements — en bas."""
    x, y = 30, 345

    if not events:
        draw.text((x, y), "Pas d'événement aujourd'hui", font=_font(16), fill=BLACK)
        return

    for i, event in enumerate(events):
        ey = y + i * 30
        # Heure
        draw.text((x, ey), event.start, font=_font(16, bold=True), fill=BLUE)
        # Titre (tronqué)
        title = event.summary
        if len(title) > 50:
            title = title[:47] + "..."
        draw.text((x + 90, ey), title, font=_font(16), fill=BLACK)
