"""Unit tests for TwilioMessagingService, TwilioMessagingAdapter, and Twilio webhook."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from httpx import AsyncClient
from twilio.base.exceptions import TwilioRestException

from app.services.twilio_service import (
    TwilioMessagingService,
    normalize_e164,
    to_whatsapp_address,
)
from app.whatsapp.client import TwilioMessagingAdapter


def _twilio_settings(
    *,
    sid: str | None = "AC_TEST_SID",
    token: str | None = "test_auth_token",
    sms_from: str | None = "+12082959266",
    wa_from: str | None = "whatsapp:+14155238886",
) -> SimpleNamespace:
    return SimpleNamespace(
        TWILIO_ACCOUNT_SID=sid,
        TWILIO_AUTH_TOKEN=token,
        TWILIO_SMS_FROM=sms_from,
        TWILIO_WHATSAPP_FROM=wa_from,
        TWILIO_FROM=sms_from,
        WHATSAPP_BUSINESS_NUMBER="+919800000000",
    )


def test_e164_and_whatsapp_normalization() -> None:
    assert normalize_e164("9876543210") == "+919876543210"
    assert normalize_e164("whatsapp:+91 98765-43210") == "+919876543210"
    assert normalize_e164("whatsapp:whatsapp:+918867767385") == "+918867767385"
    assert to_whatsapp_address("9876543210") == "whatsapp:+919876543210"
    assert to_whatsapp_address("whatsapp:whatsapp:+918867767385") == "whatsapp:+918867767385"


@pytest.mark.asyncio
async def test_twilio_dry_run_when_unconfigured() -> None:
    svc = TwilioMessagingService(_twilio_settings(sid=None, token=None))
    sms_sid = await svc.send_sms("9876543210", "Sea warning")
    wa_sid = await svc.send_whatsapp("9876543210", "Sea warning")
    assert sms_sid.startswith("dry-run-sms-")
    assert wa_sid.startswith("dry-run-wa-")


@pytest.mark.asyncio
async def test_twilio_send_sms_and_whatsapp_mocked(monkeypatch: pytest.MonkeyPatch) -> None:
    svc = TwilioMessagingService(_twilio_settings())
    fake_client = MagicMock()
    fake_client.messages.create.side_effect = [
        SimpleNamespace(sid="SM_SMS_001"),
        SimpleNamespace(sid="SM_WA_001"),
    ]
    monkeypatch.setattr(svc, "_build_client", lambda: fake_client)

    sms_sid = await svc.send_sms("9876543210", "High waves alert")
    assert sms_sid == "SM_SMS_001"
    sms_call = fake_client.messages.create.call_args_list[0].kwargs
    assert sms_call["from_"] == "+12082959266"
    assert sms_call["to"] == "+919876543210"

    wa_sid = await svc.send_whatsapp("9876543210", "High waves alert")
    assert wa_sid == "SM_WA_001"
    wa_call = fake_client.messages.create.call_args_list[1].kwargs
    assert wa_call["from_"] == "whatsapp:+14155238886"
    assert wa_call["to"] == "whatsapp:+919876543210"


@pytest.mark.asyncio
async def test_twilio_send_alert_falls_back_to_sms(monkeypatch: pytest.MonkeyPatch) -> None:
    svc = TwilioMessagingService(_twilio_settings())
    fake_client = MagicMock()
    fake_client.messages.create.side_effect = [
        TwilioRestException(status=400, uri="/Messages", msg="WhatsApp sandbox error"),
        SimpleNamespace(sid="SM_FALLBACK_SMS"),
    ]
    monkeypatch.setattr(svc, "_build_client", lambda: fake_client)

    res = await svc.send_alert("9876543210", "SOS Distress!", channel="both")
    assert res["channel"] == "sms"
    assert res["sid"] == "SM_FALLBACK_SMS"
    assert res["fallback_used"] is True


@pytest.mark.asyncio
async def test_twilio_adapter_send_text_and_template(monkeypatch: pytest.MonkeyPatch) -> None:
    svc = TwilioMessagingService(_twilio_settings(sid=None, token=None))
    adapter = TwilioMessagingAdapter(svc)
    res = await adapter.send_text("+919876543210", "Welcome to Matsya")
    assert res.accepted is True
    assert res.provider == "twilio"


@pytest.mark.asyncio
async def test_twilio_webhook_form_payload(
    async_client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.whatsapp import webhook as webhook_mod

    monkeypatch.setattr(webhook_mod, "_validate_twilio_signature", lambda *_a: True)
    # Attach webhook router if not already on test app
    if not any(getattr(r, "path", "") == "/webhooks/whatsapp" for r in async_client._transport.app.routes):  # type: ignore[attr-defined]
        async_client._transport.app.include_router(webhook_mod.router)  # type: ignore[attr-defined]

    resp = await async_client.post(
        "/webhooks/whatsapp",
        data={
            "MessageSid": "SM_TWILIO_INBOUND_1",
            "From": "whatsapp:+919876543219",
            "To": "whatsapp:+14155238886",
            "Body": "Hi",
        },
    )
    assert resp.status_code == 200
    assert "<Response></Response>" in resp.text


@pytest.mark.asyncio
async def test_whatsapp_auth_no_429_and_dev_verify_returns_jwt(
    async_client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def _raise_twilio_429(*_args: object, **_kwargs: object) -> None:
        raise TwilioRestException(status=429, uri="/Messages", msg="Daily message limit reached")

    monkeypatch.setattr(TwilioMessagingService, "send_whatsapp", _raise_twilio_429)

    for idx in range(7):
        start_resp = await async_client.post(
            "/api/v1/auth/whatsapp/start",
            json={"phone": f"+91980000010{idx}"},
        )
        assert start_resp.status_code == 200
        start_data = start_resp.json()
        assert "wa.me/14155238886" in start_data["whatsapp_deep_link"]
        code = start_data["code"]

        verify_resp = await async_client.post(
            "/api/v1/auth/whatsapp/dev-verify",
            json={"code": code, "phone_number": "+918867767385"},
        )
        assert verify_resp.status_code == 200
        v_data = verify_resp.json()
        assert v_data["verified"] is True
        assert v_data["access_token"]
        assert v_data["refresh_token"]


@pytest.mark.asyncio
async def test_ngrok_forwarded_signature_and_inbound_whatsapp_login_verification(
    async_client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from twilio.request_validator import RequestValidator

    from app.whatsapp import webhook as webhook_mod

    secret = "test_ngrok_twilio_secret"
    monkeypatch.setattr(
        webhook_mod,
        "get_settings",
        lambda: SimpleNamespace(TWILIO_AUTH_TOKEN=secret),
    )
    monkeypatch.setattr(
        TwilioMessagingService,
        "send_whatsapp",
        lambda *_a, **_kw: _async_return("SM_OTP_OK"),
    )
    if not any(
        getattr(r, "path", "") == "/webhooks/whatsapp"
        for r in async_client._transport.app.routes  # type: ignore[attr-defined]
    ):
        async_client._transport.app.include_router(webhook_mod.router)  # type: ignore[attr-defined]

    start_resp = await async_client.post(
        "/api/v1/auth/whatsapp/start", json={"phone": "+918867767385"}
    )
    assert start_resp.status_code == 200
    login_id = start_resp.json()["login_id"]
    code = start_resp.json()["code"]
    assert start_resp.json()["otp_sent"] is True

    form_data = {
        "MessageSid": "SM_NGROK_LOGIN_1",
        "From": "whatsapp:+918867767385",
        "To": "whatsapp:+14155238886",
        "Body": code,
    }
    public_url = "https://matsya-test.ngrok-free.app/webhooks/whatsapp"
    sig = RequestValidator(secret).compute_signature(public_url, form_data)

    hook_resp = await async_client.post(
        "/webhooks/whatsapp",
        data=form_data,
        headers={
            "X-Forwarded-Proto": "https",
            "X-Forwarded-Host": "matsya-test.ngrok-free.app",
            "X-Twilio-Signature": sig,
        },
    )
    assert hook_resp.status_code == 200
    assert "Verified!" in hook_resp.text

    poll_resp = await async_client.get(f"/api/v1/auth/whatsapp/status/{login_id}")
    assert poll_resp.status_code == 200
    poll_data = poll_resp.json()
    assert poll_data["status"] == "VERIFIED"
    assert poll_data["access_token"]


async def _async_return(value: str) -> str:
    return value
