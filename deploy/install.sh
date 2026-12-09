#!/usr/bin/env bash
# Install / update the satdecode Grafana + InfluxDB + ingest stack as systemd
# user units on a Linux host (tested on Ubuntu 22.04 with systemd and user
# linger enabled). Native binaries, no Docker. Run from a checkout of this repo:
#   bash deploy/install.sh            # install or update, restart
#   bash deploy/install.sh --status   # health only
#
# Survives reboot when user linger is on (loginctl enable-linger), which starts
# the systemd user manager at boot; the user units below are enabled.
# Grafana listens on 127.0.0.1:3044 only. To reach it from elsewhere, put your
# own reverse proxy in front and set SATDECODE_ROOT_URL to its public URL.
set -euo pipefail

REPO=$(cd "$(dirname "$0")/../.." && pwd)
STACK=${SATDECODE_STACK:-$HOME/satdecode-stack}
OPT=$HOME/opt
APP=$STACK/app
VENV=${SATDECODE_VENV:-$HOME/.venvs/satdecode}
ROOT_URL=${SATDECODE_ROOT_URL:-http://127.0.0.1:3044/}
INFLUX_VER=1.11.8
INFLUX_TGZ=influxdb-$INFLUX_VER-linux-amd64.tar.gz
INFLUX_URL=https://dl.influxdata.com/influxdb/releases/$INFLUX_TGZ
INFLUX_KEY_URL=https://repos.influxdata.com/influxdata-archive.key
GRAFANA_VER=11.6.0  # the version dashboard.satnogs.org reports
GRAFANA_TGZ=grafana-$GRAFANA_VER.linux-amd64.tar.gz
GRAFANA_URL=https://dl.grafana.com/oss/release/$GRAFANA_TGZ
UNITS=$HOME/.config/systemd/user
export XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}

status() {
  for u in satdecode-influxdb satdecode-grafana satdecode-ingest satdecode-ingest-suomi100 satdecode-ingest-monitor4 satdecode-ingest-tigrisat; do
    printf '%-20s %s\n' "$u" "$(systemctl --user is-active $u || true)"
  done
  curl -s -o /dev/null -w 'influx ping %{http_code}\n' http://127.0.0.1:8086/ping || true
  curl -s -o /dev/null -w 'grafana health %{http_code}\n' http://127.0.0.1:3044/api/health || true
  [ -f "$STACK/ingest/STALLED" ] && echo "INGEST STALLED: $(cat "$STACK/ingest/STALLED")"
  [ -f "$STACK/ingest/status.json" ] && cat "$STACK/ingest/status.json"
  [ -f "$STACK/ingest-43804/STALLED" ] && echo "SUOMI100 INGEST STALLED: $(cat "$STACK/ingest-43804/STALLED")"
  [ -f "$STACK/ingest-43804/status.json" ] && cat "$STACK/ingest-43804/status.json"
  [ -f "$STACK/ingest-57182/STALLED" ] && echo "MONITOR4 INGEST STALLED: $(cat "$STACK/ingest-57182/STALLED")"
  [ -f "$STACK/ingest-57182/status.json" ] && cat "$STACK/ingest-57182/status.json"
  [ -f "$STACK/ingest-40043/STALLED" ] && echo "TIGRISAT INGEST STALLED: $(cat "$STACK/ingest-40043/STALLED")"
  [ -f "$STACK/ingest-40043/status.json" ] && cat "$STACK/ingest-40043/status.json"
  return 0
}
[ "${1:-}" = "--status" ] && { status; exit 0; }

fetch() {  # url dest: download once, to a temp name, then rename
  [ -s "$2" ] && return 0
  curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"
}

mkdir -p "$OPT/dl" "$STACK"/{influxdb,grafana/data,grafana/logs,grafana/plugins,ingest,ingest-43804,ingest-57182,ingest-40043,secrets} "$UNITS"

