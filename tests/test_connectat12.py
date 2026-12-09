"""
`pytest` testing framework file for Connecta T1.2 (NORAD 55012)
Frames: tests/fixtures/connectat12_frames.json, real frames from public
SatNOGS Network observations (CC BY-SA, credited per frame in the fixture),
built by telemetry/connectat12_fixture.py with SGP4 shadow and IGRF-14
reference values per frame.
No Connecta T1.2 layout is published. Only fields shown on air are named
(evidence: reports/connecta-t12.md), and these tests check that behaviour
against things outside the frame: SatNOGS reception time, reboots, Earth
shadow and the geomagnetic field.
"""
import collections
import datetime
import json
import math
import pathlib
import statistics

import pytest

from satnogsdecoders import decoder
from satnogsdecoders.process import PlansUnescape
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'connectat12_frames.json'
FRAMES = json.loads(FIXTURE.read_text(encoding='utf-8'))['frames']
MIN_FRAMES = 300
HEADER_LEN = 16
FIXED_RAW_LEN = 93
FIXED_KIND, SHORT_KIND, TEXT_KIND = 0x0100, 0x0101, 0x4953
TEXT = 'ISTIKBAL GOKLERDEDIR! MUSTAFA KEMAL ATATURK'
LAUNCH = datetime.datetime(2023, 1, 3, tzinfo=datetime.timezone.utc)
SEQ_LOW, SEQ_HIGH = 89, 127      # sequence cycles through these 39 values
SEQ_SPAN = SEQ_HIGH - SEQ_LOW + 1
SUB0_LAG_S = (-180, 180)         # rx - unix_time: -129..134 s seen
SUB1_LAG_S = (-60, 200)          # -36..159 s seen (clock drift)
SAME_BOOT_TOL_S = 2
MIN_TIME_GAP_S = 20
COUNTER_PER_RX_MEDIAN = (0.98, 1.02)
SUN_SHADOW_MAX = 600             # unknown_46 reads 456-576 in shadow
MAG_MIN_R = 0.98                 # 0.992 seen
NT_PER_COUNT = (9.5, 11.0)       # 9.8-10.5 seen


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["payload_demod_url"][-19:]}'


def _parse(frame):
    return getattr(decoder, 'Connectat12').from_bytes(bytes.fromhex(
        frame['frame_hex']))


def _rx(frame):
    return datetime.datetime.fromisoformat(
        frame['time'].replace('Z', '+00:00')).timestamp()


def _fixed(subtype=None):
    rows = []
    for frame in FRAMES:
        parsed = _parse(frame)
        if parsed.payload.record_kind != FIXED_KIND:
            continue
        if subtype is None or parsed.payload.body.subtype == subtype:
            rows.append((frame, parsed.payload.body))
    return sorted(rows, key=lambda r: (_rx(r[0]), r[1].sequence))


