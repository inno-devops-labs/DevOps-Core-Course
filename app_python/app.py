"""DevOps Info Service — Lab 01."""
import logging
import os
import platform
import socket
from datetime import datetime, timezone

from flask import Flask, jsonify, request

# --- Конфігурація зі змінних середовища (1.4) ---
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# --- Логування (1.5) ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("devops-info-service")

app = Flask(__name__)

SERVICE_NAME = "devops-info-service"
SERVICE_VERSION = "1.0.0"
START_TIME = datetime.now(timezone.utc)

ENDPOINTS = [
    {"path": "/", "method": "GET", "description": "Service, system and runtime information"},
    {"path": "/health", "method": "GET", "description": "Health check"},
]


def get_uptime():
    delta = datetime.now(timezone.utc) - START_TIME
    seconds = int(delta.total_seconds())
    hours, remainder = divmod(seconds, 3600)
    minutes = remainder // 60
    human = f"{hours} hour{'s' if hours != 1 else ''}, {minutes} minute{'s' if minutes != 1 else ''}"
    return seconds, human


@app.route("/", methods=["GET"])
def index():
    logger.info("GET / from %s", request.remote_addr)
    uptime_seconds, uptime_human = get_uptime()
    return jsonify({
        "service": {
            "name": SERVICE_NAME,
            "version": SERVICE_VERSION,
            "description": "DevOps course info service",
            "framework": "Flask",
        },
        "system": {
            "hostname": socket.gethostname(),
            "platform": platform.system(),
            "platform_version": platform.version(),
            "architecture": platform.machine(),
            "cpu_count": os.cpu_count(),
            "python_version": platform.python_version(),
        },
        "runtime": {
            "uptime_seconds": uptime_seconds,
            "uptime_human": uptime_human,
            "current_time": datetime.now(timezone.utc).isoformat(),
            "timezone": "UTC",
        },
        "request": {
            "client_ip": request.remote_addr,
            "user_agent": request.headers.get("User-Agent"),
            "method": request.method,
            "path": request.path,
        },
        "endpoints": ENDPOINTS,
    })


@app.route("/health", methods=["GET"])
def health():
    uptime_seconds, _ = get_uptime()
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_seconds": uptime_seconds,
    }), 200


# --- Обробники помилок (1.5) ---
@app.errorhandler(404)
def not_found(error):
    logger.warning("404 Not Found: %s %s", request.method, request.path)
    return jsonify({
        "error": "Not Found",
        "message": f"Endpoint {request.path} does not exist",
        "status": 404,
    }), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error("500 Internal Server Error: %s", error)
    return jsonify({
        "error": "Internal Server Error",
        "message": "An unexpected error occurred",
        "status": 500,
    }), 500


if __name__ == "__main__":
    logger.info("Starting %s v%s on %s:%s (debug=%s)", SERVICE_NAME, SERVICE_VERSION, HOST, PORT, DEBUG)
    app.run(host=HOST, port=PORT, debug=DEBUG) 