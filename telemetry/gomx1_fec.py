"""GOMX-1 (NORAD 39430) link-layer decode: SatNOGS demod bytes -> CSP packet.

The files SatNOGS stores as `demoddata` for GOMX-1 are the bytes that follow
the 0xC3AA6655 sync word, still protected: they are NOT beacons yet. The
format is GomSpace's "U482C" packet, described at
https://destevez.net/?p=1601 (length field, scrambling, Reed-Solomon) and
implemented in gr-satellites lib/u482c_decode_impl.cc (GPL-3.0-or-later,
commit cb5d0fca22ed439e9ce029516b755491a57c5764). This module is an
independent re-implementation of the same steps, in pure Python, and is
checked against real frames by tests/test_gomx1.py:

  1. 3-byte length field, extended Golay (24,12): low 12 bits are data,
     high 12 bits parity. Data: bits 0-7 frame length (bytes after the
     length field, Reed-Solomon parity included), bit 8 Viterbi, bit 9
     scrambler, bit 10 Reed-Solomon.
  2. CCSDS pseudo-random sequence (x^8+x^7+x^5+x^3+1, all-ones seed) XORed
     over the data field when the scrambler flag is set.
  3. Reed-Solomon (255,223), field polynomial 0x187, first root alpha^(11*112),
     generator step 11, 32 parity bytes (libfec decode_rs_8), shortened.
  4. What is left is the CSP packet: 4-byte header, then the beacon.

Any frame that cannot be taken through all four steps raises Skip with the
reason. Nothing is guessed or coerced.
"""

GOLAY_N = 12
# Parity rows of the (24,12) code, from gr-satellites lib/golay24.c table H.
GOLAY_H = (0x8008ed, 0x4001db, 0x2003b5, 0x100769, 0x80ed1, 0x40da3,
           0x20b47, 0x1068f, 0x8d1d, 0x4a3b, 0x2477, 0x1ffe)
HEADER_LEN = 3
RS_PARITY = 32
RS_N = 255
RS_FIELD_POLY = 0x187
RS_FCR = 112
RS_PRIM = 11
MAX_GOLAY_ERRORS = 3
FLAG_VITERBI = 0x100
FLAG_SCRAMBLER = 0x200
FLAG_RS = 0x400


class Skip(Exception):
    """The frame is not a decodable GOMX-1 packet; the message says why."""


# ------------------------------------------------------------- Golay (24,12)


def _parity(value):
    return bin(value).count('1') & 1


def golay_encode(data):
    """24-bit codeword for a 12-bit data word (parity in the high 12 bits)."""
    data &= 0xfff
    parity = 0
    for row in GOLAY_H:
        parity = (parity << 1) | _parity(row & data)
    return (parity << GOLAY_N) | data


_GOLAY_CODEWORDS = None


def golay_decode(word):
    """(data12, bit_errors) for a received 24-bit word, or None.

    Nearest codeword by brute force over all 4096; the code has minimum
    distance 8, so up to 3 errors have a unique answer. More than 3 errors,
    or a tie, is None.
    """
    global _GOLAY_CODEWORDS  # pylint: disable=global-statement
    if _GOLAY_CODEWORDS is None:
        _GOLAY_CODEWORDS = [golay_encode(d) for d in range(1 << GOLAY_N)]
    best = [(bin(word ^ cw).count('1'), d)
            for d, cw in enumerate(_GOLAY_CODEWORDS)]
    best.sort()
    dist, data = best[0]
    if dist > MAX_GOLAY_ERRORS or best[1][0] == dist:
        return None
    return data, dist


# ------------------------------------------------------------ CCSDS scrambler


def ccsds_sequence(length):
    """First `length` bytes of the CCSDS pseudo-random sequence."""
    state = [1] * 8
    out = bytearray()
    bits = 0
    for n in range(length * 8):
        bit = state[0]
        state.append(state[7] ^ state[5] ^ state[3] ^ state[0])
        state.pop(0)
        bits = (bits << 1) | bit
        if n % 8 == 7:
            out.append(bits)
            bits = 0
    return bytes(out)


# ------------------------------------------------------------ Reed-Solomon

_EXP = [0] * 512
_LOG = [0] * 256


def _init_field():
    value = 1
    for i in range(255):
        _EXP[i] = value
        _LOG[value] = i
        value <<= 1
        if value & 0x100:
            value ^= RS_FIELD_POLY
    for i in range(255, 512):
        _EXP[i] = _EXP[i - 255]


_init_field()


def _mul(a, b):
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def _div(a, b):
    if b == 0:
        raise ZeroDivisionError
    if a == 0:
        return 0
    return _EXP[(_LOG[a] - _LOG[b]) % 255]


def _root(i):
    """alpha^(prim*(fcr+i)): the i-th generator root."""
    return _EXP[(RS_PRIM * (RS_FCR + i)) % 255]


def _poly_eval(poly, x):
    """poly[0] is the highest-degree coefficient."""
    acc = 0
    for coef in poly:
        acc = _mul(acc, x) ^ coef
    return acc


