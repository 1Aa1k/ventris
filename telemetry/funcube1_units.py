"""FUNcube-1 (AO-73, NORAD 39444) field metadata and engineering units.

Only conversions with a citable source are applied. The AMSAT-UK downlink
spec (FUNcube.Downlinkdata.doc issue 0.13,
https://funcube.org.uk/wp-content/uploads/2010/11/funcube-1-downlink-data-spec_ver1-as_flown.pdf)
gives bit layout only, no calibration. Every conversion below is copied
from gr-satellites python/telemetry/funcube.py at commit GRSAT_COMMIT
(GPL-3.0-or-later), cited by line: the Adapter._decode line holding the
formula, and the Struct line that applies that adapter to the channel.
A field with no cited conversion stays a raw count and is labelled 'raw'.
"""

GRSAT_COMMIT = 'ce0571b0efa6b5d76951c55a0300af81cd518600'
GRSAT_FILE = ('https://github.com/daniestevez/gr-satellites/blob/'
              f'{GRSAT_COMMIT}/python/telemetry/funcube.py')
RAW = 'raw'


def _cite(decode_line, struct_line):
    return f'{GRSAT_FILE}#L{decode_line} (applied at L{struct_line})'


def _linear(slope, offset):
    return lambda raw: slope * raw + offset


def _scale(factor):
    return lambda raw: factor * raw


def _power(raw):
    # gr-satellites PwrAdapter._decode, funcube.py L273
    return 5e-3 * raw**2.0629


# field -> (formula text, function, gr-satellites citation). The function
# repeats gr-satellites' arithmetic in the same operation order so the
# floats match exactly.
CONVERSIONS = {
    'solar_panel_temp_x_plus':
    ('-0.2073*raw + 158.239', _linear(-0.2073, 158.239), _cite(143, 207)),
    'solar_panel_temp_x_minus':
    ('-0.2083*raw + 159.227', _linear(-0.2083, 159.227), _cite(154, 208)),
    'solar_panel_temp_y_plus': ('-0.2076*raw + 158.656',
                                _linear(-0.2076, 158.656), _cite(165, 209)),
    'solar_panel_temp_y_minus': ('-0.2087*raw + 159.045',
                                 _linear(-0.2087, 159.045), _cite(176, 210)),
    'bus_3v3_voltage': ('4*raw', _scale(4), _cite(187, 211)),
    'bus_5v_voltage': ('6*raw', _scale(6), _cite(198, 213)),
    'rf_temperature': ('-0.857*raw + 193.672', _linear(-0.857, 193.672),
                       _cite(230, 261)),
    'rx_current': ('0.636*raw', _scale(0.636), _cite(241, 262)),
    'tx_current_3v3': ('0.636*raw', _scale(0.636), _cite(241, 263)),
    'tx_current_5v': ('1.272*raw', _scale(1.272), _cite(252, 264)),
    'pa_reverse_power': ('5e-3*raw**2.0629', _power, _cite(273, 290)),
    'pa_forward_power': ('5e-3*raw**2.0629', _power, _cite(273, 291)),
    'pa_board_current': ('0.5496*raw + 2.5435', _linear(0.5496, 2.5435),
                         _cite(284, 293)),
}

# Units of converted channels, each with its own citation. A converted
# channel missing here is shown as 'units not published': gr-satellites
# names no units, and the official telemetry equations sheet
# (funcube-1_-telemetry_equations_b1.xls) gives the formulas without units
# for the panel temperatures, RF temperature, RX/TX currents and bus
# voltages. The FUNcube Handbook names units for the PA channels only.
HANDBOOK = ('https://funcube.org.uk/wp-content/uploads/2010/11/'
            'funcube-handbook-en_v13.pdf')
UNITS = {
    # "Supply current to the PA transistor (mA)"
    'pa_board_current': ('mA', HANDBOOK),
    # "Forward RF power (mW)"
    'pa_forward_power': ('mW', HANDBOOK),
    # "Reverse (or reflected) RF power (mW)"
    'pa_reverse_power': ('mW', HANDBOOK),
}

# Subsystem of each real-time field, as grouped in the spec section 4 table.
GROUPS = {
    'eps': [
        'photo_voltage_1', 'photo_voltage_2', 'photo_voltage_3',
        'total_photo_current', 'battery_voltage', 'total_system_current',
        'reboot_count', 'eps_software_errors', 'boost_converter_temp_1',
        'boost_converter_temp_2', 'boost_converter_temp_3', 'battery_temp',
        'latch_up_count_5v1', 'latch_up_count_3v3_1', 'reset_cause',
        'power_point_tracking_mode'
    ],
    'bob': [
        'sun_sensor_x_plus', 'sun_sensor_y_plus', 'sun_sensor_z_plus',
        'solar_panel_temp_x_plus', 'solar_panel_temp_x_minus',
        'solar_panel_temp_y_plus', 'solar_panel_temp_y_minus',
        'bus_3v3_voltage', 'bus_3v3_current', 'bus_5v_voltage'
    ],
    'rf': [
        'rx_doppler', 'rx_rssi', 'rf_temperature', 'rx_current',
        'tx_current_3v3', 'tx_current_5v'
    ],
    'pa': [
        'pa_reverse_power', 'pa_forward_power', 'pa_board_temperature',
        'pa_board_current'
    ],
    'ants': [
        'ants_temp_0', 'ants_temp_1', 'ants_deployment_0', 'ants_deployment_1',
        'ants_deployment_2', 'ants_deployment_3'
    ],
    'sw': [
        'sequence_number', 'dtmf_command_count', 'dtmf_last_command',
        'dtmf_command_success', 'data_valid_asib', 'data_valid_eps',
        'data_valid_pa', 'data_valid_rf', 'data_valid_mse',
        'data_valid_ants_bus_b', 'data_valid_ants_bus_a', 'in_eclipse_mode',
        'in_safe_mode', 'hardware_abf', 'software_abf',
        'deployment_wait_at_next_boot'
    ],
}
HEADER_FIELDS = ['sat_id', 'frame_type', 'payload_kind']


def convert(field, raw):
    """Engineering value of a field, or the raw value if none is cited."""
    if field in CONVERSIONS and not isinstance(raw, bool):
        return CONVERSIONS[field][1](raw)
    return raw


def describe(field):
    """Metadata for one field: group, unit label, formula and source."""
    group = next((g for g, names in GROUPS.items() if field in names),
                 'header')
    if field in CONVERSIONS:
        formula, _, source = CONVERSIONS[field]
        unit, unit_source = UNITS.get(field, ('units not published', None))
        return {
            'group': group,
            'unit': unit,
            'unit_source': unit_source,
            'conversion': formula,
            'source': source,
        }
    return {'group': group, 'unit': RAW, 'conversion': None, 'source': None}
