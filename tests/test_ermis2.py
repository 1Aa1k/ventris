"""
`pytest` testing framework file for ERMIS-2 (NORAD 68420)
Frames: tests/fixtures/ermis2_frames.json, real frames from public SatNOGS
Network observations (CC BY-SA, credited per frame in the fixture), built
by telemetry/ermis2_fixture.py.
No published layout exists. Only fields shown on air are named (evidence:
reports/ermis2.md), and these tests check them against things outside the
frame: the CRC32C, SatNOGS reception time, SGP4 (state stored per frame in
the fixture) and IGRF-14 |B| at the SGP4 position (stored per frame).
"""
import collections
import datetime
import json
import math
import pathlib
import statistics

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'ermis2_frames.json'
FRAMES = json.loads(FIXTURE.read_text(encoding='utf-8'))['frames']
MIN_FRAMES = 50
CSP_LEN = {1: 53, 3: 84, 5: 50, 6: 47, 7: 47, 8: 118, 9: 105, 10: 105,
           11: 184, 13: 170, 15: 127, 21: 23, 30: 55, 71: 45, 72: 77,
           74: 22, 76: 27, 100: 33, 105: 33, 106: 53}
OLD_LEN = {13: 186}            # until 2026-09-26: 16 more zero bytes
OLD_LEN_UNTIL = 1790467200     # 2026-09-27T00:00Z (last 186 B 09-26, first
                               # 170 B 09-29)
STALE_TIME_TYPES = (3, 13, 15)  # 0, or a stamp older than reception
UPTIME_TYPES = (6, 7, 8, 9, 10, 11)
UNIX_LAG_S = (-20, 20)        # unix_time - reception: -11..+16 s seen
UNIX_LAG_TYPICAL_S = (-11, 0)
UNIX_LAG_TYPICAL_SHARE = 0.8
SAME_CLOCK_S = 15             # second unix stamps vs unix_time
BOOT_SLACK_S = 20             # spread of (unix_time - uptime), one type
                              # in one pass: <=6 s seen
BOOT_DRIFT = 10e-6            # types 6-11 boots part ~9 ppm of uptime:
                              # 2-7 s at <0.75 Ms, 122-124 s at 14 Ms
LAUNCH_UNIX = 1774828800      # 2026-03-30T00:00Z, Transporter-16 launch day
STATE_POS_KM = 1.0            # SGP4 fit: 0.14-0.51 km seen
STATE_VEL_M_S = 10.0          # 0.08-6.6 m/s seen
STATE_AGE_S = (-1500, 60)     # sample time vs unix_time
STATE_FIT_SHARE = 0.7         # 308 of 386 type 72 states fit (0.80); the
STATE_FIT_PASSES = 10         # rest sit in a few mid-Nov passes, off orbit
GEO_DEG = 0.02
GEO_H_KM = 2.0
MAG_RMS_UT = {'a': 1.5, 'b': 0.6}   # bias-removed |B| - IGRF: 1.1 / 0.29
MAG_NULL_FACTOR = 2.0         # shifted IGRF must fit at least this worse
SAME_AXES_MED_DEG = 10.0      # b vs permuted a: 3 deg median seen
CRC32C_POLY = 0x82F63B78


def _crc32c(data):
    crc = 0xFFFFFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (CRC32C_POLY if crc & 1 else 0)
    return crc ^ 0xFFFFFFFF


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["time"][11:19]}'


def _raw(frame):
    return bytes.fromhex(frame['frame_hex'])


def _parse(frame):
    return getattr(decoder, 'Ermis2').from_bytes(_raw(frame))


def _rx(frame):
    return datetime.datetime.fromisoformat(
        frame['time'].replace('Z', '+00:00')).timestamp()


def _of_type(*kinds):
    return [(f, _parse(f)) for f in FRAMES if _raw(f)[5] in kinds]


def test_fixture_has_enough_credited_frames():
    """
    The fixture holds real frames, each with its observation credited
    """
    assert len(FRAMES) >= MIN_FRAMES
    for frame in FRAMES:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')


@pytest.mark.parametrize('frame', FRAMES, ids=_frame_id)
def test_every_frame_decodes(frame):
    """
    Every fixture frame decodes, CSP 1:0 -> 24:30 with the CRC flag, and
    every listed field has a plain type
    """
    result = load_objects(decoder, 'Ermis2', _raw(frame))

    assert check_type(result) == len(result)
    assert (result['csp_priority'], result['csp_source'],
            result['csp_destination'], result['csp_destination_port'],
            result['csp_source_port'], result['csp_crc']) == \
        (2, 1, 24, 30, 0, 1)


