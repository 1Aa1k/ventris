"""TIGRISAT (NORAD 40043) block gate, hex-text prep and field list.

Layout: ksy/tigrisat.ksy, reverse engineered from SatNOGS Network frames
(CC BY-SA 4.0). Evidence for every named field: reports/tigrisat-format.md.
No document publishes byte layouts or scalings for this satellite, so every
stored value is the raw integer as sent and CONVERSIONS is empty: a unit
here would be invented.
"""

REPORT = 'reports/tigrisat-format.md'
BLOCKS = {22: 'beacon', 64: 'status', 100: 'sensors', 152: 'power'}
HEADER_LEN = 16
SRC_CALLSIGN = 'HNATIG'
# Hex-text frames are 116 bytes as text ("0x86 0xa2 ..." = 5 chars/byte);
# anything longer than this many tokens is not a TIGRISAT frame.
MAX_TEXT_TOKENS = HEADER_LEN + max(BLOCKS)
TEXT_PREFIX = b'0x'

CONVERSIONS = {}
UNITS = {}

RAW = ('raw', 'none')
STATUS_BYTES = list(range(0, 22)) + [43, 47, 48, 49]
POWER_WORDS = list(range(10, 108, 2))

# stored field -> (label, grafana unit)
FIELDS = {'payload_len': ('bytes', 'bytes')}
FIELDS.update({f'st_unknown_{o:02d}': RAW for o in STATUS_BYTES})
FIELDS.update({n: RAW for n in (
    'obc_year', 'obc_month', 'obc_day', 'obc_hour', 'obc_minute',
    'obc_second', 'gyro_x', 'gyro_y', 'gyro_z', 'magn_x', 'magn_y', 'magn_z',
    'accel_x', 'accel_y', 'accel_z', 'temp_cpu_raw', 'temp_fpga_raw')})
FIELDS['pw_unknown_00'] = RAW
FIELDS.update({f'pw_unknown_{o:02d}': RAW for o in range(4, 10)})
FIELDS.update({f'pw_unknown_{o:02d}': RAW for o in POWER_WORDS})
KEEP = frozenset(FIELDS)


class FrameError(ValueError):
    """Not a TIGRISAT frame with one of the four known blocks."""


def prepare(body):
    """Return frame bytes; hex-text bodies ("0x86 0xa2 ...") are converted.

    Hostile input: the token count is bounded before any conversion, and a
    token that is not 0xH, 0xHH or 0 raises instead of being skipped.
    """
    if not body.startswith(TEXT_PREFIX):
        return body
    tokens = body.split()
    if len(tokens) > MAX_TEXT_TOKENS:
        raise FrameError(f'hex text with {len(tokens)} tokens')
    out = bytearray()
    for tok in tokens:
        # printf("%#4x") style: 0x3 as well as 0x03, and zero as a bare 0
        if tok == b'0':
            out.append(0)
            continue
        if len(tok) not in (3, 4) or not tok.startswith(TEXT_PREFIX):
            raise FrameError(f'bad hex token {tok[:8]!r}')
        try:
            out.append(int(tok[2:], 16))
        except ValueError as err:
            raise FrameError(f'bad hex token {tok[:8]!r}') from err
    return bytes(out)


def check_struct(struct):
    """Raise FrameError unless the frame is HNATIG with a known block."""
    src = struct.ax25_header.src_callsign_raw.callsign_ror.callsign
    if src != SRC_CALLSIGN:
        raise FrameError(f'source {src!r}')
    if struct.payload_len not in BLOCKS:
        raise FrameError(f'payload length {struct.payload_len}')
    return struct


def convert(field, raw):
    return raw


def describe(field):
    label, _ = FIELDS[field]
    group = ('status' if field.startswith('st_') else
             'power' if field.startswith('pw_') else
             'frame' if field == 'payload_len' else 'sensors')
    return {'group': group, 'unit': label, 'conversion': None,
            'source': REPORT}
