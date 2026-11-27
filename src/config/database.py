import psycopg

from src.config.settings import settings


def get_connection():
    return psycopg.connect(settings.database_url.get_secret_value())
