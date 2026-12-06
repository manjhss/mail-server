import pytest
from aiosmtpd.controller import Controller

from src.utils import outbound
from src.utils.outbound import _deliver_to_host, deliver


class RecordingHandler:
    """A minimal receiving server that records accepted messages."""

    def __init__(self):
        self.messages = []

    async def handle_DATA(self, server, session, envelope):
        self.messages.append(envelope)
        return "250 Message accepted"


@pytest.fixture
def receiving_server(monkeypatch):
    """A local test SMTP server, with the outbound port pointed at it."""
    handler = RecordingHandler()
    controller = Controller(handler, hostname="127.0.0.1", port=8125)
    controller.start()
    monkeypatch.setattr(outbound, "SMTP_PORT", 8125)
    yield handler
    controller.stop()


def test_delivers_to_local_test_server(receiving_server):
    status, detail = _deliver_to_host(
        "127.0.0.1",
        "sender@example.com",
        "rcpt@manjhss.com",
        b"Subject: Hi\r\n\r\nHello",
    )

    assert status == "delivered"
    assert len(receiving_server.messages) == 1
    assert receiving_server.messages[0].rcpt_tos == ["rcpt@manjhss.com"]


def test_connection_failure_is_temporary(monkeypatch):
    # Nothing is listening on this port.
    monkeypatch.setattr(outbound, "SMTP_PORT", 8199)

    status, detail = _deliver_to_host(
        "127.0.0.1",
        "sender@example.com",
        "rcpt@example.com",
        b"Subject: Hi\r\n\r\nHello",
    )

    assert status == "temporary"
    assert "Connection failed" in detail


def test_deliver_with_no_mx_hosts(monkeypatch):
    monkeypatch.setattr(outbound, "resolve_mx", lambda domain: [])

    status, detail = deliver("sender@example.com", "rcpt@example.com", b"...")

    assert status == "permanent"
    assert "No mail servers" in detail


def test_deliver_falls_back_to_next_mx(monkeypatch, receiving_server):
    # First host is dead, second host is our local test server.
    monkeypatch.setattr(
        outbound,
        "resolve_mx",
        lambda domain: ["127.0.0.1.nonexistent.invalid", "127.0.0.1"],
    )

    status, detail = deliver(
        "sender@example.com", "rcpt@manjhss.com", b"Subject: Hi\r\n\r\nHello"
    )

    assert status == "delivered"
    assert len(receiving_server.messages) == 1
