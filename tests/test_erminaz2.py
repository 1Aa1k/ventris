"""
`pytest` testing framework file for ERMINAZ-2 decoder
"""

import kaitaistruct
import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

# ERMINAZ-2U (SCID 102) frames from a gr_satellites KISS capture,
# 2026-10-11, one per kind of packet. Expected values were checked against
# the mission database (XTCE) decode.
VALID_PACKETS = [
    [
        # APID 300, basic telemetry, 2026-10-11 21:54:37.76 UTC
        bytes.fromhex(
            '066336301800012cc0000077ffd7102f1016fb14fe48102c10007811441b'
            'ffcc102d140268021e023d5e0d03b10fa9fd93000fe0ff16070100000001'
            '328648000000000300000003002800000100040001040600000000000000'
            '000000000000000000000000000000000000000041090012000000287c00'
            '0045000000420000000004e6e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e001040600'),
        101,
        {
            'spacecraft_id': 102,
            'virtual_channel_id': 1,
            'master_channel_frame_count': 54,
            'clcw_virtual_channel_identification': 1,
            'clcw_farm_b_counter': 3,
            'ccsds_apid': 300,
            'ccsds_packet_length': 119,
            'power_current': -41,
            'power_voltage': 4143,
            'power_soc': 94,
            'power_rtc_vbat': 945,
            'antenna_deploy_status': 1,
            'uptime': 78470,
            'ror': 72,
            'ror_unknown': 0,
            'ror_low_power': 0,
            'ror_window_watchdog': 0,
            'ror_independent_watchdog': 1,
            'ror_software': 0,
            'ror_power_on_power_down': 0,
            'ror_external_reset_pin': 1,
            'ror_brownout': 0,
            'settings_iwdg_counter': 3,
            'settings_brownout_counter': 3,
            'settings_trx_delay': 40,
            'status_clcw_vcid0': 0x01000400,
            'status_clcw_vcid1': 0x01040600,
            'radio_tx_frames': 16649,
            'radio_rx_frames': 18,
            'radio_rx_corrected_bits': 40,
            'radio_rssi': 124,
            'radio_rf_freq_tracking': 1254,
        }
    ],
    [
        # APID 400, sensor board telemetry, 2026-10-11 21:55:42.83 UTC
        bytes.fromhex(
            '0663433c18000190c006008100000000bf920676bf907d7f00086eb7000a'
            '4e86b249c12e00003f22c0003ec428003f1738003ea20800404910004238'
            '0000c213c00041490000fda0024f00c9c23bcebdbf5600003f6980003d50'
            '00003f2fec003e9f18003f174c003e9278000350feef01e1ffccc23bcd4f'
            'bee40000be1c0000bdc80000ffc400bcffccc23bdae6e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e001040000'),
        64,
        {
            'master_channel_frame_count': 67,
            'clcw_farm_b_counter': 0,
            'ccsds_apid': 400,
            'ccsds_sequence_count': 6,
            'sb_timestamp': 3214018166,
            'radioactivity_counts': 10,
            'radioactivity_integration_time': 552631,
            'radioactivity_doserate_raw': 1129915520.0,
            'radioactivity_doserate': 217.142578125,
            'sb_temperature': -10.875,
            'rotation_real': 0.6357421875,
            'magnetic_field_raw_x': -608,
            'angular_velocity_raw_temperature': -52,
            'acceleration_raw_timestamp': 3258702566,
        }
    ],
    [
        # APID 400 without sensor board data (0xdeadbeaf fill), only the
        # headers decode, 2026-10-11 21:56:55.31 UTC
        bytes.fromhex(
            '0663787118000190c0390081000132c1deadbeafdeadbeafdeadbeafdead'
            'beafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeaf'
            'deadbeafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeafdead'
            'beafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeafdeadbeaf'
            'deadbeafdeadbeafdeadbeafdeadbeafdeadbeaf66f0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0e0'
            'e0e0e0e0e0e0e0e0e001040000'),
        26,
        {
            'master_channel_frame_count': 120,
            'ccsds_apid': 400,
            'ccsds_sequence_count': 57,
        }
    ],
]


def test_answer():
    """
    `pytest` entry point
    """

    for frame, count, expected in VALID_PACKETS:
        result = load_objects(decoder, 'Erminaz2', frame)
        assert check_type(result) == count
        for key, value in expected.items():
            assert result[key] == pytest.approx(value)


def test_reject_incomplete_or_foreign():
    """
    Truncated, extended or altered frames must not decode
    """

    errors = (EOFError, kaitaistruct.ValidationFailedError)
    for frame, _, _ in VALID_PACKETS:
        for cut in range(0, len(frame), 7):
            with pytest.raises(errors):
                load_objects(decoder, 'Erminaz2', frame[:cut])
        with pytest.raises(errors):
            load_objects(decoder, 'Erminaz2', frame + b'\x00')
    # transfer frame version, OCF flag, data field status, packet type,
    # APID 300 packet length
    alterations = ((0, 0x46), (1, 0x62), (4, 0x98), (6, 0x11), (11, 0x76))
    for offset, value in alterations:
        altered = bytearray(VALID_PACKETS[0][0])
        altered[offset] = value
        with pytest.raises(errors):
            load_objects(decoder, 'Erminaz2', bytes(altered))


if __name__ == '__main__':
    pytest.main()
