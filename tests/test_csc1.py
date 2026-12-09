"""
`pytest` testing framework file for CSC-1 (NORAD 58022)
Frames: tests/fixtures/csc1_frames.json, real frames from public SatNOGS
Network observations (CC BY-SA, credited per frame in the fixture), built
by telemetry/csc1_fixture.py.
No published layout exists. Only fields shown on air are named (evidence:
reports/csc1.md), and these tests check that behaviour against things
outside the frame: SatNOGS reception time, reboots, and IGRF-14 |B| at
the SGP4 position (stored per frame in the fixture).
"""
import collections
import datetime
import json
import math
import pathlib
import statistics

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'csc1_frames.json'
FRAMES = json.loads(FIXTURE.read_text(encoding='utf-8'))['frames']
MIN_FRAMES = 20
# type 1 was 137 B in the 2023-12 and 2024-03 frames, 177 B since 2024-06
FRAME_LEN = {1: {137, 177}, 2: {115}, 3: {161}, 4: {158}, 5: {178},
             10: {119}}
TICK_TYPES = (1, 2, 3, 4, 5)
TICK_S = 10.0
TICK_RATE_TOL = 0.001         # 0.1000..0.1001 per s seen, 2023-12..2026-12
MIN_TICK_GAP_S = 86400.0      # pass pairs at least a day apart
BOOT_SLACK_S = 3              # both words tick in whole seconds
UNIX_BEHIND_MAX_S = 600       # clock ran up to 429 s slow after reboots
UNIX_AHEAD_MAX_S = 5
UNIX_CLOSE_S = 10
UNIX_CLOSE_SHARE = 0.75
IGRF_RATIO = (0.85, 1.15)     # p05..p95 seen: 0.93..1.10
WITHIN_PASS_R_MIN_A = 0.3     # 0.60 over 423 frames, 67 passes
WITHIN_PASS_R_MIN_B = 0.6     # 0.89 over the same frames
SAME_AXES_MAX_DEG = 15.0      # 0.2..10.8 deg seen


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["payload_demod_url"][-19:]}'


def _parse(frame):
    return getattr(decoder, 'Csc1').from_bytes(bytes.fromhex(
        frame['frame_hex']))


def _rx(frame):
    return datetime.datetime.fromisoformat(
        frame['time'].replace('Z', '+00:00')).timestamp()


def _hk(frames):
    return [(f, _parse(f)) for f in frames
            if bytes.fromhex(f['frame_hex'])[16] in FRAME_LEN]


def test_fixture_has_enough_credited_frames():
    """
    The fixture holds real frames, each with its observation credited
    """
    assert len(FRAMES) >= MIN_FRAMES
    for frame in FRAMES:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')


@pytest.mark.parametrize('frame', FRAMES, ids=_frame_id)
def test_every_frame_decodes(frame):
    """
    Every fixture frame decodes, AX.25 CSC1-0 -> CSC1-1 UI, and every
    listed field has a plain type
    """
    result = load_objects(decoder, 'Csc1', bytes.fromhex(frame['frame_hex']))

    assert check_type(result) == len(result)
    assert result['dest_callsign'] == 'CSC1  '
    assert result['src_callsign'] == 'CSC1  '
    assert (result['dest_ssid'], result['src_ssid']) == (1, 0)
    assert (result['ctl'], result['pid']) == (0x03, 0xf0)


def test_frame_type_fixes_the_length():
    """
    Frame byte 16 selects one fixed frame length (type 1: one of two)
    """
    lengths = collections.defaultdict(set)
    for frame in FRAMES:
        raw = bytes.fromhex(frame['frame_hex'])
        lengths[raw[16]].add(len(raw))
    for kind, sizes in FRAME_LEN.items():
        assert lengths[kind] and lengths[kind] <= sizes


def test_rejects_other_callsign():
    """
    A frame for another AX.25 destination is not decoded as CSC-1
    """
    raw = bytearray.fromhex(FRAMES[0]['frame_hex'])
    raw[0] = ord('X') << 1
    with pytest.raises(Exception):
        getattr(decoder, 'Csc1').from_bytes(bytes(raw))


def test_unix_time_follows_reception_time():
    """
    unix_time is never ahead of the SatNOGS reception time and mostly
    within seconds of it (it lags after some reboots until corrected)
    """
    lag = [_rx(f) - p.body.common.unix_time for f, p in _hk(FRAMES)]
    assert all(-UNIX_AHEAD_MAX_S <= x <= UNIX_BEHIND_MAX_S for x in lag)
    close = sum(abs(x) <= UNIX_CLOSE_S for x in lag) / len(lag)
    assert close >= UNIX_CLOSE_SHARE


