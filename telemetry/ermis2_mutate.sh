#!/bin/bash
# Mutation check for ksy/ermis2.ksy: each named field shifted or mis-read
# must make tests/test_ermis2.py fail (the unknown tails are size-eos, so a
# 1-byte pad just shifts the field). Runs from the repo root.
cd "$(dirname "$0")/.." || exit 1
KSC=${KSC:-kaitai-struct-compiler}
PY=python3
cp ksy/ermis2.ksy /tmp/ermis2.orig.ksy
run() {
  name=$1; shift
  cp /tmp/ermis2.orig.ksy ksy/ermis2.ksy
  "$@"
  $KSC --target python --outdir satnogsdecoders/decoder ksy/ermis2.ksy >/dev/null 2>&1 || { echo "$name: compile failed"; return; }
  timeout -s INT 240 $PY -m pytest -q -p no:cacheprovider tests/test_ermis2.py > /tmp/ermis2_mut.log 2>&1
  echo "$name: $(tail -1 /tmp/ermis2_mut.log)"
}
sub() {  # sub OLD NEW: literal replace in the ksy
  python3 -c "import sys;p='ksy/ermis2.ksy';s=open(p).read();o,n=sys.argv[1:];assert o in s,o;open(p,'w').write(s.replace(o,n))" "$1" "$2"
}
run unix_time_shift_1B sub "  - id: unknown_6
    size: 5" "  - id: unknown_6
    size: 6"
run unix_time_little_endian sub "  - id: unix_time
    type: u4" "  - id: unix_time
    type: u4le"
run uptime_shift_1B sub "      - id: uptime_s
        type: u4" "      - id: pad
        size: 1
      - id: uptime_s
        type: u4"
run uptime_b_shift_1B sub "      - id: uptime_b_s
        type: u4" "      - id: pad
        size: 1
      - id: uptime_b_s
        type: u4"
run unix_b_type100_shift_1B sub "        size: 4
        doc: frame bytes 17-20
      - id: unix_time_b" "        size: 5
        doc: frame bytes 17-20
      - id: unix_time_b"
run latitude_shift_1B sub "      - id: latitude_deg" "      - id: pad
        size: 1
      - id: latitude_deg"
run height_as_f4 sub "      - id: height_m
        type: f8" "      - id: height_m
        type: f4"
run position_shift_1B sub "      - id: position_x_m" "      - id: pad
        size: 1
      - id: position_x_m"
run velocity_shift_1B sub "      - id: velocity_x_m_s" "      - id: pad
        size: 1
      - id: velocity_x_m_s"
run mag_a_shift_1B sub "      - id: magnetic_field_a_x_ut" "      - id: pad
        size: 1
      - id: magnetic_field_a_x_ut"
run mag_b_shift_1B sub "      - id: magnetic_field_b_x_ut" "      - id: pad
        size: 1
      - id: magnetic_field_b_x_ut"
run mag_b_little_endian python3 -c "
p='ksy/ermis2.ksy';s=open(p).read()
for a in 'xyz': s=s.replace('      - id: magnetic_field_b_%s_ut\n        type: f4' % a,'      - id: magnetic_field_b_%s_ut\n        type: f4le' % a)
open(p,'w').write(s)"
run unix_b_type106_shift_1B sub "      - id: unix_time_b
        type: u4
        doc: frame bytes 41-44; unix seconds
      - id: unknown_45
        size-eos: true
        doc: frame byte 45 to the end, CRC32C(s) included" "      - id: pad
        size: 1
      - id: unix_time_b
        type: u4
        doc: frame bytes 41-44; unix seconds
      - id: unknown_45
        size-eos: true
        doc: frame byte 45 to the end, CRC32C(s) included"
cp /tmp/ermis2.orig.ksy ksy/ermis2.ksy
$KSC --target python --outdir satnogsdecoders/decoder ksy/ermis2.ksy && echo "original: $(timeout -s INT 240 $PY -m pytest -q -p no:cacheprovider tests/test_ermis2.py 2>&1 | tail -1)"
