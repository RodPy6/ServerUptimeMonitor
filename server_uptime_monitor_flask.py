import config
import sqlite3
import requests
import uptime_monitor_db
from flask import Flask, jsonify, request, redirect


app = Flask(__name__)
app.secret_key = config.FLASK_SECRET_KEY
app.config["SESSION_COOKIE_DOMAIN"] = config.SESSION_COOKIE_DOMAIN
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


PUBLIC_ENDPOINT = {"monitor_service_health"}

@app.before_request
def protect_routes():
    if request.endpoint not in PUBLIC_ENDPOINT:
        try:
            auth_response = requests.get(config.ASK_AUTH_IF_ADMIN_URL,
                                     cookies=request.cookies,
                                     allow_redirects=False,
                                     timeout=5
                                     )
            if auth_response.status_code != 200:
                return redirect("https://youtu.be/TA58lXTP8j4?si=-lj0OrPHaPbpK9dE")

        except Exception:
            return redirect("https://youtu.be/TA58lXTP8j4?si=-lj0OrPHaPbpK9dE")


@app.route("/monitor/monitor_service_health")
def monitor_service_health():
    return jsonify({"status": "ok"})


@app.route("/admin/start_monitoring_this_service", methods=["POST"])
def start_monitoring_this_service():
    try:
        data = request.get_json()
        service = data["start_monitoring_this_service"]
        uptime_monitor_db.add_service(service)
        return jsonify("Service added successfully."), 201

    except sqlite3.IntegrityError:
        return jsonify(f"Service {service} is already monitored"), 409
    except Exception as e:
        return jsonify(f"Database error. Service was not added: {e}"), 500


@app.route("/admin/stop_monitoring_this_service", methods=["DELETE"])
def stop_monitoring_this_service():
    try:
        data = request.get_json()
        service = data["stop_monitoring_this_service"]
        uptime_monitor_db.remove_service(service)
        return jsonify("Service deleted successfully."), 200

    except Exception as e:
        return jsonify(f"Database error. Service was not deleted: {e}"), 500


@app.route("/admin/fetch_monitored_services", methods=["GET"])
def fetch_monitored_services():
    try:
        services = uptime_monitor_db.fetch_all_services()
        # Returns (URL: str, is_active: 0 | 1, paused: 0 | 1) even though they are stored as BOOLEAN
        return jsonify(services)

    except Exception as e:
        return jsonify(f"Database error. Failed to fetch monitored services: {e}"), 500


@app.route("/admin/pause_service_monitoring", methods=["PUT"])
def pause_service_monitoring():
    try:
        data = request.get_json()
        url = data["pause_service_monitoring"]
        uptime_monitor_db.pause_service(url)
        return jsonify("Service paused successfully."), 200

    except Exception as e:
        return jsonify(f"Database error. Failed to pause service monitoring: {e}"), 500


@app.route("/admin/unpause_service_monitoring", methods=["PUT"])
def unpause_service_monitoring():
    try:
        data = request.get_json()
        url = data["unpause_service_monitoring"]
        uptime_monitor_db.unpause_service(url)
        return jsonify("Service unpaused successfully."), 200

    except Exception as e:
        return jsonify(f"Database error. Failed to unpause service monitoring: {e}"), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5004, debug=False)