"""Demonstrate outbound SMTP delivery against a local test server.

This starts a throwaway SMTP server on localhost, then uses the outbound
deliver() function to send a message to it. No real external mail servers
are contacted.

Run: uv run python scripts/demo_outbound.py
"""

import time
from email.message import EmailMessage

from aiosmtpd.controller import Controller

from src.config.logger import logger
from src.utils import outbound

TEST_PORT = 8127


class Receiver:
    """A local test server that just logs whatever it receives."""

    async def handle_DATA(self, server, session, envelope):
        logger.info("Receiver got message from {} to {}", envelope.mail_from, envelope.rcpt_tos)
        logger.info("Body:\n{}", envelope.content.decode(errors="replace"))
        return "250 Message accepted"


def main() -> None:
    controller = Controller(Receiver(), hostname="127.0.0.1", port=TEST_PORT)
    controller.start()
    # Give the server a moment to bind.
    time.sleep(0.3)

    # Point the outbound flow at our local test server instead of real DNS
    # and the standard port 25.
    outbound.resolve_mx = lambda domain: ["127.0.0.1"]
    outbound.SMTP_PORT = TEST_PORT

    message = EmailMessage()
    message["From"] = "sender@example.com"
    message["To"] = "user@remote.example"
    message["Subject"] = "Outbound test"
    message.set_content("Hello from the outbound delivery flow.")

    try:
        status, detail = outbound.deliver(
            mail_from="sender@example.com",
            rcpt_to="user@remote.example",
            raw_message=message.as_bytes(),
        )
        logger.info("Result: {} - {}", status, detail)
    finally:
        controller.stop()


if __name__ == "__main__":
    main()
