# collectors/system.py: Phase 2
#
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
