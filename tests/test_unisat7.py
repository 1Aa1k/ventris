"""
`pytest` testing framework file for UNISAT-7 (NORAD 47945)
Frames: tests/fixtures/unisat7_frames.json, real frames from public SatNOGS
Network observations (CC BY-SA, credited per frame in the fixture), built
by telemetry/unisat7_fixture.py.
No UniSat-7 layout is published. Only fields shown on air are named
(evidence: reports/unisat7.md), and these tests check that behaviour
against things outside the frame: SatNOGS reception time and reboots.
"""
import collections
import datetime
import json
import pathlib
import statistics

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'unisat7_frames.json'
FRAMES = json.loads(FIXTURE.read_text(encoding='utf-8'))['frames']
MIN_FRAMES = 100
FRAME_LEN = {50: 32, 51: 45, 52: 117, 53: 194, 54: 215, 55: 83}
PAYLOAD_START = 25
INDEX_STEP_S = (6.0, 9.0)        # 7.5 s per packet median in passes
# SatNOGS demod file names carry the reception time, but stations write
# the files in bursts: gaps between two type-51 packets read 62-78 s where
# uptime_ms says 71 s. So only the median is held tight.
UPTIME_PER_RX_MEDIAN = (0.98, 1.02)
UPTIME_PER_RX_ALL = (0.85, 1.20)
FILE_TIME_JITTER_S = 10
MIN_TIME_GAP_S = 20
CLOCK_RATE_TOL = 1e-4            # 0.99997 per second over 138 days
CLOCK_LAG_SPAN_S = 900           # rx - clock_s 669,728,105..460 seen
UPTIME_PER_CLOCK = (1.003, 1.006)  # 1.0039..1.0044 seen in one boot
SAME_BOOT_TOL = 0.01
MIN_BOOT_GAP_S = 3600


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["payload_demod_url"][-19:]}'


def _parse(frame):
    return getattr(decoder, 'Unisat7').from_bytes(bytes.fromhex(
        frame['frame_hex']))


def _rx(frame):
    return datetime.datetime.fromisoformat(
        frame['time'].replace('Z', '+00:00')).timestamp()


def _packets():
    return [(f, _parse(f)) for f in FRAMES
            if bytes.fromhex(f['frame_hex'])[16:19] == b'US7']


def _type51():
    rows = [(_rx(f), f['observation_id'], p.body.payload)
            for f, p in _packets() if p.body.packet_type == 51]
    return sorted(rows, key=lambda r: r[0])


def _same_boot(a, b):
    """a, b = type-51 payloads, a sent first. True / False / None."""
    dc = b.clock_s - a.clock_s
    if dc <= 0:
        return None
    if b.uptime_ms > a.uptime_ms and \
            abs((b.uptime_ms - a.uptime_ms) / 1000 / dc - 1) < SAME_BOOT_TOL:
        return True
    if b.uptime_ms / 1000 < dc:
        return False
    return None


