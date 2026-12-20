import socket
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

import httpx


def check_one(service):
    start_timer = time.perf_counter()
    is_online = False
    if service["type"] == "http":
        try:
            service_status = httpx.get(
                service["url"], timeout=service.get("timeout_seconds", 3)
            )
            if 200 <= service_status.status_code < 400:
                is_online = True

        except httpx.HTTPError as e:
            print(f"{service["name"]} HTTPerror {e}")

    if service["type"] == "tcp":
        try:
            tcp_response = socket.create_connection(
                (service["host"], service["port"]), timeout=service.get("timeout_seconds", 3)
            )
            # dont need to check, if connection fails jump to except
            is_online = True
            tcp_response.close()

        except OSError as e:
            print(f"{service["name"]} error occured: {e}")

    if service["type"] == "systemd":
        try:
            system_response = subprocess.run(
                ["systemctl", "is-active", service["unit"]],
                check=False,
                capture_output=True,
                text=True,
                timeout=service["timeout_seconds"],
            )
            if system_response.stdout.strip() == "active":
                is_online = True

        except subprocess.TimeoutExpired as e:
            print(f"{service["name"]} timeout: {e}")
        except FileNotFoundError as e:
            print(f"{service["name"]} file not found: {e}")

    stop_timer = time.perf_counter()
    response_time = (stop_timer - start_timer) * 1000
    return {
        "name": service["name"],
        "status": is_online,
        "response_ms": int(response_time),
    }


def check_all(services: list):

    with ThreadPoolExecutor() as pool:
        return_check = list(pool.map(check_one, services))
    return return_check


# TODO
#   LAST_SEEN_UP = {}   # name -> time, in memory for now
#
#   function check_one(service):
#       start timer
#       if type is "http":    GET url with timeout, up if status 200 to 399
#       if type is "tcp":     open socket to host:port with timeout, up if it connects
#       if type is "systemd": run ["systemctl", "is-active", unit] as a LIST, up if "active"
#       on any error/timeout -> down
#       if up: LAST_SEEN_UP[name] = now
#       return {name, up, response_ms, last_seen_up}
#
#   function check_all(services):
#       run check_one for every service AT THE SAME TIME
#       (asyncio.gather for FastAPI, ThreadPoolExecutor for Flask)
#       return the list of results