fetch "$INFLUX_URL" "$OPT/dl/$INFLUX_TGZ"
# InfluxData publishes a detached GPG signature (.asc), not a .sha256, for 1.x.
fetch "$INFLUX_URL.asc" "$OPT/dl/$INFLUX_TGZ.asc"
fetch "$INFLUX_KEY_URL" "$OPT/dl/influxdata-archive.key"
gpg --dearmor < "$OPT/dl/influxdata-archive.key" > "$OPT/dl/influxdata-archive.gpg"
gpgv --keyring "$OPT/dl/influxdata-archive.gpg" "$OPT/dl/$INFLUX_TGZ.asc" "$OPT/dl/$INFLUX_TGZ"
fetch "$GRAFANA_URL" "$OPT/dl/$GRAFANA_TGZ"
fetch "$GRAFANA_URL.sha256" "$OPT/dl/$GRAFANA_TGZ.sha256"
echo "$(cat "$OPT/dl/$GRAFANA_TGZ.sha256")  $OPT/dl/$GRAFANA_TGZ" | sha256sum -c -

# Despite the .tar.gz name, the 1.11.8 file is a plain tar with the binaries
# at its top level, so let tar detect the format and do not strip a directory.
if [ ! -x "$OPT/influxdb-$INFLUX_VER/influxd" ]; then
  mkdir -p "$OPT/influxdb-$INFLUX_VER"
  tar -xf "$OPT/dl/$INFLUX_TGZ" -C "$OPT/influxdb-$INFLUX_VER"
fi
INFLUXD=$(find "$OPT/influxdb-$INFLUX_VER" -type f -name influxd | head -1)
[ -x "$INFLUXD" ] || { echo "no influxd under $OPT/influxdb-$INFLUX_VER"; exit 1; }
if [ ! -x "$OPT/grafana-$GRAFANA_VER/bin/grafana" ]; then
  mkdir -p "$OPT/grafana-$GRAFANA_VER"
  tar -xzf "$OPT/dl/$GRAFANA_TGZ" -C "$OPT/grafana-$GRAFANA_VER" --strip-components=1
fi

# The running services use a copy, so a later repo sync cannot change code
# under them mid-run; re-running this script is the update.
mkdir -p "$APP"
rsync -a --delete --exclude __pycache__ "$REPO/telemetry" "$REPO/grafana" "$REPO/influxdb" "$APP/"

if [ ! -s "$STACK/secrets/grafana_admin" ]; then
  umask 077; head -c 24 /dev/urandom | base64 | tr -d '/+=' > "$STACK/secrets/grafana_admin"
fi
"$VENV/bin/python" -c "from satnogsdecoders import decoder; assert hasattr(decoder, 'Funcube1') and hasattr(decoder, 'Suomi100') and hasattr(decoder, 'Sputnixusp') and hasattr(decoder, 'Tigrisat')"

cat > "$UNITS/satdecode-influxdb.service" <<EOF
[Unit]
Description=satdecode InfluxDB $INFLUX_VER (localhost only)

[Service]
Environment=INFLUXDB_META_DIR=$STACK/influxdb/meta
Environment=INFLUXDB_DATA_DIR=$STACK/influxdb/data
Environment=INFLUXDB_DATA_WAL_DIR=$STACK/influxdb/wal
ExecStart=$INFLUXD -config $APP/influxdb/influxdb.conf
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
EOF

cat > "$UNITS/satdecode-grafana.service" <<EOF
[Unit]
Description=satdecode Grafana OSS $GRAFANA_VER (127.0.0.1:3044, anonymous Viewer)
After=satdecode-influxdb.service

[Service]
Environment=SATDECODE_HOME=$APP
Environment=SATDECODE_ROOT_URL=$ROOT_URL
Environment=GF_PATHS_DATA=$STACK/grafana/data
Environment=GF_PATHS_LOGS=$STACK/grafana/logs
Environment=GF_PATHS_PLUGINS=$STACK/grafana/plugins
Environment=GF_PATHS_PROVISIONING=$APP/grafana/provisioning
Environment=GF_SECURITY_ADMIN_PASSWORD__FILE=$STACK/secrets/grafana_admin
ExecStart=$OPT/grafana-$GRAFANA_VER/bin/grafana server --homepath $OPT/grafana-$GRAFANA_VER --config $APP/grafana/grafana.ini
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
EOF

