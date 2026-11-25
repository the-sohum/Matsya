# FILE:                  backend/alembic/versions/0001_initial_schema.py
# PURPOSE:               Initial Alembic migration creating PostGIS and pgvector extensions, all 31 application tables, spatial GIST indexes, vector index, and uniqueness constraints.
# FEATURES:              Full database schema for F1-F26 across all 5 Hackathon Tracks
# TECH:                  Alembic `op.*`, PostgreSQL UUID PKs, TIMESTAMPTZ, PostGIS `Geometry(..., srid=4326)` + GIST, pgvector `VECTOR(EMBEDDING_DIM)` + HNSW/IVFFlat.
# CONTENTS TO IMPLEMENT:
#   - Extension setup in `upgrade()`:
#     * `op.execute("CREATE EXTENSION IF NOT EXISTS postgis;")`
#     * `op.execute("CREATE EXTENSION IF NOT EXISTS vector;")`
#   - All 31 tables with UUID PKs (`gen_random_uuid()`), `TIMESTAMPTZ` timestamps (`created_at`, `updated_at`), and FKs:
#     1. `users` (phone_number unique, display_name, language, home_site_id, consent_phone_at, consent_location_at, is_active)
#     2. `emergency_contacts` (user_id FK, name, phone_number, opt_in_status PENDING/ACTIVE/DECLINED/REVOKED, opt_in_requested_at, opted_in_at)
#     3. `number_change_requests` (user_id FK, old_phone, new_phone, old_code_hash, new_code_hash, old_confirmed_at, new_confirmed_at, cooling_off_until, status, expires_at)
#     4. `website_login_codes` (code_hash, user_id nullable FK, phone_number, status PENDING/VERIFIED/EXPIRED, expires_at, verified_at)
#     5. `whatsapp_sessions` (phone_number unique, user_id nullable FK, state, context_jsonb, last_inbound_at)
#     6. `whatsapp_message_log` (wa_message_id UNIQUE, direction, phone_number, message_type, payload_jsonb, received_at)
#     7. `landing_sites` (code unique, name_en, name_kn, name_hi, district, exposure_factor, location Geometry(POINT, 4326) + GIST, hazard_radius_m, is_active)
#     8. `forecasts` (site_id FK, source, is_official, slot_start, slot_end, wave_height_m, wave_period_s, wind_speed_ms, current_speed_ms, fetched_at, is_valid, anomaly_score)
#     9. `status_cache` (site_id FK, slot_start, slot_end, risk_level GO/CAUTION/NO_GO/NO_DATA, reason_codes, source, is_official, last_updated, UNIQUE(site_id, slot_start))
#    10. `site_ratings` (site_id FK, slot_start, rating Calm/Moderate/Rough, score, factors_jsonb, computed_at, UNIQUE(site_id, slot_start))
#    11. `data_source_health` (source_name, checked_at, status HEALTHY/STALE/ANOMALOUS/ERROR, freshness_age_s, anomaly_flag, details_jsonb)
#    12. `subscriptions` (user_id FK, site_id FK, channel WHATSAPP/SMS/PUSH, preferred_send_time_ist, is_active, UNIQUE active per (user_id, site_id, channel) partial index)
#    13. `alert_log` (user_id FK, site_id FK, alert_type DAILY/URGENT/SOS/TRIP_OVERDUE, channel, template_name, status, idempotency_key UNIQUE, sent_at)
#    14. `satellite_provenance` (satellite_name, sensor_name, product_id, parameter, pass_timestamp, spatial_resolution_m, processing_timestamp, cloud_cover_pct, source_url)
#    15. `ocean_indicators` (site_id FK, provenance_id FK, sst_c, sst_anomaly_c, chl_a_mg_m3, chl_anomaly, observed_at, cloud_obscured)
#    16. `ocean_fronts` (provenance_id FK, detected_at, method, strength, geom Geometry(MULTILINESTRING, 4326) + GIST)
#    17. `fish_aggregation_zones` (site_id FK, provenance_id FK, centroid Geometry(POINT, 4326) + GIST, distance_km, bearing_deg, confidence LOW/MEDIUM/HIGH, index_score, valid_date)
#    18. `pfz_advisories` (site_id nullable FK, source, is_official, bulletin_date, advisory_text, geom Geometry(GEOMETRY, 4326) + GIST, portal_url)
#    19. `bloom_alerts` (site_id nullable FK, provenance_id FK, severity, cloud_obscured, notice_text, area_geom Geometry(POLYGON, 4326) + GIST, detected_at)
#    20. `cyclones` (imd_id unique, name, category, status, advisory_text, is_official, issued_at, updated_at)
#    21. `cyclone_track_points` (cyclone_id FK, point_time, category, wind_kt, position Geometry(POINT, 4326) + GIST, cone_geom Geometry(POLYGON, 4326) + GIST)
#    22. `safe_locations` (name_en, name_kn, name_hi, location_type HARBOUR/LANDING_SITE/RELIEF_SHELTER, site_id nullable FK, geom Geometry(POINT, 4326) + GIST, facilities_jsonb, is_active)
#    23. `restricted_zones` (name, zone_type, authority, geom Geometry(MULTIPOLYGON, 4326) + GIST, active_from, active_to, is_active)
#    24. `helplines` (name_en, name_kn, name_hi, category, phone_number, whatsapp_number, display_order, is_official, is_active)
#    25. `trips` (user_id FK, site_id nullable FK, started_at, expected_return_at, extended_until, checked_in_at, status ACTIVE/EXTENDED/SAFE/OVERDUE_REMINDED/ESCALATED, reminder_sent_at, escalated_at)
#    26. `sos_events` (user_id FK, location Geometry(POINT, 4326) + GIST, status ACTIVE/CANCELLED/RESOLVED, triggered_at, cancelled_at, notified_contacts_count)
#    27. `safe_route_requests` (user_id nullable FK, origin Geometry(POINT, 4326), target_safe_location_id FK, hazard_detected, route_geom Geometry(LINESTRING, 4326), distance_km, bearing_deg, requested_at)
#    28. `rag_documents` (title, source_org, doc_type, language, source_url, published_at, indexed_at, content_hash UNIQUE)
#    29. `rag_chunks` (document_id FK, chunk_index, content, language, embedding VECTOR(EMBEDDING_DIM) + HNSW/IVFFlat cosine index)
#    30. `chat_sessions` (user_id nullable FK, channel WEB/WHATSAPP, language, started_at)
#    31. `chat_messages` (session_id FK, role USER/ASSISTANT, content, intent, citations_jsonb, audio_path, created_at)
#   - `downgrade()` dropping tables in reverse dependency order
# INPUTS:                `EMBEDDING_DIM` from runtime config/env during migration execution.
# OUTPUTS:               Full relational, spatial, and vector database schema.
# CONNECTS TO:           backend/alembic/env.py, backend/db/init_extensions.sql, all `*/models.py` files.
# DATA NOTES:            All geometries use SRID 4326 (lon, lat order in PostGIS); all timestamps use TIMESTAMPTZ.
# GOTCHAS:               Read `EMBEDDING_DIM` carefully so `rag_chunks.embedding` matches `sentence-transformers` output dimension (TODO: confirm dimension).
# TODO:                  1) Execute `CREATE EXTENSION IF NOT EXISTS postgis;` and `CREATE EXTENSION IF NOT EXISTS vector;` first
#                        2) Create all 31 tables with UUID PKs, TIMESTAMPTZ, FKs, and partial unique index on active `subscriptions`
#                        3) Create GIST spatial indexes on all geometry columns and HNSW/IVFFlat index on `rag_chunks.embedding`.
