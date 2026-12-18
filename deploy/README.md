# Deploy (Phase 6)

Put the files for running the dashboard permanently here, for example:

- `home-server-dashboard.service`: a systemd unit that points at the venv's Python,
  sets `WorkingDirectory` to the repo, and uses `Restart=on-failure`
- `Caddyfile` or an nginx site file: reverse proxy from a name like `dash.home.lan` to `127.0.0.1:8000`

Useful commands: `systemctl daemon-reload`, `systemctl enable --now <name>`, `systemctl status <name>`,
`journalctl -u <name> -f`.

Keep it LAN-only or behind a VPN. Do not port-forward it.