@pytest.mark.parametrize('frame', FRAMES, ids=_frame_id)
def test_crc32c_closes_the_csp_packet(frame):
    """
    The 4 bytes after the CSP packet are CRC32C over its payload; a
    station-appended 4-byte trailer is CRC32C over everything before it
    """
    raw = _raw(frame)
    n = frame['csp_len']

    assert _crc32c(raw[4:n - 4]) == int.from_bytes(raw[n - 4:n], 'big')
    assert len(raw) in (n, n + 4)
    if len(raw) == n + 4:
        assert _crc32c(raw[:n]) == int.from_bytes(raw[n:], 'big')


def test_frame_type_fixes_the_length():
    """
    Frame byte 5, decoded as frame_type, selects one CSP packet length
    (type 13 was 16 B longer before late Sep 2026)
    """
    seen = collections.defaultdict(set)
    for frame in FRAMES:
        kind = _parse(frame).frame_type
        old = kind in OLD_LEN and _rx(frame) < OLD_LEN_UNTIL
        assert frame['csp_len'] == (OLD_LEN[kind] if old else CSP_LEN[kind])
        seen[kind].add(frame['csp_len'])
    assert seen.keys() == CSP_LEN.keys()
    assert seen[13] == {CSP_LEN[13], OLD_LEN[13]}


def test_unix_time_follows_reception_time():
    """
    unix_time sits a few seconds before SatNOGS reception; types 3, 13
    and 15 hold 0 or a stamp older than reception
    """
    lags = []
    for frame, parsed in _of_type(*CSP_LEN):
        if parsed.frame_type in STALE_TIME_TYPES:
            assert parsed.unix_time <= _rx(frame)
            continue
        lags.append(parsed.unix_time - _rx(frame))
    assert lags
    assert all(UNIX_LAG_S[0] <= lag <= UNIX_LAG_S[1] for lag in lags)
    typical = [lag for lag in lags
               if UNIX_LAG_TYPICAL_S[0] <= lag <= UNIX_LAG_TYPICAL_S[1]]
    assert len(typical) >= UNIX_LAG_TYPICAL_SHARE * len(lags)


@pytest.mark.parametrize('kinds,field', [
    (UPTIME_TYPES, 'uptime_s'), ((1,), 'uptime_b_s')])
