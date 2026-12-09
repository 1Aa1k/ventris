"""Suomi 100 (NORAD 43804) field metadata and the CSP CRC32C gate.

No conversion is applied and no unit is stated: the only public source for
the beacon layout is the gr-satellites suomi100 parser, and that parser
(python/telemetry/suomi100.py at GRSAT_COMMIT, GPL-3.0-or-later) applies no
scaling and names no units; no Aalto or vendor document is public. Every
field is therefore labelled 'raw'. CONVERSIONS and UNITS stay empty so the
dashboard builder takes the same code path as FUNcube-1 without a cited
unit. Onboard timestamps (*_timestamp, b1_obc_clock) are the satellite
clock and read as year 2068 in real frames; they are never used as time.

CRC32C: CSP v1 frames with the header CRC flag carry a CRC32C (Castagnoli,
reflected polynomial 0x82F63B78, init and final xor 0xFFFFFFFF) of all
preceding bytes in the last 4 bytes, big-endian (libcsp csp_crc32.c). The
check value for b"123456789" is 0xE3069283 (CRC RevEng catalogue,
CRC-32/ISCSI). A frame that fails is rejected with
CrcError, never decoded.
"""

GRSAT_COMMIT = 'cb5d0fca22ed439e9ce029516b755491a57c5764'
GRSAT_FILE = ('https://github.com/daniestevez/gr-satellites/blob/'
              f'{GRSAT_COMMIT}/python/telemetry/suomi100.py')
RAW = 'raw'
CRC32C_POLY = 0x82F63B78
CRC_LEN = 4

CONVERSIONS = {}
UNITS = {}

# Subsystem groups, in the gr-satellites section order. Keys are the stored
# Influx field names: b<beacon type>_<section>_<field>[_<index>].
GROUPS = {'b0_com': ['b0_com_timestamp', 'b0_com_temp_1', 'b0_com_temp_2',
            'b0_com_rssi', 'b0_com_rferr', 'b0_com_rssi_bgnd'],
 'b0_eps': ['b0_eps_timestamp', 'b0_eps_pv_v_1', 'b0_eps_pv_v_2',
            'b0_eps_pv_v_3', 'b0_eps_batt_v', 'b0_eps_output_cur_1',
            'b0_eps_output_cur_2', 'b0_eps_output_cur_3',
            'b0_eps_output_cur_4', 'b0_eps_output_cur_5',
            'b0_eps_output_cur_6', 'b0_eps_output_cur_7', 'b0_eps_pv_cur_1',
            'b0_eps_pv_cur_2', 'b0_eps_pv_cur_3', 'b0_eps_batt_in_cur',
            'b0_eps_batt_out_cur', 'b0_eps_temp_1', 'b0_eps_temp_2',
            'b0_eps_temp_3', 'b0_eps_temp_4', 'b0_eps_temp_5',
            'b0_eps_temp_6', 'b0_eps_batt_mode'],
 'b0_obc': ['b0_obc_timestamp', 'b0_obc_cur_1', 'b0_obc_cur_2',
            'b0_obc_cur_3', 'b0_obc_cur_4', 'b0_obc_cur_5', 'b0_obc_cur_6',
            'b0_obc_temp_1', 'b0_obc_temp_2'],
 'b1_com': ['b1_com_timestamp', 'b1_com_tx_duty', 'b1_com_total_tx_count',
            'b1_com_total_rx_count', 'b1_com_total_tx_bytes',
            'b1_com_total_rx_bytes', 'b1_com_boot_count', 'b1_com_boot_cause',
            'b1_com_tx_bytes', 'b1_com_rx_bytes', 'b1_com_config',
            'b1_com_tx_count', 'b1_com_rx_count'],
 'b1_eps': ['b1_eps_timestamp', 'b1_eps_wdt_i2c', 'b1_eps_wdt_gnd',
            'b1_eps_boot_count', 'b1_eps_wdt_i2c_count',
            'b1_eps_wdt_gnd_count', 'b1_eps_wdt_csp_count_1',
            'b1_eps_wdt_csp_count_2', 'b1_eps_wdt_csp_1', 'b1_eps_wdt_csp_2',
            'b1_eps_boot_cause', 'b1_eps_latchup_1', 'b1_eps_latchup_2',
            'b1_eps_latchup_3', 'b1_eps_latchup_4', 'b1_eps_latchup_5',
            'b1_eps_latchup_6', 'b1_eps_out_val_1', 'b1_eps_out_val_2',
            'b1_eps_out_val_3', 'b1_eps_out_val_4', 'b1_eps_out_val_5',
            'b1_eps_out_val_6', 'b1_eps_out_val_7', 'b1_eps_out_val_8',
            'b1_eps_ppt_mode'],
 'b1_obc': ['b1_obc_timestamp', 'b1_obc_pwr_1', 'b1_obc_pwr_2',
            'b1_obc_pwr_3', 'b1_obc_pwr_4', 'b1_obc_pwr_5', 'b1_obc_pwr_6',
            'b1_obc_sw_count', 'b1_obc_filesystem', 'b1_obc_boot_count',
            'b1_obc_boot_cause', 'b1_obc_clock']}
HEADER_FIELDS = [
    'csp_priority', 'csp_source', 'csp_destination', 'csp_destination_port',
    'csp_source_port', 'csp_reserved', 'csp_fragmentation', 'csp_hmac',
    'csp_xtea', 'csp_rdp', 'csp_crc', 'beacon_type', 'crc32c_received'
]


class CrcError(ValueError):
    """The frame's CSP CRC32C does not match its contents."""


def crc32c(data):
    crc = 0xFFFFFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (CRC32C_POLY if crc & 1 else 0)
    return crc ^ 0xFFFFFFFF


def crc_ok(frame):
    if len(frame) <= CRC_LEN:
        return False
    return int.from_bytes(frame[-CRC_LEN:], 'big') == crc32c(frame[:-CRC_LEN])


def check_crc32c(frame):
    """Return frame if its CRC32C verifies, else raise CrcError."""
    if not crc_ok(frame):
        raise CrcError(f'CRC32C mismatch on {len(frame)}-byte frame')
    return frame


def convert(field, raw):
    return raw


def describe(field):
    group = next((g for g, names in GROUPS.items() if field in names),
                 'header')
    return {'group': group, 'unit': RAW, 'conversion': None, 'source': None}
