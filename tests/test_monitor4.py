"""
Monitor-4 (NORAD 57182): real SatNOGS frames, UHF (0x4246) and
power-supply (0xED21) blocks, checked field by field against an independent
decoder.

Oracle: baskiton/SatsDecoder, SatsDecoder/systems/usp.py at commit 57fe55d
(MIT, https://github.com/baskiton/SatsDecoder). Its construct structs
`uhf_beacon` and `ps_regular_telemetry_5ch` were run on each fixture frame
and the output stored in the fixture under `oracle`. The ksy decoder
(satnogs-decoders, GPL-3.0-or-later) must agree exactly on every stored field.
"""

import datetime
import importlib.util
import json
import pathlib

import pytest

from satnogsdecoders import decoder

TESTS = pathlib.Path(__file__).resolve().parent
ROOT = TESTS.parent
FRAMES = json.loads((TESTS / 'fixtures' / 'monitor4_frames.json')
                    .read_text(encoding='utf-8'))['frames']
MIN_FRAMES = 30
FRAME_LEN = 105
ONE_DAY_S = 86400
ORACLE = json.loads((TESTS / 'fixtures' / 'monitor4_frames.json')
                    .read_text(encoding='utf-8'))['oracle']['frames']
# ksy field -> oracle field (stored fields only). Oracle RSSIidle is the
# negative of the ksy's raw count; oracle flags0 is a 3-byte bit-packed
# BitStruct, compared separately in test_ps_flags_match_oracle.
UHF_MAP = {'t_amp': 't_amp', 't_uhf': 't_uhf', 'pf': 'Pf', 'pb': 'Pb',
           'nres_uhf': 'uhf_reset_counter', 'fl_uhf': 'FL',
           'time_uhf': 'Time', 'uptime_uhf': 'UpTime',
           'rxbitrate': 'RxBitrate', 'current_uhf': 'CurrentConsumption',
           'uuhf': 'InputVoltage'}
PS_MAP = {'usb1': 'VTG_SOL1', 'usb2': 'VTG_SOL2', 'usb3': 'VTG_SOL3',
          'isb1': 'CUR_SOL1', 'isb2': 'CUR_SOL2', 'isb3': 'CUR_SOL3',
          'iab': 'CUR_BAT', 'ich1': 'CUR_PCH1', 'ich2': 'CUR_PCH2',
          'ich3': 'CUR_PCH3', 'ich4': 'CUR_PCH4', 'ich5': 'CUR_PCH5',
          'uab': 'VBAT', 'reg_tel_id': 'REC_ID',
          'nres_ps': 'ps_reset_counter', 'fl_ps': 'reset_reason'}
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


UNITS = _load('telemetry/monitor4_units.py', 'monitor4_units')
ING = _load('telemetry/ingest_satnogs.py', 'ingest_satnogs_monitor4')


def _id(frame):
    return f'{frame["observation_id"]}-{frame["frame_hex"][:8]}'


def _obs_epoch(frame):
    return datetime.datetime.fromisoformat(
        frame['start'].replace('Z', '+00:00')).timestamp()


def _meta(frame):
    return {'station_id': frame['station_id'],
            'station_name': frame['station_name'],
            'observer': frame['observer']}


def _decoded(frame):
    struct = decoder.Sputnixusp.from_bytes(bytes.fromhex(frame['frame_hex']))
    return struct, decoder.get_fields(struct)


def test_fixture_has_enough_credited_frames():
    """
    The fixture holds real frames from many observations, each credited
    """
    assert len(FRAMES) >= MIN_FRAMES
    assert len({f['observation_id'] for f in FRAMES}) >= 10
    for frame in FRAMES:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')
        assert len(bytes.fromhex(frame['frame_hex'])) == FRAME_LEN


@pytest.mark.parametrize('frame', FRAMES, ids=_id)
def test_uhf_block_is_first_packet_with_expected_length(frame):
    """
    Every frame starts with a 25-byte 0x4246 UHF beacon packet
    """
    struct, _ = _decoded(frame)
    head = struct.ax25_frame.payload[0]
    assert head.packet_type == UNITS.UHF_PACKET_TYPE
    assert head.len == UNITS.UHF_PACKET_LEN
    assert UNITS.check_struct(struct) is struct


def _idx(frame):
    return FRAMES.index(frame)


@pytest.mark.parametrize('frame', FRAMES, ids=_id)
def test_uhf_block_agrees_with_oracle(frame):
    """
    Every stored UHF field equals the SatsDecoder value, exactly
    """
    _, raw = _decoded(frame)
    ora = ORACLE[_idx(frame)]['uhf']
    for ksy, name in UHF_MAP.items():
        assert raw[ksy] == ora[name], ksy
    assert raw['rssi_idle'] == -ora['RSSIidle']
    flags = ora['flags0']
    assert raw['num_active_schedules'] == flags['NumActiveSchedules']
    assert bool(raw['backup_sch_active']) == flags['BackupScheduleActive']
    assert bool(raw['reset_during_sch']) == flags[
        'ResetOccurredDuringExecution']
    assert abs(raw['time_uhf'] - _obs_epoch(frame)) < ONE_DAY_S


