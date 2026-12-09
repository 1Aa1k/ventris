"""
`pytest` testing framework file for CPSat decoder
"""

import kaitaistruct
import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

# In-orbit BCN beacons, one per beacon mode, from SatNOGS DB (CPSAT, NORAD
# 98194). Expected values were cross-checked against the mission ground
# station decode and, for the TRXVU fields, against the radio documentation.
VALID_PACKETS = [
    [
        # mode 1, observation 15146816, station 1664,
        # 2026-10-07 11:25:15.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c51500a157f78351835500'
            '00000001010000009a0000ff0ccf00000200800007ffffffffffffffff'
            'ffffffff0000000000000a0102030405060708090a0000000000000000'
            '048c032200ffffffffffffffffffffffffffffffffffffffffffffffff'
            '04000000000000000000000000008005100002000000ff7f0000000000'
            '0000000000000000000000000000005f090000ffffff00000100000001'
            'fe1f0000190000000000'),
        85,
        [
            'm01_ant_deploy_status_packed',
            'm01_gs_elev_x100',
            'm01_ant_deploy_count_0',
        ],
        {
            'beacon_mode': 1,
            'spacecraft_seconds_raw': 1475838801,
            'spacecraft_subseconds_raw': 33621,
            'm01_sw_version': 1,
            'm01_beacon_frame': 154,
            'm01_leop_next_phase_idx': 2,
            'm01_bcn_seq_len': 10,
        }
    ],
    [
        # mode 2, observation 15146816, station 1664,
        # 2026-10-07 11:25:35.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c51600e157f78365854000'
            '00000002000079d200000001000000ae00000000000000000000008903'
            '17005c03030005030600000000000000b1ff2c004900eb011d037b0401'
            '0000000200ecf5fce515ddfcfffffff7ff7c400200b916f757c76c0000'
            'c86c000000000000000000000000000000000000000000000000000000'
            '00000000000000000000000000000002020001ca1f01590000e1027400'
            '000009030e00a204000002030f0045000000020307000d00000009030e'
            '000a00000000000000000000000000af6c000000000001010000000000'
            '68000000040001000000000001000000'),
        128,
        [],
        {
            'beacon_mode': 2,
            'spacecraft_seconds_raw': 1475838821,
            'spacecraft_subseconds_raw': 34112,
            'm02_sw_version': 1,
            'm02_beacon_frame': 174,
            'm02_v_battery_voltage': 8.138665,
            'm02_gyro_w_x': -0.79,
        }
    ],
    [
        # mode 3, observation 15146817, station 1664,
        # 2026-10-07 12:59:17.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c62f006957f79959854400'
            '00000003e501000000ff027c027a0278027902f40317023402f703f803'
            '24023c023f029b029b0204020f029a029b02330204029c029c02010302'
            '03ffff91098a097e0000000000000000002703f8029b0271023403f002'
            'b20900000100000080f57700'),
        54,
        ['m03_ant_temp'],
        {
            'beacon_mode': 3,
            'spacecraft_seconds_raw': 1475844441,
            'spacecraft_subseconds_raw': 34116,
            'm03_bat_motherboard_temperature': 12.506878000000029,
            'm03_power_amplifier_temperature': 7.789890000000014,
            'm03_local_oscillator_temperature': 8.326720000000023,
            'm03_obc_temp_dc': 12.600000000000001,
        }
    ],
    [
        # mode 4, observation 15146816, station 1664,
        # 2026-10-07 11:22:55.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c50e009557f782c5834f00'
            '00000004000000dc00000000000000c802c802800033008c0310001000'
            '01007f030900820305005d03680006030200020001008703010001005b'
            '0307030d0006030200020001000100020001000200040002002400fe02'
            'ff0211001200203100000200ff00010007006f000b008203fd02fe0200'
            '0000000000000000000000000000002846000048d8000059000000'),
        84,
        ['m04_eps_static_wdt_period'],
        {
            'beacon_mode': 4,
            'spacecraft_seconds_raw': 1475838661,
            'spacecraft_subseconds_raw': 33615,
            'm04_eps_pdm_actual_state': 712,
            'm04_bcr_output_voltage': 8.165786556,
            'm04_eps_output_bat_voltage': 8.062244,
            'm04_eps_output_3_v3_bus_voltage': 3.3367139999999997,
        }
    ],
    [
        # mode 5, observation 15146816, station 1664,
        # 2026-10-07 11:29:55.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c523005757f78469835900'
            '000000051eff0000010001018000003608b5358a031b000800fd020300'
            '5b03060005037902760275027602020002000200020091036d03300027'
            '03f8029d0299029a029d02040000000001000000000000'),
        52,
        [],
        {
            'beacon_mode': 5,
            'spacecraft_seconds_raw': 1475839081,
            'spacecraft_subseconds_raw': 33625,
            'm05_bat_get_version': 2102,
            'm05_bat_wdt_reset_counter': 1,
            'm05_battery_output_voltage': 8.147658,
            'm05_motherboard_temperature': 11.762010000000032,
        }
    ],
    [
        # mode 6, observation 15146808, station 1663,
        # 2026-10-07 11:30:15.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c52400d957f7847d833f00'
            '0000000600000060ffa3000c004c007f06500024008f00010097099009'
            'a5ffa3000c0000000000e06d0000df6d00000000000002020000000000'
            '0000000000d4008d002201480c8003b2090000000000000000ab390200'
            '11ac06004350534154310000435053415431000000000000000000008f'
            '09000000004a03fc0b000000000000f14df75706000000000000000000'
            '000000000000b816f757b816f757480c12048003b2095408a4093c08a3'
            '093c08d40000002201e3fe00004256000000000000c4090000000013a9'
            '0000002701030000'),
        120,
        ['m06_rssi_min'],
        {
            'beacon_mode': 6,
            'spacecraft_seconds_raw': 1475839101,
            'spacecraft_subseconds_raw': 33599,
            'm06_power_bus_voltage': 8.11544,
            'm06_power_amplifier_temperature': 7.329750000000018,
            'm06_transmitter_status_idle': False,
            'm06_transmitter_status_beacon': False,
            'm06_transmitter_status_rate': 3,
            'm06_receiver_uptime': 28128,
        }
    ],
    [
        # mode 7, observation 15146816, station 1664,
        # 2026-10-07 11:30:35.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c52500e157f78491834500'
            '0000000700f300010015fed9fe32031c0047ffd60398014f008d030000'
            '0000000000000100000000000000888e2500575f623a00000000000000'
            '0000000000000000000000000000000000000000000000000000000000'
            '00000000000000000000640064006400bc614bfe000000000000000000'
            '00000000004679467902780078f37f9c6946794679007b0000b0000000'
            '000000000000000000000000000000000000000000005fdc9320c70aff'
            'ff0600ffff9afd49ffff0218fc18fc18fcff1e4679a1d2326496dc0038'
            '0105000000000d050000000000000000'),
        120,
        [],
        {
            'beacon_mode': 7,
            'spacecraft_seconds_raw': 1475839121,
            'spacecraft_subseconds_raw': 33605,
            'm07_command_counter': 243,
            'm07_dss_payload_dss_dir1_x': -0.491,
            'm07_gps_payload_jd_int': 2461320,
            'm07_beacon_adcs_mode_0': 30,
        }
    ],
    [
        # mode 8, observation 15146817, station 1664,
        # 2026-10-07 13:00:57.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c634005957f799bd85c900'
            '000000086a01000000000000000000000000006bdcef0e000000000000'
            '0000000000000000000000000000000000000000000000000000000000'
            '00000000000000000000000000000000000000000000000000'),
        57,
        [],
        {
            'beacon_mode': 8,
            'spacecraft_seconds_raw': 1475844541,
            'spacecraft_subseconds_raw': 34249,
            'm08_moon_dist_c256': 377136.0,
            'm08_moon_valid': 1,
            'm08_app_state': 0,
            'm08_temperature': 0.0,
        }
    ],
    [
        # mode 9, observation 15146816, station 1664,
        # 2026-10-07 11:24:35.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c51300c357f78329834500'
            '0000000900000000000000926800007fb7e113ee0300000000470007c0'
            '000000000005c0684df800081e70000000000000000003400000000800'
            '00000000f000000000000000000000000061800000002000000001f480'
            '0000000000000000000000004000000076e40000000000000000010200'
            '006ac5c06f000ee6806ac5c06f6ac5c06f6ac5bca003d0000100000000'
            '000000100ff0001000004340002000000000119077100780000003c000'
            '000000000000000000000004060000'),
        115,
        ['m09_led_temp_peak_c10'],
        {
            'beacon_mode': 9,
            'spacecraft_seconds_raw': 1475838761,
            'spacecraft_subseconds_raw': 33605,
            'm09_cmd_counter': 71,
            'm09_activate_count': 1,
            'm09_total_operating_time_sec': 974,
            'm09_uart_timeout_count': 104,
        }
    ],
    [
        # mode 10, observation 15146816, station 1664,
        # 2026-10-07 11:24:55.00 UTC
        bytes.fromhex(
            '86a0a682a862e086a0a682a8626103f00903c51400af57f7833d855500'
            '0000000a0010008200070102000f00f5031d0202000c007001a6010200'
            '2502f703b1020200fc0002001700fa033d0202004d00e501d80007004a'
            '024602b90102000701050003009702970202000200ac01250004000002'
            '130240000c00080101000400970298020200020084010f000200250203'
            '02170002000501050002009702970202000200ffffffffffffffffffff'
            '010000960000977400980000000000000000000010000000'),
        99,
        [],
        {
            'beacon_mode': 10,
            'spacecraft_seconds_raw': 1475838781,
            'spacecraft_subseconds_raw': 34133,
            'm10_bcr_frame_seq': 130,
            'm10_shd_flags8': 16,
            'm10_eps_bcr2_voltage': 11.8709808,
            'm10_eps_bcr4_voltage': 15.645178499999998,
        }
    ],
]


