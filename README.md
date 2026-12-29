![cellvane banner](assets/banner.svg)

# cellvane

Standalone weather, geocoding, routing, and location-audit microservice with Four-Zone data separation (KOGL/CDLA-2.0/ODbL) and MCP 2026-07-28.

- **License**: Apache-2.0 (Python standard library only, zero runtime dependencies)
- **Standalone Default Port**: `:8801`
- **Contracts**: Draft 2020-12 `v0.2.2` (`schemas/contracts/contracts.lock.json`)
- **Protocols**: HTTP/1.1, RFC 9457 `application/problem+json`, Stateless MCP `2026-07-28`

## Quickstart (Standalone)
```bash
python3 -m cellvane.cli serve --host 127.0.0.1 --port 8801
curl -fsS http://127.0.0.1:8801/health
curl -fsS http://127.0.0.1:8801/.well-known/sysruna-service.json
```

## EreOn MSA Integration
Configure `CELLVANE_URL=http://labs-cellvane:8801` and `EREON_LABS_REGISTRY=1` on `Sysruna/ereon`.

## Verification
```bash
python3 tools/verify_contracts.py
python3 tools/verify_license_zones.py
python3 -m unittest discover -s tests -v
```

- Portal: https://www.sysruna.com/oss/cellvane