def _pass_boots():
    """First type-51 payload of every pass, in time order."""
    first = {}
    for t, obs, pay in _type51():
        first.setdefault(obs, (t, pay))
    return sorted(((t, obs, pay) for obs, (t, pay) in first.items()),
                  key=lambda r: r[0])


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
    Every fixture frame decodes, AX.25 II0US -> CQ UI, and every listed
    field has a plain type
    """
    result = load_objects(decoder, 'Unisat7',
                          bytes.fromhex(frame['frame_hex']))

    assert check_type(result) == len(result)
    assert result['dest_callsign'] == 'CQ    '
    assert result['src_callsign'] == 'II0US '
    assert (result['dest_ssid'], result['src_ssid']) == (0, 0)
    assert (result['ctl'], result['pid']) == (0x03, 0xf0)
    assert result['sync'] in ('US7', 'Uni')


def test_text_beacon_decodes():
    """
    The 24-byte frames carry the ASCII beacon "UniSat-7"
    """
    beacons = [_parse(f) for f in FRAMES if f['role'] == 'beacon']
    assert beacons
    for parsed in beacons:
        assert parsed.body.beacon_text == 'UniSat-7'


def test_packet_type_fixes_length_and_payload_size():
    """
    Frame byte 23 selects one frame length; payload_size counts the bytes
    after it
    """
    types = set()
    for frame, parsed in _packets():
        raw = bytes.fromhex(frame['frame_hex'])
        types.add(parsed.body.packet_type)
        assert len(raw) == FRAME_LEN[parsed.body.packet_type]
        assert parsed.body.payload_size == len(raw) - PAYLOAD_START
    assert types == set(FRAME_LEN)


def test_rejects_other_callsign():
    """
    A frame from another AX.25 source is not decoded as UNISAT-7
    """
    raw = bytearray.fromhex(FRAMES[0]['frame_hex'])
    raw[7] = ord('X') << 1
    with pytest.raises(Exception):
        getattr(decoder, 'Unisat7').from_bytes(bytes(raw))


def test_packet_index_steps_once_per_packet_in_a_pass():
    """
    Inside one pass packet_index rises by one per packet, about every
    7.5 s of reception time
    """
    by_obs = collections.defaultdict(dict)
    for frame, parsed in _packets():
        if frame['role'] == 'index_pass':
            by_obs[frame['observation_id']][parsed.body.packet_index] = \
                _rx(frame)
    rates = []
    for seq in by_obs.values():
        items = sorted(seq.items())
        for (ia, ta), (ib, tb) in zip(items, items[1:]):
            assert tb > ta - FILE_TIME_JITTER_S, \
                'index must rise with time inside a pass'
            rates.append((tb - ta) / (ib - ia))
    assert rates
    low, high = INDEX_STEP_S
    assert low <= statistics.median(rates) <= high


def test_uptime_ms_counts_milliseconds_in_a_pass():
    """
    Between two type-51 packets of one pass uptime_ms advances ~1000 per
    second of reception time (median; single gaps carry file-time jitter)
    """
    rows = _type51()
    ratios = []
    for (ta, oa, a), (tb, ob, b) in zip(rows, rows[1:]):
        if oa == ob and tb - ta >= MIN_TIME_GAP_S:
            ratios.append((b.uptime_ms - a.uptime_ms) / 1000 / (tb - ta))
    assert ratios
    low, high = UPTIME_PER_RX_MEDIAN
    assert low <= statistics.median(ratios) <= high
    low, high = UPTIME_PER_RX_ALL
    assert all(low <= r <= high for r in ratios)


def test_clock_s_follows_reception_time_across_reboots():
    """
    clock_s runs at one per second of reception time over months and
    keeps a fixed offset to it across reboots
    """
    rows = _type51()
    xs = [t for t, _, _ in rows]
    ys = [p.clock_s for _, _, p in rows]
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / \
        sum((x - mx) ** 2 for x in xs)
    assert abs(slope - 1) < CLOCK_RATE_TOL
    lag = [x - y for x, y in zip(xs, ys)]
    assert max(lag) - min(lag) < CLOCK_LAG_SPAN_S


def test_reboot_count_steps_exactly_at_reboots():
    """
    Between passes reboot_count is unchanged inside one boot (uptime_ms
    kept pace with clock_s) and rises where uptime_ms restarted
    """
    boots = _pass_boots()
    reboots = 0
    for (_, _, a), (_, _, b) in zip(boots, boots[1:]):
        same = _same_boot(a, b)
        assert same is not None
        if same:
            assert b.reboot_count == a.reboot_count
        else:
            reboots += 1
            assert b.reboot_count > a.reboot_count
    assert reboots, 'fixture must span at least one reboot'


def test_uptime_ms_runs_with_clock_s_inside_one_boot():
    """
    Inside one boot uptime_ms gains 1003-1006 per clock_s second over
    hours to days (an onboard clock about 0.4% fast)
    """
    boots = _pass_boots()
    rates = [(b.uptime_ms - a.uptime_ms) / 1000 / (b.clock_s - a.clock_s)
             for (_, _, a), (_, _, b) in zip(boots, boots[1:])
             if _same_boot(a, b) and b.clock_s - a.clock_s > MIN_BOOT_GAP_S]
    assert rates
    low, high = UPTIME_PER_CLOCK
    assert all(low <= r <= high for r in rates)


def test_packet_index_restarts_only_at_reboots():
    """
    Between passes packet_index only goes down where uptime_ms shows a
    reboot
    """
    first_index = {}
    for frame, parsed in sorted(_packets(), key=lambda fp: _rx(fp[0])):
        first_index.setdefault(frame['observation_id'],
                               parsed.body.packet_index)
    boots = [(t, obs, pay) for t, obs, pay in _pass_boots()
             if obs in first_index]
    downs = 0
    for (_, oa, a), (_, ob, b) in zip(boots, boots[1:]):
        if first_index[ob] < first_index[oa]:
            downs += 1
            assert _same_boot(a, b) is False
    assert downs
