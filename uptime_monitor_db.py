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
            is_active = TRUE AND paused = FALSE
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
            is_active = FALSE AND paused = FALSE
        """)
        result = cursor.fetchall()
        urls = [url[0] for url in result]
        return urls



def fetch_all_services():
    with get_connection() as cursor:
        cursor.execute("""
        SELECT
            url, is_active, paused
        FROM
            services
        """)
        result = cursor.fetchall()
        return result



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



def pause_service(url: str):
    with get_connection() as cursor:
        cursor.execute("""
        UPDATE
            services
        SET
            paused = TRUE
        WHERE
            url = ?
        """, (url, ))
        return True


def unpause_service(url: str):
    with get_connection() as cursor:
        cursor.execute("""
        UPDATE
            services
        SET
            paused = FALSE
        WHERE
            url = ?
        """, (url, ))
        return True

