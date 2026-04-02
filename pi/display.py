#!/usr/bin/env python3
"""Client Pi — fetch l'image depuis le serveur et l'affiche sur l'e-ink.

Usage:
    python3 display.py [--server URL]

Cron (toutes les 15 min):
    */15 * * * * cd /home/ink/ink-dashboard/pi && python3 display.py >> /tmp/ink-dashboard.log 2>&1
"""

import argparse
import sys
from io import BytesIO
from datetime import datetime

try:
    import requests
except ImportError:
    # Fallback pour les Pi avec urllib seulement
    import urllib.request

    class _Requests:
        @staticmethod
        def get(url, timeout=30):
            resp = urllib.request.urlopen(url, timeout=timeout)
            return type("Response", (), {
                "status_code": resp.status,
                "content": resp.read(),
                "raise_for_status": lambda: None,
            })()

    requests = _Requests()

from PIL import Image

# Le driver Waveshare est dans le path du Pi
sys.path.insert(0, "/home/ink/e-Paper/RaspberryPi_JetsonNano/python/lib")

DEFAULT_SERVER = "http://your-server:8080"


def display_image(server_url: str):
    print(f"[{datetime.now():%H:%M:%S}] Fetching image from {server_url}")

    resp = requests.get(f"{server_url}/api/image", timeout=30)
    resp.raise_for_status()

    img = Image.open(BytesIO(resp.content)).convert("RGB")
    print(f"  Image: {img.size[0]}x{img.size[1]}")

    try:
        from waveshare_epd import epd7in3f

        epd = epd7in3f.EPD()
        epd.init()

        buf = epd.getbuffer(img)
        epd.display(buf)
        epd.sleep()

        print("  Display updated OK")
    except ImportError:
        # Mode dev — pas de hardware
        img.save("/tmp/ink-dashboard-preview.png")
        print("  No e-ink hardware — saved to /tmp/ink-dashboard-preview.png")


def main():
    parser = argparse.ArgumentParser(description="ink-dashboard Pi client")
    parser.add_argument(
        "--server",
        default=DEFAULT_SERVER,
        help=f"Server URL (default: {DEFAULT_SERVER})",
    )
    args = parser.parse_args()
    display_image(args.server)


if __name__ == "__main__":
    main()
