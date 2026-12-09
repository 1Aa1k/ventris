#!/bin/bash
# Mutation check for ksy/bisonsatv2.ksy: each named field mis-read (wrong
# endianness, shifted a word, swapped with a neighbour, unmasked, wrong
# equation sign) must make tests/test_bisonsat.py fail. Runs in the
# run from the repo root:
#   bash telemetry/bisonsat_mutate.sh
cd "$(dirname "$0")/.." || exit 1
KSC=${KSC:-kaitai-struct-compiler}
PY=python3
K=ksy/bisonsatv2.ksy
cp $K /tmp/bisonsat.orig.ksy
run() {
  name=$1; old=$2; new=$3
  cp /tmp/bisonsat.orig.ksy $K
  OLD="$old" NEW="$new" python3 -c "
import os;p='$K';s=open(p).read();o=os.environ['OLD'].replace('\\\\n','\n')
assert s.count(o)==1,o;open(p,'w').write(s.replace(o,os.environ['NEW'].replace('\\\\n','\n')))" \
    || { echo "$name: pattern not found"; return; }
  $KSC --target python --outdir satnogsdecoders/decoder $K >/dev/null 2>&1 || { echo "$name: compile failed"; return; }
  timeout -s INT 120 $PY -m pytest -q -p no:cacheprovider tests/test_bisonsat.py > /tmp/bisonsat_mut.log 2>&1
  echo "$name: $(tail -1 /tmp/bisonsat_mut.log)"
}
run ticks_big_endian '- id: os_ticks\n        type: u4' '- id: os_ticks\n        type: u4be'
run rtc_binary_not_bcd 'value: ((rtc_second_raw & 0x7f) >> 4) * 10 + (rtc_second_raw & 0x0f)' 'value: rtc_second_raw & 0x3f'
run eps_shift_one_word '- id: unknown_43\n        size: 20' '- id: unknown_43\n        size: 22'
run panel_current_reads_temp 'value: y_plus_current_raw & 0x3ff' 'value: y_plus_temperature_raw & 0x3ff'
run panel_temp_reads_dead_word 'value: x_plus_temperature_raw & 0x3ff' 'value: x_plus_current_raw & 0x3ff'
run bat_v_reads_bat_t 'value: bat0_full_voltage_raw & 0x3ff' 'value: bat0_temperature_raw & 0x3ff'
run bat_t_reads_bat_v 'value: bat1_temperature_raw & 0x3ff' 'value: bat1_full_voltage_raw & 0x3ff'
run bat_v_unmasked 'value: bat1_full_voltage_raw & 0x3ff' 'value: bat1_full_voltage_raw'
run temp_equation_sign 'value: 110.338 - 0.163 * y_plus_temperature_adc' 'value: 110.338 + 0.163 * y_plus_temperature_adc'
cp /tmp/bisonsat.orig.ksy $K
$KSC --target python --outdir satnogsdecoders/decoder $K && echo "original: $(timeout -s INT 120 $PY -m pytest -q -p no:cacheprovider tests/test_bisonsat.py 2>&1 | tail -1)"
