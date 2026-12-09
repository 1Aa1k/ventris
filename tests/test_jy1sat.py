"""
`pytest` testing framework file for JY1Sat (JO-97, NORAD 43803)
Frames: tests/fixtures/jy1sat_frames.json, real frames from public SatNOGS
Network observations (CC BY-SA, credited per frame in the fixture), built
by contrib/satnogs_fetch/crosscheck_jy1sat.py.
Layout: FUNcube team data pack jy1sat_data_budget-with-tlm-equations-2f.xls.
Expected values: an independent decode of the same frames with
gr-satellites RealTimeNayif1 (same published channel order), raw counts.
Evidence that the layout holds on air: reports/jy1sat-rtt.md. The counter
and sun sensor tests check behaviour (time, SGP4 Earth shadow), not just
agreement with the oracle.
"""
import datetime
import json
import pathlib

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'jy1sat_frames.json'
FRAMES = json.loads(FIXTURE.read_text(encoding='utf-8'))['frames']
MIN_FRAMES = 20
SEQ_PERIOD_S = 120.0


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["payload_demod_url"][-22:]}'


def test_fixture_has_enough_credited_frames():
    """
    The fixture holds real frames, each with its observation credited
    """
    assert len(FRAMES) >= MIN_FRAMES
    for frame in FRAMES:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')
        assert len(bytes.fromhex(frame['frame_hex'])) == 256


@pytest.mark.parametrize('frame', FRAMES, ids=_frame_id)
def test_fields_agree_with_gr_satellites(frame):
    """
    Every decoded field equals the independent decode of the same frame
    """
    expected = frame['grsat_raw']
    result = load_objects(decoder, 'Jy1sat',
                          bytes.fromhex(frame['frame_hex']))

    assert check_type(result) == len(result)
    assert set(result) == set(expected)
    mismatches = {
        k: (result[k], v)
        for k, v in expected.items() if result[k] != v
    }
    assert not mismatches


def test_rejects_other_extended_header():
    """
    A frame whose extended header is not 0x10 is not decoded as JY1Sat
    """
    frame = bytearray.fromhex(FRAMES[0]['frame_hex'])
    frame[1] = 0x08
    with pytest.raises(Exception):
        getattr(decoder, 'Jy1sat').from_bytes(bytes(frame))


def test_sequence_number_follows_reception_time():
    """
    In one observation the sequence number advances one step per 120 s
    """
    run = [f for f in FRAMES if f['consecutive_run']]
    assert len(run) >= 10

    def at(frame):
        return datetime.datetime.fromisoformat(
            frame['time'].replace('Z', '+00:00'))

    first = run[0]
    first_seq = getattr(decoder, 'Jy1sat').from_bytes(
        bytes.fromhex(first['frame_hex'])).rtt.sequence_number
    for frame in run[1:]:
        seq = getattr(decoder, 'Jy1sat').from_bytes(
            bytes.fromhex(frame['frame_hex'])).rtt.sequence_number
        expect = (at(frame) - at(first)).total_seconds() / SEQ_PERIOD_S
        assert abs((seq - first_seq) - expect) <= 1.0


UPTIME_TICK_S = 5.0
UPTIME_SLACK_TICKS = 3   # demod file times jitter by a few seconds


def test_imtq_uptime_counts_five_second_ticks():
    """
    In one pass with iMTQ data valid, imtq_uptime advances one per 5 s
    """
    run = [f for f in FRAMES if f['consecutive_run']]
    decoded = [(f, getattr(decoder, 'Jy1sat').from_bytes(
        bytes.fromhex(f['frame_hex'])).rtt) for f in run]
    assert all(rtt.data_valid_imtq for _, rtt in decoded)

    def at(frame):
        return datetime.datetime.fromisoformat(
            frame['time'].replace('Z', '+00:00'))

    first, first_rtt = decoded[0]
    for frame, rtt in decoded[1:]:
        expect = (at(frame) - at(first)).total_seconds() / UPTIME_TICK_S
        got = rtt.imtq_uptime - first_rtt.imtq_uptime
        assert abs(got - expect) <= UPTIME_SLACK_TICKS


SUN_SENSORS = ('sun_sensor_x_plus', 'sun_sensor_x_minus',
               'sun_sensor_y_plus', 'sun_sensor_y_minus',
               'sun_sensor_z_plus', 'sun_sensor_z_minus')
SUNLIT_MIN = 900   # brightest sensor in sunlight: 987..1002 over 682 frames
SHADOW_MAX = 20    # brightest sensor in shadow: 8..9 over 490 frames


def test_sun_sensors_go_dark_in_earth_shadow():
    """
    With ASIB data valid, some sun sensor reads near full scale when SGP4
    puts the satellite in sunlight, and every one reads near zero in shadow
    """
    seen = set()
    for frame in FRAMES:
        rtt = getattr(decoder, 'Jy1sat').from_bytes(
            bytes.fromhex(frame['frame_hex'])).rtt
        if not rtt.data_valid_asib:
            continue
        brightest = max(getattr(rtt, name) for name in SUN_SENSORS)
        if frame['sgp4_shadow']:
            assert brightest <= SHADOW_MAX
        else:
            assert brightest >= SUNLIT_MIN
        seen.add(frame['sgp4_shadow'])
    assert seen == {True, False}