def rs_encode(message):
    """message + 32 parity bytes (shortened code; message <= 223 bytes)."""
    if len(message) > RS_N - RS_PARITY:
        raise ValueError('message too long for RS(255,223)')
    gen = [1]
    for i in range(RS_PARITY):
        root = _root(i)
        nxt = [0] * (len(gen) + 1)
        for j, coef in enumerate(gen):
            nxt[j] ^= coef
            nxt[j + 1] ^= _mul(coef, root)
        gen = nxt
    rem = list(message) + [0] * RS_PARITY
    for i in range(len(message)):
        coef = rem[i]
        if coef:
            for j in range(1, len(gen)):
                rem[i + j] ^= _mul(gen[j], coef)
    return bytes(message) + bytes(rem[len(message):])


def rs_decode(codeword):
    """(corrected message without parity, byte errors) or None.

    Berlekamp-Massey, Chien search, Forney. Up to 16 byte errors.
    """
    n = len(codeword)
    if n <= RS_PARITY or n > RS_N:
        return None
    word = list(codeword)
    synd = [_poly_eval(word, _root(i)) for i in range(RS_PARITY)]
    if not any(synd):
        return bytes(word[:-RS_PARITY]), 0
    # Berlekamp-Massey: locator[k] is the coefficient of x^k.
    locator, prev, shift, last_l, last_d = [1], [1], 1, 0, 1
    for i in range(RS_PARITY):
        disc = synd[i]
        for k in range(1, last_l + 1):
            if k < len(locator):
                disc ^= _mul(locator[k], synd[i - k])
        if disc == 0:
            shift += 1
            continue
        update = [0] * shift + [_mul(c, _div(disc, last_d)) for c in prev]
        size = max(len(locator), len(update))
        new = [(locator[k] if k < len(locator) else 0) ^
               (update[k] if k < len(update) else 0) for k in range(size)]
        if 2 * last_l <= i:
            prev, last_l, last_d, shift = locator, i + 1 - last_l, disc, 1
        else:
            shift += 1
        locator = new
    while len(locator) > 1 and locator[-1] == 0:
        locator.pop()
    n_err = len(locator) - 1
    if n_err == 0 or n_err > RS_PARITY // 2:
        return None
    # Chien search over the transmitted positions only.
    positions = []
    for idx in range(n):
        power = n - 1 - idx  # degree of this symbol in the codeword
        x_inv = _EXP[(-RS_PRIM * power) % 255]
        acc = 0
        for k, coef in enumerate(locator):
            acc ^= _mul(coef, _EXP[(_LOG[x_inv] * k) % 255]) if x_inv else 0
        if acc == 0:
            positions.append((idx, power))
    if len(positions) != n_err:
        return None
    # Forney: omega = (synd * locator) mod x^32, all in ascending order.
    omega = [0] * RS_PARITY
    for i in range(RS_PARITY):
        for k, coef in enumerate(locator):
            if i + k < RS_PARITY:
                omega[i + k] ^= _mul(coef, synd[i])
    for idx, power in positions:
        x_val = _EXP[(RS_PRIM * power) % 255]
        x_inv = _EXP[(-RS_PRIM * power) % 255]
        num = 0
        for k, coef in enumerate(omega):
            num ^= _mul(coef, _EXP[(_LOG[x_inv] * k) % 255]) if x_inv else 0
        den = 0
        for k in range(1, len(locator), 2):  # formal derivative, odd terms
            den ^= _mul(locator[k], _EXP[(_LOG[x_inv] * (k - 1)) % 255])
        if den == 0:
            return None
        magnitude = _mul(_EXP[(_LOG[x_val] * (1 - RS_FCR)) % 255],
                         _div(num, den))
        word[idx] ^= magnitude
    if any(_poly_eval(word, _root(i)) for i in range(RS_PARITY)):
        return None
    return bytes(word[:-RS_PARITY]), n_err


# ------------------------------------------------------------ whole frame


def to_csp_packet(raw):
    """CSP packet (wire byte order, header first) from SatNOGS demod bytes.

    Returns (packet, golay_errors, rs_errors). Raises Skip otherwise.
    """
    if len(raw) < HEADER_LEN + RS_PARITY + 1:
        raise Skip(f'too short for a length field and RS parity: {len(raw)} B')
    field = (raw[0] << 16) | (raw[1] << 8) | raw[2]
    got = golay_decode(field)
    if got is None:
        raise Skip('length field: Golay decode failed')
    data, golay_errors = got
    frame_len = data & 0xff
    if data & FLAG_VITERBI:
        raise Skip('Viterbi flag set; convolutional decode not implemented')
    if not data & FLAG_RS:
        raise Skip('Reed-Solomon flag not set')
    if len(raw) < HEADER_LEN + frame_len:
        raise Skip(f'frame truncated: length field says {frame_len} B, '
                   f'{len(raw) - HEADER_LEN} B present')
    body = bytes(raw[HEADER_LEN:HEADER_LEN + frame_len])
    if data & FLAG_SCRAMBLER:
        seq = ccsds_sequence(frame_len)
        body = bytes(a ^ b for a, b in zip(body, seq))
    decoded = rs_decode(body)
    if decoded is None:
        raise Skip('Reed-Solomon decode failed')
    return decoded[0], golay_errors, decoded[1]