def test_uptime_counts_seconds_since_boot(kinds, field):
    """
    unix_time - uptime is one boot instant per type inside each pass, after
    launch; across types it parts only by a ppm-scale clock drift
    """
    boots = collections.defaultdict(list)
    uptime = collections.defaultdict(int)
    for frame, parsed in _of_type(*kinds):
        up = getattr(parsed.body, field)
        boots[frame['observation_id'], parsed.frame_type].append(
            parsed.unix_time - up)
        uptime[frame['observation_id']] = max(
            uptime[frame['observation_id']], up)
    assert sum(1 for e in boots.values() if len(e) >= 2) >= 3
    medians = collections.defaultdict(list)
    for (obs, _), epochs in boots.items():
        assert max(epochs) - min(epochs) <= BOOT_SLACK_S
        assert LAUNCH_UNIX <= min(epochs) <= max(epochs)
        medians[obs].append(sorted(epochs)[len(epochs) // 2])
    for obs, meds in medians.items():
        assert max(meds) - min(meds) <= \
            BOOT_SLACK_S + BOOT_DRIFT * uptime[obs]


@pytest.mark.parametrize('kind', [1, 100, 106])
def test_second_unix_stamp_matches_unix_time(kind):
    """
    unix_time_b (types 1, 100, 106) is the same clock as unix_time
    """
    pairs = _of_type(kind)
    assert pairs
    for _, parsed in pairs:
        assert abs(parsed.body.unix_time_b - parsed.unix_time) <= \
            SAME_CLOCK_S


def test_type_72_is_the_earth_fixed_state_vector():
    """
    Position and velocity match SGP4 (Earth-fixed) at a sample time
    shortly before unix_time, in most frames and many passes
    """
    pairs = [(f, p) for f, p in _of_type(72) if 'sgp4_ecef_m' in f]
    fits = []
    for frame, parsed in pairs:
        b = parsed.body
        pos = (b.position_x_m, b.position_y_m, b.position_z_m)
        vel = (b.velocity_x_m_s, b.velocity_y_m_s, b.velocity_z_m_s)
        if math.dist(pos, frame['sgp4_ecef_m']) / 1e3 <= STATE_POS_KM:
            assert math.dist(vel, frame['sgp4_vel_m_s']) <= STATE_VEL_M_S
            assert STATE_AGE_S[0] <= frame['sgp4_offset_s'] <= \
                STATE_AGE_S[1]
            fits.append(frame['observation_id'])
    assert len(fits) >= STATE_FIT_SHARE * len(pairs)
    assert len(set(fits)) >= STATE_FIT_PASSES


def test_type_71_is_the_geodetic_position():
    """
    Latitude, longitude and height match the SGP4 WGS-84 position
    """
    pairs = [(f, p) for f, p in _of_type(71) if 'sgp4_geodetic' in f]
    fits = []
    for frame, parsed in pairs:
        lat, lon, h = frame['sgp4_geodetic']
        b = parsed.body
        if abs(b.latitude_deg - lat) <= GEO_DEG and \
                abs((b.longitude_deg - lon + 180) % 360 - 180) <= GEO_DEG \
                and abs(b.height_m - h) / 1e3 <= GEO_H_KM:
            fits.append(frame['observation_id'])
    assert len(fits) >= STATE_FIT_SHARE * len(pairs)
    assert len(set(fits)) >= STATE_FIT_PASSES


def _mag(parsed, which):
    b = parsed.body
    return tuple(getattr(b, f'magnetic_field_{which}_{a}_ut') for a in 'xyz')


def _solve(a, y):
    """Least squares a x = y through the normal equations (tiny n)."""
    n = len(a[0])
    m = [[sum(r[i] * r[j] for r in a) for j in range(n)] +
         [sum(r[i] * v for r, v in zip(a, y))] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c:
                k = m[r][c] / m[c][c]
                m[r] = [x - k * z for x, z in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def _bias_fit_rms(vecs, igrf):
    """Fit a constant offset b with |v - b| = |B_igrf|; rms residual."""
    rows = [[2 * v[0], 2 * v[1], 2 * v[2], -1.0] for v in vecs]
    y = [sum(c * c for c in v) - g * g for v, g in zip(vecs, igrf)]
    bias = _solve(rows, y)[:3]
    res = [math.dist(v, bias) - g for v, g in zip(vecs, igrf)]
    return math.sqrt(statistics.mean(r * r for r in res)), bias


def _mag_frames():
    pairs = [(f, p) for f, p in _of_type(106) if 'igrf_ut' in f]
    assert len({f['observation_id'] for f, _ in pairs}) >= 4
    return pairs


@pytest.mark.parametrize('which', ['a', 'b'])
def test_magnetic_field_has_igrf_magnitude(which):
    """
    After one constant offset, |field| equals IGRF-14 |B| at the SGP4
    position; pairing each frame with another frame's IGRF fits worse
    """
    pairs = _mag_frames()
    vecs = [_mag(p, which) for _, p in pairs]
    igrf = [f['igrf_ut'] for f, _ in pairs]
    shifted = igrf[len(igrf) // 2:] + igrf[:len(igrf) // 2]

    rms, _ = _bias_fit_rms(vecs, igrf)
    null, _ = _bias_fit_rms(vecs, shifted)

    assert rms <= MAG_RMS_UT[which]
    assert null >= MAG_NULL_FACTOR * rms


def test_magnetic_fields_share_one_field():
    """
    With offsets removed, b is a with axes permuted (x<->z, y flipped)
    """
    pairs = _mag_frames()
    igrf = [f['igrf_ut'] for f, _ in pairs]
    _, bias_a = _bias_fit_rms([_mag(p, 'a') for _, p in pairs], igrf)
    _, bias_b = _bias_fit_rms([_mag(p, 'b') for _, p in pairs], igrf)
    angles = []
    for _, parsed in pairs:
        a = [x - o for x, o in zip(_mag(parsed, 'a'), bias_a)]
        b = [x - o for x, o in zip(_mag(parsed, 'b'), bias_b)]
        pa = (a[2], -a[1], a[0])
        cos = sum(x * y for x, y in zip(pa, b)) / \
            (math.hypot(*pa) * math.hypot(*b))
        angles.append(math.degrees(math.acos(max(-1.0, min(1.0, cos)))))
    assert statistics.median(angles) <= SAME_AXES_MED_DEG
