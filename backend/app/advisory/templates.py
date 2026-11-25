# FILE:                  backend/app/advisory/templates.py
# PURPOSE:               Deterministic localized message and reason-code template renderer supporting Kannada (`kn`), English (`en`), and Hindi (`hi`).
# FEATURES:              Site-wise status (F1), Automatic daily messages (F3), Urgent alerts (F4), SOS/Check-in/Route copy (F16, F19, F20)
# TECH:                  PyYAML loader reading `backend/config/message_templates.yaml` with strict fallback chain `kn` -> `en` -> `hi`.
# CONTENTS TO IMPLEMENT:
#   - `SUPPORTED_LANGUAGES = ("kn", "en", "hi")`
#   - `TemplateCatalog`: cached loader for `message_templates.yaml`
#   - `render_template(key: str, lang: str, context: dict[str, Any]) -> str` (applies fallback chain and appends required disclaimer)
#   - `localize_reason_codes(codes: Sequence[ReasonCode], lang: str) -> list[str]`
#   - `get_disclaimer(disclaimer_key: str, lang: str) -> str`
# INPUTS:                Template key, user preferred language (`kn`/`en`/`hi`), `ReasonCode` list, and structured context values.
# OUTPUTS:               Localized plain-language strings ready for REST API responses, WhatsApp messages, and TTS synthesis.
# CONNECTS TO:           backend/config/message_templates.yaml, app/advisory/service.py, app/alerts/service.py, app/safety/sos.py, app/whatsapp/flows_safety.py.
# DATA NOTES:            Default language is `kn` (Kannada); fallback order if a specific translation key is missing must be predictable (`requested` -> `en` -> `kn`).
# GOTCHAS:               NEVER pass template outputs through an LLM to rewrite safety alerts or disclaimers; format placeholders safely to avoid `KeyError`.
# TODO:                  1) Implement YAML catalog loader 2) Implement `render_template`, `localize_reason_codes`, and `get_disclaimer` with safe fallback.
