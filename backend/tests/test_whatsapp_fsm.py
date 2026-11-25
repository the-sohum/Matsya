# FILE:                  backend/tests/test_whatsapp_fsm.py
# PURPOSE:               Tests for WhatsApp conversation state machine transitions, interactive menus, safe-route pin handling, two-sided number change, and web login.
# FEATURES:              Emergency contacts opt-in (F18), Safe route (F19), WhatsApp onboarding (F22), Q&A (F23), SOS menu (F24), Account changes (F25), Web login (F26)
# TECH:                  `pytest`, `pytest-asyncio`, mocked WhatsApp Cloud API client & HMAC webhook payloads.
# CONTENTS TO IMPLEMENT:
#   - `test_first_message_triggers_onboarding_and_records_consent`: `NEW_USER` collects language, home site, alert time, and explicit phone/location consent
#   - `test_sos_menu_and_location_pin_triggers_safe_route`: interactive SOS menu selection + shared GPS pin transitions to `AWAITING_SAFE_ROUTE_PIN` and returns nearest safe harbour
#   - `test_contact_opt_in_yes_activates_contact`: inbound `"YES"` from invited emergency contact transitions contact from `PENDING` to `ACTIVE`
#   - `test_two_sided_number_change_enforces_codes_and_cooling_off`: requires confirmation codes from BOTH old and new numbers, enforces `NUMBER_CHANGE_COOLING_OFF_H`, and sends security notice to old number
#   - `test_web_login_code_matching_activates_jwt_session`: inbound code matching `website_login_codes` marks session verified for polling endpoint
#   - `test_webhook_deduplicates_wa_message_id`: duplicate `wa_message_id` webhook delivery is ignored cleanly
# INPUTS:                Simulated Meta Cloud API webhook payloads and HMAC-SHA256 signatures.
# OUTPUTS:               Assertions verifying FSM transitions, outbound template/interactive calls, and database state.
# CONNECTS TO:           backend/app/whatsapp/webhook.py, backend/app/whatsapp/state_machine.py, backend/app/whatsapp/flows_*.py, backend/app/users/service.py.
# DATA NOTES:            Test 24-hour customer service window checks for business-initiated vs session replies.
# GOTCHAS:               Ensure free text, voice notes, and GPS pins arriving in ANY unexpected FSM state are handled gracefully without dead-ending the user.
# TODO:                  1) Build helper factories for Meta webhook text/button/location events 2) Test every FSM flow and edge case listed above.
