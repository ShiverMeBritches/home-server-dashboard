# collectors/system.py: Phase 2
import psutil


def collect_system():
    # uptime
    boot_time = psutil.boot_time()
    now = psutil.time.time()
    uptime_secs = now - boot_time
    # fix this later
    # uptime_str = format_uptime(uptime_secs)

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
        "uptime": uptime_secs,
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
