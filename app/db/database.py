import psycopg

from app.core.config import settings


def get_connection():
    return psycopg.connect(settings.DATABASE_URL)


def get_db():
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()


def test_database_connection():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            return cursor.fetchone()[0]
