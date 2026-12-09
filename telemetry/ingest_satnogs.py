#!/usr/bin/env python3
"""Long-running, polite SatNOGS Network ingest for FUNcube-1 into InfluxDB 1.x.

What it does, forever:
  * every HEAD_EVERY_S it re-reads the newest HEAD_PAGES pages of FUNcube-1
    observations (any vetting status) so new passes show up fast;
  * between those polls it walks the whole public history backwards, one
    cursor page of status=good observations at a time (the backfill);
  * for every observation with demodulated data it downloads each frame
    file, decodes it with this repo's ksy decoder, applies the cited unit
    conversions (telemetry/funcube1_units.py) and writes one InfluxDB point
    per frame, tagged with the observation id and the station.

Politeness (SatNOGS asks nothing of anonymous readers beyond being kind):
  * at most one HTTP request every MIN_INTERVAL_S seconds, across all hosts;
  * HTTP 429/503 sleep for the full Retry-After (seconds or HTTP date);
  * every frame file and every backfill page is cached on disk by URL and
    never fetched again. Only the HEAD_PAGES "newest" pages are re-read.

Resumable: progress lives in <state>/ingest.sqlite. Kill it at any point and
the next start carries on; re-writing a point to InfluxDB is idempotent
(same measurement, tags and timestamp overwrite).

Circuit breaker: after STALL_AFTER observations in a row where no frame
decodes, it writes <state>/STALLED and exits 0, so systemd does not loop it.

Data licence: SatNOGS Network observations are CC BY-SA
(https://network.satnogs.org/). The dashboard carries that credit.

Usage:
  ingest_satnogs.py --state ~/satdecode-stack/ingest \\
      --influx http://127.0.0.1:8086 --db satdecode
  ingest_satnogs.py ... --once   # one head poll + one pending obs, then exit
  ingest_satnogs.py ... --norad 57182   # Monitor-4: UHF block only
  ingest_satnogs.py ... --norad 43804   # Suomi 100: frames failing the CSP
    # CRC32C gate are skipped and counted, never decoded (default 39444)
"""

import argparse
import datetime
import email.utils
import hashlib
import importlib.util
import json
import os
import pathlib
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent

NORAD = 39444
API = 'https://network.satnogs.org/api/observations/'
HEAD_URL = f'{API}?format=json&norad_cat_id={NORAD}'
BACKFILL_URL = f'{API}?format=json&norad_cat_id={NORAD}&status=good'
MEASUREMENT = str(NORAD)  # SatNOGS dashboards use the NORAD id ($suid)
# Per satellite: units module, exact frame length (None = any), and whether
# frames must pass the CSP CRC32C gate (telemetry/suomi100_units.py).
SATELLITES = {
    39444: {'units': 'funcube1_units', 'frame_len': 256, 'crc32c': False},
    43804: {'units': 'suomi100_units', 'frame_len': None, 'crc32c': True},
    # Monitor-4: UHF block only (telemetry/monitor4_units.py KEEP list).
    57182: {'units': 'monitor4_units', 'frame_len': 105, 'crc32c': False},
    # TIGRISAT: four block lengths, some frames saved as hex text
    # (telemetry/tigrisat_units.py prepare + check_struct).
    40043: {'units': 'tigrisat_units', 'frame_len': None, 'crc32c': False},
}
USER_AGENT = 'satdecode-research/0.1'

MIN_INTERVAL_S = 5.0
HEAD_EVERY_S = 20 * 60
HEAD_PAGES = 2
# A pass newer than this may still gain demod files; re-check it later.
SETTLE_S = 24 * 3600
RECHECK_S = HEAD_EVERY_S
STALL_AFTER = 8
MAX_BODY = 5_000_000
TRANSIENT_RETRIES = 5
TRANSIENT_SLEEP_S = 60
DEFAULT_RETRY_AFTER_S = 60
MAX_RETRY_AFTER_S = 6 * 3600


def use_satellite(norad):
    """Point this module's URLs and measurement at another satellite."""
    global NORAD, HEAD_URL, BACKFILL_URL, MEASUREMENT
    if norad not in SATELLITES:
        raise ValueError(f'no ingest config for NORAD {norad}')
    NORAD = norad
    HEAD_URL = f'{API}?format=json&norad_cat_id={NORAD}'
    BACKFILL_URL = f'{API}?format=json&norad_cat_id={NORAD}&status=good'
    MEASUREMENT = str(NORAD)


