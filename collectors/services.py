# collectors/services.py: Phase 3
#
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