def test_uptime_counts_seconds_since_boot():
    """
    Within a pass unix_time - uptime_s (the boot time) stays put; between
    passes it jumps forward at reboots, where uptime_s restarts near 0
    """
    by_obs = collections.defaultdict(list)
    for frame, parsed in _hk(FRAMES):
        common = parsed.body.common
        by_obs[frame['observation_id']].append(
            (_rx(frame), common.unix_time - common.uptime_s))
    boots = []
    for seq in by_obs.values():
        values = [b for _, b in seq]
        assert max(values) - min(values) <= BOOT_SLACK_S
        boots.append((min(t for t, _ in seq), statistics.median(values)))
    boots.sort()
    resets = [b for a, b in zip(boots, boots[1:])
              if b[1] - a[1] > TICK_S * 60]
    assert resets, 'fixture must span at least one reboot'


def test_ticks_count_ten_second_periods_across_reboots():
    """
    ticks_10s advances 0.1 per second of reception time between passes a
    day or more apart, including pairs that straddle a reboot. The only
    exception is a restart of the counter (3 seen, 2023-12 to 2025-01):
    then its implied zero (rx - 10 * ticks) jumps later by over a day.
    """
    firsts = {}
    for frame, parsed in _hk(FRAMES):
        if parsed.frame_type not in TICK_TYPES:
            continue
        firsts.setdefault(frame['observation_id'], (frame, parsed))
    seq = sorted(firsts.values(), key=lambda fp: _rx(fp[0]))
    checked = straddled = 0
    for (fa, pa), (fb, pb) in zip(seq, seq[1:]):
        gap = _rx(fb) - _rx(fa)
        if gap < MIN_TICK_GAP_S:
            continue
        rate = (pb.body.ticks_10s - pa.body.ticks_10s) / gap
        if abs(rate - 1 / TICK_S) > TICK_RATE_TOL:
            zero_a = _rx(fa) - TICK_S * pa.body.ticks_10s
            zero_b = _rx(fb) - TICK_S * pb.body.ticks_10s
            assert zero_b - zero_a > MIN_TICK_GAP_S, 'not a counter restart'
            continue
        checked += 1
        if pb.body.common.uptime_s < pa.body.common.uptime_s:
            straddled += 1
    assert checked >= 5
    assert straddled >= 1


def _vec(parsed, which):
    body = parsed.body
    return [getattr(body, f'magnetic_field_{which}_{axis}_t')
            for axis in 'xyz']


def _norm(parsed, which):
    return math.sqrt(sum(c * c for c in _vec(parsed, which)))


def _type5(frames):
    """Type-5 frames with an IGRF value; the rare frames whose two field
    vectors are all 0.0 (3 of 540 seen) carry no reading and are left out"""
    pairs = [(f, _parse(f)) for f in frames if 'igrf_norm_t' in f]
    return [(f, p) for f, p in pairs
            if any(_vec(p, 'a')) and any(_vec(p, 'b'))]


@pytest.mark.parametrize('which', ['a', 'b'])
def test_magnetic_field_has_igrf_magnitude(which):
    """
    |magnetic_field_a| and |magnetic_field_b| in tesla match IGRF-14 |B|
    at the SGP4 position
    """
    pairs = _type5(FRAMES)
    assert len(pairs) >= 10
    for frame, parsed in pairs:
        ratio = _norm(parsed, which) / frame['igrf_norm_t']
        assert IGRF_RATIO[0] <= ratio <= IGRF_RATIO[1]


def test_magnetic_fields_share_axes():
    """
    The two field vectors point the same way in every frame
    """
    for _, parsed in _type5(FRAMES):
        a, b = _vec(parsed, 'a'), _vec(parsed, 'b')
        cos = sum(x * y for x, y in zip(a, b)) / (
            _norm(parsed, 'a') * _norm(parsed, 'b'))
        assert math.degrees(math.acos(min(1.0, cos))) <= SAME_AXES_MAX_DEG


@pytest.mark.parametrize('which,r_min', [('a', WITHIN_PASS_R_MIN_A),
                                         ('b', WITHIN_PASS_R_MIN_B)])
def test_magnetic_field_tracks_igrf_within_a_pass(which, r_min):
    """
    Inside each pass |magnetic_field| rises and falls with IGRF-14 |B|
    (pass means removed, so a fixed scale error cannot help)
    """
    by_obs = collections.defaultdict(list)
    for frame, parsed in _type5(FRAMES):
        by_obs[frame['observation_id']].append(
            (_norm(parsed, which), frame['igrf_norm_t']))
    dev_v, dev_m = [], []
    for vals in by_obs.values():
        if len(vals) < 4:
            continue
        mean_v = statistics.fmean(v for v, _ in vals)
        mean_m = statistics.fmean(m for _, m in vals)
        dev_v += [v - mean_v for v, _ in vals]
        dev_m += [m - mean_m for _, m in vals]
    assert len(dev_v) >= 10
    assert statistics.correlation(dev_v, dev_m) >= r_min
