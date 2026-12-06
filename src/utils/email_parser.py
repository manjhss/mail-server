"""Parse a raw email message into structured fields."""

from email import policy
from email.parser import BytesParser


def parse_email(raw_content: bytes) -> dict:
    """Return the message's fields as a dict: from, to, subject, date,
    text_body, html_body, attachments."""
    message = BytesParser(policy=policy.default).parsebytes(raw_content)

    text_part = message.get_body(preferencelist=("plain",))
    text_body = text_part.get_content() if text_part else None

    html_part = message.get_body(preferencelist=("html",))
    html_body = html_part.get_content() if html_part else None

    attachments = []
    for part in message.iter_attachments():
        attachments.append(
            {
                "filename": part.get_filename(),
                "content_type": part.get_content_type(),
                "content": part.get_payload(decode=True),
            }
        )

    return {
        "from": str(message.get("From", "")),
        "to": str(message.get("To", "")),
        "subject": str(message.get("Subject", "")),
        "date": message.get("Date"),
        "text_body": text_body,
        "html_body": html_body,
        "attachments": attachments,
    }
