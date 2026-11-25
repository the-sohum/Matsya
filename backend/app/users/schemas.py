# FILE:                  backend/app/users/schemas.py
# PURPOSE:               Pydantic v2 schemas for user profile, emergency contact opt-in CRUD, WhatsApp web login start/polling, and JWT token responses.
# FEATURES:              Emergency contacts (F18), Account changes (F25), Website login via WhatsApp (F26)
# TECH:                  Pydantic v2 (`BaseModel`, `UUID`, `datetime`).
# CONTENTS TO IMPLEMENT:
#   - `WebLoginStartOut`: `login_id: UUID`, `code: str`, `whatsapp_deep_link: str`, `expires_at: datetime`
#   - `WebLoginStatusOut`: `status: Literal["PENDING", "VERIFIED", "EXPIRED"]`, `access_token: str | None`, `refresh_token: str | None`, `token_type: str = "bearer"`
#   - `RefreshTokenIn` / `TokenPairOut`: `refresh_token`, `access_token`
#   - `UserProfileOut`: `id`, `phone_number`, `display_name`, `fisher_id_code`, `language`, `home_site_id`, `consent_phone_at`, `consent_location_at`
#   - `UserProfileUpdateIn`: optional `display_name`, `fisher_id_code`, `language`, `home_site_id`
#   - `EmergencyContactCreateIn`: `name: str`, `phone_number: str`
#   - `EmergencyContactOut`: `id`, `name`, `phone_number`, `opt_in_status`, `opt_in_requested_at`, `opted_in_at`
# INPUTS:                HTTP payloads from Web App and service responses.
# OUTPUTS:               Validated user, contact, and JWT auth DTOs.
# CONNECTS TO:           app/users/router.py, app/users/service.py.
# DATA NOTES:            Mask or validate E.164 phone numbers cleanly in Pydantic validators.
# GOTCHAS:               `WebLoginStatusOut` only returns JWT tokens once `status == "VERIFIED"` and transitions the login code to `CONSUMED` so it cannot be replayed.
# TODO:                  1) Define auth, profile, and emergency contact Pydantic schemas.
