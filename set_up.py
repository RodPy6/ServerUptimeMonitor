from uptime_monitor_db import get_connection


def set_up_monitoring_tables():
    with get_connection() as cursor:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS services(
        url                 TEXT UNIQUE NOT NULL,
        is_active           BOOL NOT NULL DEFAULT TRUE,
        paused              BOOL NOT NULL DEFAULT FALSE
        )
        """)
        return True


if __name__ == '__main__':
    set_up_monitoring_tables()