def _pairs_in_pass(rows):
    for (fa, a), (fb, b) in zip(rows, rows[1:]):
        if fa['observation_id'] == fb['observation_id']:
            yield fa, a, fb, b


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
    Every fixture frame decodes, AX.25 CONT12 -> PLANS1 UI, and every
    listed field has a plain type
    """
    result = load_objects(decoder, 'Connectat12',
                          bytes.fromhex(frame['frame_hex']))

    assert check_type(result) == len(result)
    assert result['dest_callsign'] == 'PLANS1'
    assert result['src_callsign'] == 'CONT12'
    assert (result['ctl'], result['pid']) == (0x03, 0xf0)
    assert result['record_kind'] in (FIXED_KIND, SHORT_KIND, TEXT_KIND)


def test_rejects_other_plan_s_satellite():
    """
    A frame from another Plan-S satellite (CNT001) is not decoded as
    Connecta T1.2
    """
    raw = bytearray.fromhex(FRAMES[0]['frame_hex'])
    raw[7:13] = bytes(c << 1 for c in b'CNT001')
    with pytest.raises(Exception):
        getattr(decoder, 'Connectat12').from_bytes(bytes(raw))


def test_raw_info_field_never_holds_cr_or_lf():
    """
    The byte stuffing removes every 0x0A and 0x0D from the air bytes
    """
    for frame in FRAMES:
        info = bytes.fromhex(frame['frame_hex'])[HEADER_LEN:]
        assert b'\x0a' not in info and b'\x0d' not in info


def test_unescape_maps_the_three_pairs():
    """
    5C 61 -> 0A, 5C 64 -> 0D, 5C 5C -> 5C; a lone or trailing 5C stays
    """
    out = PlansUnescape().decode(bytes.fromhex('015c61025c64035c5c045c'))
    assert bytes(out) == bytes.fromhex('010a020d035c045c')
    assert bytes(PlansUnescape().decode(b'\x5c\x41')) == b'\x5c\x41'


def test_fixed_records_have_fixed_air_length_and_three_subtypes():
    """
    0x0100 records are 93 B on air and carry subtype 0, 1 or 2
    """
    subtypes = collections.Counter()
    for frame, body in _fixed():
        assert len(bytes.fromhex(frame['frame_hex'])) == FIXED_RAW_LEN
        subtypes[body.subtype] += 1
    assert set(subtypes) == {0, 1, 2}


def test_sequence_steps_forward_through_39_values():
    """
    sequence stays in 89-127 and moves forward (mod 39) between records
    of one pass, by one between records received the same second
    """
    rows = _fixed()
    assert {b.sequence for _, b in rows} <= set(range(SEQ_LOW, SEQ_HIGH + 1))
    same_second = []
    for fa, a, fb, b in _pairs_in_pass(rows):
        step = (b.sequence - a.sequence) % SEQ_SPAN
        assert step != 0
        if abs(_rx(fb) - _rx(fa)) < 1:
            same_second.append(step)
    assert same_second
    assert statistics.median(same_second) == 1


@pytest.mark.parametrize('subtype,lag', [(0, SUB0_LAG_S), (1, SUB1_LAG_S)])
def test_unix_time_follows_reception_time(subtype, lag):
    """
    unix_time is within minutes of SatNOGS reception time in every frame,
    2023-2026
    """
    rows = _fixed(subtype)
    assert rows
    low, high = lag
    for frame, body in rows:
        assert low <= _rx(frame) - body.record.unix_time <= high


def test_uptime_s_counts_from_a_boot_after_launch():
    """
    unix_time - uptime_s is constant inside a pass and falls after launch
    and before reception; it moves forward at reboots
    """
    boots = collections.defaultdict(list)
    for frame, body in _fixed(1):
        boot = body.record.unix_time - body.record.uptime_s
        boots[frame['observation_id']].append((boot, _rx(frame)))
    assert boots
    epochs = set()
    for vals in boots.values():
        assert max(b for b, _ in vals) - min(b for b, _ in vals) <= \
            SAME_BOOT_TOL_S
        for boot, rx in vals:
            assert LAUNCH.timestamp() < boot < rx
        epochs.add(round(vals[0][0] / 86400))
    assert len(epochs) > 1


def test_seconds_counter_counts_seconds_in_a_pass():
    """
    seconds_counter advances one per second of reception time inside a
    pass; unix_time_50 stays constant inside a pass and is earlier than
    unix_time
    """
    rows = _fixed(0)
    ratios = []
    for fa, a, fb, b in _pairs_in_pass(rows):
        assert a.record.unix_time_50 == b.record.unix_time_50
        if _rx(fb) - _rx(fa) >= MIN_TIME_GAP_S:
            ratios.append((b.record.seconds_counter -
                           a.record.seconds_counter) / (_rx(fb) - _rx(fa)))
    for _, body in rows:
        assert body.record.unix_time_50 < body.record.unix_time
    assert ratios
    low, high = COUNTER_PER_RX_MEDIAN
    assert low <= statistics.median(ratios) <= high


def test_subtype_1_word_46_is_dark_exactly_in_earth_shadow():
    """
    unknown_46 reads below 600 in every frame received in SGP4 Earth
    shadow and above it in every sunlit frame except at sunrise
    """
    lit, dark = [], []
    for frame, body in _fixed(1):
        if frame['shadow'] is None:
            continue
        (dark if frame['shadow'] else lit).append(body.record.unknown_46)
    assert lit and dark
    assert max(dark) < SUN_SHADOW_MAX
    assert statistics.median(lit) > 4 * SUN_SHADOW_MAX
    assert sum(v < SUN_SHADOW_MAX for v in lit) <= 1   # one sunrise frame


def test_mag_field_tracks_igrf_strength():
    """
    The norm of mag_field_0..2 follows the IGRF-14 field strength at the
    SGP4 position, ~10.2 nT per count
    """
    norms, model = [], []
    for frame, body in _fixed(2):
        rec = body.record
        vec = (rec.mag_field_0, rec.mag_field_1, rec.mag_field_2)
        if vec == (0, 0, 0) or 'igrf_nt' not in frame:
            continue
        norms.append(math.sqrt(sum(v * v for v in vec)))
        model.append(frame['igrf_nt'])
    assert len(norms) >= 30
    r = statistics.correlation(norms, model)
    assert r > MAG_MIN_R
    low, high = NT_PER_COUNT
    assert low <= statistics.median(m / n for m, n in zip(model, norms)) \
        <= high


def test_text_record_reads_the_ataturk_quote():
    """
    The ASCII record reads "ISTIKBAL GOKLERDEDIR! MUSTAFA KEMAL ATATURK"
    """
    texts = [_parse(f).payload.body.text for f in FRAMES
             if _parse(f).payload.record_kind == TEXT_KIND]
    assert texts
    for text in texts:
        assert text == TEXT
