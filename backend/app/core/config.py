# FILE:                  backend/app/core/config.py
# PURPOSE:               Strongly typed application settings loaded from environment variables and `.env` via `pydantic-settings`.
# FEATURES:              Platform configuration across F1-F26
# TECH:                  `pydantic-settings` (`BaseSettings`, `SettingsConfigDict`), `functools.lru_cache`.
# CONTENTS TO IMPLEMENT:
#   - `Settings(BaseSettings)`:
#     * Database: `DATABASE_URL: str`
#     * Security/Auth: `JWT_SECRET: str`, `JWT_ALGORITHM: str`, `ACCESS_TOKEN_EXPIRE_MINUTES: int`, `ADMIN_API_KEY: str`
#     * LLM & RAG: `ANTHROPIC_API_KEY: str | None`, `EMBEDDING_MODEL: str`, `EMBEDDING_DIM: int`
#     * Speech/Translation: `BHASHINI_USER_ID: str | None`, `BHASHINI_API_KEY: str | None`, `AUDIO_CACHE_DIR: str`
#     * WhatsApp & SMS: `WHATSAPP_TOKEN: str | None`, `WHATSAPP_PHONE_NUMBER_ID: str | None`, `WHATSAPP_VERIFY_TOKEN: str | None`, `WHATSAPP_APP_SECRET: str | None`,
#       `TWILIO_ACCOUNT_SID: str | None`, `TWILIO_AUTH_TOKEN: str | None`, `TWILIO_FROM: str | None`
#     * Earth Observation: `COPERNICUS_MARINE_USER: str | None`, `COPERNICUS_MARINE_PASSWORD: str | None`, `MOSDAC_USER: str | None`, `MOSDAC_PASSWORD: str | None`
#     * Safety & Behaviour: `MAX_FORECAST_AGE_H: int`, `TRIP_GRACE_MINUTES: int`, `NUMBER_CHANGE_COOLING_OFF_H: int`, `DEFAULT_LANGUAGE: str`, `TZ: str`, `CORS_ORIGINS: list[str]`, `OSRM_BASE_URL: str | None`
#   - `@lru_cache def get_settings() -> Settings`
# INPUTS:                Environment variables / `.env` file matching `.env.example`.
# OUTPUTS:               Immutable cached `Settings` singleton.
# CONNECTS TO:           .env.example, app/main.py, app/core/database.py, app/core/security.py, all services & adapters.
# DATA NOTES:            `TZ` defaults to `Asia/Kolkata`; `DEFAULT_LANGUAGE` defaults to `kn`; numeric operational parameters must come from env/config without inventing unverified defaults.
# GOTCHAS:               Parse comma-separated `CORS_ORIGINS` cleanly in a Pydantic validator so both JSON lists and CSV strings work in `.env`.
# TODO:                  1) Define `Settings` fields matching `.env.example` 2) Add `CORS_ORIGINS` validator 3) Implement cached `get_settings()`.
