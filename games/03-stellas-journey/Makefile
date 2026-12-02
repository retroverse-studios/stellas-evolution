ROM := build/proto1.bin
ROM2 := build/proto2.bin
ROM3 := build/proto3.bin
ROM4 := build/proto4.bin
GAME := build/journey.bin
# the game's rooms, in order (tools/genroom.py has what each one is)
WORLD := bigger second three stutter half headroom gate_a gate_b edges_a edges_b question_a question_b cost_a cost_b three_alone

all: $(GAME) checkgame $(ROM) check $(ROM2) check2 $(ROM3) check3 $(ROM4) check4

# THE GAME (src/journey.asm), on the prototypes' engine. Its rooms'
# pictures go to the drawing banks, 2 and 3 (world2.inc, world3.inc),
# their physics tables to the rules banks, 1 and 4 (worldp.inc,
# worldp4.inc: half the rooms each), and what bank 0 reads to world.inc.
WORLDINC := src/world.inc src/worldp.inc src/worldp4.inc src/world2.inc src/world3.inc
$(WORLDINC): tools/genroom.py src/journey.asm
	python3 tools/genroom.py src/journey.asm src/world.inc src/worldp.inc --world $(WORLD) --pack --banks src/world2.inc src/world3.inc --rules src/worldp4.inc

# The narration (tools/genstory.py): its pages, into the story banks
# 5 to 7, and which page each room's begins on, for bank 0.
STORYINC := src/story.inc src/story5.inc src/story6.inc src/story7.inc src/storyat.inc src/titleword.inc
$(STORYINC): tools/genstory.py Makefile
	python3 tools/genstory.py src/story.inc src/storyat.inc $(WORLD)

$(GAME): src/journey.asm src/sound.asm src/menu.asm src/closing.asm src/title.asm $(WORLDINC) $(STORYINC) src/vcs.h
	@mkdir -p build
	cd src && dasm journey.asm -f3 -v0 -o../$(GAME) -l../build/journey.lst -s../build/journey.sym
	@size=$$(wc -c < $(GAME)); \
	if [ $$size -ne 32768 ]; then \
		echo "ERROR: ROM is $$size bytes, expected 32768 (F4 = 8 x 4K)"; \
		rm -f $(GAME); exit 1; \
	fi

# The game's checks: the opening, the cast, a route that finishes
# every room played in the cartridge, and a soak. The build fails if a
# room's route does not end with everyone home.
checkgame: $(GAME)
	python3 tools/check_journey.py $(GAME) build/journey.sym

# Find a route through every room again (tools/solve.py), and keep
# them in tools/routes.json for `checkgame` to play. Needed after a
# room or the rules change; not part of `make`, which only replays.
routes: $(GAME)
	python3 tools/solve.py $(GAME) build/journey.sym

# The obvious dead ends: places one character can get to alone that
# nobody can get it back from. Minutes a room.
deadends: $(GAME)
	python3 tools/solve.py $(GAME) build/journey.sym --dead

# A room that teaches a move should not be finishable without it:
# each room is tried without what tools/genroom.py says it needs. A
# few minutes.
lessons: $(GAME)
	python3 tools/solve.py $(GAME) build/journey.sym --lessons $(WORLD)

# A room's route as build/roomN.gif, to watch: make film ROOM=3
film: $(GAME)
	python3 tools/solve.py $(GAME) build/journey.sym --film $(ROOM)

# The narration's words, page by page, as the game sets them (to read
# and rewrite them in tools/genstory.py)
story:
	python3 tools/genstory.py --show

# The solver's own check: a test cartridge with a pit nobody can climb
# out of, which it must report, and report nothing else.
checksolver:
	python3 tools/check_solver.py

run: $(GAME)
	stella $(GAME)

# Prototype 1, the tall room (decision #61). The room's playfield and
# boxes are generated from one list of boxes (tools/genroom.py), which
# fails the build if anything drawn is not solid.
src/room1.inc: tools/genroom.py src/proto1.asm
	python3 tools/genroom.py src/proto1.asm src/room1.inc climb

$(ROM): src/proto1.asm src/room1.inc src/vcs.h
	@mkdir -p build
	cd src && dasm proto1.asm -f3 -v0 -o../$(ROM) -l../build/proto1.lst -s../build/proto1.sym
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 16384 ]; then \
		echo "ERROR: ROM is $$size bytes, expected 16384 (F6 = 4 x 4K)"; \
		rm -f $(ROM); exit 1; \
	fi

# Run the ROM headlessly (tools/check_proto1.py): every frame 262 lines,
# no drawn line past its 76 cycles, the stack clear of the variables,
# the view following the held character, and every character drawn
# where it stands, checked on pictures replayed from the TIA writes.
check: $(ROM)
	python3 tools/check_proto1.py $(ROM) build/proto1.sym

