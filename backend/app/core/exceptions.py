# FILE:                  backend/app/core/exceptions.py
# PURPOSE:               Domain-specific exception hierarchy and FastAPI exception handlers returning structured, consistent JSON error payloads.
# FEATURES:              Platform error handling across F1-F26
# TECH:                  FastAPI `Request`, `JSONResponse`, `status`.
# CONTENTS TO IMPLEMENT:
#   - `class DomainError(Exception)`: base exception with `code`, `message`, `http_status`
#   - `NotFoundError`, `AuthenticationError`, `AuthorizationError`, `ValidationDomainError`, `ExternalProviderError`, `RateLimitError`, `CoolingOffError`
#   - `register_exception_handlers(app: FastAPI) -> None` mapping `DomainError` subclasses to clean JSON `{error: {code, message, details}}`
# INPUTS:                Exceptions raised by domain services.
# OUTPUTS:               Structured HTTP 4xx/5xx JSON responses without leaking stack traces or secrets.
# CONNECTS TO:           app/main.py, all domain `service.py` and `router.py` modules.
# DATA NOTES:            Safety-critical `NO_DATA` states are NOT errors—they are valid domain responses returned with HTTP 200 and `risk_level="NO_DATA"`.
# GOTCHAS:               Never swallow unexpected DB/security exceptions silently; log with correlation context while sanitizing client error output.
# TODO:                  1) Define `DomainError` hierarchy 2) Implement `register_exception_handlers(app)`.
