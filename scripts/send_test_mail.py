import smtplib
from email.message import EmailMessage

from src.config.settings import settings

MAIL_FROM = "sender@example.com"
# Must be an existing mailbox in the "mailboxes" table on a hosted domain.
RCPT_TO = ["alice@manjhss.com"]

message = EmailMessage()
message["From"] = MAIL_FROM
message["To"] = ", ".join(RCPT_TO)
message["Subject"] = "Test Email"
message.set_content("Hello from the test client.")


def main() -> None:
    with smtplib.SMTP(settings.host, settings.port) as client:
        client.send_message(message)
    print(f"Sent test email from {MAIL_FROM} to {', '.join(RCPT_TO)}")


if __name__ == "__main__":
    main()
