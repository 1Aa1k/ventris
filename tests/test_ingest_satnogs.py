"""Tests for telemetry/ingest_satnogs.py: politeness, cache, line protocol."""

import datetime
import email.message
import email.utils
import importlib.util
import io
import json
import pathlib
import urllib.error

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location(
    'ingest_satnogs', ROOT / 'telemetry' / 'ingest_satnogs.py')
ING = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ING)
FIXTURE = ROOT / 'tests' / 'fixtures' / 'funcube1_frames.json'


class FakeClock:

    def __init__(self):
        self.t = 1000.0
        self.slept = []

    def clock(self):
        return self.t

    def sleep(self, s):
        self.slept.append(s)
        self.t += s


def http_error(code, retry_after=None):
    hdrs = email.message.Message()
    if retry_after is not None:
        hdrs['Retry-After'] = retry_after
    return urllib.error.HTTPError('u', code, 'x', hdrs, io.BytesIO(b''))


def test_requests_are_spaced_at_least_min_interval():
    clk = FakeClock()
    times = []

    def opener(url):
        times.append(clk.t)
        return b'ok', {}

    http = ING.Polite(opener, clk.clock, clk.sleep)
    for _ in range(4):
        http.get('u')
    gaps = [b - a for a, b in zip(times, times[1:])]
    assert all(g >= ING.MIN_INTERVAL_S for g in gaps)


def test_429_sleeps_full_retry_after_then_succeeds():
    clk = FakeClock()
    replies = [http_error(429, '120'), (b'ok', {})]

    def opener(url):
        r = replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    http = ING.Polite(opener, clk.clock, clk.sleep)
    assert http.get('u') == (b'ok', {})
    assert 120 in clk.slept


def test_retry_after_http_date():
    now = datetime.datetime(2026, 12, 2, tzinfo=datetime.timezone.utc)
    later = email.utils.format_datetime(now + datetime.timedelta(seconds=90),
                                        usegmt=True)
    assert ING.retry_after_seconds(later, now) == 91
    assert ING.retry_after_seconds(None) == ING.DEFAULT_RETRY_AFTER_S
    assert ING.retry_after_seconds('999999999') == ING.MAX_RETRY_AFTER_S


def test_404_returns_none_and_is_never_refetched(tmp_path):
    clk = FakeClock()
    calls = []

    def opener(url):
        calls.append(url)
        raise http_error(404)

    http = ING.Polite(opener, clk.clock, clk.sleep)
    cache = ING.Cache(tmp_path)
    assert ING.cached_get(http, cache, 'u') is None
    assert ING.cached_get(http, cache, 'u') is None
    assert calls == ['u']


def test_cached_body_is_never_refetched(tmp_path):
    calls = []

    def opener(url):
        calls.append(url)
        return b'frame', {}

    clk = FakeClock()
    http = ING.Polite(opener, clk.clock, clk.sleep)
    cache = ING.Cache(tmp_path)
    for _ in range(3):
        assert ING.cached_get(http, cache, 'u') == b'frame'
    assert calls == ['u']


def test_next_link_parses_cursor():
    hdr = {'Link': '<https://x/api/?cursor=abc&format=json>; rel="next"'}
    assert ING.next_link(hdr) == 'https://x/api/?cursor=abc&format=json'
    assert ING.next_link({}) is None


def test_line_protocol_escapes_tags_and_strings():
    out = ING.line('39444', {'station': 'Back Yard, VA', 'empty': ''},
                   {'n': 3, 'flag': True, 'x': 1.5, 's': 'say "hi"'}, 7)
    assert out == ('39444,station=Back\\ Yard\\,\\ VA '
                   'n=3i,flag=1i,x=1.5,s="say \\"hi\\"" 7')


def test_upsert_reopens_done_obs_when_files_grow(tmp_path):
    db = ING.open_state(str(tmp_path / 's.sqlite'))
    obs = {'id': 1, 'start': '2026-12-01T00:00:00Z',
           'end': '2026-12-01T00:10:00Z', 'ground_station': 5,
           'station_name': 'S', 'observer': 'o',
           'demoddata': [{'payload_demod': 'a'}]}
    ING.upsert(db, obs, head=False)
    db.execute('UPDATE obs SET done=1')
    ING.upsert(db, obs, head=True)
    assert db.execute('SELECT done FROM obs').fetchone()[0] == 1
    obs['demoddata'].append({'payload_demod': 'b'})
    ING.upsert(db, obs, head=True)
    assert db.execute('SELECT done, head FROM obs').fetchone() == (0, 1)


def test_obs_without_demod_data_is_not_queued(tmp_path):
    db = ING.open_state(str(tmp_path / 's.sqlite'))
    ING.upsert(db, {'id': 2, 'demoddata': []}, head=True)
    assert db.execute('SELECT COUNT(*) FROM obs').fetchone()[0] == 0


def test_fixture_frames_become_points_tagged_with_obs_and_station():
    pytest.importorskip('satnogsdecoders.decoder')
    doc = json.loads(FIXTURE.read_text())
    first = doc['frames'][0]
    same = [f for f in doc['frames']
            if f['observation_id'] == first['observation_id']]
    bodies = {f['payload_demod_url']: bytes.fromhex(f['frame_hex'])
              for f in same}
    bodies['https://x/data_1_2026-12-01T00-00-00_short'] = b'\x00' * 10
    meta = {'station_id': first['station_id'],
            'station_name': first['station_name'],
            'observer': first['observer']}
    lines, bad = ING.obs_points(ING.Decoder(), first['observation_id'],
                                meta, bodies)
    assert bad == 1
    assert len(lines) == len(same)
    assert all(f'observation_id={first["observation_id"]}' in ln
               for ln in lines)
    assert all('battery_voltage=' in ln and 'reboot_count=' in ln
               for ln in lines)
    assert any('pa_forward_power_conv=' in ln for ln in lines)
