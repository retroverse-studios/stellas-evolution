#!/bin/sh
# Builds build/NAME.bin from src/NAME.asm and src/arm/NAME.c:
#   1. assemble, for the labels the C code needs (build/NAME-labels.h)
#   2. compile and link the ARM code (build/NAME-arm.bin)
#   3. assemble again, with the ARM code in place
set -e
cd "$(dirname "$0")/.."
NAME=${1:?usage: tools/build.sh NAME}
DASM=${DASM:-dasm}
T=${ARM:-arm-none-eabi}
B=build
sh tools/get_driver.sh
[ -f $B/$NAME-arm.bin ] || : > $B/$NAME-arm.bin
[ -f src/arm/$NAME.c ] || { echo "no src/arm/$NAME.c" >&2; exit 1; }
asm() {
  $DASM src/$NAME.asm -Isrc -I$B -f3 -v0 -DARMCODE=1 \
    -s$B/$NAME.sym -l$B/$NAME.lst -o$B/$NAME.bin > $B/$NAME.dasm.txt || { cat $B/$NAME.dasm.txt; exit 1; }
}
asm
{ echo "// made by tools/build.sh from build/$NAME.sym; do not edit"
  awk '$1 ~ /^_/ {printf "#define %-24s 0x%s\n", $1, $2}' $B/$NAME.sym; } > $B/$NAME-labels.h
# -O2 for speed, with r8 to r11 kept out of use: otherwise GCC's Thumb
# prologues carry r11 in LR, which the emulators' ARM cores warn about
# (decision #105)
OPT=${OPT:--O2 -ffixed-r8 -ffixed-r9 -ffixed-r10 -ffixed-r11}
CFLAGS="-mcpu=arm7tdmi -mthumb $OPT -std=c11 -ffreestanding -fno-builtin \
  -fno-tree-loop-distribute-patterns -ffunction-sections -fdata-sections \
  -g -Wall -Wextra -Werror -Isrc/arm -I$B -include $NAME-labels.h"
$T-gcc $CFLAGS -c src/arm/boot.S -o $B/$NAME-boot.o
$T-gcc $CFLAGS -c src/arm/$NAME.c -o $B/$NAME-c.o
# a prototype that plays by the rules links them in (src/arm/rules.c)
EXTRA=
if grep -q '#include "rules.h"' src/arm/$NAME.c; then
  $T-gcc $CFLAGS -c src/arm/rules.c -o $B/$NAME-rules.o
  EXTRA=$B/$NAME-rules.o
fi
$T-gcc $CFLAGS -o $B/$NAME-arm.elf $B/$NAME-boot.o $B/$NAME-c.o $EXTRA \
  -T src/arm/arm.ld -nostartfiles -nostdlib -Wl,-Map=$B/$NAME-arm.map,--gc-sections -lgcc
if $T-nm $B/$NAME-arm.elf | grep -E '__aeabi|_from_thumb|_from_arm|memset|memcpy'; then
  echo "$NAME: a library helper was linked in (see above); the emulators run Thumb code only" >&2
  exit 1
fi
$T-objcopy -O binary $B/$NAME-arm.elf $B/$NAME-arm.bin
asm
grep -- '----' $B/$NAME.dasm.txt | sed "s/^ *---- */$NAME: /"
echo "$NAME: ARM code $(wc -c < $B/$NAME-arm.bin | tr -d ' ') bytes; build/$NAME.bin"