def test_answer():
    """
    `pytest` entry point
    """

    for frame, count, absent, expected in VALID_PACKETS:
        result = load_objects(decoder, 'Cpsat', frame)
        assert check_type(result) == count
        # not measured yet (e.g. antenna temperature 0xFFFF): field omitted
        assert all(key not in result for key in absent)
        for key, value in expected.items():
            assert result[key] == pytest.approx(value)
        mode_prefix = f"m{expected['beacon_mode']:02d}_"
        assert all(not key.startswith('m') or key.startswith(mode_prefix)
                   for key in result)


def test_reject_incomplete_or_foreign():
    """
    Truncated, extended or altered frames must not decode
    """

    errors = (EOFError, kaitaistruct.ValidationFailedError)
    for frame, _, _, _ in VALID_PACKETS:
        for cut in range(0, len(frame), 7):
            with pytest.raises(errors):
                load_objects(decoder, 'Cpsat', frame[:cut])
        with pytest.raises(errors):
            load_objects(decoder, 'Cpsat', frame + b'\x00')
    # destination callsign, MID, beacon mode 0 and 11
    for offset, value in ((0, 0x40), (17, 0x04), (32, 0), (32, 11)):
        altered = bytearray(VALID_PACKETS[0][0])
        altered[offset] = value
        with pytest.raises(errors):
            load_objects(decoder, 'Cpsat', bytes(altered))


if __name__ == '__main__':
    pytest.main()
