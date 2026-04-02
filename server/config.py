from pathlib import Path

# Écran
DISPLAY_WIDTH = 800
DISPLAY_HEIGHT = 480

# Serveur
HOST = "0.0.0.0"
PORT = 8080

# Météo — Saint-Maur-des-Fossés
WEATHER_LAT = 48.7933
WEATHER_LON = 2.4975

# Transports IDFM
IDFM_API_KEY = ""  # Clé API PRIM à renseigner
RER_A_STOP = "Saint-Maur - Créteil"
LIGNE_14_STOP = "Gare de Lyon"

# Calendrier
ICS_URL = ""  # URL du .ics iCloud à renseigner

# Chemins
BASE_DIR = Path(__file__).parent
PHOTOS_DIR = BASE_DIR / "photos"
FONTS_DIR = BASE_DIR / "fonts"
PHOTOS_DIR.mkdir(exist_ok=True)
