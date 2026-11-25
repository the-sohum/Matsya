# FILE:                  backend/app/core/security.py
# PURPOSE:               Cryptographic and authentication primitives: JWT token issue/verify, `X-Admin-API-Key` validation, one-time code hashing, and Meta webhook HMAC verification.
# FEATURES:              Web JWT auth (F26), Admin route protection, WhatsApp webhook security
# TECH:                  `python-jose` (HS256 JWT), Python `hmac`/`hashlib` (`sha256`, `compare_digest`), `secrets`.
# CONTENTS TO IMPLEMENT:
#   - `create_access_token(user_id: UUID, expires_delta: timedelta | None = None) -> str`
#   - `create_refresh_token(user_id: UUID) -> str`
#   - `decode_jwt_token(token: str) -> dict[str, Any]`
#   - `hash_otp_code(code: str) -> str` / `verify_otp_code(code: str, code_hash: str) -> bool`
#   - `verify_whatsapp_signature(raw_body: bytes, signature_header: str | None, app_secret: str) -> bool` (validates `X-Hub-Signature-256: sha256=...`)
#   - `verify_admin_api_key(api_key: str | None, expected_key: str) -> bool` (constant-time `hmac.compare_digest`)
# INPUTS:                `JWT_SECRET`, `ADMIN_API_KEY`, `WHATSAPP_APP_SECRET` from `Settings`; HTTP headers and raw webhook body.
# OUTPUTS:               Signed JWT strings, decoded claims, and constant-time verification booleans.
# CONNECTS TO:           app/core/config.py, app/core/dependencies.py, app/users/service.py, app/whatsapp/webhook.py, app/admin/router.py.
# DATA NOTES:            Store only hashed OTP/login/number-change codes in the database—never plaintext codes.
# GOTCHAS:               Meta `X-Hub-Signature-256` MUST be computed against the exact raw request body bytes before JSON parsing; use `hmac.compare_digest` to prevent timing attacks.
# TODO:                  1) Implement JWT access/refresh helpers 2) Implement HMAC-SHA256 webhook verifier 3) Implement constant-time admin key and OTP hash helpers.
