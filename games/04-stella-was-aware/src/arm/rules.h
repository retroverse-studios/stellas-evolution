// Stella Was Aware: the rules of movement, ported from Game 3.
//
// Game 3 (games/03-stellas-journey/src/journey.asm, the RULESBANK
// macro and bank 3's MarkLamps) runs these rules in overscan on the
// 6507. Here they are portable C, for the ARM: the same order, the same
// 8-bit sums and the same tests, so that a frame here is the ROM's frame
// to the byte. tools/check_rules.py proves it against the ROM, frame by
// frame.
//
// One room only. Going through a gate, handing over to someone in the
// other room, and the next room after the glow are noticed (rules_frame
// returns a job) but not done: the room is the caller's business.
// One player only: the second player's turns (decision #93) are left out.
//
// Units, as in Game 3: x in pixels (the left edge), y in du (a double
// scanline, the top edge, 0 at the top of the room and growing down)
// with 8 bits of fraction, and velocity in du a frame, 8.8 and signed.

#ifndef RULES_H
#define RULES_H

#include <stdint.h>

enum { RULES_STELLA, RULES_ALEX, RULES_MARCUS, RULES_FLICKER, RULES_CAST };

#define RULES_NOBODY 0xFF       // on_head: standing on nobody

// The stick and the button, a bit each (pressed is 1)
#define RULES_LEFT 0x01
#define RULES_RIGHT 0x02
#define RULES_DOWN 0x04
#define RULES_UP 0x08
#define RULES_FIRE 0x10

// What rules_frame asks of the caller: nothing, or a room change, which
// the rules leave undone. The frame that asks has done no physics.
enum
{
    RULES_JOB_NONE,
    RULES_JOB_GATE,             // through the gate, or held someone in the other room
    RULES_JOB_NEXT,             // the room is finished and its glow is over
};

// Which way a character falls. Only DOWN is done so far: the rest are
// kept, so that later work can turn the fall axis per character (see
// "the fall axis" in rules.c).
enum { RULES_GRAV_DOWN, RULES_GRAV_UP, RULES_GRAV_LEFT, RULES_GRAV_RIGHT };

#define RULES_MAX_BOXES 40
#define RULES_MAX_SOLIDS 8
#define RULES_BANDS 32

// A room as the rules see it. It is never written, so on the ARM it can
// live in flash (a const table) and cost the RAM nothing.
typedef struct
{
    // Boxes in order of top. A one-way ledge has bot == top; a solid
    // box is listed in solids as well.
    uint8_t top[RULES_MAX_BOXES], bot[RULES_MAX_BOXES];
    uint8_t left[RULES_MAX_BOXES], right[RULES_MAX_BOXES];  // [left, right)
    // band_start[b]: the first box whose top is in band b (8 du) or
    // below; band_start[32] is the number of boxes
    uint8_t band_start[RULES_BANDS + 1];
    uint8_t solids[RULES_MAX_SOLIDS + 1];   // box numbers, then 0xFF
    // the highest solid top and lowest solid bottom of the whole game:
    // anyone wholly above or below them skips the solids (Game 3's
    // SOLID_TOP and SOLID_BOT)
    uint8_t solid_top, solid_bot;
    // the static: one box, [cor_l, cor_r) by [cor_top, cor_bot)
    uint8_t has_static, cor_top, cor_bot, cor_l, cor_r;
    // each character's home: the y it stands at and the ledge's left
    // and right (0, 0, 0 for none)
    uint8_t home_y[RULES_CAST], home_l[RULES_CAST], home_r[RULES_CAST];
    // the switch: the y feet stand at on it, its left and right, and 1
    // if only Flicker can hold it down (sw_top 0: no switch)
    uint8_t sw_top, sw_l, sw_r, sw_flick;
    uint8_t done_mask;          // who must be home for the room to be done
    uint8_t gate_side;          // 1 the gate is on the right, 0 on the left
    uint8_t gate_top;           // the gate's top: all who go through are below it
} rules_room;

// Everything the rules keep from one frame to the next.
typedef struct
{
    const rules_room *room;
    int16_t vy[RULES_CAST];         // 8.8, down is positive
    uint8_t x[RULES_CAST];
    uint8_t y[RULES_CAST], ylo[RULES_CAST];     // 8.8
    uint8_t on_ground[RULES_CAST];
    uint8_t face[RULES_CAST];       // 0 left, 1 right
    uint8_t on_head[RULES_CAST];    // whose head each stands on, or RULES_NOBODY
    uint8_t heads[RULES_CAST];      // on_head as the stack was last worked out
    uint8_t check_x[RULES_CAST];    // where the static sends each back to:
    uint8_t check_y[RULES_CAST];    // its last home stood on, or its start
    uint8_t grav[RULES_CAST];       // which way each falls (RULES_GRAV_DOWN only)
    uint8_t active;                 // the held character
    uint8_t fire_prev;              // 0x80: fire let go since its last press
    uint8_t frame;                  // counts frames, from 0 after 255
    uint8_t moved;                  // a bit each: moved by the stick or the static
    uint8_t fused;                  // a bit each: in Flicker's stack
    uint8_t froot;                  // the bottom of Flicker's stack
    uint8_t home_mask;              // a bit each: standing home
    uint8_t on_sw;                  // a bit each: standing on the switch
    uint8_t here;                   // a bit each: in this room
    uint8_t cast;                   // a bit each: in the cast
    uint8_t back_n;                 // times the static has sent someone back
    uint8_t done;                   // frames of glow left, once all are home
} rules_world;

// Empties the world, points it at a room, and stands nobody on anybody
// with Flicker a stack of one. The caller places the cast.
void rules_init(rules_world *w, const rules_room *room);

// One frame: the stick and fire (RULES_ bits). Returns a RULES_JOB_.
int rules_frame(rules_world *w, int input);

#endif
