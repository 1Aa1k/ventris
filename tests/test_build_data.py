"""
`pytest` testing framework file for telemetry/build_data.py

Builds the FUNcube-1 static JSON from the fixture frames and checks that
values, series and provenance line up with the frames they came from.
"""

import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIXTURE = json.loads((ROOT / 'tests' / 'fixtures' /
                      'funcube1_frames.json').read_text(encoding='utf-8'))
_SPEC = importlib.util.spec_from_file_location(
    'build_data', ROOT / 'telemetry' / 'build_data.py')
BUILD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(BUILD)
DOC = BUILD.build(FIXTURE)


def test_frames_are_time_ordered_and_credited():
    """
    Frames come out oldest first, each with its observation and credit
    """
    times = [f['time'] for f in DOC['frames']]
    assert times == sorted(times)
    assert len(times) == len(FIXTURE['frames'])
    for frame in DOC['frames']:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')
        assert 'CC BY-SA' in frame['credit']
        assert frame['station_name'] in frame['credit']


def test_series_align_with_frames_and_latest_is_last():
    """
    Each series has one value per frame and 'latest' is the last of it
    """
    count = len(DOC['frames'])
    for field, series in DOC['series'].items():
        assert len(series) == count, field
        assert DOC['latest'][field]['value'] == series[-1], field


def test_values_match_the_oracle_decode_of_the_same_frame():
    """
    A frame's raw values in the build equal gr-satellites' for that frame
    """
    by_file = {f['payload_demod_url']: f for f in FIXTURE['frames']}
    for frame in DOC['frames']:
        oracle = by_file[frame['demod_file']]['grsat_raw']
        index = frame['index']
        assert DOC['series']['sequence_number'][index] == \
            oracle['sequence_number']
        assert frame['frame_type'] == oracle['frame_type']


def test_unconverted_fields_are_labelled_raw():
    """
    Fields without a cited conversion carry the 'raw' unit label
    """
    for meta in DOC['fields'].values():
        if meta['conversion'] is None:
            assert meta['unit'] == 'raw'
        else:
            assert meta['source']
