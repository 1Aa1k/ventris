#!/bin/bash
# Mutation check for ksy/csc1.ksy: each named field shifted or mis-read
# must make tests/test_csc1.py fail (the unknown tails are size-eos, so a
# 1-byte pad just shifts the field). Runs from the repo root.
cd "$(dirname "$0")/.." || exit 1
KSC=${KSC:-kaitai-struct-compiler}
PY=python3
cp ksy/csc1.ksy /tmp/csc1.orig.ksy
run() {
  name=$1; shift
  cp /tmp/csc1.orig.ksy ksy/csc1.ksy
  "$@"
  $KSC --target python --outdir satnogsdecoders/decoder ksy/csc1.ksy >/dev/null 2>&1 || { echo "$name: compile failed"; return; }
  $PY -m pytest -q -p no:cacheprovider tests/test_csc1.py > /tmp/mut.log 2>&1
  echo "$name: $(tail -1 /tmp/mut.log)"
}
run time_shift_1B python3 -c "
import re;p='ksy/csc1.ksy';s=open(p).read()
s=s.replace('      - id: unknown_22\n        size: 13','      - id: unknown_22\n        size: 12')
s=s.replace('      - id: unknown_43\n        size: 1','      - id: unknown_43\n        size: 2');open(p,'w').write(s)"
run ticks_big_endian2 python3 -c "
p='ksy/csc1.ksy';s=open(p).read()
s=s.replace('      - id: ticks_10s\n        type: u4','      - id: ticks_10s\n        type: u4be');open(p,'w').write(s)"
run ticks_shift_1B python3 -c "
p='ksy/csc1.ksy';s=open(p).read()
s=s.replace('      - id: ticks_10s\n        type: u4','      - id: pad\n        size: 1\n      - id: ticks_10s\n        type: u4')
s=s.replace('      - id: unknown_22\n        size: 13','      - id: unknown_22\n        size: 12');open(p,'w').write(s)"
run mag_a_shift_1B python3 -c "
p='ksy/csc1.ksy';s=open(p).read()
s=s.replace('      - id: magnetic_field_a_x_t','      - id: pad\n        size: 1\n      - id: magnetic_field_a_x_t')
open(p,'w').write(s)"
run mag_b_shift_1B python3 -c "
p='ksy/csc1.ksy';s=open(p).read()
s=s.replace('      - id: magnetic_field_b_x_t','      - id: pad\n        size: 1\n      - id: magnetic_field_b_x_t')
open(p,'w').write(s)"
run mag_b_big_endian python3 -c "
p='ksy/csc1.ksy';s=open(p).read()
for a in 'xyz': s=s.replace('      - id: magnetic_field_b_%s_t\n        type: f4' % a,'      - id: magnetic_field_b_%s_t\n        type: f4be' % a)
open(p,'w').write(s)"
cp /tmp/csc1.orig.ksy ksy/csc1.ksy
$KSC --target python --outdir satnogsdecoders/decoder ksy/csc1.ksy && echo "original: $($PY -m pytest -q -p no:cacheprovider tests/test_csc1.py 2>&1 | tail -1)"
