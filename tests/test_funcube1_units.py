"""
`pytest` testing framework file for FUNcube-1 engineering units

telemetry/funcube1_units.py copies its conversions from gr-satellites
python/telemetry/funcube.py (GPL-3.0-or-later). The fixture holds that
file's own calibrated decode of every frame (grsat_eng, recorded by
contrib/satnogs_fetch/crosscheck_funcube1.py). The tests assert our
converted values equal it, and that every field we leave raw is one
gr-satellites leaves raw too.
"""

import importlib.util
import json
import math
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRAMES = json.loads(
    (ROOT / 'tests' / 'fixtures' /
     'funcube1_frames.json').read_text(encoding='utf-8'))['frames']
_SPEC = importlib.util.spec_from_file_location(
    'funcube1_units', ROOT / 'telemetry' / 'funcube1_units.py')
UNITS = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(UNITS)


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["frame_hex"][:8]}'


@pytest.mark.parametrize('frame', FRAMES, ids=_frame_id)
def test_converted_values_equal_gr_satellites(frame):
    """
    Converted fields match gr-satellites; raw fields are raw there too
    """
    raw, eng = frame['grsat_raw'], frame['grsat_eng']
    mismatches = {}
    for field, expected in eng.items():
        got = UNITS.convert(field, raw[field])
        if field not in UNITS.CONVERSIONS:
            ok = got == expected == raw[field]
        else:
            ok = math.isclose(got, expected, rel_tol=1e-12, abs_tol=1e-12)
        if not ok:
            mismatches[field] = (got, expected)
    assert not mismatches


def test_every_conversion_is_cited():
    """
    Each conversion names its formula and a gr-satellites line
    """
    for field, (formula, func, source) in UNITS.CONVERSIONS.items():
        assert formula and callable(func), field
        assert source.startswith(UNITS.GRSAT_FILE + '#L'), field


def test_metadata_covers_every_decoded_field():
    """
    Every field the decoder emits has a group and a unit label
    """
    fields = set(FRAMES[0]['grsat_raw']) - {'high_resolution'}
    grouped = set(UNITS.HEADER_FIELDS).union(*UNITS.GROUPS.values())
    assert grouped == fields
    for field in fields:
        meta = UNITS.describe(field)
        assert meta['unit']
        if field not in UNITS.CONVERSIONS:
            assert meta['unit'] == UNITS.RAW
