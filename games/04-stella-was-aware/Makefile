# Stella Was Aware: 32K CDFJ (decisions #101, #102, #105).
#   make          build every ROM and run its checks
#   make proto1   build one
# Needs dasm, arm-none-eabi-gcc, node (with `npm install` run once in
# site/player-src) and python3. The CDFJ driver is fetched into build/ on
# first use.

ROMS := proto0 cal proto1 proto3

all: check-proto0 check-cal check-proto1 check-proto3 check-rules

$(ROMS): %: build/%.bin

KERNEL := src/shell.asm src/kernel.asm src/arm/kernel.h
build/proto3.bin: src/arm/rules.c src/arm/rules.h

build/%.bin: src/%.asm src/arm/%.c src/arm/boot.S src/arm/arm.ld src/arm/cdfj.h src/cdfj.h src/vcs.h tools/build.sh $(KERNEL)
	sh tools/build.sh $*

# prototype 0: the pipeline, with the stick held left half the time
check-proto0: build/proto0.bin
	node tools/run.mjs build/proto0.bin --frames 200 --tap left@60-140

# the event kernel's calibration: where timed writes land
check-cal: build/cal.bin
	python3 tools/calibrate.py build/cal.bin

# prototype 1: four steady bodies
check-proto1: build/proto1.bin
	python3 tools/check_proto1.py build/proto1.bin build/proto1.sym

# the rules of movement, Game 3's ported to C (src/arm/rules.c): played
# against Game 3's ROM frame by frame, and compiled for the ARM
check-rules:
	python3 tools/check_rules.py

# prototype 3: a room whose down points at a wall, the four turned
check-proto3: build/proto3.bin
	python3 tools/check_proto3.py build/proto3.bin build/proto3.sym

clean:
	rm -f build/proto* build/cal*

.PHONY: all clean check-rules $(ROMS) $(addprefix check-,$(ROMS))
