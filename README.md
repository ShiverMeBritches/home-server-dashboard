# Home Server Dashboard

A small self-hosted web page that shows, at a glance:

- **System health** of the home server: uptime, CPU, memory, disks, network, temperature
- **Service status**: whether each of my services (Plex, Pi-hole, SSH, ...) is up, and how fast it answers
- **Local weather** from [Open-Meteo](https://open-meteo.com/) (free, no API key)

This is a **learning project**. The code here is written by hand, phase by phase, following the
[learning guide](https://claude.ai/artifact/5oWJqBZbbyC839mAMkcGLP). The placeholder files only
contain TODO notes and pseudocode; turning them into real Python is the exercise.

## How it fits together

```
 psutil ──────────► collectors/system.py   ──► GET /api/system   ─┐
 your services ───► collectors/services.py ──► GET /api/services ─┼──► templates/index.html + static/app.js
 Open-Meteo API ──► collectors/weather.py  ──► GET /api/weather  ─┘     (refreshes every 30 to 60 s)
```

Collectors gather raw data, `app.py` turns it into JSON at three URLs, and the page in the browser
asks those URLs for fresh JSON on a timer and redraws its cards.

## Project layout

```
home-server-dashboard/
├── app.py                  # web app: routes for /, /api/health, /api/system, /api/services, /api/weather
├── collectors/
│   ├── system.py           # Phase 2: psutil stats
│   ├── services.py         # Phase 3: http / tcp / systemd checks
│   ├── weather.py          # Phase 4: Open-Meteo call + cache
│   └── media.py            # Phase 7: Radarr, Sonarr and Plex APIs
├── templates/index.html    # Phase 5: page layout
├── static/
│   ├── app.js              # Phase 5: fetch + redraw on a timer
│   └── style.css           # Phase 5: card grid, dark mode
├── tests/                  # pytest tests for the pure logic
├── deploy/                 # Phase 6: systemd unit, reverse proxy notes
├── config.example.yaml     # copy to config.yaml and fill in
└── requirements.txt
```

## Getting started

Requires Python 3.11 or newer on a Linux server.

```bash
git clone https://github.com/ShiverMeBritches/home-server-dashboard.git
cd home-server-dashboard

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp config.example.yaml config.yaml   # then edit: location, services, port
```

`config.yaml` is ignored by Git so your coordinates and internal hostnames never get pushed.

Running the app depends on the framework you pick in Phase 1 (see `requirements.txt`).

## Progress

Tick these off as each phase's "done when" check passes, and commit at the end of every phase.

- [✓] **Phase 1: Setup**: `/api/health` returns `{"status": "ok"}` from another device on the LAN
- [✓] **Phase 2: System stats**: `/api/system` returns sensible numbers, and the network rate moves during a big download
- [✓] **Phase 3: Service checks**: stopping a service flips it to down on the next request, without the request hanging
- [✓] **Phase 4: Weather**: two calls to `/api/weather` in a row make only one request to Open-Meteo
- [✓] **Phase 5: Frontend**: a stopped service turns red on the open page within 30 s, with no reload
- [ ] **Phase 6: Deploy**: after a reboot the dashboard loads at its proxy address with nothing started by hand
- [ ] **Phase 7: Media**: the Media card shows library counts, recent downloads and what Plex is playing, and stopping Sonarr hides only its part

### Stretch goals

- [ ] Alerts to Discord or Telegram when a service changes state
- [ ] History charts (SQLite + Chart.js)
- [ ] Docker container status
- [ ] Pending apt updates count
- [ ] Reload `config.yaml` without restarting
- [ ] Auth, if it is ever exposed beyond the LAN

## Security note

This page shows what runs on the network and when it is down. Keep it on the LAN or behind a VPN
(Tailscale, WireGuard). Do not port-forward it on the router.

## Resources

- [psutil docs](https://psutil.readthedocs.io/)
- [Open-Meteo forecast API](https://open-meteo.com/en/docs)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/) / [Flask quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
- [HTTPX docs](https://www.python-httpx.org/)
- [MDN: Using the Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)
- [MDN: CSS grid layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)
- [systemd.service man page](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)
