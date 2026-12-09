"""JY1Sat (43803) real-time telemetry, from the FUNcube team's published layout.

Source: "jy1sat_data_budget-with-tlm-equations-2f.xls", sheet "Real time
telemetry" (FUNcube / AMSAT-UK, last saved 2018-11-21), linked from
https://funcube.org.uk/2018/11/15/jy1sat/ :
https://funcube.org.uk/wp-content/uploads/2018/11/jy1sat_data_budget-with-tlm-equations-2f.xls

432 bits = 54 bytes, MSB first, in the order of the sheet's rows. The
channel order and widths are the same as Nayif-1's real-time block
(gr-satellites python/telemetry/funcube.py RealTimeNayif1), which
gr-satellites only applies to extheader 0x08; JY1Sat frames carry 0x10.

Values here are the raw transmitted integers. Calibrations quoted in the
sheet are listed in CALIBRATION but not applied by decode().

Frame (after AO-40 FEC decode, 256 bytes):
  byte 0  bits 7-6 sat id (3 = extended), bits 5-0 frame type
  byte 1  extended header (0x10 for JY1Sat)
  bytes 2-55   real-time telemetry (this module)
  bytes 56-255 payload (whole orbit / high resolution / fitter / SSDV)
"""

FRAME_LEN = 256
RTT_OFFSET = 2
RTT_LEN = 54
SAT_ID_EXTENDED = 3
EXT_HEADER_JY1SAT = 0x10

# (name, bits) in transmission order. Names follow the sheet's
# "Data Channel Name" column.
FIELDS = (
    # EPS (GomSpace P31u, i2c 0x02), 170 bits
    ('photo_voltage_1', 14), ('photo_voltage_2', 14), ('photo_voltage_3', 14),
    ('battery_voltage', 14),
    ('photo_current_1', 10), ('photo_current_2', 10), ('photo_current_3', 10),
    ('total_photo_current', 10), ('total_system_current', 10),
    ('reboot_count', 8),
    ('boost_converter_temp_1', 8), ('boost_converter_temp_2', 8),
    ('boost_converter_temp_3', 8), ('battery_temp', 8),
    ('latch_up_count_5v_sw1', 8), ('channel_current_5v_sw1', 8),
    ('reset_cause', 4), ('power_point_tracking_mode', 4),
    # iMTQ (i2c 0x10), 14 bits
    ('imtq_mode', 2), ('imtq_error_code', 3), ('imtq_configuration_set', 1),
    ('imtq_mcu_temperature', 8),
    # ASIB (i2c 0x35), 100 bits
    ('sun_sensor_x_plus', 10), ('sun_sensor_x_minus', 10),
    ('sun_sensor_y_plus', 10), ('sun_sensor_y_minus', 10),
    ('sun_sensor_z_plus', 10), ('sun_sensor_z_minus', 10),
    ('bus_3v3_voltage', 10), ('imtq_uptime', 20), ('bus_5v_voltage', 10),
    # RF (i2c 0x33), 48 bits
    ('rx_doppler', 8), ('rx_rssi', 8), ('rf_temperature', 8),
    ('rx_current', 8), ('tx_current_3v3', 8), ('tx_current_5v', 8),
    # PA (i2c 0x34), 32 bits incl. antenna temps
    ('pa_reverse_power', 8), ('pa_forward_power', 8),
    ('pa_board_temperature', 8), ('pa_board_current', 8),
    ('ants_temp_0', 8), ('ants_temp_1', 8),
    # ANTS deployment, 4 bits
    ('ants_deployment_0', 1), ('ants_deployment_1', 1),
    ('ants_deployment_2', 1), ('ants_deployment_3', 1),
    # SW, 48 bits
    ('sequence_number', 24), ('dtmf_command_count', 6),
    ('dtmf_last_command', 5), ('dtmf_command_success', 1),
    ('data_valid_asib', 1), ('data_valid_eps', 1), ('data_valid_pa', 1),
    ('data_valid_rf', 1), ('data_valid_imtq', 1),
    ('data_valid_ants_bus_b', 1), ('data_valid_ants_bus_a', 1),
    ('in_eclipse_mode', 1), ('in_safe_mode', 1),
    ('hardware_abf', 1), ('software_abf', 1),
    ('deployment_wait_at_next_boot', 1),
)
assert sum(b for _, b in FIELDS) == RTT_LEN * 8

# Quoted from the sheet's "Calibration formulae" column. Not applied.
CALIBRATION = {
    'photo_voltage_*, battery_voltage': 'millivolts as transmitted',
    'photo_current_*, total_*_current': 'milliamps as transmitted',
    'channel_current_5v_sw1': 'milliamps (8 LSB of uint16)',
    'bus_3v3_voltage': 'ADC count divided by 4',
    'bus_5v_voltage': 'ADC count divided by 6',
    'imtq_uptime': '20 bit count of 5 s periods',
    'rf_temperature': '(-0.98*ADC) + 234.58',
    'rx_current, tx_current_3v3, tx_current_5v': '0.636 * ADC',
    'pa_reverse_power, pa_forward_power': '0.005 * raw^2.0629',
    'pa_board_current': '0.5496*ADC + 2.5435',
    'imtq_mode': '0 idle, 1 selftest, 2 detumbling, rest invalid',
    'imtq_mcu_temperature': 'raw unless 85 then invalid',
    'sun_sensor_*': 'lookup table raw ADC -> log10(lux) in the sheet',
}


class FrameError(ValueError):
    """Not a JY1Sat extended-header 0x10 frame."""


def header(frame):
    """(sat_id, frame_type, ext_header) of a 256-byte frame."""
    if len(frame) != FRAME_LEN:
        raise FrameError(f'frame is {len(frame)} bytes, not {FRAME_LEN}')
    return frame[0] >> 6, frame[0] & 0x3F, frame[1]


def check_frame(frame):
    sat_id, _, ext = header(frame)
    if sat_id != SAT_ID_EXTENDED or ext != EXT_HEADER_JY1SAT:
        raise FrameError(f'sat_id {sat_id} ext 0x{ext:02x}')


def decode_rtt(block):
    """Dict of raw field values from the 54-byte RTT block."""
    if len(block) != RTT_LEN:
        raise FrameError(f'RTT block is {len(block)} bytes, not {RTT_LEN}')
    value = int.from_bytes(block, 'big')
    pos = RTT_LEN * 8
    out = {}
    for name, bits in FIELDS:
        pos -= bits
        out[name] = (value >> pos) & ((1 << bits) - 1)
    return out


def decode(frame):
    """Header plus raw RTT fields of one JY1Sat frame. Raises FrameError."""
    check_frame(frame)
    sat_id, frame_type, ext = header(frame)
    out = {'sat_id': sat_id, 'frame_type': frame_type, 'ext_header': ext}
    out.update(decode_rtt(frame[RTT_OFFSET:RTT_OFFSET + RTT_LEN]))
    return out
