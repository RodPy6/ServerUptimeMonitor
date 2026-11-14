import time
import requests
import uptime_monitor_db
import send_imessage_notification
from exceptions import DatabaseError, ServerUptimeMonitorError, OopsMyFaultError, APIError


def send_requests_to_live_services():
    try:
        services_to_be_checked = uptime_monitor_db.fetch_live_services()

        for service in services_to_be_checked:
            try:
                response = requests.get(service, timeout=5)
            except requests.exceptions.ConnectionError:
                uptime_monitor_db.set_service_dead(service)
                send_imessage_notification.send_service_is_down(service)
                continue
            if response.status_code != 200:
                uptime_monitor_db.set_service_dead(service)
                send_imessage_notification.send_service_is_down(service)
    except DatabaseError:
        raise
    except APIError:
        raise
    except Exception as e:
        raise ServerUptimeMonitorError("Something went wrong") from e


def send_requests_to_dead_services():
    try:
        dead_services = uptime_monitor_db.fetch_dead_services()
        for service in dead_services:
            try:
                response = requests.get(service, timeout=5)
            except requests.exceptions.ConnectionError:
                continue
            if response.status_code == 200:
                uptime_monitor_db.set_service_live(service)
                send_imessage_notification.send_service_is_up_again(service)
    except DatabaseError:
        raise
    except APIError:
        raise
    except Exception as e:
        raise ServerUptimeMonitorError("Something went wrong") from e



def coordinator():
    uptime_monitor_error_count = 0
    database_error_count = 0

    while True:
        try:
            send_requests_to_live_services()
            send_requests_to_dead_services()

            database_error_count = 0
            uptime_monitor_error_count = 0

        except requests.exceptions.ConnectionError:
            return None
        except APIError:
            return True
        except OopsMyFaultError:
            send_imessage_notification.send_failure_notification("developer")
            return False
        except DatabaseError:
            database_error_count += 1
            if database_error_count == 10:
                try:
                    send_imessage_notification.send_failure_notification("database")
                except OopsMyFaultError:
                    raise
                return False
        except Exception:
            uptime_monitor_error_count += 1
            if uptime_monitor_error_count == 10:
                try:
                    send_imessage_notification.send_failure_notification("uptime monitor")
                except OopsMyFaultError:
                    raise
                return False

        finally:
            time.sleep(5)


while True:
    coordinator()
