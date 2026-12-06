import psycopg

from src.config.settings import settings


def get_connection():
    return psycopg.connect(settings.database_url.get_secret_value())


def mailbox_exists(email_address: str) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM mailboxes WHERE email_address = %s LIMIT 1",
                (email_address.lower(),),
            )
            return cur.fetchone() is not None
