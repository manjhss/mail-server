import os

from aiosmtpd.controller import Controller
from dotenv import load_dotenv

from src.handler import Handler

load_dotenv()

HOST = os.getenv("SMTP_HOST", "127.0.0.1")
PORT = int(os.getenv("SMTP_PORT", "1025"))


def main() -> None:
    controller = Controller(Handler(), hostname=HOST, port=PORT)
    controller.start()
    print(f"SMTP server listening on {HOST}:{PORT}")
    try:
        input("Press Enter to stop...\n")
    finally:
        controller.stop()


if __name__ == "__main__":
    main()