def log(msg):
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%SZ')
    print(f'{stamp} {msg}', flush=True)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- HTTP


class TransientError(Exception):
    """Network or server trouble that should be retried later."""


def retry_after_seconds(value, now=None):
    """Seconds to wait from a Retry-After header (delta or HTTP date)."""
    if not value:
        return DEFAULT_RETRY_AFTER_S
    value = value.strip()
    if value.isdigit():
        return min(int(value), MAX_RETRY_AFTER_S)
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return DEFAULT_RETRY_AFTER_S
    now = now or datetime.datetime.now(datetime.timezone.utc)
    return max(0, min(int((when - now).total_seconds()) + 1,
                      MAX_RETRY_AFTER_S))


class Polite:
    """One request at a time, MIN_INTERVAL_S apart, honouring Retry-After."""

    def __init__(self, opener=None, clock=time.monotonic, sleep=time.sleep):
        self._open = opener or self._urlopen
        self._clock = clock
        self._sleep = sleep
        self._last = None
        self.requests = 0

    @staticmethod
    def _urlopen(url):
        req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read(MAX_BODY + 1)
            if len(body) > MAX_BODY:
                raise ValueError(f'response over {MAX_BODY} bytes: {url}')
            return body, dict(resp.headers)

    def _space(self):
        if self._last is not None:
            wait = self._last + MIN_INTERVAL_S - self._clock()
            if wait > 0:
                self._sleep(wait)
        self._last = self._clock()

    def get(self, url):
        """(body, headers), or None for a 404. Raises TransientError."""
        for _ in range(TRANSIENT_RETRIES):
            self._space()
            self.requests += 1
            try:
                return self._open(url)
            except urllib.error.HTTPError as err:
                if err.code == 404:
                    return None
                if err.code in (429, 503):
                    wait = retry_after_seconds(err.headers.get('Retry-After'))
                    log(f'{err.code} on {url}; sleeping Retry-After {wait}s')
                    self._sleep(wait)
                    continue
                if err.code < 500:
                    raise
                log(f'HTTP {err.code} on {url}; retry in {TRANSIENT_SLEEP_S}s')
            except (urllib.error.URLError, TimeoutError, OSError) as err:
                log(f'network error on {url}: {err}; retry later')
            self._sleep(TRANSIENT_SLEEP_S)
        raise TransientError(url)


# ---------------------------------------------------------------- cache


class Cache:
    """Bodies on disk by sha256(url); a .404 tombstone for missing files."""

    def __init__(self, root):
        self.root = pathlib.Path(root)

    def _path(self, url):
        digest = hashlib.sha256(url.encode()).hexdigest()
        return self.root / digest[:2] / digest

    def get(self, url):
        path = self._path(url)
        if path.exists():
            return path.read_bytes()
        if path.with_suffix('.404').exists():
            return None
        raise KeyError(url)

    def put(self, url, body):
        path = self._path(url)
        path.parent.mkdir(parents=True, exist_ok=True)
        if body is None:
            path.with_suffix('.404').touch()
            return
        tmp = path.with_name(path.name + f'.tmp{os.getpid()}')
        tmp.write_bytes(body)
        os.replace(tmp, path)


def cached_get(http, cache, url):
    """Body of url, fetched at most once ever. None if the server says 404."""
    try:
        return cache.get(url)
    except KeyError:
        pass
    got = http.get(url)
    body = None if got is None else got[0]
    cache.put(url, body)
    return body


def next_link(headers):
    """URL of rel="next" in a Link header, or None."""
    link = next((v for k, v in headers.items() if k.lower() == 'link'), '')
    for part in link.split(','):
        if 'rel="next"' in part:
            return part.split(';')[0].strip().strip('<>')
    return None


def listing(http, cache, url, use_cache):
    """(observations, next_url) for one cursor page."""
    key = 'listing:' + url
    if use_cache:
        try:
            doc = json.loads(cache.get(key))
            return doc['results'], doc['next']
        except KeyError:
            pass
    got = http.get(url)
    if got is None:
        raise TransientError(f'404 on listing {url}')
    results = json.loads(got[0])
    if not isinstance(results, list):
        raise ValueError(f'unexpected listing shape from {url}')
    nxt = next_link(got[1])
    if use_cache:
        cache.put(key, json.dumps({'results': results,
                                   'next': nxt}).encode())
    return results, nxt


