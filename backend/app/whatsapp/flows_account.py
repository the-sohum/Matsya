# FILE:                  backend/app/whatsapp/flows_account.py
# PURPOSE:               Handles WhatsApp account management: display name/ID, language, home site, alert schedule, unsubscribe, and two-sided phone number change.
# FEATURES:              Account changes on WhatsApp (F25)
# TECH:                  Interactive WhatsApp menus, `users/service.py`, `alerts/service.py`, `NUMBER_CHANGE_COOLING_OFF_H`.
# CONTENTS TO IMPLEMENT:
#   - `async def send_account_menu(phone: str, lang: str, messaging: MessagingProvider) -> None`
#     (interactive list: Change Language, Change Home Site, Change Daily Alert Time, Update Display Name/ID, Change Phone Number, Unsubscribe)
#   - `async def handle_account_action(db, session, user, msg: InboundWhatsAppMessage, messaging: MessagingProvider) -> ConversationState`
#   - `async def handle_number_change_flow(db, session, user, msg: InboundWhatsAppMessage, messaging: MessagingProvider) -> ConversationState`:
#     * Collects new phone number -> invokes `UserService.initiate_number_change`
#     * Sends confirmation code to OLD number and confirmation code to NEW number
#     * Confirms each side independently; enforces `NUMBER_CHANGE_COOLING_OFF_H` cooling-off window; sends final security notice to old number upon completion
# INPUTS:                `WhatsAppSession` state (`ACCOUNT_MENU`, `NUMBER_CHANGE_2FA`), interactive selections, OTP codes.
# OUTPUTS:               Updated `User` preferences, `Subscription` schedule/unsubscription, and `NumberChangeRequest` audit state.
# CONNECTS TO:           app/whatsapp/state_machine.py, app/users/service.py, app/alerts/service.py, app/jobs/safety_jobs.py.
# DATA NOTES:            Do not mutate `users.phone_number` immediately; wait until both old and new codes are verified AND `NUMBER_CHANGE_COOLING_OFF_H` elapses.
# GOTCHAS:               Always send a final security notice to the old WhatsApp number when the swap completes so account hijacking is detectable.
# TODO:                  1) Implement interactive account settings menu 2) Implement unsubscribe confirmation 3) Implement two-sided number change FSM steps.
