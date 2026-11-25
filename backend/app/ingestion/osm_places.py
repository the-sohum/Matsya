# FILE:                  backend/app/ingestion/osm_places.py
# PURPOSE:               OpenStreetMap Overpass API adapter used to discover and enrich Karnataka coastal harbours and relief shelter candidates for seeding.
# FEATURES:              Route to a safer location (F19)
# TECH:                  `httpx.AsyncClient` querying Overpass QL (`TODO: confirm endpoint/rate limits`), `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class OsmPlacesAdapter(BaseDataAdapter)`:
#     * `source_name = "OPENSTREETMAP_OVERPASS"`, `is_official = False`
#     * `async def fetch_coastal_harbours_and_shelters(bbox: tuple[float, float, float, float]) -> list[SafeLocationCandidate]`
#       (queries `harbour`, `marina`, `shelter` nodes/ways in coastal Karnataka bbox and normalizes centroids to `SRID 4326`)
# INPUTS:                Karnataka coastal bounding box (`TODO: confirm`).
# OUTPUTS:               Candidate `safe_locations` records for review/seeding into `seeds/safe_locations.yaml` or DB.
# CONNECTS TO:           app/ingestion/base.py, app/safety/models.py, backend/scripts/seed_db.py.
# DATA NOTES:            OSM data is community-maintained (`is_official=False`) and should be reviewed against official harbour/shelter lists before production use.
# GOTCHAS:               Respect Overpass API rate limits and timeouts; never query Overpass live during an emergency F19 safe-route request—read only from pre-seeded PostGIS `safe_locations`.
# TODO:                  1) Implement Overpass QL query for coastal harbours and shelters 2) Normalize way centroids to `(lon, lat)` `SRID 4326`.
