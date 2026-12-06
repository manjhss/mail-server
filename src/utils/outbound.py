"""Outbound SMTP delivery: resolve a recipient domain's MX records and
deliver the message to the remote mail server.
"""

import smtplib

import dns.resolver

from src.config.logger import logger

SMTP_PORT = 25


def resolve_mx(domain: str) -> list[str]:
    """Return the domain's mail servers, most-preferred first.

    Falls back to the domain itself when it has no MX records.
    """
    try:
        answers = dns.resolver.resolve(domain, "MX")
    except (
        dns.resolver.NoAnswer,
        dns.resolver.NXDOMAIN,
        dns.resolver.NoNameservers,
        dns.resolver.LifetimeTimeout,
    ) as exc:
        logger.warning("MX lookup for {} failed ({}); using host directly", domain, exc)
        return [domain]

    # Sort by priority; drop trailing dots and empty hosts (null MX).
    hosts = sorted(
        (record.preference, str(record.exchange).rstrip(".")) for record in answers
    )
    return [host for _, host in hosts if host]


def deliver(mail_from: str, rcpt_to: str, raw_message: bytes) -> tuple[str, str]:
    """Deliver raw_message to the mail server for rcpt_to.

    Returns (status, detail) with status "delivered", "temporary" (4xx,
    retryable), or "permanent" (5xx).
    """
    domain = rcpt_to.rsplit("@", 1)[-1].lower()
    hosts = resolve_mx(domain)
    if not hosts:
        return "permanent", f"No mail servers found for {domain}"

    result = ("permanent", "No mail servers available")
    for host in hosts:
        result = _deliver_to_host(host, mail_from, rcpt_to, raw_message)
        if result[0] == "delivered":
            return result
        logger.warning("Delivery via {} failed: {}", host, result[1])

    return result


def _deliver_to_host(
    host: str, mail_from: str, rcpt_to: str, raw_message: bytes
) -> tuple[str, str]:
    """Connect to host and run the SMTP flow: EHLO, MAIL, RCPT, DATA, QUIT."""
    logger.info("Connecting to {}:{} to deliver to {}", host, SMTP_PORT, rcpt_to)
    try:
        with smtplib.SMTP(host, SMTP_PORT, timeout=30) as client:
            client.ehlo()
            client.sendmail(mail_from, [rcpt_to], raw_message)
    except smtplib.SMTPRecipientsRefused as exc:
        return "permanent", f"Recipient refused: {exc.recipients}"
    except smtplib.SMTPSenderRefused as exc:
        return "permanent", f"Sender refused: {exc.smtp_error}"
    except smtplib.SMTPDataError as exc:
        return _status_for_code(exc.smtp_code), f"Data error {exc.smtp_code}: {exc.smtp_error}"
    except smtplib.SMTPResponseException as exc:
        return _status_for_code(exc.smtp_code), f"SMTP error {exc.smtp_code}: {exc.smtp_error}"
    except (OSError, smtplib.SMTPException) as exc:
        # Connection problems (refused, DNS, timeout) are worth retrying.
        return "temporary", f"Connection failed: {exc}"

    return "delivered", f"Accepted by {host}"


def _status_for_code(smtp_code: int) -> str:
    """4xx is retryable, 5xx is not."""
    return "temporary" if 400 <= smtp_code < 500 else "permanent"
