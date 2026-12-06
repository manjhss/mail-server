import pytest

from aiosmtpd.smtp import Envelope

from src.handler import Handler


@pytest.fixture
def handler():
    return Handler(hosted_domains={"manjhss.com"})


@pytest.fixture
def envelope():
    envelope = Envelope()
    envelope.mail_from = "sender@example.com"
    return envelope


def _patch_mailbox_exists(monkeypatch, existing: set[str]):
    monkeypatch.setattr(
        "src.handler.mailbox_exists",
        lambda address: address.lower() in existing,
    )


@pytest.mark.asyncio
async def test_accepts_known_mailbox(handler, envelope, monkeypatch):
    _patch_mailbox_exists(monkeypatch, {"alice@manjhss.com"})

    result = await handler.handle_RCPT(None, None, envelope, "alice@manjhss.com", [])

    assert result == "250 OK"
    assert envelope.rcpt_tos == ["alice@manjhss.com"]


@pytest.mark.asyncio
async def test_rejects_unknown_mailbox(handler, envelope, monkeypatch):
    _patch_mailbox_exists(monkeypatch, set())

    result = await handler.handle_RCPT(None, None, envelope, "ghost@manjhss.com", [])

    assert result == "550 5.1.1 No such user here"
    assert envelope.rcpt_tos == []


@pytest.mark.asyncio
async def test_rejects_non_hosted_domain(handler, envelope, monkeypatch):
    _patch_mailbox_exists(monkeypatch, {"alice@gmail.com"})

    result = await handler.handle_RCPT(None, None, envelope, "alice@gmail.com", [])

    assert result == "550 5.7.1 This server does not accept mail for this domain"
    assert envelope.rcpt_tos == []


@pytest.mark.asyncio
async def test_rejects_malformed_address(handler, envelope, monkeypatch):
    _patch_mailbox_exists(monkeypatch, set())

    result = await handler.handle_RCPT(None, None, envelope, "not-an-email", [])

    assert result == "550 5.1.3 Bad recipient address syntax"
    assert envelope.rcpt_tos == []
