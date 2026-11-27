import smtplib

HOST = "127.0.0.1"
PORT = 1025
MAIL_FROM = "sender@example.com"
RCPT_TO = ["rcpt@example.com"]
MESSAGE = """\
Subject: Test Email

Hello from the test client.
"""


def main() -> None:
    with smtplib.SMTP(HOST, PORT) as smtp:
        smtp.sendmail(MAIL_FROM, RCPT_TO, MESSAGE)
    print(f"Sent test email from {MAIL_FROM} to {', '.join(RCPT_TO)}")


if __name__ == "__main__":
    main()
