"""Transports IDF via API PRIM (SIRI Lite).

Nécessite une clé API gratuite : https://prim.iledefrance-mobilites.fr/
"""

from dataclasses import dataclass, field

import httpx

from server.config import IDFM_API_KEY

PRIM_BASE = "https://prim.iledefrance-mobilites.fr/marketplace"

# IDs IDFM — à ajuster si besoin via le référentiel PRIM
LINE_IDS = {
    "RER A": "STIF:Line::C01742:",
    "Ligne 14": "STIF:Line::C01384:",
}

# StopArea IDs — à récupérer dans le référentiel PRIM
# Format: STIF:StopArea:SP:<id>:
STOP_IDS = {
    "RER A": "STIF:StopArea:SP:474151:",      # Saint-Maur - Créteil (à vérifier)
    "Ligne 14": "STIF:StopArea:SP:71801:",     # Gare de Lyon Métro (à vérifier)
}


@dataclass
class LineStatus:
    line: str
    status: str  # "OK", "Perturbé", "Interrompu"
    message: str = ""


@dataclass
class TransportInfo:
    lines: list[LineStatus] = field(default_factory=list)


async def _fetch_disruptions(client: httpx.AsyncClient, line_id: str) -> list[dict]:
    """Fetch general messages (disruptions) for a line."""
    resp = await client.get(
        f"{PRIM_BASE}/general-message",
        params={"LineRef": line_id},
        headers={"apikey": IDFM_API_KEY},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()

    try:
        deliveries = data["Siri"]["ServiceDelivery"]["GeneralMessageDelivery"]
        messages = []
        for delivery in deliveries:
            for msg in delivery.get("InfoMessage", []):
                content = msg.get("Content", {})
                texts = content.get("Message", [])
                for t in texts:
                    text = t.get("MessageText", {}).get("value", "")
                    if text:
                        messages.append({"text": text})
        return messages
    except (KeyError, TypeError):
        return []


async def fetch_transport() -> TransportInfo:
    if not IDFM_API_KEY:
        return TransportInfo(lines=[
            LineStatus(line="RER A", status="?", message="Clé API PRIM non configurée"),
            LineStatus(line="Ligne 14", status="?", message="Clé API PRIM non configurée"),
        ])

    info = TransportInfo()
    async with httpx.AsyncClient() as client:
        for name, line_id in LINE_IDS.items():
            try:
                messages = await _fetch_disruptions(client, line_id)
                if messages:
                    # Prendre le premier message pertinent
                    msg_text = messages[0]["text"]
                    if len(msg_text) > 80:
                        msg_text = msg_text[:77] + "..."
                    info.lines.append(LineStatus(
                        line=name,
                        status="Perturbé",
                        message=msg_text,
                    ))
                else:
                    info.lines.append(LineStatus(line=name, status="OK"))
            except Exception:
                info.lines.append(LineStatus(
                    line=name, status="?", message="Erreur API"
                ))

    return info
