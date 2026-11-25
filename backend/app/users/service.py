# FILE:                  backend/app/users/service.py
# PURPOSE:               Business logic for WhatsApp-keyed user onboarding, emergency contact opt-in `YES` workflow, two-sided phone number change, and web login code verification.
# FEATURES:              Emergency contacts (F18), WhatsApp sign-up (F22), Account changes (F25), Website login via WhatsApp (F26)
# TECH:                  SQLAlchemy async queries, `core/security.py` (JWT & OTP hashing), `MessagingProvider`, `NUMBER_CHANGE_COOLING_OFF_H`.
# CONTENTS TO IMPLEMENT:
#   - `class UserService`:
#     * `async def get_or_create_by_phone(db, phone_number: str) -> tuple[User, bool]`
#     * `async def update_profile(db, user: User, data: UserProfileUpdateIn) -> UserProfileOut`
#     * `async def add_emergency_contact(db, user: User, data: EmergencyContactCreateIn, messaging: MessagingProvider) -> EmergencyContactOut`
#       (creates `PENDING` contact and dispatches Meta opt-in request template asking contact to reply `YES`)
#     * `async def handle_contact_opt_in_reply(db, contact_phone: str, reply_text: str) -> bool`
#       (if `YES`, sets `opt_in_status="ACTIVE"` and `opted_in_at=now`; if `NO`/`STOP`, sets `DECLINED`/`REVOKED`)
#     * `async def remove_emergency_contact(db, user_id: UUID, contact_id: UUID) -> None`
#     * `async def initiate_number_change(db, user: User, new_phone: str, messaging: MessagingProvider) -> NumberChangeRequest`
#       (generates separate confirmation codes for old & new numbers)
#     * `async def confirm_number_change_side(db, phone: str, code: str, messaging: MessagingProvider) -> NumberChangeRequest`
#       (marks old/new confirmed; once both confirmed, starts `NUMBER_CHANGE_COOLING_OFF_H` timer; finalizes swap after cooling-off and sends security notice to old number)
#     * `async def start_whatsapp_web_login(db) -> WebLoginStartOut`
#     * `async def verify_whatsapp_web_login_code(db, phone_number: str, code: str) -> bool`
#     * `async def poll_whatsapp_web_login(db, login_id: UUID) -> WebLoginStatusOut`
# INPUTS:                Phone numbers, OTP codes, `UserProfileUpdateIn`, `EmergencyContactCreateIn`, `NUMBER_CHANGE_COOLING_OFF_H`.
# OUTPUTS:               Updated user/contact/auth rows, JWT pairs, and outbound WhatsApp security/opt-in templates.
# CONNECTS TO:           app/users/models.py, app/users/router.py, app/core/security.py, app/whatsapp/flows_*.py, app/jobs/safety_jobs.py.
# DATA NOTES:            All codes (`WebsiteLoginCode`, `NumberChangeRequest`) are stored hashed and expire automatically.
# GOTCHAS:               Two-sided number change MUST require BOTH old and new confirmations AND wait `NUMBER_CHANGE_COOLING_OFF_H` before swapping `users.phone_number`, then notify the old number.
# TODO:                  1) Implement `get_or_create_by_phone` and profile updates 2) Implement emergency contact opt-in `YES` workflow
#                        3) Implement two-sided number change with cooling-off finalization 4) Implement WhatsApp web login start/verify/poll.
