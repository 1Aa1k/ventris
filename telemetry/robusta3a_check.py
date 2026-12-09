#!/usr/bin/env python3
"""ROBUSTA-3A: match CSUM dashboard snapshots to SatNOGS frames, search layouts.

Inputs
  * frames JSON from robusta3a_sample.py (real SatNOGS demod files);
  * dash.jsonl from robusta3a_dash.py poll (CSUM dashboard, two panes).

Frame structure (from the frames themselves, see reports/robusta3a.md):
  bytes 0-15 AX.25 UI FX6FRD -> F4KJX, 16-19 a 4-byte header, 20 packet type,
  then from byte 21 TLV records [tag u1, len u1, body]. Tag 0x30 is a
  subsystem block: body = [0x00, subsystem u1, unix time u4 BE, items...].

Pairing rule: the dashboard "ham" pane carries the ground receive time of the
beacon it shows (GENERAL.timestamp). A SatNOGS frame is a candidate for the
same transmission when its demod file time is within --tol seconds of it and
it is a 219 B type-5 beacon. Values are then compared per field.

Search: for every numeric dashboard value, every offset inside the matching
subsystem block, types u8/i8/u16/i16/u32/i32/f32 in both byte orders, and a
set of scale factors; a candidate survives only if it reproduces the value to
the dashboard's displayed precision in EVERY paired snapshot.

Usage:
  robusta3a_check.py pairs  FRAMES.json... --dash out/robusta3a/dash.jsonl
  robusta3a_check.py search FRAMES.json... --dash out/robusta3a/dash.jsonl
  robusta3a_check.py blocks FRAMES.json...
"""

import argparse
import collections
import datetime
import json
import math
import re
import struct

HEADER = bytes.fromhex('8c689694b040e08cb06c8ca488e103f0')  # F4KJX <- FX6FRD
TYPE_OFF = 20
TLV_START = 21
BLOCK_TAG = 0x30
BEACON_TYPE, BEACON_LEN = 5, 219
# from 2026-12-07 ~17:31Z the beacon is 223 bytes: the EPS block grew 59 -> 63
BEACON_LENS = (219, 223)
SUBSYS = {1: 'OBDH', 2: 'ADCS', 3: 'EPS', 4: 'TTC', 11: 'MISSION_CTL'}
TYPES = {'u1': ('B', 1), 'i1': ('b', 1), 'u2': ('H', 2), 's2': ('h', 2),
         'u4': ('I', 4), 's4': ('i', 4), 'f4': ('f', 4)}
SCALES = [1, 10, 100, 1000, 0.1, 0.01, 0.001, 0.0001, 1 / 16, 1 / 256,
          0.5, 0.25, 0.125, 0.0625, 0.008, 0.004, 0.002, 0.03125]
NUM = re.compile(r'^(-?\d+(?:\.(\d+))?)(?:\s|$)')


def ts(text):
    text = text.replace(' UTC', '+00:00').replace('Z', '+00:00')
    if 'T' not in text:
        text = text.replace(' ', 'T', 1)
    return datetime.datetime.fromisoformat(text).timestamp()


def load_frames(paths):
    out, seen = [], set()
    for p in paths:
        for f in json.load(open(p))['frames']:
            if not f.get('hex') or not f.get('time'):
                continue
            b = bytes.fromhex(f['hex'])
            key = (f['observation_id'], b)
            if key in seen or b[:16] != HEADER or len(b) <= TLV_START:
                continue
            seen.add(key)
            out.append(dict(f, b=b, t=ts(f['time'])))
    return sorted(out, key=lambda f: f['t'])


def tlv(b):
    """[(offset, tag, body)] from byte 21; stops at a record that overruns."""
    i, out = TLV_START, []
    while i + 2 <= len(b):
        tag, n = b[i], b[i + 1]
        if i + 2 + n > len(b):
            break
        out.append((i, tag, b[i + 2:i + 2 + n]))
        i += 2 + n
    return out


def blocks(b):
    """{subsystem: (frame offset of body item 0, unix time, items bytes)}."""
    out = {}
    for off, tag, body in tlv(b):
        if tag == BLOCK_TAG and len(body) >= 6 and body[0] == 0:
            out.setdefault(body[1], (off + 8, int.from_bytes(body[2:6], 'big'),
                                     body[6:]))
    return out


def load_dash(path):
    snaps = []
    for line in open(path):
        rec = json.loads(line)
        for pane, vals in rec['panes'].items():
            when = vals.get('GENERAL.timestamp') or vals.get('GENERAL.measurement_date')
            if when:
                snaps.append({'pane': pane, 't': ts(when), 'vals': vals,
                              'fetched': rec['fetched']})
    uniq = {}
    for s in snaps:   # one per pane + time (the poller re-saves when either pane moves)
        uniq[(s['pane'], s['t'])] = s
    return sorted(uniq.values(), key=lambda s: s['t'])


def numeric(text):
    m = NUM.match(text.strip())
    if not m:
        return None
    return float(m.group(1)), len(m.group(2) or '')


TX_KEYS = ('TTC.TTC_NET_STATUS.TTC_RADIO_TX_PKT_CNTR',   # ham pane
           'TTC.NET_STATUS.TTC_RADIO_TX_PKT_CNTR')       # csum pane
