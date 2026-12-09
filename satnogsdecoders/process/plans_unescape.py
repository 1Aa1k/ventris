"""
Preprocessor used in kaitai struct to undo the byte stuffing in Plan-S
Connecta T1.2 frames: 0x5C 0x61 -> 0x0A, 0x5C 0x64 -> 0x0D and
0x5C 0x5C -> 0x5C (evidence: reports/connecta-t12.md).
"""

ESCAPE = 0x5C
UNESCAPED = {0x5C: 0x5C, 0x61: 0x0A, 0x64: 0x0D}


class PlansUnescape(object):  # pylint: disable=too-few-public-methods
    """
    Plan-S unescape preprocessor class
    """

    def __init__(self):
        pass

    def decode(self, in_bindata):  # pylint: disable=no-self-use
        """
        Undo the escaping. A 0x5C followed by any other byte, or as the
        last byte (the transmitter cuts frames at a fixed length, so an
        escape pair can be split), is kept as is.
        """
        data = bytearray(in_bindata)
        out = bytearray()
        i = 0
        while i < len(data):
            if data[i] == ESCAPE and i + 1 < len(data) and \
                    data[i + 1] in UNESCAPED:
                out.append(UNESCAPED[data[i + 1]])
                i += 2
            else:
                out.append(data[i])
                i += 1
        return out
