"""Calendrier iCloud via fichier .ics."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

import httpx
from icalendar import Calendar

from server.config import ICS_URL


@dataclass
class Event:
    summary: str
    start: str      # HH:MM ou "Journée"
    end: Optional[str] = None  # HH:MM ou None


async def fetch_events(max_events: int = 4) -> list[Event]:
    if not ICS_URL:
        return []

    async with httpx.AsyncClient() as client:
        resp = await client.get(ICS_URL, timeout=15)
        resp.raise_for_status()

    cal = Calendar.from_ical(resp.content)
    today = date.today()
    events = []

    for component in cal.walk():
        if component.name != "VEVENT":
            continue

        dtstart = component.get("dtstart")
        if dtstart is None:
            continue
        dt = dtstart.dt

        # Filtrer sur aujourd'hui
        if isinstance(dt, datetime):
            if dt.date() != today:
                continue
            start_str = dt.strftime("%H:%M")
            dtend = component.get("dtend")
            end_str = dtend.dt.strftime("%H:%M") if dtend else None
        elif isinstance(dt, date):
            if dt != today:
                continue
            start_str = "Journée"
            end_str = None
        else:
            continue

        summary = str(component.get("summary", "Sans titre"))
        events.append(Event(summary=summary, start=start_str, end=end_str))

    # Trier par heure (journée entière en premier)
    events.sort(key=lambda e: ("0" if e.start == "Journée" else e.start))
    return events[:max_events]
