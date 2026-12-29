# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations
from typing import Any
from cellvane.core import CellVaneEngine
from cellvane.http_base import make_handler, problem_json

TOOLS = [
    {"name": "weather_forecast", "description": "Grid-cached weather forecast with mandatory attribution.", "inputSchema": {"type": "object", "required": ["lat", "lon"]}},
    {"name": "geo_geocode", "description": "Zone-2 separated geocoding (blocks ODbL merges).", "inputSchema": {"type": "object", "required": ["query"]}},
    {"name": "geo_route", "description": "Routing envelope (Valhalla/GraphHopper/TAGO).", "inputSchema": {"type": "object", "required": ["origin", "destination"]}},
    {"name": "location_audit_logs", "description": "180-day fuzzed location audit log receipts.", "inputSchema": {"type": "object"}},
]

def create_handler():
    eng = CellVaneEngine()
    def call_tool(name: str, args: dict[str, Any]):
        return {"weather_forecast": eng.weather_forecast, "geo_geocode": eng.geocode, "geo_route": eng.route}.get(name, lambda _: (200, eng.location_audit_logs()) if name == "location_audit_logs" else (404, {"error": "unknown_tool", "detail": name}))(args)
    def route(method: str, path: str, body: dict[str, Any], tid: str):
        mapping = {("POST", "/v1/weather/forecast"): eng.weather_forecast, ("POST", "/v1/geo/geocode"): eng.geocode, ("POST", "/v1/geo/route"): eng.route}
        if (method, path) in mapping:
            st, d = mapping[(method, path)](body)
            return (st, problem_json(st, d["error"], "Error", d["detail"], path, tid), True) if st >= 400 else (st, d, False)
        if method == "GET" and path == "/v1/compliance/location-logs":
            return 200, eng.location_audit_logs(), False
        return None
    return make_handler(TOOLS, call_tool, route)
