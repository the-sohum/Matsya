# FILE:                  backend/scripts/seed_db.py
# PURPOSE:               Idempotent CLI script seeding `landing_sites`, `safe_locations`, `helplines`, and `restricted_zones` from YAML files into Postgres/PostGIS.
# FEATURES:              Landing sites (F1), Helplines (F17), Safe locations (F19), Restricted zones (F21)
# TECH:                  `asyncio`, `PyYAML`, `async_session_factory`, GeoAlchemy2 / PostGIS `ST_SetSRID(ST_MakePoint(lon, lat), 4326)`.
# CONTENTS TO IMPLEMENT:
#   - `async def seed_all(db: AsyncSession) -> dict[str, int]`
#   - `seed_landing_sites(db, path)` (skips/warns cleanly on entries with `TODO` placeholder coordinates)
#   - `seed_safe_locations(db, path)`
#   - `seed_helplines(db, path)`
#   - `seed_restricted_zones(db, path)` (no-op cleanly when `zones: []`)
#   - `main()` CLI entrypoint (`python -m scripts.seed_db`)
# INPUTS:                `backend/seeds/*.yaml`.
# OUTPUTS:               Upserted PostGIS/PostgreSQL seed rows and summary counts.
# CONNECTS TO:           backend/seeds/*.yaml, app/core/database.py, app/advisory/models.py, app/safety/models.py, Makefile (`seed`).
# DATA NOTES:            PostGIS `ST_MakePoint(lon, lat)` takes longitude first, latitude second (`SRID 4326`).
# GOTCHAS:               Must be strictly idempotent (`ON CONFLICT DO UPDATE` by unique `code`/`name`) so `make seed` can be re-run safely anytime.
# TODO:                  1) Implement YAML loaders and idempotent upserts 2) Skip `TODO` placeholder rows safely during early local boot.
