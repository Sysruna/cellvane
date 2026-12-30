<p align="center">
  <img src="./assets/banner.svg" alt="cellvane — Grid-Level Spatiotemporal Weather, Geocoding & Four-Zone Geo Audit" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Sysruna/cellvane/actions/workflows/ci.yml"><img src="https://github.com/Sysruna/cellvane/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/Sysruna/cellvane/releases/tag/v0.2.2"><img src="https://img.shields.io/badge/Release-v0.2.2-6366f1?style=flat-square" alt="Release v0.2.2" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-3b82f6?style=flat-square" alt="Apache-2.0" /></a>
  <a href="./llms.txt"><img src="https://img.shields.io/badge/AI%20Index-llms.txt-22d3ee?style=flat-square" alt="llms.txt" /></a>
  <a href="https://www.sysruna.com/oss/cellvane"><img src="https://img.shields.io/badge/Portal-sysruna.com%2Foss%2Fcellvane-0ea5e9?style=flat-square" alt="Portal" /></a>
</p>

# cellvane — Grid-Level Spatiotemporal Weather, Geocoding & Four-Zone Geo Audit

[Korean (`README.ko.md`)](./README.ko.md) · [Agent Spec (`llms.txt`)](./llms.txt) · [Full Context (`llms-full.txt`)](./llms-full.txt) · [Showcase](https://www.sysruna.com/oss/cellvane)

> Zero-dependency Python microservice for weather forecasts, geocoding, routing, and Four-Zone geospatial data compliance (KOGL / CDLA-2.0 / ODbL).

## Architecture & Open-Standards Design

`cellvane` isolates geospatial and meteorological queries behind a clean, vendor-neutral HTTP and stateless MCP `2026-07-28` boundary so any AI agent framework can consume location-aware context without leaking provider keys or mixing incompatible map/data licenses.

| Zone | Scope | Typical Open Data License | Handling |
| :--- | :--- | :--- | :--- |
| **Core Runtime** | Python 3.12 stdlib engine, MCP & HTTP router | `Apache-2.0` | Directly linked |
| **Weather / Grids** | Spatiotemporal forecast cells & telemetry | `KOGL` / `CDLA-2.0` / `CC-BY-4.0` | Isolated API boundary |
| **Base Maps / Routes** | Geocoding & road-graph routing | `ODbL` (e.g. OSM/OSRM) | Isolated adapter boundary |
| **Audit Ledger** | Location query logs & redaction receipts | Internal JSONL / RFC 8785 | Read-only safe |

- **Zero external runtime dependencies**: Runs on Python 3.12 standard library alone (`read_only: true`, `cap_drop: ALL`, `96 MB` memory budget).
- **Standalone & interoperable**: Works on `127.0.0.1:8801` with any MCP client, HTTP agent, or behind [`Sysruna/ereon`](https://github.com/Sysruna/ereon).

## Quickstart (Standalone)

```bash
# Python CLI
python3 -m cellvane.cli serve --host 127.0.0.1 --port 8801

# Docker
docker build -t sysruna-cellvane .
docker run --rm -p 127.0.0.1:8801:8801 --read-only --cap-drop ALL sysruna-cellvane
```

## Endpoints

| Method | Path | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` / `/ready` | Liveness and readiness probes |
| `GET` | `/.well-known/sysruna-service.json` | Machine-readable service manifest & MCP tool index |
| `GET` | `/.well-known/oauth-protected-resource` | OAuth 2.1 protected resource metadata |
| `GET` | `/llms.txt` | Agent-readable service guide |
| `POST` | `/mcp` | Stateless MCP `2026-07-28` JSON-RPC endpoint |

## Stateless MCP `2026-07-28` Usage

```bash
# Discover tools
curl -fsS -X POST http://127.0.0.1:8801/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

# Call weather_forecast
curl -fsS -X POST http://127.0.0.1:8801/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"weather_forecast","arguments":{"lat":37.5665,"lon":126.978}}}'
```

Exposed tools: `weather_forecast`, `geo_geocode`, `geo_route`, `location_audit_logs`.

## Error Format (RFC 9457)

Errors return `application/problem+json` with `type: "urn:x-sysruna:problem:cellvane/<code/>"`, `title`, `status`, `detail`, `retryable`, and `trace_id`.

## Integration with `Sysruna/ereon`

```bash
# Point any EreOn gateway instance at your standalone cellvane deployment
export CELLVANE_URL=http://127.0.0.1:8801
```

Optional environment variables: `CELLVANE_HOST` (default `127.0.0.1`), `CELLVANE_PORT` (default `8801`), `CELLVANE_API_TOKEN` (optional Bearer auth).

## Verification

```bash
python3 tools/verify_contracts.py
python3 tools/verify_license_zones.py
python3 -m unittest discover -s tests -v
```

<!-- sysruna-ecosystem-v022 -->
## Sysruna Agent-Native Control Plane (31 Modular Repositories)

Every module in the **[Sysruna](https://github.com/Sysruna)** ecosystem is **100% standalone**, vendor-neutral, licensed under **Apache-2.0**, and shares **byte-pinned `v0.2.2` Draft 2020-12 JSON Schema contracts**, **RFC 9457 Problem Details**, and **stateless MCP `2026-07-28`**. Compose any subset independently or orchestrate **29 registered downstream services** behind [`Sysruna/ereon`](https://github.com/Sysruna/ereon) (`factscan` incubates Stage-1 inside `siftdex`).

- **Identity & Secrets**: [`ufq-id`](https://github.com/Sysruna/ufq-id) · [`safedok`](https://github.com/Sysruna/safedok) · [`sigpass`](https://github.com/Sysruna/sigpass)
- **Governance, Evaluation, Grants & Discovery**: [`rolemd`](https://github.com/Sysruna/rolemd) · [`vestmd`](https://github.com/Sysruna/vestmd) · [`agentapis`](https://github.com/Sysruna/agentapis) · [`toolskim`](https://github.com/Sysruna/toolskim) · [`gorigate`](https://github.com/Sysruna/gorigate) · [`spanproof`](https://github.com/Sysruna/spanproof) · [`seednow`](https://github.com/Sysruna/seednow) · [`factscan`](https://github.com/Sysruna/factscan)
- **Memory, Kinship & Routing**: [`memseal`](https://github.com/Sysruna/memseal) · [`wayve`](https://github.com/Sysruna/wayve) · [`fromfive`](https://github.com/Sysruna/fromfive) · [`folkdex`](https://github.com/Sysruna/folkdex)
- **Execution, Browser, Voice, KVM, Spatial & Alerts**: [`kaged`](https://github.com/Sysruna/kaged) · [`leowser`](https://github.com/Sysruna/leowser) · [`clearsip`](https://github.com/Sysruna/clearsip) · [`knokup`](https://github.com/Sysruna/knokup) · [`brefin`](https://github.com/Sysruna/brefin) · [`cellvane`](https://github.com/Sysruna/cellvane) · [`siftdex`](https://github.com/Sysruna/siftdex) · [`keyhelm`](https://github.com/Sysruna/keyhelm) · [`tiltmo`](https://github.com/Sysruna/tiltmo)
- **Orchestration, Stage, Intents, Intake & Settlement**: [`ereon`](https://github.com/Sysruna/ereon) · [`syncdok`](https://github.com/Sysruna/syncdok) · [`relaypad`](https://github.com/Sysruna/relaypad) · [`vroker`](https://github.com/Sysruna/vroker) · [`mimeroom`](https://github.com/Sysruna/mimeroom) · [`podtap`](https://github.com/Sysruna/podtap) · [`askbay`](https://github.com/Sysruna/askbay)

Indexes: [Portal (`www.sysruna.com/oss`)](https://www.sysruna.com/oss) · [Org Profile](https://github.com/Sysruna) · [OSS Benchmarks](https://github.com/Sysruna/.github/blob/main/docs/OSS_BENCHMARKS.md) · [`llms.txt`](https://www.sysruna.com/llms.txt) · [`llms-full.txt`](https://www.sysruna.com/llms-full.txt)
<!-- /sysruna-ecosystem-v022 -->
