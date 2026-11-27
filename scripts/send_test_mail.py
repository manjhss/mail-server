import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()

HOST = os.getenv("SMTP_HOST", "127.0.0.1")
PORT = int(os.getenv("SMTP_PORT", "1025"))
MAIL_FROM = "sender@example.com"
RCPT_TO = ["rcpt@example.com"]

message = EmailMessage()
message["From"] = MAIL_FROM
message["To"] = ", ".join(RCPT_TO)
message["Subject"] = "Test Email"
message.set_content("Hello from the test client.")


def main() -> None:
    with smtplib.SMTP(HOST, PORT) as client:
        client.send_message(message)
    print(f"Sent test email from {MAIL_FROM} to {', '.join(RCPT_TO)}")


if __name__ == "__main__":
    main()
