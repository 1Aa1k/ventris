"""
`pytest` testing framework file for FUNcube-1 (AO-73, NORAD 39444)

Frames: tests/fixtures/funcube1_frames.json, real frames from public SatNOGS
Network observations (CC BY-SA, credited per frame in the fixture).
Expected values: an independent decode of the same frames by gr-satellites
python/telemetry/funcube.py (GPL-3.0-or-later), recorded in the fixture by
contrib/satnogs_fetch/crosscheck_funcube1.py. The test asserts the ksy and
gr-satellites agree on every field of every frame.
"""

import json
import pathlib

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'funcube1_frames.json'
FRAMES = json.loads(FIXTURE.read_text(encoding='utf-8'))['frames']
MIN_FRAMES = 20


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["frame_hex"][:8]}'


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
    Every decoded field equals the gr-satellites decode of the same frame
    """
    expected = dict(frame['grsat_raw'])
    expected_hr = expected.pop('high_resolution', None)
    result = load_objects(decoder, 'Funcube1',
                          bytes.fromhex(frame['frame_hex']))

    assert check_type(result) == len(result)
    assert set(result) == set(expected)
    mismatches = {
        k: (result[k], v)
        for k, v in expected.items() if result[k] != v
    }
    assert not mismatches

    if expected_hr is not None:
        parsed = getattr(decoder, 'Funcube1').from_bytes(
            bytes.fromhex(frame['frame_hex']))
        samples = [{
            k: getattr(s, k)
            for k in expected_hr[0]
        } for s in parsed.payload.samples]
        assert samples == expected_hr
