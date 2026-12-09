"""
TIGRISAT (NORAD 40043): real SatNOGS frames (CC BY-SA 4.0) through
ksy/tigrisat.ksy and telemetry/tigrisat_units.py.

There is no independent decoder to compare against (the only one, DK3WN's
tigrisat.exe, is closed VB6). These tests pin the behaviours that the field
names in reports/tigrisat-format.md rest on, so a layout change that breaks
the evidence fails here.
"""

import datetime
import importlib.util
import json
import pathlib

import pytest

from satnogsdecoders import decoder

TESTS = pathlib.Path(__file__).resolve().parent
ROOT = TESTS.parent
FRAMES = json.loads((TESTS / 'fixtures' / 'tigrisat_frames.json')
                    .read_text(encoding='utf-8'))['frames']
BLOCK_LENS = {22, 64, 100, 152}
YEAR_BASE = 2000
UNSET_YEAR_MIN = 100  # 0xa5 / 0x96 seen while the OBC clock was not set
ADC_MAX = 0x3FF
POWER_MARKERS = {74, 106}  # always 0xc000


def _units():
    spec = importlib.util.spec_from_file_location(
        'tigrisat_units', ROOT / 'telemetry' / 'tigrisat_units.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


UNITS = _units()


def _decoded():
    out = []
    for f in FRAMES:
        body = UNITS.prepare(bytes.fromhex(f['hex']))
        if len(body) - UNITS.HEADER_LEN not in BLOCK_LENS:
            continue
        out.append((f, decoder.Tigrisat.from_bytes(body)))
    return out


DECODED = _decoded()


def _rx_time(frame):
    return datetime.datetime.fromisoformat(frame['time'].replace('Z', ''))


def test_fixture_is_real_satnogs_frames():
    assert len(FRAMES) >= 25
    for f in FRAMES:
        assert f['observation_id'] > 0
        assert f['url'].startswith('https://')


def test_every_block_type_is_covered():
    lens = {s.payload_len for _, s in DECODED}
    assert lens == BLOCK_LENS


def test_hex_text_frames_decode_like_binary():
    text = [f for f in FRAMES if bytes.fromhex(f['hex'])[:2] == b'0x']
    assert text, 'fixture must hold hex-text frames'
    for f in text:
        body = UNITS.prepare(bytes.fromhex(f['hex']))
        assert body[:16].hex() == '86a24040404060909c82a8928ee103f0'


@pytest.mark.parametrize('bad', [
    b'0x86 0xzz', b'0x86 0x1234', b'0x86 ' * 200, b'0x86 86'])
def test_prepare_rejects_hostile_text(bad):
    with pytest.raises(UNITS.FrameError):
        UNITS.prepare(bad)


def test_header_is_hnatig_to_cq():
    for _, s in DECODED:
        h = s.ax25_header
        assert h.src_callsign_raw.callsign_ror.callsign == 'HNATIG'
        # some frames carry 0x44 in the last dest byte (reads 'CQ   "')
        assert h.dest_callsign_raw.callsign_ror.callsign[:2] == 'CQ'
        assert (h.ctl, h.pid) == (0x03, 0xF0)
        UNITS.check_struct(s)


def test_beacon_text():
    beacons = [s for _, s in DECODED if s.payload_len == 22]
    assert beacons
    for s in beacons:
        assert s.payload.text == 'TIGRISAT ABACUS BEACON'


def test_short_frames_are_rejected():
    short = [f for f in FRAMES
             if len(UNITS.prepare(bytes.fromhex(f['hex']))) == 17]
    assert short
    for f in short:
        s = decoder.Tigrisat.from_bytes(UNITS.prepare(bytes.fromhex(f['hex'])))
        with pytest.raises(UNITS.FrameError):
            UNITS.check_struct(s)


def test_obc_time_is_a_valid_past_date_in_the_rx_year():
    sensors = [(f, s.payload) for f, s in DECODED if s.payload_len == 100]
    set_clock = 0
    for f, p in sensors:
        assert 1 <= p.obc_month <= 12
        assert 1 <= p.obc_day <= 31
        assert p.obc_hour < 24 and p.obc_minute < 60 and p.obc_second < 60
        if p.obc_year >= UNSET_YEAR_MIN:
            continue
        set_clock += 1
        obc = datetime.datetime(YEAR_BASE + p.obc_year, p.obc_month,
                                p.obc_day, p.obc_hour, p.obc_minute,
                                p.obc_second)
        rx = _rx_time(f)
        assert obc <= rx
        assert obc.year == rx.year
    assert set_clock >= 5


def test_sensor_words_are_little_endian_and_tail_is_zero():
    for f, s in DECODED:
        if s.payload_len != 100:
            continue
        p = s.payload
        assert all(abs(a) <= 10 for a in (p.accel_x, p.accel_y, p.accel_z))
        assert not any(p.unknown_28_raw)


def test_power_words_are_10_bit_except_markers():
    for _, s in DECODED:
        if s.payload_len != 152:
            continue
        for off in UNITS.POWER_WORDS:
            v = getattr(s.payload, f'pw_unknown_{off:02d}')
            if off in POWER_MARKERS:
                assert v == 0xC000
            elif off < 108:
                assert v <= ADC_MAX
        assert not any(s.payload.pw_unknown_108_raw)


def test_get_fields_covers_keep_for_each_block():
    by_block = {}
    for _, s in DECODED:
        by_block.setdefault(s.payload_len, set()).update(
            decoder.get_fields(s))
    stored = set().union(*by_block.values())
    assert UNITS.KEEP <= stored
    assert {'gyro_x', 'obc_year'} <= by_block[100]
    assert 'st_unknown_00' in by_block[64]
    assert 'pw_unknown_10' in by_block[152]
    # status and power must not leak each other's fields
    assert not any(f.startswith('pw_') for f in by_block[64])
    assert not any(f.startswith('st_') for f in by_block[152])
