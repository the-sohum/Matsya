# FILE:                  backend/app/ingestion/isro_mosdac.py
# PURPOSE:               ISRO MOSDAC satellite ocean and meteorological product adapter (SST, chlorophyll, INSAT cloud imagery).
# FEATURES:              Satellite layers (F8), Cyclone cloud imagery (F13), Provenance (F14)
# TECH:                  `httpx.AsyncClient`, `xarray` / `rasterio` (`MOSDAC_USER`, `MOSDAC_PASSWORD`), `BaseDataAdapter`.
# CONTENTS TO IMPLEMENT:
#   - `class IsroMosdacAdapter(BaseDataAdapter)`:
#     * `source_name = "ISRO_MOSDAC"`, `is_official = True` (official ISRO EO data; check product metadata)
#     * `product_ids = "TODO: confirm MOSDAC Oceansat-3 / INSAT-3D/3DR product IDs and API endpoints"`
#     * `async def fetch_latest_products(target_date: date) -> list[EoGridRecord]`
# INPUTS:                `MOSDAC_USER`, `MOSDAC_PASSWORD` from `Settings` (registration `TODO`).
# OUTPUTS:               `EoGridRecord` datasets/metadata and INSAT cloud imagery references.
# CONNECTS TO:           app/ingestion/base.py, app/satellite/layers.py, app/satellite/cyclones.py, app/satellite/provenance.py, app/jobs/satellite_jobs.py.
# DATA NOTES:            MOSDAC requires portal registration and session/token login (`TODO: confirm`).
# GOTCHAS:               Handle missing MOSDAC credentials gracefully during local hackathon boot so `docker-compose up` never fails.
# TODO:                  1) Complete MOSDAC registration and confirm product IDs/endpoints 2) Implement authenticated download & provenance extraction.
