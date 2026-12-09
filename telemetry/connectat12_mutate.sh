#!/bin/bash
# Mutation check for ksy/connectat12.ksy: each named field shifted or
# mis-read, and the unescape step dropped, must make
# tests/test_connectat12.py fail. Runs from the repo root.
cd "$(dirname "$0")/.." || exit 1
KSC=${KSC:-kaitai-struct-compiler}
PY=python3
cp ksy/connectat12.ksy /tmp/connectat12.orig.ksy
run() {
  name=$1; shift
  cp /tmp/connectat12.orig.ksy ksy/connectat12.ksy
  "$@"
  $KSC --target python --outdir satnogsdecoders/decoder ksy/connectat12.ksy >/dev/null 2>&1 || { echo "$name: compile failed"; return; }
  $PY -m pytest -q -p no:cacheprovider tests/test_connectat12.py > /tmp/mut12.log 2>&1
  echo "$name: $(tail -1 /tmp/mut12.log)"
}
sub() {  # sub OLD NEW: replace the first occurrence in the ksy
  python3 - "$1" "$2" <<'PY'
import sys
p = 'ksy/connectat12.ksy'
s = open(p).read()
assert sys.argv[1] in s, sys.argv[1]
open(p, 'w').write(s.replace(sys.argv[1], sys.argv[2], 1))
PY
}
run no_unescape sub '    process: satnogsdecoders.process.plans_unescape
' ''
run sequence_shift_1B sub '      - id: unknown_2
        size: 2' '      - id: unknown_2
        size: 3'
run sub0_time_big_endian sub '      - id: unix_time
        type: u4' '      - id: unix_time
        type: u4be'
run sub0_time_shift_1B sub '        size: 37' '        size: 38'
run sub0_time50_shift_1B sub '      - id: unix_time_50' '      - id: pad
        size: 1
      - id: unix_time_50'
run counter_shift_1B sub '      - id: unknown_54
        size: 4' '      - id: unknown_54
        size: 5'
run counter_big_endian sub '      - id: seconds_counter
        type: u4' '      - id: seconds_counter
        type: u4be'
run sub1_time_shift_1B sub '      - id: unknown_9
        size: 9' '      - id: unknown_9
        size: 10'
run uptime_big_endian sub '      - id: uptime_s
        type: u4' '      - id: uptime_s
        type: u4be'
swap_sub1() {  # rename subtype-1 unix_time <-> uptime_s
  sub '      - id: unix_time
        type: u4
        doc: payload 18' '      - id: tmp_x
        type: u4
        doc: payload 18'
  sub '      - id: uptime_s' '      - id: unix_time'
  sub '      - id: tmp_x' '      - id: uptime_s'
}
run time_uptime_swapped swap_sub1
run sun_word_shift_2B sub '      - id: unknown_26
        size: 16' '      - id: unknown_26
        size: 18'
run mag_shift_1B sub '        size: 36' '        size: 37'
run mag_big_endian bash -c "sed -i 's/        type: s2\$/        type: s2be/' ksy/connectat12.ksy"
cp /tmp/connectat12.orig.ksy ksy/connectat12.ksy
$KSC --target python --outdir satnogsdecoders/decoder ksy/connectat12.ksy && echo "original: $($PY -m pytest -q -p no:cacheprovider tests/test_connectat12.py 2>&1 | tail -1)"