cat > "$UNITS/satdecode-ingest.service" <<EOF
[Unit]
Description=satdecode polite SatNOGS ingest for FUNcube-1
After=satdecode-influxdb.service
Wants=satdecode-influxdb.service

[Service]
WorkingDirectory=$APP
ExecStart=$VENV/bin/python -u $APP/telemetry/ingest_satnogs.py --state $STACK/ingest --influx http://127.0.0.1:8086 --db satdecode
# Exits 0 when STALLED, so systemd leaves it stopped; crashes restart.
Restart=on-failure
RestartSec=60
Nice=10

[Install]
WantedBy=default.target
EOF

# Suomi 100 (NORAD 43804): own state dir, so its cursor, cache and STALLED
# flag never touch FUNcube-1's. Frames failing the CSP CRC32C are skipped
# and counted in status.json, never written.
cat > "$UNITS/satdecode-ingest-suomi100.service" <<EOF
[Unit]
Description=satdecode polite SatNOGS ingest for Suomi 100 (43804)
After=satdecode-influxdb.service
Wants=satdecode-influxdb.service

[Service]
WorkingDirectory=$APP
ExecStart=$VENV/bin/python -u $APP/telemetry/ingest_satnogs.py --norad 43804 --state $STACK/ingest-43804 --influx http://127.0.0.1:8086 --db satdecode
Restart=on-failure
RestartSec=60
Nice=10

[Install]
WantedBy=default.target
EOF

# Monitor-4 (NORAD 57182): own state dir. UHF beacon block only; frames
# that do not start with the 25-byte 0x4246 packet are skipped and counted.
cat > "$UNITS/satdecode-ingest-monitor4.service" <<EOF
[Unit]
Description=satdecode polite SatNOGS ingest for Monitor-4 (57182), UHF block only
After=satdecode-influxdb.service
Wants=satdecode-influxdb.service

[Service]
WorkingDirectory=$APP
ExecStart=$VENV/bin/python -u $APP/telemetry/ingest_satnogs.py --norad 57182 --state $STACK/ingest-57182 --influx http://127.0.0.1:8086 --db satdecode
Restart=on-failure
RestartSec=60
Nice=10

[Install]
WantedBy=default.target
EOF

# TIGRISAT (NORAD 40043): own state dir. Beacon, status, sensors and power
# blocks by payload length; hex-text demod files are converted first.
cat > "$UNITS/satdecode-ingest-tigrisat.service" <<EOF
[Unit]
Description=satdecode polite SatNOGS ingest for TIGRISAT (40043)
After=satdecode-influxdb.service
Wants=satdecode-influxdb.service

[Service]
WorkingDirectory=$APP
ExecStart=$VENV/bin/python -u $APP/telemetry/ingest_satnogs.py --norad 40043 --state $STACK/ingest-40043 --influx http://127.0.0.1:8086 --db satdecode
Restart=on-failure
RestartSec=60
Nice=10

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable satdecode-influxdb satdecode-grafana satdecode-ingest satdecode-ingest-suomi100 satdecode-ingest-monitor4 satdecode-ingest-tigrisat
systemctl --user restart satdecode-influxdb
for _ in $(seq 30); do curl -sf http://127.0.0.1:8086/ping && break; sleep 1; done
systemctl --user restart satdecode-grafana
if [ "${SATDECODE_NO_INGEST:-0}" = 1 ]; then
  systemctl --user stop satdecode-ingest satdecode-ingest-suomi100 satdecode-ingest-monitor4 satdecode-ingest-tigrisat
else
  systemctl --user restart satdecode-ingest satdecode-ingest-suomi100 satdecode-ingest-monitor4 satdecode-ingest-tigrisat
fi
for _ in $(seq 60); do curl -sf -o /dev/null http://127.0.0.1:3044/api/health && break; sleep 1; done
status
