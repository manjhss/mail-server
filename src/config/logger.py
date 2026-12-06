import sys

from loguru import logger

# Replace loguru's default handler with our formatted stderr handler.
logger.remove()
logger.add(
    sys.stderr,
    level="INFO",
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level}</level> | "
        "<level>{message}</level>"
    ),
)

__all__ = ["logger"]
