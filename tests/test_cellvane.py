import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest
from cellvane.core import CellVaneEngine

class CellVaneTests(unittest.TestCase):
    def test_weather_cache_and_attribution(self):
        e = CellVaneEngine(60)
        _, d1 = e.weather_forecast({"lat": 37.5665, "lon": 126.9780, "provider": "kma-kogl1"})
        _, d2 = e.weather_forecast({"lat": 37.5670, "lon": 126.9782, "provider": "kma-kogl1"})
        self.assertFalse(d1["cacheHit"]); self.assertTrue(d2["cacheHit"]); self.assertEqual(d1["attribution"]["license"], "KOGL-Type-1")
    def test_odbl_merge_blocked(self):
        st, d = CellVaneEngine().geocode({"query": "Seoul", "provider": "photon-osm-produced", "merge_providers": True, "merge_with": ["overture-cdla2"]})
        self.assertEqual(st, 422); self.assertEqual(d["error"], "odbl_derivative_merge_blocked")
    def test_fuzzed_audit_logs(self):
        e = CellVaneEngine(); e.weather_forecast({"lat": 37.566512, "lon": 126.978012})
        l = e.location_audit_logs(); self.assertEqual(l["retentionDays"], 180); self.assertNotIn("37.566512", l["logs"][0]["fuzzedCell"])
    def test_transit_defaults_tago(self):
        _, d = CellVaneEngine().route({"origin": "A", "destination": "B", "mode": "transit"})
        self.assertEqual(d["engine"], "tago-transit")
