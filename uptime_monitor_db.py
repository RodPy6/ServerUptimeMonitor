import sqlite3
from config import DB_ROUTE
from contextlib import contextmanager


@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_ROUTE)
    cursor = connection.cursor()
    try:
        yield cursor
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def set_up_monitoring_tables():
    with get_connection() as cursor:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS services(
        url                 TEXT UNIQUE NOT NULL,
        is_active           BOOL NOT NULL DEFAULT TRUE
        )
        """)
        return True


def add_service(url: str):
    with get_connection() as cursor:
        cursor.execute("""
        INSERT INTO
            services
                (url)
        VALUES
            (?)
        """, (url, ))
        return True


def remove_service(url: str):
    with get_connection() as cursor:
        cursor.execute("""
        DELETE FROM
            services
        WHERE
            url = ?
        """, (url, ))
        return True

def fetch_live_services():
    with get_connection() as cursor:
        cursor.execute("""
        SELECT
            url
        FROM
            services
        WHERE
            is_active = TRUE
        """)
        result = cursor.fetchall()
        urls = [url[0] for url in result]
        return urls


def fetch_dead_services():
    with get_connection() as cursor:
        cursor.execute("""
        SELECT
            url
        FROM
            services
        WHERE
            is_active = FALSE
        """)
        result = cursor.fetchall()
        urls = [url[0] for url in result]
        return urls


def set_service_dead(url: str):
    with get_connection() as cursor:
        cursor.execute("""
        UPDATE
            services
        SET
            is_active = FALSE
        WHERE
            url = ?
        """, (url, ))
        return True


def set_service_live(url: str):
    with get_connection() as cursor:
        cursor.execute("""
        UPDATE
            services
        SET
            is_active = TRUE
        WHERE
            url = ?
        """, (url, ))
        return True


