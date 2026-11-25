# FILE:                  backend/tests/test_satellite_eo.py
# PURPOSE:               Tests for satellite ocean front detection, cloud-masked algal bloom detection, risk isolation, and PFZ unavailable fallback.
# FEATURES:              Ocean front detection (F9), Fish aggregation index (F10), Official PFZ display (F11), Bloom watch (F15)
# TECH:                  `pytest`, `numpy`, synthetic 2D SST and chlorophyll-a arrays.
# CONTENTS TO IMPLEMENT:
#   - `test_ocean_front_detection_on_synthetic_sst_grid`: constructs synthetic 2D SST step-gradient array, verifies Sobel/Cayula-Cornillon detector outputs GeoJSON front lines labeled `"front detected"`
#   - `test_bloom_detection_with_cloud_mask_returns_no_clear_pass`: verifies cloud-masked pixels emit `"no clear pass"` caveat instead of false negatives
#   - `test_bloom_alert_never_alters_go_caution_no_go_status`: confirms high chlorophyll-a bloom alert leaves `status_cache` `GO`/`CAUTION`/`NO_GO` completely unchanged
#   - `test_pfz_unavailable_returns_empty_with_official_portal_note`: when INCOIS PFZ cannot be ingested, endpoint returns empty items plus official portal reference
#   - `test_fish_aggregation_index_includes_provenance_and_non_official_label`: checks distance, bearing, confidence band, and non-official disclaimer
# INPUTS:                Synthetic NumPy SST/chlorophyll-a/cloud-mask grids and mocked `status_cache` rows.
# OUTPUTS:               Assertions verifying Track 2 scientific algorithms and safety isolation rules.
# CONNECTS TO:           backend/app/satellite/fronts.py, backend/app/satellite/bloom.py, backend/app/satellite/fish_index.py, backend/app/advisory/rules.py.
# DATA NOTES:            Verify GeoJSON coordinate ordering `[lon, lat]` for SRID 4326 compliance.
# GOTCHAS:               Watch NaN propagation in NumPy gradient filters around masked coastal/cloud pixels.
# TODO:                  1) Build synthetic SST step array and cloud-masked Chl-a array 2) Assert GeoJSON output, `"no clear pass"` text, and zero side-effects on `status_cache`.
