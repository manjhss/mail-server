import pytest
from aiosmtpd.controller import Controller

from src.utils import outbound
from src.utils.outbound import _deliver_to_host


class RejectRecipientHandler:
    """Rejects the recipient with a permanent 5xx error."""

    async def handle_RCPT(self, server, session, envelope, address, rcpt_options):
        return "550 5.1.1 No such user here"


class TemporaryDataHandler:
    """Accepts the recipient, but rejects DATA with a 4xx error."""

    async def handle_RCPT(self, server, session, envelope, address, rcpt_options):
        envelope.rcpt_tos.append(address)
        return "250 OK"

    async def handle_DATA(self, server, session, envelope):
        return "451 4.3.0 Temporary failure, try again later"


class PermanentDataHandler:
    """Rejects DATA with a permanent 5xx error."""

    async def handle_RCPT(self, server, session, envelope, address, rcpt_options):
        envelope.rcpt_tos.append(address)
        return "250 OK"

    async def handle_DATA(self, server, session, envelope):
        return "554 5.7.1 Message rejected"


def _run_with_handler(handler, monkeypatch):
    controller = Controller(handler, hostname="127.0.0.1", port=8126)
    controller.start()
    monkeypatch.setattr(outbound, "SMTP_PORT", 8126)
    try:
        return _deliver_to_host("127.0.0.1", "sender@example.com", "rcpt@x.com", b"hi")
    finally:
        controller.stop()


def test_recipient_rejection_is_permanent(monkeypatch):
    status, detail = _run_with_handler(RejectRecipientHandler(), monkeypatch)

    assert status == "permanent"
    assert "Recipient refused" in detail


def test_temporary_data_error_is_temporary(monkeypatch):
    status, detail = _run_with_handler(TemporaryDataHandler(), monkeypatch)

    assert status == "temporary"
    assert "451" in detail


def test_permanent_data_error_is_permanent(monkeypatch):
    status, detail = _run_with_handler(PermanentDataHandler(), monkeypatch)

    assert status == "permanent"
    assert "554" in detail