# ---------------------------------------------------------------- state


SCHEMA = """
CREATE TABLE IF NOT EXISTS obs (
  id INTEGER PRIMARY KEY, start TEXT, end_ts REAL, meta TEXT,
  head INTEGER DEFAULT 0, done INTEGER DEFAULT 0, next_check REAL DEFAULT 0,
  frames INTEGER DEFAULT 0, bad INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT);
"""


def open_state(path):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def kv_get(db, key, default=None):
    row = db.execute('SELECT value FROM kv WHERE key=?', (key, )).fetchone()
    return default if row is None else row[0]


def kv_set(db, key, value):
    db.execute('INSERT OR REPLACE INTO kv VALUES (?, ?)', (key, value))
    db.commit()


def demod_urls(obs):
    data = obs.get('demoddata') or []
    if isinstance(data, str):
        return []
    return [d['payload_demod'] for d in data if d.get('payload_demod')]


def parse_ts(text):
    return datetime.datetime.fromisoformat(text.replace('Z', '+00:00')) \
        .timestamp()


def upsert(db, obs, head):
    """Queue an observation that has demod data. Done ones stay done,
    unless new files appeared (then it is re-opened)."""
    urls = demod_urls(obs)
    if not urls:
        return
    meta = json.dumps({
        'urls': urls,
        'station_id': obs.get('ground_station'),
        'station_name': obs.get('station_name'),
        'observer': obs.get('observer'),
    })
    row = db.execute('SELECT meta, done FROM obs WHERE id=?',
                     (obs['id'], )).fetchone()
    if row is None:
        db.execute(
            'INSERT INTO obs (id, start, end_ts, meta, head) '
            'VALUES (?, ?, ?, ?, ?)',
            (obs['id'], obs['start'], parse_ts(obs['end']), meta, int(head)))
    elif len(json.loads(row[0])['urls']) != len(urls):
        db.execute(
            'UPDATE obs SET meta=?, done=0, next_check=0, '
            'head=MAX(head, ?) WHERE id=?', (meta, int(head), obs['id']))


def next_pending(db, now):
    return db.execute(
        'SELECT id, start, end_ts, meta FROM obs WHERE done=0 AND '
        'next_check<=? ORDER BY head DESC, start DESC LIMIT 1',
        (now, )).fetchone()


# ---------------------------------------------------------------- decode


def _esc_key(text):
    return (str(text).replace('\\', '\\\\').replace(',', '\\,')
            .replace('=', '\\=').replace(' ', '\\ '))


def _field_value(value):
    if isinstance(value, bool):
        return f'{int(value)}i'
    if isinstance(value, int):
        return f'{value}i'
    if isinstance(value, float):
        return repr(value)
    text = str(value).replace('\\', '\\\\').replace('"', '\\"')
    return f'"{text}"'


def line(measurement, tags, fields, ts_ns):
    """One InfluxDB line-protocol record. Empty tag values are dropped."""
    tag_part = ''.join(f',{_esc_key(k)}={_esc_key(v)}'
                       for k, v in sorted(tags.items())
                       if v is not None and str(v) != '')
    field_part = ','.join(f'{_esc_key(k)}={_field_value(v)}'
                          for k, v in fields.items() if v is not None)
    return f'{_esc_key(measurement)}{tag_part} {field_part} {ts_ns}'


