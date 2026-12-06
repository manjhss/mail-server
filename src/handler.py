import base64
import json

from aiosmtpd.smtp import SMTP, Envelope, Session

from src.config.database import get_connection, mailbox_exists
from src.config.logger import logger
from src.utils.email_parser import parse_email
from src.utils.validators import parse_recipient


class Handler:
    def __init__(self, hosted_domains: set[str]):
        self.hosted_domains = {domain.strip().lower() for domain in hosted_domains}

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

        # Check 1: is the address syntactically valid?
        parsed = parse_recipient(address)
        if parsed is None:
            logger.warning("Rejected malformed recipient address: {}", address)
            return "550 5.1.3 Bad recipient address syntax"

        local_part, domain = parsed

        # Check 2: does this server host the recipient's domain?
        if domain not in self.hosted_domains:
            logger.warning("Rejected recipient for unhosted domain: {}", address)
            return "550 5.7.1 This server does not accept mail for this domain"

        # Check 3: does the mailbox actually exist here?
        if not mailbox_exists(f"{local_part}@{domain}"):
            logger.warning("Rejected unknown mailbox: {}", address)
            return "550 5.1.1 No such user here"

        envelope.rcpt_tos.append(address)
        return "250 OK"

    async def handle_DATA(self, server: SMTP, session: Session, envelope: Envelope):
        try:
            parsed = parse_email(envelope.content)

            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO emails (
                            sender,
                            recipients,
                            subject,
                            date,
                            text_body,
                            html_body,
                            attachments,
                            raw_content
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            envelope.mail_from,
                            envelope.rcpt_tos,
                            parsed["subject"],
                            parsed["date"],
                            parsed["text_body"],
                            parsed["html_body"],
                            json.dumps(_serialize_attachments(parsed["attachments"])),
                            envelope.content,
                        ),
                    )

            logger.info(
                "Email stored in DB: from={} to={} subject={} attachments={}",
                envelope.mail_from,
                envelope.rcpt_tos,
                parsed["subject"],
                len(parsed["attachments"]),
            )
            return "250 Email accepted"
        except Exception:
            logger.exception("Failed to store incoming email")
            return "451 Temporary server failure"


def _serialize_attachments(attachments: list[dict]) -> list[dict]:
    return [
        {
            "filename": attachment["filename"],
            "content_type": attachment["content_type"],
            "content": base64.b64encode(attachment["content"]).decode("ascii")
            if attachment["content"]
            else None,
        }
        for attachment in attachments
    ]
