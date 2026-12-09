"""Monitor-4 (NORAD 57182) UHF beacon (0x4246) and power-supply (0xED21) blocks.

Layout source: ksy/sputnixusp.ksy (satnogs-decoders, GPL-3.0-or-later), types
`uhf_beacon` (25 bytes) and `ps_regular_telemetry_5ch` (48 bytes).

ORACLE: baskiton/SatsDecoder, SatsDecoder/systems/usp.py, commit 57fe55d,
MIT licence (LICENSE-MIT, (c) 2024 Alexander Baskikh). Its `uhf_beacon` and
`ps_regular_telemetry_5ch` construct structs are an independent
implementation of both packets; tests/test_monitor4.py checks every stored
field of all 45 fixture frames against its output, exactly. Units are the
ones that file's field comments state (degree C, dBm, mV, mA, seconds).
gr-satellites (MONITOR-4.yml) and the USP document cover framing only.

NOT STORED: the PS packet's own clock (`time`): it reads 2018 on every frame,
so it is an unset clock, not a time. `reserved1` is reserved.
"""

UHF_PACKET_TYPE = 0x4246
UHF_PACKET_LEN = 25
KSY_FILE = ('https://gitlab.com/librespacefoundation/satnogs/'
            'satnogs-decoders/-/blob/master/ksy/sputnixusp.ksy')

PS_PACKET_TYPE = 0xED21
PS_PACKET_LEN = 48
ORACLE_URL = ('https://github.com/baskiton/SatsDecoder/blob/57fe55d/'
              'SatsDecoder/systems/usp.py')
# Battery temperatures are sent in hundredths of a degree (oracle RegTemp);
# the converted value is stored next to the raw count as <name>_conv.
CONVERSIONS = {f't{i}_pw': 'degC' for i in range(1, 5)}
UNITS = {}

# stored field -> (label, grafana unit). Label text is the ksy field doc.
FIELDS = {
    't_amp': ('degC', 'celsius'),        # UHF amplifier temperature
    't_uhf': ('degC', 'celsius'),        # UHF temperature
    'rssi_idle': ('raw', 'none'),        # noise idle RSSI level (negative)
    'pf': ('dBm', 'dBm'),                # forward wave power
    'pb': ('dBm', 'dBm'),                # reflected wave power
    'nres_uhf': ('raw', 'none'),         # UHF reset counter
    'fl_uhf': ('raw', 'none'),           # UHF service flags
    'time_uhf': ('raw', 'none'),         # UHF timestamp, no unit in the doc
    'uptime_uhf': ('s', 's'),            # uptime (seconds)
    'rxbitrate': ('raw', 'none'),        # uplink bitrate, no unit in the doc
    'current_uhf': ('raw', 'none'),      # UHF consumption current, no unit
    'uuhf': ('mV', 'mvolt'),             # UHF voltage (mV)
    'num_active_schedules': ('raw', 'none'),
    'backup_sch_active': ('raw', 'none'),
    'reset_during_sch': ('raw', 'none'),
    # power-supply packet 0xED21 (oracle names in comments)
    'usb1': ('mV', 'mvolt'),             # VTG_SOL1 solar panel 1 voltage
    'usb2': ('mV', 'mvolt'),             # VTG_SOL2
    'usb3': ('mV', 'mvolt'),             # VTG_SOL3
    'isb1': ('mA', 'mamp'),              # CUR_SOL1 solar panel 1 current
    'isb2': ('mA', 'mamp'),              # CUR_SOL2
    'isb3': ('mA', 'mamp'),              # CUR_SOL3
    'iab': ('mA', 'mamp'),               # CUR_BAT battery current (signed)
    'ich1': ('mA', 'mamp'),              # CUR_PCH1 channel current
    'ich2': ('mA', 'mamp'),
    'ich3': ('mA', 'mamp'),
    'ich4': ('mA', 'mamp'),
    'ich5': ('mA', 'mamp'),
    't1_pw_conv': ('degC', 'celsius'),   # TMP_BAT1 (raw is hundredths)
    't2_pw_conv': ('degC', 'celsius'),
    't3_pw_conv': ('degC', 'celsius'),
    't4_pw_conv': ('degC', 'celsius'),
    'uab': ('mV', 'mvolt'),              # VBAT battery voltage
    'reg_tel_id': ('raw', 'none'),       # REC_ID PSS telemetry number
    'nres_ps': ('raw', 'none'),          # ps_reset_counter
    'fl_ps': ('raw', 'none'),            # reset_reason
    'flags1': ('raw', 'none'),           # flags0 byte 0, bit-packed
    'flags2': ('raw', 'none'),           # flags0 byte 1
    'flags3': ('raw', 'none'),           # flags0 byte 2
}
KEEP = frozenset(FIELDS)
PS_FIELDS = frozenset(list(FIELDS)[list(FIELDS).index('usb1'):])
# rss_rx (received signal strength) is in the ksy block but the ksy does not
# export it through its :field list, so decoder.get_fields omits it.


class FrameError(ValueError):
    """The frame does not start with a 25-byte UHF beacon packet."""


def check_struct(struct):
    """Raise FrameError unless the first packet is the UHF beacon block."""
    packets = struct.ax25_frame.payload
    if not packets:
        raise FrameError('no packets')
    head = packets[0]
    if head.packet_type != UHF_PACKET_TYPE or head.len != UHF_PACKET_LEN:
        raise FrameError(f'first packet {head.packet_type:#06x} '
                         f'len {head.len}, not a UHF beacon')
    return struct


def has_ps(struct):
    """True when the second packet is the 48-byte power-supply packet."""
    packets = struct.ax25_frame.payload
    return (len(packets) > 1 and packets[1].packet_type == PS_PACKET_TYPE
            and packets[1].len == PS_PACKET_LEN)


def convert(field, raw):
    if field in CONVERSIONS:
        return raw / 100.0
    return raw


def describe(field):
    label, _ = FIELDS[field]
    ps = field in PS_FIELDS
    return {'group': 'ps' if ps else 'uhf', 'unit': label,
            'conversion': 'raw / 100' if field.endswith('_conv') else None,
            'source': ORACLE_URL if ps else KSY_FILE}
