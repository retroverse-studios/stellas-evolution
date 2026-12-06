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

// Which way down points. The rules never ask: they run as if down were
// down, and a room that falls another way is the same table seen through
// another frame ("gravity", below). grav, per character, is kept for the
// day some fall against their room (#103's split gravity); it is not
// read yet.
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
    // the walls: nobody's left edge goes below x_min, nor past x_max
    // less its width. They are the room's own (Game 3's rooms: 4 and
    // 156): a room with its floor on a wall has a floor as long as the
    // screen is high.
    uint8_t x_min, x_max;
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

// ---------------------------------------------------------------- gravity
//
// Down as a direction (#103, #110). The rules run in a frame where down
// is down: x runs along the floor in pixels, y toward the floor in du.
// What changes from room to room is how that frame lies on the screen:
//
//   RULES_GRAV_DOWN    the frame is the screen
//   RULES_GRAV_UP      the screen, top to bottom
//   RULES_GRAV_LEFT    a quarter turn: the left wall is the floor; the
//                      screen's top-to-bottom is the frame's
//                      left-to-right, and across the screen, right to
//                      left, is the frame's top-to-bottom
//   RULES_GRAV_RIGHT   the other quarter turn
//
// The units hold under a turn: a du is two pixels along gravity, and a
// pixel is one scanline along the floor. A character keeps its height
// and its width in every frame, and on screen it is simply turned:
// Stella standing on a wall is 18 pixels long and 8 lines thick. A room
// does not keep its size: one with its floor on a wall has a floor as
// long as the screen is high, and is 80 du high at most, so its walls
// are its own. The sky does not turn with a room: it stays at the top
// of the screen (#110).

// A room's extent on the screen: w pixels across, h scanlines down
typedef struct
{
    uint16_t w, h;
} rules_screen;

// A rectangle of the frame on the screen, and back: x, y, w and h as
// the rules have them (the left edge in pixels, the top in du, the
// width in pixels, the height in du); the screen's left and top, width
// in pixels and height in scanlines. Going to the screen and back
// drops a half-pixel (a du is two pixels). Each returns 1 if the
// rectangle lies whole in the screen (to) or came from it (from), else 0.
int rules_rect_to_screen(int grav, const rules_screen *s, uint8_t x, uint8_t y, uint8_t w, uint8_t h,
                         uint16_t *sx, uint16_t *sy, uint8_t *sw, uint8_t *sh);
int rules_rect_from_screen(int grav, const rules_screen *s, uint16_t sx, uint16_t sy, uint8_t sw,
                           uint8_t sh, uint8_t *x, uint8_t *y, uint8_t *w, uint8_t *h);

// The room turns over while it is played (#103's clock): the picture
// stays and down is the other way. The frame's y is mirrored within
// [y_top, y_bot] du, so leave y_top room for the tallest stack: what
// stood on the floor stands on the ceiling, if the room has one. A
// one-way ledge stays one-way in the new frame, which is the other way
// round on the screen: a room on the clock wants solids where it will
// be flipped. Homes, the switch and the gate mirror with the picture.
// The caller's: a home is a place to stand, and a room's homes may want
// to be its ceiling's (#25); dst may be src's twin in RAM.
void rules_flip_room(rules_room *dst, const rules_room *src, uint8_t y_top, uint8_t y_bot);

// The cast at the moment of the turn: where they were becomes where
// they are (to the half-pixel), a speed toward the old floor is a
// speed away from the new one, and nobody is on the ground or on
// anybody until the next frame puts them down. room is the flipped
// table. The stick and fire are the caller's, as ever.
void rules_flip_world(rules_world *w, const rules_room *room, uint8_t y_top, uint8_t y_bot);

#endif
