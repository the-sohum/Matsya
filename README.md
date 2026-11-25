<<<<<<< HEAD
# Fisher Safety App (Web App + WhatsApp)

![System Architecture](docs/assets/architecture.svg)

A **voice-first, Kannada-first** marine safety and advisory backend for small-scale fishermen on the **Karnataka coast**, supporting both a **mobile-first Web App** (`/api/v1` REST + OpenAPI) and **WhatsApp** (Meta Cloud API webhook + interactive conversation engine) over a single shared core of deterministic safety rules and domain services.

> **Scaffold Status:** This repository is an **architectural scaffold** built for parallel hackathon execution across 5 engineering tracks. All code, infrastructure, migration, seed, and test files contain **comment-only implementation specifications** (`Section 5` headers) with zero executable stubs and zero invented thresholds, helpline numbers, coordinates, or API endpoints (`TODO` markers where official values are required).

---

## Why This Exists & How It Differentiates

Official services like INCOIS (SAMUDRA, Sagar Vani, Machli) and ISRO (NABHMITRA) provide vital macro marine advisories. The **Fisher Safety App** bridges the last mile for small-scale Karnataka fishermen by being:

1. **Landing-Site & 3-Hour Slot Specific:** Status (`GO`, `CAUTION`, `NO_GO`, `NO_DATA`) per Karnataka landing site across today and the next 2–3 days.
2. **WhatsApp- & Voice-First (Kannada Primary):** Native Kannada (`kn`), English (`en`), and Hindi (`hi`) voice notes and ~3-line interactive WhatsApp menus—plus a low-bandwidth web companion (`ETag` + offline caching).
3. **Family-Safety Oriented:** Return-time trip check-in timers with automatic escalation and one-tap SOS strictly gated to opted-in (`YES`) emergency contacts.
4. **Satellite-Explained with Provenance:** SST, chlorophyll-a, ocean fronts, fish aggregation hints, algal bloom watch, and cyclone overlays backed by a `"satellite data used today"` provenance log—while strictly isolating deterministic risk evaluation from ML/EO/LLM outputs.

---

## High-Level System Overview

```mermaid
flowchart TB
    WEB["Mobile-First Web App (PWA)<br/>JWT Auth, ETag REST, Map"] -->|/api/v1| GW["FastAPI Gateway<br/>CORS, HMAC, Admin Key"]
    WA["WhatsApp Cloud API + Twilio SMS<br/>Voice Notes, Buttons, GPS Pins"] -->|/webhooks/whatsapp| GW

    GW --> T1["Track 1: advisory/ & alerts/<br/>Quality Gate, Deterministic Rules, Templates"]
    GW --> T2["Track 2: satellite/<br/>SST/Chl-a, Fronts, Fish Index, PFZ, Bloom, Cyclones"]
    GW --> T3["Track 3: safety/ & users/<br/>SOS, Opt-In Contacts, Safe Route, Check-In, Geofence"]
    GW --> T4["Track 4: whatsapp/ & voice_rag/<br/>FSM, Bhashini/AI4Bharat Speech, pgvector + Anthropic RAG"]

    T5["Track 5: jobs/ & ingestion/<br/>Single-Instance APScheduler (Asia/Kolkata) + 9 Adapters"] --> T1
    T5 --> T2
    T5 --> T3

    T1 & T2 & T3 & T4 --> DB[("PostgreSQL 16<br/>PostGIS SRID 4326 + pgvector")]
```

---

## Repository Layout & Hackathon Tracks

Browse the full file-by-file ownership index in [`docs/PROJECT_MAP.md`](docs/PROJECT_MAP.md).