@pytest.mark.parametrize('frame', FRAMES, ids=_id)
def test_ps_block_agrees_with_oracle(frame):
    """
    Every stored power-supply field equals the SatsDecoder value, exactly;
    battery temperatures agree after the /100 the oracle applies
    """
    struct, raw = _decoded(frame)
    assert UNITS.has_ps(struct)
    ora = ORACLE[_idx(frame)]['ps']
    for ksy, name in PS_MAP.items():
        assert raw[ksy] == ora[name], ksy
    for i in range(1, 5):
        assert raw[f't{i}_pw'] / 100 == pytest.approx(ora[f'TMP_BAT{i}'])
        assert UNITS.convert(f't{i}_pw', raw[f't{i}_pw']) == pytest.approx(
            ora[f'TMP_BAT{i}'])


@pytest.mark.parametrize('frame', FRAMES, ids=_id)
def test_ps_flags_match_oracle(frame):
    """
    The three flag bytes equal the oracle's bit-packed flags, MSB first
    """
    _, raw = _decoded(frame)
    bits = list(ORACLE[_idx(frame)]['ps']['flags0'].values())
    assert len(bits) == 23  # 8 + 8 + 7 named bits (one reserved bit unnamed)
    got = [(raw['flags1'] >> s) & 1 for s in range(7, -1, -1)]
    got += [(raw['flags2'] >> s) & 1 for s in range(7, -1, -1)]
    got += [(raw['flags3'] >> s) & 1 for s in range(6, -1, -1)]
    assert [bool(b) for b in got] == bits


@pytest.mark.parametrize('frame', FRAMES, ids=_id)
def test_ingest_stores_exactly_the_keep_fields(frame):
    """
    The ingest output holds the stored UHF and PS fields, the converted
    battery temperatures, and nothing else (no PS clock, no reserved byte)
    """
    ING.use_satellite(57182)
    try:
        out = ING.Decoder().fields(bytes.fromhex(frame['frame_hex']))
    finally:
        ING.use_satellite(39444)
    assert set(out) == set(UNITS.KEEP)
    assert 'time' not in out and 'reserved1' not in out
    ora = ORACLE[_idx(frame)]['ps']
    for i in range(1, 5):
        assert out[f't{i}_pw_conv'] == pytest.approx(ora[f'TMP_BAT{i}'])


def test_frame_without_uhf_block_is_rejected():
    """
    A frame whose first packet is not the UHF beacon raises FrameError and
    writes no point
    """
    raw = bytearray(bytes.fromhex(FRAMES[0]['frame_hex']))
    at = raw.index(bytes([0x46, 0x42]))  # 0x4246 little-endian
    raw[at:at + 2] = bytes([0x00, 0x00])  # unknown packet type
    ING.use_satellite(57182)
    try:
        dec = ING.Decoder()
        with pytest.raises(dec.units.FrameError):
            dec.fields(bytes(raw))
        lines, bad = ING.obs_points(dec, '1', _meta(FRAMES[0]),
                                    {FRAMES[0]['payload_demod_url']:
                                     bytes(raw)})
    finally:
        ING.use_satellite(39444)
    assert lines == [] and bad == 1


def test_wrong_length_frame_is_counted_bad():
    """
    A frame that is not 105 bytes writes no point
    """
    frame = FRAMES[0]
    ING.use_satellite(57182)
    try:
        lines, bad = ING.obs_points(
            ING.Decoder(), '1', _meta(frame),
            {frame['payload_demod_url']: bytes.fromhex(frame['frame_hex'])[:50]})
    finally:
        ING.use_satellite(39444)
    assert lines == [] and bad == 1


def test_ingest_points_take_time_from_observation():
    """
    Good frames become points stamped from the demod file name, in
    measurement 57182
    """
    frame = FRAMES[0]
    ING.use_satellite(57182)
    try:
        dec = ING.Decoder()
        lines, bad = ING.obs_points(
            dec, frame['observation_id'], _meta(frame),
            {frame['payload_demod_url']: bytes.fromhex(frame['frame_hex'])})
        assert ING.MEASUREMENT == '57182'
    finally:
        ING.use_satellite(39444)
    assert bad == 0 and len(lines) == 1
    ts = int(lines[0].rsplit(' ', 1)[1])
    expected = int(ING.parse_ts(dec.build.frame_time(
        frame['payload_demod_url']))) * 10**9
    assert ts == expected
    assert lines[0].startswith('57182,')
