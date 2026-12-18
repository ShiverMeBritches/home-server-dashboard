# collectors/system.py: Phase 2
import psutil
import platform

os = platform.system().lower()


def format_bytes(n):
    """Convert a number of bytes into a human-readable string."""
    if n < 1024:
        return f"{n} B"
    elif n < 1024**2:
        return f"{n / 1024:.1f} KB"
    elif n < 1024**3:
        return f"{n / 1024**2:.1f} MB"
    elif n < 1024**4:
        return f"{n / 1024**3:.1f} GB"
    else:
        return f"{n / 1024**4:.1f} TB"


def format_uptime(secs):
    """Convert uptime in seconds into a human-readable string."""
    days = secs // 86400
    hours = (secs % 86400) // 3600
    minutes = (secs % 3600) // 60
    return f"{days}d {hours}h {minutes}m"


def format_disk(disk_usage):
    """Convert disk usage into a human-readable string."""
    return f"{format_bytes(disk_usage.used)} / {format_bytes(disk_usage.total)} ({disk_usage.percent}%)"


def collect_system():
    # uptime
    boot_time = psutil.boot_time()
    now = psutil.time.time()
    uptime_secs = now - boot_time
    # fix this later
    uptime_str = format_uptime(int(uptime_secs))

    # cpu
    cpu_percent = psutil.cpu_percent(interval=1)
    load_avg = psutil.getloadavg()
    cpu_count = psutil.cpu_count()

    # memory
    virtual_mem = psutil.virtual_memory()

    # disks
    disk_partitions = psutil.disk_partitions()
    disk_usages = [
        format_disk(psutil.disk_usage(partition.mountpoint))
        for partition in disk_partitions
    ]

    # temperature
    if os != "linux":
        temps = None
    else:
        temps = psutil.sensors_temperatures()
        if temps is not None:
            temps = temps[0].current
    return {
        "uptime": uptime_str,
        "boot_time": boot_time,
        "now": now,
        "cpu": {"percent": cpu_percent, "load_avg": load_avg, "count": cpu_count},
        "memory": {
            "total": format_bytes(virtual_mem.total),
            "percent": virtual_mem.percent,
        },
        "temp": temps.get("coretemp", [None])[0] if temps else None,
        "disks": {
            "usage": disk_usages,
            "partitions": [p.mountpoint for p in disk_partitions],
        },
    }