| Track | Folder(s) Owned | Scope |
|---|---|---|
| **Track 1: Core Advisory & Rules** | `backend/app/advisory/`, `backend/app/alerts/`, `backend/config/thresholds.yaml`, `backend/config/message_templates.yaml` | Quality/anomaly gate (`F2`), deterministic Go/Caution/No-Go rules (`F1`), site ratings (`F12`), daily & urgent template alerts (`F3`, `F4`), low-bandwidth `ETag` summaries (`F7`) |
| **Track 2: Space/EO & GIS** | `backend/app/satellite/`, `backend/app/ingestion/incois_pfz.py`, `incois_bloom.py`, `nasa_gibs.py`, `copernicus_marine.py`, `isro_mosdac.py` | SST/Chl-a layers (`F8`), ocean front detection (`F9`), heuristic fish index (`F10`), official PFZ (`F11`), cyclone tracks (`F13`), provenance (`F14`), bloom watch (`F15`) |
| **Track 3: Safety & Geo-Routing** | `backend/app/safety/`, `backend/app/users/`, `backend/seeds/safe_locations.yaml`, `helplines.yaml`, `restricted_zones.yaml` | One-tap SOS (`F16`), helplines (`F17`), opt-in contacts (`F18`), PostGIS+OSRM safe routing (`F19`), trip check-in (`F20`), geofences (`F21`), WhatsApp Web login (`F26`) |
| **Track 4: WhatsApp & Voice/RAG** | `backend/app/whatsapp/`, `backend/app/voice_rag/`, `backend/config/whatsapp_meta_templates.yaml`, `intent_training.yaml` | WhatsApp FSM (`F22`–`F26`), Bhashini + AI4Bharat STT/TTS (`F5`), `scikit-learn` intent routing, `pgvector` + Anthropic grounded RAG (`F6`) |
| **Track 5: Platform, DB & Ingestion** | `docker-compose.yml`, `Makefile`, `backend/alembic/`, `backend/app/core/`, `backend/app/ingestion/`, `backend/app/jobs/`, `backend/app/admin/`, `backend/scripts/` | Local-first Docker + PostGIS + `pgvector`, 31-table initial schema, core protocols/security, INCOIS/IMD/fallback adapters, single-instance APScheduler, admin API, test harness |

---

## Quick-Start Workflow (Once Implemented)

1. **Copy environment template:** `cp .env.example .env` and fill local dev values (`DATABASE_URL`, `JWT_SECRET`, `ADMIN_API_KEY`, etc.).
2. **Boot local stack (zero paid cloud dependencies required):** `make up`
3. **Run initial PostGIS + `pgvector` migrations:** `make migrate`
4. **Load Karnataka seed schemas:** `make seed`
5. **Run a manual ingestion & rules cycle:** `docker compose exec backend python -m scripts.run_ingestion_once --all`
6. **Test WhatsApp flows locally without Meta public webhooks:** `docker compose exec backend python -m scripts.simulate_whatsapp_webhook`
7. **Export OpenAPI contract for frontend development:** `make openapi` -> `backend/openapi.yaml`
8. **Run test suite & linter:** `make test` and `make lint`

---

## Documentation Index

- [`docs/PROJECT_MAP.md`](docs/PROJECT_MAP.md) — Every file in the repository, its purpose, features, and Track Owner.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — Deep dive into the 5-tier architecture with three Mermaid diagrams.
- [`docs/FEATURES.md`](docs/FEATURES.md) — All 26 features (`F1`–`F26`) mapped to modules, endpoints, and status.
- [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) — All 9 external feeds, access methods (`TODO`), licenses, and fallbacks.
- [`docs/SAFETY_PRINCIPLES.md`](docs/SAFETY_PRINCIPLES.md) — Non-negotiable deterministic rules, `NO_DATA` fail-safe, and disclaimers.
- [`docs/WHATSAPP_FLOWS.md`](docs/WHATSAPP_FLOWS.md) — FSM states, interactive messaging rules, and Meta template checklist.
- [`frontend/README.md`](frontend/README.md) — Mobile-first web app (future PWA) specification and open decisions.
=======
# Fisherman
>>>>>>> 00b6265e044451af9f2c35889717d788e3716ec8
