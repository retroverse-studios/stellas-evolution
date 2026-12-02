# Stella Was Aware: 32K CDFJ (decisions #101, #102).
#   make          build every prototype and check each in the browser's emulator
#   make proto0   build one
# Needs dasm, arm-none-eabi-gcc and node (with `npm install` run once in
# site/player-src). The CDFJ driver is fetched into build/ on first use.

PROTOS := proto0

all: $(PROTOS:%=check-%)

$(PROTOS): %: build/%.bin

build/%.bin: src/%.asm src/arm/%.c src/arm/boot.S src/arm/arm.ld src/arm/cdfj.h src/cdfj.h src/vcs.h tools/build.sh
	sh tools/build.sh $*

# prototype 0: run with the stick held left half the time
check-proto0: build/proto0.bin
	node tools/run.mjs build/proto0.bin --frames 200 --tap left@60-140

clean:
	rm -f build/proto*

.PHONY: all clean $(PROTOS) $(PROTOS:%=check-%)
