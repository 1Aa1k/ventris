"""
Suomi 100 (NORAD 43804): real SatNOGS frames against the gr-satellites oracle

The fixture holds real demod frames with each observation credited, the
gr-satellites suomi100 parse of each (UNIXTimestampAdapter replaced by
identity) and whether the CSP CRC32C verifies. Frames that fail the CRC are
rejected by the ingest gate, never decoded.
"""

import importlib.util
import json
import pathlib

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

TESTS = pathlib.Path(__file__).resolve().parent
ROOT = TESTS.parent
FRAMES = json.loads((TESTS / 'fixtures' / 'suomi100_frames.json')
                    .read_text(encoding='utf-8'))['frames']
GOOD = [f for f in FRAMES if f['crc_ok']]
BAD = [f for f in FRAMES if not f['crc_ok']]
MIN_FRAMES = 20


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


UNITS = _load('telemetry/suomi100_units.py', 'suomi100_units')
ING = _load('telemetry/ingest_satnogs.py', 'ingest_satnogs_suomi100')


def _id(frame):
    return f'{frame["observation_id"]}-{frame["frame_hex"][:8]}'


def test_crc32c_check_value():
    """
    CRC32C of the standard check string is the catalogue value
    """
    assert UNITS.crc32c(b'123456789') == 0xE3069283


def test_fixture_has_enough_credited_frames():
    """
    The fixture holds real frames, each with its observation credited, and
    both CRC outcomes
    """
    assert len(GOOD) >= MIN_FRAMES
    assert BAD
    for frame in FRAMES:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')
        assert bytes.fromhex(frame['frame_hex'])


@pytest.mark.parametrize('frame', FRAMES, ids=_id)
def test_crc_gate_matches_fixture(frame):
    """
    The CRC32C gate verdict equals the recorded verdict for every frame
    """
    assert UNITS.crc_ok(bytes.fromhex(frame['frame_hex'])) is frame['crc_ok']


@pytest.mark.parametrize('frame', GOOD, ids=_id)
def test_fields_agree_with_gr_satellites(frame):
    """
    Every decoded field equals the gr-satellites decode of the same frame
    """
    expected = frame['grsat_raw']
    result = load_objects(decoder, 'Suomi100',
                          bytes.fromhex(frame['frame_hex']))

    assert check_type(result) == len(result)
    assert set(result) == set(expected)
    mismatches = {
        k: (result[k], v)
        for k, v in expected.items() if result[k] != v
    }
    assert not mismatches


def test_both_beacon_types_are_covered():
    """
    The CRC-passing sample contains beacon 0 and beacon 1 frames
    """
    types = {f['grsat_raw']['beacon_type'] for f in GOOD}
    assert types == {0, 1}


@pytest.mark.parametrize('frame', BAD, ids=_id)
def test_crc_failing_frame_is_rejected(frame):
    """
    A CRC-failing frame raises CrcError, is counted, and writes no point
    """
    body = bytes.fromhex(frame['frame_hex'])
    ING.use_satellite(43804)
    try:
        dec = ING.Decoder()
        with pytest.raises(dec.units.CrcError):
            dec.fields(body)
        assert dec.crc_rejected == 1
        meta = {'station_id': frame['station_id'],
                'station_name': frame['station_name'],
                'observer': frame['observer']}
        lines, bad = ING.obs_points(dec, frame['observation_id'], meta,
                                    {frame['payload_demod_url']: body})
    finally:
        ING.use_satellite(39444)
    assert lines == []
    assert bad == 1
    assert dec.crc_rejected == 2


def test_ingest_points_for_good_frames_take_time_from_observation():
    """
    Good frames become points stamped from the demod file name, not from the
    satellite's own clock
    """
    frame = GOOD[0]
    body = bytes.fromhex(frame['frame_hex'])
    ING.use_satellite(43804)
    try:
        dec = ING.Decoder()
        meta = {'station_id': frame['station_id'],
                'station_name': frame['station_name'],
                'observer': frame['observer']}
        lines, bad = ING.obs_points(dec, frame['observation_id'], meta,
                                    {frame['payload_demod_url']: body})
        assert ING.MEASUREMENT == '43804'
    finally:
        ING.use_satellite(39444)
    assert bad == 0 and len(lines) == 1
    ts = int(lines[0].rsplit(' ', 1)[1])
    expected = int(ING.parse_ts(dec.build.frame_time(
        frame['payload_demod_url']))) * 10**9
    assert ts == expected
    assert lines[0].startswith('43804,')
