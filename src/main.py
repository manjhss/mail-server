from aiosmtpd.controller import Controller

from src.config.logger import logger
from src.config.settings import settings
from src.handler import Handler


def main() -> None:
    if not settings.hosted_domains:
        raise ValueError("Configure at least one SMTP domain")

    handler = Handler(hosted_domains=settings.hosted_domains)
    controller = Controller(handler, hostname=settings.host, port=settings.port)
    controller.start()
    logger.info("SMTP server listening on {}:{}", settings.host, settings.port)
    try:
        input("Press Enter to stop...\n")
    finally:
        controller.stop()


if __name__ == "__main__":
    main()
