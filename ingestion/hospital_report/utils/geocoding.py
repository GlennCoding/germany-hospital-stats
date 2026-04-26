from __future__ import annotations

import os
from dataclasses import dataclass
import requests
from shared.config import settings


@dataclass(frozen=True)
class GeocodeResult:
    status: str
    lat: float | None = None
    lng: float | None = None
    bundesland: str | None = None


def geocode_google(address: str, timeout_s: int = 10) -> GeocodeResult:
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": address, "key": settings.GOOGLE_MAPS_API_KEY}

    try:
        r = requests.get(url, params=params, timeout=timeout_s) # max 10 sek per requests
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        return GeocodeResult(status="ERROR")

    status = data.get("status", "ERROR")
    if status != "OK":
        return GeocodeResult(status=status)

    results = data.get("results") or []
    if not results:
        return GeocodeResult(status="ZERO_RESULTS")

    loc = (results[0].get("geometry") or {}).get("location") or {}
    lat = loc.get("lat")
    lng = loc.get("lng")
    if lat is None or lng is None:
        return GeocodeResult(status="ERROR")
    
    bundesland = None
    for component in results[0].get("address_components", []):
        if "administrative_area_level_1" in component.get("types", []):
            bundesland = component.get("long_name")
            break
    print("Bundesland!!!!!!: ", bundesland)

    return GeocodeResult(status="OK", lat=float(lat), lng=float(lng), bundesland=bundesland)
