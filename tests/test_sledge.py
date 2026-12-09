"""
`pytest` testing framework file for SLEDGE decoder
"""

import kaitaistruct
import pytest

from satnogsdecoders import decoder
from tests.shared_methods import load_objects


def test_answer():
    """
    `pytest` entry point
    """

    # Frames from a ground recording of the flight model (2026-08-28,
    # 401.775 MHz 19k2 GFSK AX.25 G3RUH), decoded with gr-satellites.
    valid_packets = [
        [
            # APID 0xE0 first block
            bytes.fromhex(
                '828486888a8ce08aa68ea66062e103f0bc62a61008e0c1270051000f47'
                '290a1c0000000029470f00040a9901ffff343bff0f00000410f00fff3f'
                '0c1e09000600060006000d00080006000c0008000800080006000d0000'
                '000000000058'),
            {
                'dest_callsign': 'ABCDEF',
                'src_callsign': 'ESGS01',
                'src_ssid': 0,
                'dest_ssid': 0,
                'ctl': 3,
                'pid': 240,
                'adcs_mode': 'sun_capture',
                'adcs_control_mode': 0,
                'adcs_determination_mode': 0,
            }
        ],
        [
            # APID 0xF1 first block
            bytes.fromhex(
                '828486888a8ce08aa68ea66062e103f0bc62a41008f1c1260081000f47'
                '29549f0000000061c43ea9528e2e41010001000001010101001b010000'
                'be00040008001e00a8019f00d400ba497c40cdcc7c407f6a7c40cd0000'
                '000000000088'),
            {
                'dest_callsign': 'ABCDEF',
                'src_callsign': 'ESGS01',
                'src_ssid': 0,
                'dest_ssid': 0,
                'ctl': 3,
                'pid': 240,
                'eps_timestamp': 1001257.330557,
                'eps_switch_1': 'on',
                'eps_switch_2': 'off',
                'eps_switch_3': 'on',
                'eps_switch_4': 'off',
                'eps_switch_5': 'off',
                'eps_switch_6': 'on',
                'eps_switch_7': 'on',
                'eps_switch_8': 'on',
                'eps_switch_9': 'on',
                'eps_current_1': 283,
                'eps_current_2': 0,
                'eps_current_3': 190,
                'eps_current_4': 4,
                'eps_current_5': 8,
                'eps_current_6': 30,
                'eps_current_7': 424,
                'eps_current_8': 159,
                'eps_current_9': 212,
            }
        ],
        [
            # APID 0xF1 second block (offset 65 of 136)
            bytes.fromhex(
                '828486888a8ce08aa68ea66062e103f0bc62a410cc7c4091ed7c410101'
                '000000000000000000000801750d6de77b40e17a7c400ad77b401d5a7c'
                '4019047c41000000000000803f0000803f0001ff000000000000000000'
                '004100000088'),
            {
                'dest_callsign': 'ABCDEF',
                'src_callsign': 'ESGS01',
                'src_ssid': 0,
                'dest_ssid': 0,
                'ctl': 3,
                'pid': 240,
                'bat1_pack_voltage': 15.807999610900879,
                'bat1_temp1': 26.400000000000002,
                'bat1_temp2': 344.5,
                'bat2_pack_voltage': 15.75100040435791,
                'bat2_temp1': 25.6,
                'bat2_temp2': 25.5,
                'uhf_antenna_deployed': 'stowed',
                'solar_panel1_deployed': 'stowed',
                'solar_panel2_deployed': 'stowed',
            }
        ],
        [
            # other packet type, first block (header fields only)
            bytes.fromhex(
                '828486888a8ce08aa68ea66062e103f0bc62a51008e5c1270059000f47'
                '290a260000000029470f00040a99010000000000000000000000000000'
                '0000000000000000000000000000ffffff7f0000000000000000000000'
                '000000000060'),
            {
                'dest_callsign': 'ABCDEF',
                'src_callsign': 'ESGS01',
                'src_ssid': 0,
                'dest_ssid': 0,
                'ctl': 3,
                'pid': 240,
            }
        ],
        [
            # continuation block
            bytes.fromhex(
                '828486888a8ce08aa68ea66062e103f0bc62a610000f000f000d000f00'
                '0f000f0010000d001000000110000000004100000058'),
            {
                'dest_callsign': 'ABCDEF',
                'src_callsign': 'ESGS01',
                'src_ssid': 0,
                'dest_ssid': 0,
                'ctl': 3,
                'pid': 240,
            }
        ],
        [
            # non-fragmented short frame (header fields only)
            bytes.fromhex('828486888a8ce08aa68ea66062e103f08462a0001234'),
            {
                'dest_callsign': 'ABCDEF',
                'src_callsign': 'ESGS01',
                'src_ssid': 0,
                'dest_ssid': 0,
                'ctl': 3,
                'pid': 240,
            }
        ],
    ]

    for packet in valid_packets:
        assert load_objects(decoder, 'Sledge', packet[0]) == packet[1]

    # Frame with an unknown source callsign ('XYZ123') must be rejected
    invalid_packet = bytes.fromhex(
        '828486888a8ce0b0b2b4626466e103f0bc62a61008e0c1270051000f47'
        '290a1c0000000029470f00040a9901ffff343bff0f00000410f00fff3f'
        '0c1e09000600060006000d00080006000c0008000800080006000d0000'
        '000000000058')
    with pytest.raises(kaitaistruct.ValidationNotAnyOfError):
        load_objects(decoder, 'Sledge', invalid_packet)


if __name__ == '__main__':
    pytest.main()
