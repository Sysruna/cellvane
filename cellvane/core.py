# SPDX-License-Identifier: Apache-2.0
"""Four-Zone weather, geocoding, routing, and fuzzed location audit store."""
from __future__ import annotations
import hashlib, time
from typing import Any

WEATHER_PROVIDERS: dict[str, dict[str, Any]] = {
    "kma-kogl1": {"source": "Korea Meteorological Administration API Hub", "license": "KOGL-Type-1", "attributionRequired": True},
    "noaa-open": {"source": "NOAA Open Data (GFS/HRRR)", "license": "Public-Domain", "attributionRequired": True},
    "ecmwf-ccby4": {"source": "ECMWF Open Data (IFS/AIFS)", "license": "CC-BY-4.0", "attributionRequired": True},
    "dwd-icon": {"source": "Deutscher Wetterdienst (ICON)", "license": "CC-BY-4.0", "attributionRequired": True},
}
GEO_PROVIDERS: dict[str, dict[str, Any]] = {
    "juso-kogl1": {"source": "MOIS Road Name Address DB", "license": "KOGL-Type-1", "odbl": False, "attributionRequired": True},
    "overture-cdla2": {"source": "Overture Maps Places", "license": "CDLA-Permissive-2.0", "odbl": False, "attributionRequired": True},
    "photon-osm-produced": {"source": "OpenStreetMap contributors (Produced Work)", "license": "ODbL-1.0", "odbl": True, "attributionRequired": True},
}
ROUTE_ENGINES: dict[str, dict[str, Any]] = {
    "valhalla": {"source": "Valhalla Routing Engine", "license": "MIT", "attributionRequired": True},
    "graphhopper": {"source": "GraphHopper", "license": "Apache-2.0", "attributionRequired": True},
    "tago-transit": {"source": "MOLIT TAGO Public Transit API", "license": "KOGL-Type-1", "attributionRequired": True},
}

def _grid_cell(lat: float, lon: float, precision: int = 3) -> str:
    p = max(1, min(4, int(precision)))
    step = {1: 1.0, 2: 0.1, 3: 0.05, 4: 0.01}[p]
    return f"{round(round(lat / step) * step, 4):.4f},{round(round(lon / step) * step, 4):.4f}:p{p}"

class CellVaneEngine:
    def __init__(self, cache_ttl_sec: int = 900) -> None:
        self.cache_ttl_sec = cache_ttl_sec
        self._weather_cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self._audit_logs: list[dict[str, Any]] = []
        self._prev_digest = "sha256:" + ("0" * 64)

    def _record_audit(self, action: str, lat: float, lon: float, provider: str) -> dict[str, Any]:
        entry = {
            "receipt_version": "0.2.2", "action": action, "provider": provider,
            "fuzzedCell": _grid_cell(lat, lon, 4), "retentionDays": 180,
            "timestamp_unix_ms": int(time.time() * 1000), "prev_receipt_digest": self._prev_digest,
        }
        entry["receipt_digest"] = "sha256:" + hashlib.sha256(repr(sorted(entry.items())).encode()).hexdigest()
        self._prev_digest = entry["receipt_digest"]
        self._audit_logs = (self._audit_logs + [entry])[-500:]
        return entry

    def weather_forecast(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        try: lat, lon = float(payload["lat"]), float(payload["lon"])
        except (KeyError, TypeError, ValueError): return 400, {"error": "invalid_coordinates", "detail": "numeric lat and lon required"}
        provider = str(payload.get("provider") or "kma-kogl1")
        if provider not in WEATHER_PROVIDERS: return 400, {"error": "unsupported_provider", "detail": f"invalid provider: {provider}"}
        key = f"{provider}:{_grid_cell(lat, lon, int(payload.get('grid_precision') or 3))}"
        now = time.monotonic()
        if key in self._weather_cache and self._weather_cache[key][0] > now:
            data = dict(self._weather_cache[key][1]); data["cacheHit"] = True; return 200, data
        data = {"gridCell": _grid_cell(lat, lon, int(payload.get("grid_precision") or 3)), "provider": provider, "ttlSec": self.cache_ttl_sec, "cacheHit": False, "forecast": {"mode": "adapter-envelope", "status": "ready", "items": []}, "attribution": WEATHER_PROVIDERS[provider]}
        self._weather_cache[key] = (now + self.cache_ttl_sec, data)
        self._record_audit("weather.forecast", lat, lon, provider)
        return 200, data

    def geocode(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        query = str(payload.get("query") or "").strip()
        if not query: return 400, {"error": "query_required", "detail": "non-empty query required"}
        provider = str(payload.get("provider") or "juso-kogl1")
        if provider not in GEO_PROVIDERS: return 400, {"error": "unsupported_provider", "detail": f"invalid provider: {provider}"}
        if bool(payload.get("merge_providers", False)):
            sel = [provider] + [str(x) for x in (payload.get("merge_with") or []) if str(x) in GEO_PROVIDERS]
            if any(GEO_PROVIDERS[p]["odbl"] for p in sel) and any(not GEO_PROVIDERS[p]["odbl"] for p in sel):
                return 422, {"error": "odbl_derivative_merge_blocked", "detail": "ODbL cannot be merged with non-ODbL sources."}
        return 200, {"query": query, "provider": provider, "collectiveDbIsolated": True, "results": [], "attribution": GEO_PROVIDERS[provider]}

    def route(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        if not payload.get("origin") or not payload.get("destination"): return 400, {"error": "endpoints_required", "detail": "origin and destination required"}
        mode = str(payload.get("mode") or "car")
        engine = str(payload.get("engine") or ("tago-transit" if mode == "transit" else "valhalla"))
        if engine not in ROUTE_ENGINES: return 400, {"error": "unsupported_engine", "detail": f"invalid engine: {engine}"}
        return 200, {"mode": mode, "engine": engine, "origin": payload["origin"], "destination": payload["destination"], "legs": [], "attribution": ROUTE_ENGINES[engine]}

    def location_audit_logs(self) -> dict[str, Any]:
        return {"retentionDays": 180, "count": len(self._audit_logs), "logs": list(self._audit_logs)}