class Decoder:
    """ksy decode + cited conversions, reusing telemetry/build_data.py."""

    def __init__(self):
        self.build = _load('build_data')
        cfg = SATELLITES[NORAD]
        self.units = _load(cfg['units'])
        self.frame_len = cfg['frame_len']
        self.check_crc = cfg['crc32c']
        self.crc_rejected = 0  # frames dropped by the CRC32C gate, counted
        self.sat = self.build.SATELLITES[NORAD]

    def fields(self, body):
        prepare = getattr(self.units, 'prepare', None)
        if prepare:  # e.g. TIGRISAT: some stations saved frames as hex text
            body = prepare(body)
        if self.check_crc:
            try:
                self.units.check_crc32c(body)
            except self.units.CrcError:
                self.crc_rejected += 1
                raise
        cls = getattr(self.build.decoder, self.sat['decoder'])
        struct = cls.from_bytes(body)
        gate = getattr(self.units, 'check_struct', None)
        if gate:
            gate(struct)  # raises on frames without the expected block
        raw = self.build.decoder.get_fields(struct)
        out = dict(raw)
        # Converted values sit next to the raw count, suffixed _conv; the
        # formula and its gr-satellites line are in funcube1_units.py.
        for name in self.units.CONVERSIONS:
            if name in raw:
                out[f'{name}_conv'] = float(self.units.convert(name, raw[name]))
        keep = getattr(self.units, 'KEEP', None)
        if keep is not None:  # store only the verified block's fields
            out = {k: v for k, v in out.items() if k in keep}
        if raw.get('payload_kind') == 'fitter_message':
            # Unused fitter slots are all padding; an empty string is not a
            # message, so it is not stored.
            text = self.build.fitter_text(struct.payload)
            if text:
                out['fitter_text'] = text
        return out


def obs_points(decoder, obs_id, meta, bodies):
    """(lines, n_bad) for one observation. bodies: {url: bytes|None}."""
    tags = {
        'observation_id': obs_id,
        'station_id': meta['station_id'],
        'station': meta['station_name'],
        'observer': meta['observer'],
    }
    lines, bad, per_second = [], 0, {}
    for url in sorted(bodies):
        body = bodies[url]
        if body is None or (decoder.frame_len is not None
                            and len(body) != decoder.frame_len):
            bad += 1
            continue
        try:
            fields = decoder.fields(body)
            sec = int(parse_ts(decoder.build.frame_time(url)))
        except Exception as err:  # hostile bytes: count, never crash
            log(f'decode failed obs {obs_id} {url.rsplit("/", 1)[-1]}: '
                f'{type(err).__name__}: {err}')
            bad += 1
            continue
        # Two frames saved in the same second keep distinct timestamps.
        rank = per_second.get(sec, 0)
        per_second[sec] = rank + 1
        lines.append(line(MEASUREMENT, tags, fields, sec * 10**9 + rank))
    return lines, bad


# ---------------------------------------------------------------- influx


