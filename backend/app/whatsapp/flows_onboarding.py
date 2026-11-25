# FILE:                  backend/app/whatsapp/flows_onboarding.py
# PURPOSE:               Handles WhatsApp first-contact guided sign-up (language, home site, alert time, explicit consent) and website login code verification.
# FEATURES:              Sign-up via WhatsApp (F22), Website login via WhatsApp (F26)
# TECH:                  Interactive WhatsApp buttons/lists, `users/service.py`, `alerts/service.py`, `advisory/service.py`.
# CONTENTS TO IMPLEMENT:
#   - `async def handle_onboarding_step(db, session: WhatsAppSession, user: User, msg: InboundWhatsAppMessage, messaging: MessagingProvider) -> ConversationState`:
#     * Step 1 (`SELECT_LANG`): interactive buttons for Kannada (`kn`), English (`en`), Hindi (`hi`)
#     * Step 2 (`SELECT_SITE`): interactive list of Karnataka `landing_sites`
#     * Step 3 (`SELECT_ALERT_TIME`): interactive quick choices / HH:MM input in `Asia/Kolkata`
#     * Step 4 (`CONSENT`): explicit opt-in consent to store phone number and location (`consent_phone_at`, `consent_location_at`), creates active `Subscription`, transitions to `IDLE_MENU`
#   - `async def handle_web_login_code(db, user: User, code_text: str, messaging: MessagingProvider) -> bool`:
#     * Validates one-time code from `"Login with WhatsApp"` deep link via `UserService.verify_whatsapp_web_login_code`, confirms login in chat
# INPUTS:                `WhatsAppSession.context_jsonb` step state, interactive button/list IDs, login deep-link code text.
# OUTPUTS:               Populated `User` profile, explicit consent timestamps, `Subscription` row, or verified `WebsiteLoginCode`.
# CONNECTS TO:           app/whatsapp/state_machine.py, app/users/service.py, app/alerts/service.py, app/advisory/service.py.
# DATA NOTES:            Store explicit UTC timestamps for `consent_phone_at` and `consent_location_at`; never auto-subscribe without user consent.
# GOTCHAS:               WhatsApp interactive list messages support at most 10 rows per section—paginate or group Karnataka landing sites by district if > 10 sites.
# TODO:                  1) Implement 4-step interactive onboarding flow with district-grouped site lists 2) Implement web login code extraction and verification.
