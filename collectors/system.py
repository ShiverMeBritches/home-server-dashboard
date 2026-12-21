# collectors/system.py: Phase 2
import platform
import time

import psutil

os = platform.system().lower()

_last_net = None  # for calculating data rate


def format_bytes(n):
    """Convert a number of bytes into a human-readable string."""
    if n < 1024:
        return f"{n:.0f} B"
    elif n < 1024**2:
        return f"{n / 1024:.2f} KB"
    elif n < 1024**3:
        return f"{n / 1024**2:.2f} MB"
    elif n < 1024**4:
        return f"{n / 1024**3:.2f} GB"
    else:
        return f"{n / 1024**4:.2f} TB"


def format_uptime(secs):
    """Convert uptime in seconds into a human-readable string."""
    days = secs // 86400
    hours = (secs % 86400) // 3600
    minutes = (secs % 3600) // 60
    return f"{days}d {hours}h {minutes}m"


def collect_system(disk_config=None):
    # uptime
    boot_time = psutil.boot_time()
    now = time.time()
    uptime_secs = now - boot_time
    uptime_str = format_uptime(int(uptime_secs))

    # cpu
    cpu_percent = psutil.cpu_percent(interval=1)
    load_avg = psutil.getloadavg()
    cpu_count = psutil.cpu_count()

    # data rate
    # when I say _last_net in here, I mean the one at the top of the file
    global _last_net
    current_net = psutil.net_io_counters()
    if _last_net is None:
        # First request: nothing to compare to yet, so "don't know"
        data_rate = {
            "sent_per_sec": None,
            "recv_per_sec": None,
            "sent_bps": None,
            "recv_bps": None,
        }
    else:
        # Unpack the (counters, time) pair we saved last time
        last_counters, last_time = _last_net
        seconds_passed = now - last_time
        # speed = distance / time
        sent_rate = (current_net.bytes_sent - last_counters.bytes_sent) / seconds_passed
        recv_rate = (current_net.bytes_recv - last_counters.bytes_recv) / seconds_passed
        data_rate = {
            "sent_per_sec": format_bytes(sent_rate) + "/s",
            "recv_per_sec": format_bytes(recv_rate) + "/s",
            # the same rates as plain numbers (bytes per second) for the graphs
            "sent_bps": round(sent_rate),
            "recv_bps": round(recv_rate),
        }
    # Save this reading (and when we took it) for next time
    _last_net = (current_net, now)

    # memory
    virtual_mem = psutil.virtual_memory()

    # disks
    # Which disks to show: the list from config.yaml if there is one
    # (needed in Docker, where the host's disks are mounted under /hostfs),
    # otherwise every real partition psutil can find.
    if disk_config:
        disk_list = [(d["name"], d["path"]) for d in disk_config]
    else:
        disk_list = [(p.mountpoint, p.mountpoint) for p in psutil.disk_partitions()]

    # One dict per disk, so each disk's info stays together.
    disks = []
    for name, path in disk_list:
        usage = psutil.disk_usage(path)
        disks.append(
            {
                "mount": name,
                "used": format_bytes(usage.used),
                "total": format_bytes(usage.total),
                "percent": usage.percent,  # keep as a number for the frontend
            }
        )

    # temperature
    # Start with None: if we never find the sensor, that's what we return.
    cpu_temp = None
    if os == "linux":
        # sensors_temperatures() returns a dict of lists, e.g.
        #   {"acpitz": [...], "coretemp": [Package id 0, Core 0, Core 1, ...]}
        all_temps = psutil.sensors_temperatures()
        # Step 1: get the list for the "coretemp" chip ([] if it doesn't exist)
        coretemp_readings = all_temps.get("coretemp", [])
        # Step 2: find the reading for the whole CPU package
        for reading in coretemp_readings:
            if reading.label == "Package id 0":
                cpu_temp = reading.current
                break  # found it, stop looking

    return {
        "uptime": uptime_str,
        "boot_time": boot_time,
        "now": now,
        "cpu": {"percent": cpu_percent, "load_avg": load_avg, "count": cpu_count},
        "memory": {
            "total": format_bytes(virtual_mem.total),
            "percent": virtual_mem.percent,
        },
        "cpu_temp": cpu_temp,
        "disks": disks,
        "network": data_rate,
    }
