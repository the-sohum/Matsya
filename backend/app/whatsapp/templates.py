# FILE:                  backend/app/whatsapp/templates.py
# PURPOSE:               Loads Meta-approved WhatsApp template definitions (`whatsapp_meta_templates.yaml`) and builds positional variable payloads.
# FEATURES:              Daily messages (F3), Urgent alerts (F4), SOS (F16), Contact opt-in (F18), Number change (F25), Web login (F26)
# TECH:                  PyYAML loader over `backend/config/whatsapp_meta_templates.yaml`.
# CONTENTS TO IMPLEMENT:
#   - `MetaTemplateSpec(BaseModel)`: `meta_template_name`, `category`, `approval_status`, `languages`
#   - `load_meta_templates() -> dict[str, MetaTemplateSpec]`
#   - `build_template_components(template_name: str, lang: str, variables: list[str]) -> dict[str, Any]`
#   - `is_template_approved(template_name: str) -> bool` (checks explicit approval status; logs warning in local dev if `TODO: Meta approval required`)
# INPUTS:                `backend/config/whatsapp_meta_templates.yaml`, template name, language (`kn`/`en`/`hi`), parameter list.
# OUTPUTS:               Meta Cloud API `template` payload dictionary.
# CONNECTS TO:           backend/config/whatsapp_meta_templates.yaml, app/whatsapp/client.py, app/alerts/service.py.
# DATA NOTES:            All templates start with `approval_status: TODO: Meta approval required` until Meta Business verification passes.
# GOTCHAS:               Meta strictly matches language locale codes (`kn`, `en`, `hi`) and parameter count; mismatched counts fail API validation.
# TODO:                  1) Implement YAML catalog loader 2) Validate parameter count against template placeholders before API call.