# Prototype 2, through the static (decision #63): prototype 1's room
# with a band of corruption across it, which only Flicker's stack
# passes. Four versions of the playfield, differing only in the static.
src/room2.inc: tools/genroom.py src/proto2.asm
	python3 tools/genroom.py src/proto2.asm src/room2.inc static

$(ROM2): src/proto2.asm src/room2.inc src/vcs.h
	@mkdir -p build
	cd src && dasm proto2.asm -f3 -v0 -o../$(ROM2) -l../build/proto2.lst -s../build/proto2.sym
	@size=$$(wc -c < $(ROM2)); \
	if [ $$size -ne 16384 ]; then \
		echo "ERROR: ROM is $$size bytes, expected 16384 (F6 = 4 x 4K)"; \
		rm -f $(ROM2); exit 1; \
	fi

# Prototype 2 gets prototype 1's checks (timing, the stack, the view,
# every character drawn exactly) and its own: the static, riding,
# stacks that move as one, jumping off. Not the stack-alignment check:
# prototype 2 has the landing bug decision #66 found, and is kept as
# it was. Prototype 3 fixes it and runs the check.
check2: $(ROM2)
	python3 tools/check_proto1.py $(ROM2) build/proto2.sym --quiet
	python3 tools/check_proto2.py $(ROM2) build/proto2.sym --no-align

# Prototype 3, bodies that block: prototype 2 with friends solid
# sideways, in prototype 2's room. Its rules run in bank 1, so the
# room comes in two halves: what the drawing reads, and what physics
# reads.
src/room3.inc src/room3p.inc: tools/genroom.py src/proto3.asm
	python3 tools/genroom.py src/proto3.asm src/room3.inc static --split src/room3p.inc

$(ROM3): src/proto3.asm src/room3.inc src/room3p.inc src/vcs.h
	@mkdir -p build
	cd src && dasm proto3.asm -f3 -v0 -o../$(ROM3) -l../build/proto3.lst -s../build/proto3.sym
	@size=$$(wc -c < $(ROM3)); \
	if [ $$size -ne 16384 ]; then \
		echo "ERROR: ROM is $$size bytes, expected 16384 (F6 = 4 x 4K)"; \
		rm -f $(ROM3); exit 1; \
	fi

# Prototype 3 gets every earlier check, and its own: walking into a
# friend, walking apart, a stack walking into someone.
check3: $(ROM3)
	python3 tools/check_proto1.py $(ROM3) build/proto3.sym --quiet
	python3 tools/check_proto2.py $(ROM3) build/proto3.sym --quiet
	python3 tools/check_proto3.py $(ROM3) build/proto3.sym

# Prototype 4, a gate and a switch: prototype 3 in two rooms. The
# rooms' drawing tables go to bank 0 and their physics tables to bank 1.
src/world4.inc src/world4p.inc: tools/genroom.py src/proto4.asm
	python3 tools/genroom.py src/proto4.asm src/world4.inc src/world4p.inc --world gated beyond

$(ROM4): src/proto4.asm src/world4.inc src/world4p.inc src/vcs.h
	@mkdir -p build
	cd src && dasm proto4.asm -f3 -v0 -o../$(ROM4) -l../build/proto4.lst -s../build/proto4.sym
	@size=$$(wc -c < $(ROM4)); \
	if [ $$size -ne 16384 ]; then \
		echo "ERROR: ROM is $$size bytes, expected 16384 (F6 = 4 x 4K)"; \
		rm -f $(ROM4); exit 1; \
	fi

# Prototype 4 gets every earlier check (a character in the other room
# is not drawn, and the checks know it), and its own: the gate shut and
# open, the switches, going through and coming back, and a soak across
# both rooms.
check4: $(ROM4)
	python3 tools/check_proto1.py $(ROM4) build/proto4.sym --quiet
	python3 tools/check_proto2.py $(ROM4) build/proto4.sym --quiet
	python3 tools/check_proto3.py $(ROM4) build/proto4.sym --quiet
	python3 tools/check_proto4.py $(ROM4) build/proto4.sym

# Pictures of the prototype, from the ROM's own TIA writes.
pictures: $(ROM)
	python3 tools/picture.py $(ROM) build/proto1.sym build/pictures

# The manual's pictures (manual/pictures), real frames of the game drawn
# by tools/manual_pictures.py: the title and its four games, the
# choices, a page of the story, the opening, each stage's start and
# homes (its route played in the cartridge), the world turned over and
# the closing screen. About a minute and a half. Needs Pillow. Not part
# of `make`: a picture changes only when the game does.
manual: $(GAME)
	python3 tools/manual_pictures.py $(GAME) build/journey.sym manual/pictures

room:
	python3 tools/genroom.py src/proto1.asm src/room1.inc climb --show
	python3 tools/genroom.py src/proto2.asm src/room2.inc static --show
	python3 tools/genroom.py src/proto4.asm src/world4.inc src/world4p.inc --world gated beyond --show

.PHONY: all checkgame routes deadends lessons film story checksolver run check check2 check3 check4 pictures manual room
