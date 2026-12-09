#!/bin/bash
# Mutation check for ksy/unisat7.ksy: each named field shifted or mis-read
# must make tests/test_unisat7.py fail (unknown tails are size-eos, so a
# 1-byte pad just shifts the field). Runs from the repo root.
cd "$(dirname "$0")/.." || exit 1
KSC=${KSC:-kaitai-struct-compiler}
PY=python3
cp ksy/unisat7.ksy /tmp/unisat7.orig.ksy
run() {
  name=$1; shift
  cp /tmp/unisat7.orig.ksy ksy/unisat7.ksy
  "$@"
  $KSC --target python --outdir satnogsdecoders/decoder ksy/unisat7.ksy >/dev/null 2>&1 || { echo "$name: compile failed"; return; }
  $PY -m pytest -q -p no:cacheprovider tests/test_unisat7.py > /tmp/mut7.log 2>&1
  echo "$name: $(tail -1 /tmp/mut7.log)"
}
sub() {  # sub OLD NEW: replace the first occurrence in the ksy
  python3 - "$1" "$2" <<'PY'
import sys
p = 'ksy/unisat7.ksy'
s = open(p).read()
assert sys.argv[1] in s, sys.argv[1]
open(p, 'w').write(s.replace(sys.argv[1], sys.argv[2], 1))
PY
}
run index_little_endian sub '        type: u2be' '        type: u2le'
run index_shift_1B sub '      - id: unknown_19
        size: 2' '      - id: unknown_19
        size: 3'
run uptime_big_endian sub '      - id: uptime_ms
        type: u4' '      - id: uptime_ms
        type: u4be'
run uptime_shift_1B sub '      - id: uptime_ms' '      - id: pad
        size: 1
      - id: uptime_ms'
run clock_big_endian sub '      - id: clock_s
        type: u4' '      - id: clock_s
        type: u4be'
run clock_uptime_swapped bash -c "sed -i 's/- id: uptime_ms/- id: tmp_x/; s/- id: clock_s/- id: uptime_ms/; s/- id: tmp_x/- id: clock_s/' ksy/unisat7.ksy"
run reboot_big_endian sub '      - id: reboot_count
        type: u2' '      - id: reboot_count
        type: u2be'
run reboot_shift_1B sub '      - id: reboot_count' '      - id: pad
        size: 1
      - id: reboot_count'
cp /tmp/unisat7.orig.ksy ksy/unisat7.ksy
$KSC --target python --outdir satnogsdecoders/decoder ksy/unisat7.ksy && echo "original: $($PY -m pytest -q -p no:cacheprovider tests/test_unisat7.py 2>&1 | tail -1)"
