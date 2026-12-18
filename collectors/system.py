# collectors/system.py: Phase 2
import psutil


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


def collect_system():
    # uptime
    boot_time = format_uptime(psutil.boot_time())
    now = psutil.time.time()
    uptime_secs = now - boot_time
    # fix this later
    uptime_str = format_uptime(uptime_secs)

    # cpu
    cpu_percent = psutil.cpu_percent(interval=1)
    load_avg = psutil.getloadavg()
    cpu_count = psutil.cpu_count()

    # memory
    virtual_mem = psutil.virtual_memory()
    swap_mem = psutil.swap_memory()

    # disks
    disk_partitions = psutil.disk_partitions()

    # temperature
    # temps = psutil.sensors_temperatures()

    return {
        "uptime": uptime_str,
        "boot_time": boot_time,
        "now": now,
        "cpu": {"percent": cpu_percent, "load_avg": load_avg, "count": cpu_count},
        "memory": {"virtual": virtual_mem, "swap": swap_mem},
        "disks": disk_partitions,
    }


# TODO
#   function collect_system():
#       uptime      = now - psutil boot time, formatted as days / hours / minutes
#       cpu         = cpu percent (mind the interval argument), load average, core count
#       memory      = total, available (not free!), percent; swap too
#       disks       = for each real partition (skip tmpfs, squashfs...): used, total, percent
#       network     = bytes/sec since the previous reading (counter -> rate)
#       temperature = pick a sensor if any exist, else None
#       return all of it as one dict
#
# Helpers worth writing (and testing):
#   format_bytes(n)       -> "512 MB", "1.8 TB"
#   format_uptime(secs)   -> "3d 4h 12m"