TTC_SID, TTC_TX_ITEM = 4, 3   # TTC block: 0x62 then six u16 BE, tx is word 2


def is_beacon(f):
    # Stored-housekeeping chunk 5 is also type 5 and can be 219 bytes; its
    # first record is a file name (0x39), a beacon's is a block (0x30).
    b = f['b']
    return (len(b) in BEACON_LENS and b[TYPE_OFF] == BEACON_TYPE
            and b[TYPE_OFF + 1] == BLOCK_TAG)


def frame_tx(f):
    bl = blocks(f['b'])
    if TTC_SID not in bl:
        return None
    items = bl[TTC_SID][2]
    return int.from_bytes(items[TTC_TX_ITEM:TTC_TX_ITEM + 2], 'big')


def pairs(frames, snaps, tol, key='time'):
    """key=time: nearest beacon within tol of the ham receive time.
    key=tx: the beacon whose TTC tx counter equals the dashboard's, i.e. the
    same transmission (either pane), with |dt| <= tol as a sanity bound.
    key=onboard: csum pane, a beacon whose block times bracket
    measurement_date within tol (onboard clock, no reception jitter)."""
    out = []
    for s in snaps:
        cand = [f for f in frames if is_beacon(f)]
        if key == 'time':
            if s['pane'] != 'ham':
                continue
            near = [f for f in cand if abs(f['t'] - s['t']) <= tol]
        elif key == 'tx':
            want = next((numeric(s['vals'][k])[0] for k in TX_KEYS
                         if k in s['vals']), None)
            near = [f for f in cand if want is not None
                    and frame_tx(f) == want and abs(f['t'] - s['t']) <= tol]
        else:
            if s['pane'] != 'csum':
                continue
            near = [f for f in cand if any(abs(v[1] - s['t']) <= tol
                                           for v in blocks(f['b']).values())]
        if near:
            best = min(near, key=lambda f: abs(f['t'] - s['t']))
            out.append((s, best))
    return out


def decode(b, off, typ, endian):
    fmt, size = TYPES[typ]
    if off + size > len(b):
        return None
    v = struct.unpack(('>' if endian == 'be' else '<') + fmt, b[off:off + size])[0]
    return None if (typ == 'f4' and not math.isfinite(v)) else v


def candidates(b, start, end, value, decimals):
    tol = 0.5 * 10 ** -decimals + 1e-9
    for off in range(start, end):
        for typ in TYPES:
            for endian in (('be', 'le') if TYPES[typ][1] > 1 else ('be',)):
                raw = decode(b, off, typ, endian)
                if raw is None:
                    continue
                for k in ([1] if typ == 'f4' else SCALES):
                    if abs(raw * k - value) <= tol:
                        yield (off - start, typ, endian, k)


def search(frames, snaps, tol, key='time'):
    prs = pairs(frames, snaps, tol, key)
    print(f'{len(prs)} paired snapshots (key={key})')
    keys = sorted({k for s, _ in prs for k in s['vals']})
    results = {}
    for key in keys:
        surv, n, values = None, 0, []
        for s, f in prs:
            got = numeric(s['vals'].get(key, ''))
            if got is None:
                continue
            value, dec = got
            n += 1
            values.append(value)
            here = set()
            for sid, (start, _, items) in blocks(f['b']).items():
                for c in candidates(f['b'], start, start + len(items), value, dec):
                    here.add((sid,) + c)
            surv = here if surv is None else surv & here
        if n:
            results[key] = (n, len(set(values)), sorted(surv or []))
    for key, (n, distinct, surv) in results.items():
        lab = ', '.join(f'{SUBSYS.get(c[0], c[0])}+{c[1]} {c[2]}{c[3]}*{c[4]:g}'
                        for c in surv[:6])
        more = f' (+{len(surv) - 6})' if len(surv) > 6 else ''
        print(f'{key}: n={n} distinct={distinct} -> {len(surv)} {lab}{more}')
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('cmd', choices=['pairs', 'search', 'blocks'])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--dash', default='out/robusta3a/dash.jsonl')
    ap.add_argument('--tol', type=float, default=8.0)
    ap.add_argument('--key', choices=['time', 'tx', 'onboard'], default='time')
    args = ap.parse_args()
    frames = load_frames(args.frames)
    if args.cmd == 'blocks':
        c = collections.Counter((len(f['b']), f['b'][TYPE_OFF]) for f in frames)
        print(len(frames), 'frames; (len, type):', dict(c.most_common()))
        for f in frames:
            bl = blocks(f['b'])
            print(f['time'], len(f['b']), f['b'][TYPE_OFF],
                  {SUBSYS.get(k, k): (v[1] - int(f['t']), len(v[2])) for k, v in bl.items()})
        return
    snaps = load_dash(args.dash)
    if args.cmd == 'pairs':
        for s, f in pairs(frames, snaps, args.tol, args.key):
            print(s['pane'], datetime.datetime.utcfromtimestamp(s['t']).isoformat(),
                  f['time'], f['station'], f'{f["t"] - s["t"]:+.0f}s', 'tx', frame_tx(f))
        return
    search(frames, snaps, args.tol, args.key)


if __name__ == '__main__':
    main()