class Influx:

    def __init__(self, base, db):
        self.base = base.rstrip('/')
        self.db = db

    def _post(self, path, params, body=b''):
        url = f'{self.base}{path}?{urllib.parse.urlencode(params)}'
        req = urllib.request.Request(url, data=body, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except (urllib.error.URLError, OSError) as err:
            raise TransientError(f'influx {path}: {err}') from err

    def create_db(self):
        self._post('/query', {'q': f'CREATE DATABASE "{self.db}"'})

    def write(self, lines, batch=5000):
        for i in range(0, len(lines), batch):
            body = '\n'.join(lines[i:i + batch]).encode()
            self._post('/write', {'db': self.db, 'precision': 'ns'}, body)


# ---------------------------------------------------------------- loop


class Ingest:

    def __init__(self, state_dir, influx, http=None, decoder=None):
        self.state_dir = pathlib.Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.cache = Cache(self.state_dir / 'cache')
        self.db = open_state(str(self.state_dir / 'ingest.sqlite'))
        self.http = http or Polite()
        self.decoder = decoder or Decoder()
        self.influx = influx
        self.dead_streak = 0
        self.counts = {'frames_written': 0, 'bad_frames': 0,
                       'fetch_errors': 0, 'write_errors': 0}

    def head_poll(self):
        url = HEAD_URL
        for _ in range(HEAD_PAGES):
            results, url = listing(self.http, self.cache, url, False)
            for obs in results:
                upsert(self.db, obs, head=True)
            if not url:
                break
        self.db.commit()

    def backfill_step(self):
        """One cached cursor page of good observations. False when done."""
        if kv_get(self.db, 'backfill_done') == '1':
            return False
        url = kv_get(self.db, 'backfill_next', BACKFILL_URL)
        results, nxt = listing(self.http, self.cache, url, True)
        for obs in results:
            upsert(self.db, obs, head=False)
        if results:
            kv_set(self.db, 'backfill_reached', results[-1]['start'])
        if nxt:
            kv_set(self.db, 'backfill_next', nxt)
        else:
            kv_set(self.db, 'backfill_done', '1')
        self.db.commit()
        return True

    def process(self, row, now):
        obs_id, _start, end_ts, meta_text = row
        meta = json.loads(meta_text)
        bodies = {u: cached_get(self.http, self.cache, u)
                  for u in meta['urls']}
        lines, bad = obs_points(self.decoder, obs_id, meta, bodies)
        self.influx.write(lines)
        self.counts['frames_written'] += len(lines)
        self.counts['bad_frames'] += bad
        settled = now - end_ts > SETTLE_S
        self.db.execute(
            'UPDATE obs SET done=?, next_check=?, frames=?, bad=? WHERE id=?',
            (int(settled), now + RECHECK_S, len(lines), bad, obs_id))
        self.db.commit()
        self.dead_streak = 0 if lines else self.dead_streak + 1
        log(f'obs {obs_id} {meta["station_name"]}: {len(lines)} frames, '
            f'{bad} bad, {"done" if settled else "recheck"}')

    def stalled(self):
        if self.dead_streak < STALL_AFTER:
            return False
        msg = (f'{self.dead_streak} observations in a row decoded no frame; '
               'stopped. Delete this file and restart after fixing.\n')
        (self.state_dir / 'STALLED').write_text(msg)
        log('STALLED: ' + msg.strip())
        return True

    def write_status(self):
        row = self.db.execute(
            'SELECT COUNT(*), SUM(done), SUM(frames), SUM(bad) FROM obs'
        ).fetchone()
        status = {
            'updated': datetime.datetime.now(datetime.timezone.utc)
            .strftime('%Y-%m-%dT%H:%M:%SZ'),
            'observations_queued': row[0], 'observations_done': row[1] or 0,
            'frames_in_db_by_obs': row[2] or 0, 'bad_frames_total': row[3] or 0,
            'backfill_reached': kv_get(self.db, 'backfill_reached'),
            'backfill_done': kv_get(self.db, 'backfill_done') == '1',
            'http_requests_this_run': self.http.requests,
            'this_run': self.counts,
            'crc32c_rejected_this_run': getattr(self.decoder, 'crc_rejected', 0),
        }
        tmp = self.state_dir / 'status.json.tmp'
        tmp.write_text(json.dumps(status, indent=1) + '\n')
        os.replace(tmp, self.state_dir / 'status.json')

    def step(self, next_head):
        """One unit of work. Returns the time of the next head poll."""
        now = time.time()
        if now >= next_head:
            self.head_poll()
            return now + HEAD_EVERY_S
        row = next_pending(self.db, now)
        if row:
            self.process(row, now)
        elif not self.backfill_step():
            time.sleep(min(60, max(1, next_head - now)))
        return next_head

    def run_once(self):
        """Smoke mode: one head poll, one pending observation, status."""
        self.influx.create_db()
        self.head_poll()
        row = next_pending(self.db, time.time())
        if row:
            self.process(row, time.time())
        self.write_status()

    def run(self):
        self.influx.create_db()
        next_head = 0.0
        while not self.stalled():
            try:
                next_head = self.step(next_head)
            except TransientError as err:
                key = 'write_errors' if 'influx' in str(err) else 'fetch_errors'
                self.counts[key] += 1
                log(f'transient: {err}; pausing {TRANSIENT_SLEEP_S}s')
                time.sleep(TRANSIENT_SLEEP_S)
            self.write_status()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--state', type=pathlib.Path, required=True)
    ap.add_argument('--influx', default='http://127.0.0.1:8086')
    ap.add_argument('--db', default='satdecode')
    ap.add_argument('--once', action='store_true')
    ap.add_argument('--norad', type=int, default=NORAD)
    args = ap.parse_args()
    use_satellite(args.norad)
    if (args.state / 'STALLED').exists():
        log(f'{args.state / "STALLED"} exists; not starting')
        return 0
    ingest = Ingest(args.state, Influx(args.influx, args.db))
    if args.once:
        ingest.run_once()
    else:
        ingest.run()
    return 0


if __name__ == '__main__':
    sys.exit(main())
