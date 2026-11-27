from aiosmtpd.smtp import SMTP, Envelope, Session

from src.config.database import get_connection
from src.config.logger import logger


class Handler:
    async def handle_MAIL(
        self,
        server: SMTP,
        session: Session,
        envelope: Envelope,
        address: str,
        mail_options: list[str],
    ) -> str:
        logger.info("MAIL FROM: {}", address)
        envelope.mail_from = address
        return "250 OK"

    async def handle_RCPT(
        self,
        server: SMTP,
        session: Session,
        envelope: Envelope,
        address: str,
        rcpt_options: list[str],
    ) -> str:
        logger.info("RCPT TO: {}", address)
        envelope.rcpt_tos.append(address)
        return "250 OK"

    async def handle_DATA(self, server, session, envelope):
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO emails (
                            sender,
                            recipients,
                            raw_content
                        )
                        VALUES (%s, %s, %s)
                        """,
                        (
                            envelope.mail_from,
                            envelope.rcpt_tos,
                            envelope.content,
                        ),
                    )

            logger.info(
                "Email stored: from={} to={}",
                envelope.mail_from,
                envelope.rcpt_tos,
            )
            return "250 Email accepted"
        except Exception:
            logger.exception("Failed to store incoming email")
            return "451 Temporary server failure"
