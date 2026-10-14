"""Focos de calor satelitales (NASA FIRMS). Opcional: requiere FIRMS_MAP_KEY gratuita.
Verifica formato y fuentes vigentes en la documentación oficial de FIRMS."""
import csv
import io
import os
import time

import httpx

# west, south, east, north (zona Paute y alrededores; ajústala)
AREA = os.getenv("FIRMS_AREA", "-79.2,-3.1,-78.4,-2.5")
_cache = {"t": 0.0, "datos": []}


def focos() -> list[dict]:
    clave = os.getenv("FIRMS_MAP_KEY")
    if not clave:
        return []
    if time.time() - _cache["t"] < 900:  # 15 min
        return _cache["datos"]
    url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{clave}/VIIRS_SNPP_NRT/{AREA}/1"
    try:
        r = httpx.get(url, timeout=15)
        r.raise_for_status()
        filas = csv.DictReader(io.StringIO(r.text))
        datos = [{"lat": float(f["latitude"]), "lng": float(f["longitude"]),
                  "fecha": f.get("acq_date"), "hora": f.get("acq_time")} for f in filas]
    except Exception:
        return _cache["datos"]
    _cache.update(t=time.time(), datos=datos)
    return datos
