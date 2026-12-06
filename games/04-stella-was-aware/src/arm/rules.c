// Stella Was Aware: the rules of movement, ported from Game 3's 6502.
//
// Each function here is a routine of games/03-stellas-journey/src/
// journey.asm, named in its comment, in the same order and with the
// same 8-bit sums: a sum the ROM lets wrap past 255 wraps here too, and
// every comparison is the ROM's, unsigned unless it says otherwise. A
// rule that looks odd is the ROM's own: tools/check_rules.py plays the
// ROM and this side by side and fails on the first byte that differs.
//
// For the ARM build (-ffreestanding -nostdlib): no division, no library
// calls, no initialised variables that are not const.
//
// The last section is Game 4's own, not the ROM's: down as a direction
// around rules that never ask (#110).

#include "rules.h"

typedef uint8_t u8;
typedef uint16_t u16;

#define GRAV_LO 0x30            // gravity: 0.1875 du a frame, each frame
#define MAX_FALL 0x0300         // the fastest fall: 3 du a frame
#define DONE_T 95               // frames of glow when everyone is home
#define BIT(c) ((u8)(1u << (c)))

static const u8 HEIGHT[RULES_CAST] = {9, 3, 6, 4};             // du
static const u8 WIDTH[RULES_CAST] = {8, 16, 8, 6};             // pixels
// a walk is SPEED px a frame, and a pixel more on odd frames for those
// with SPEED_HALF: Marcus and Flicker walk 1.5
static const u8 SPEED[RULES_CAST] = {1, 2, 1, 1};
static const u8 SPEED_HALF[RULES_CAST] = {0, 0, 1, 1};
// a jump's first speed: Stella rises 21 du, Alex 10, Marcus and Flicker 16
static const int16_t JUMP_VY[RULES_CAST] = {-0x2E0, -0x1F0, -0x280, -0x280};

// the walls are the room's own (rules.h): nobody's left edge goes
// below the left one, nor past the right one less its width
static u8 max_x(const rules_world *w, int c)
{
    return (u8)(w->room->x_max - WIDTH[c]);
}

// the heights of everyone in a mask, as a stack stands (StackHTbl)
static u8 stack_h(unsigned mask)
{
    u8 h = 0;
    for (int c = 0; c < RULES_CAST; c++)
        if (mask & BIT(c))
            h = (u8)(h + HEIGHT[c]);
    return h;
}

// side by side with box b: some of c's width is over it (OverBox)
static int over_box(const rules_world *w, int c, int b)
{
    const rules_room *r = w->room;
    return w->x[c] < r->right[b] && (u8)(w->x[c] + WIDTH[c]) > r->left[b];
}

// ---------------------------------------------------------------- walking

// WalkSpeed: this frame's step. A stack walks at its bottom's pace.
static u8 walk_speed(const rules_world *w, int c)
{
    return (u8)(SPEED[c] + (w->frame & SPEED_HALF[c] & 1));
}

// ClampBoxes: a solid box in the way stops a walk at its edge. nx is
// where c would be; right is the way it walks.
static u8 clamp_boxes(const rules_world *w, int c, u8 nx, int right)
{
    const rules_room *r = w->room;
    u8 cy = w->y[c];
    if (cy >= r->solid_bot)
        return nx;              // below every solid
    u8 cyh = (u8)(cy + HEIGHT[c]);
    if (cyh <= r->solid_top)
        return nx;              // above every solid
    for (const u8 *s = r->solids; *s != 255; s++)
    {
        int b = *s;
        if (r->top[b] >= cyh || r->bot[b] <= cy)
            continue;           // not level with c
        if (nx >= r->right[b] || (u8)(nx + WIDTH[c]) <= r->left[b])
            continue;           // not in the way
        nx = right ? (u8)(r->left[b] - WIDTH[c]) : r->right[b];
    }
    return nx;
}

// TryStep: how much of a step (signed, in a byte) c can take alone:
// walls and solids stop it, and the answer is never past the step or
// behind it.
static u8 try_step(const rules_world *w, int c, u8 step)
{
    u8 nx = clamp_boxes(w, c, (u8)(w->x[c] + step), !(step & 0x80));
    u8 wall = max_x(w, c);
    if (nx < w->room->x_min)
        nx = w->room->x_min;
    if (nx >= wall)
        nx = wall;
    u8 got = (u8)(nx - w->x[c]);
    if (!(step & 0x80))
    {
        if (got & 0x80)
            return 0;
        return got < step ? got : step;
    }
    if (!(got & 0x80))
        return 0;
    return got >= step ? got : step;    // both below 0: the nearer
}

// Pair: c walks, o is a friend. If o is ahead, nearer than the step and
// level with c, the step goes no further than the gap. Nobody pushes
// (Game 3's decision #53), and two who overlap can walk apart.
static u8 pair(const rules_world *w, int c, int o, u8 step)
{
    u8 gap;
    if (!(step & 0x80))
    {
        u8 edge = (u8)(w->x[c] + WIDTH[c]);
        if (w->x[o] < edge)
            return step;        // behind, or overlapping
        gap = (u8)(w->x[o] - edge);
        if (gap >= step)
            return step;
    }
    else
    {
        u8 edge = (u8)(w->x[o] + WIDTH[o]);
        if (w->x[c] < edge)
            return step;
        gap = (u8)(w->x[c] - edge);
        if (gap + step >= 0x100)
            return step;        // the gap is at least the step
        gap = (u8)(0 - gap);
    }
    if (w->y[o] >= (u8)(w->y[c] + HEIGHT[c]))
        return step;            // its top at or below c's feet
    if ((u8)(w->y[o] + HEIGHT[o]) <= w->y[c])
        return step;            // its feet at or above c's top
    return gap;
}

// BlockStep: c walks alone (mine is c's bit) or is the bottom of a stack
// (mine is the stack): friends outside it stop the step at their edge.
// A stack is first tried whole, from its bottom's feet up by the sum of
// its heights, so a friend above or below all of it costs one test.
static u8 block_step(const rules_world *w, int c, unsigned mine, u8 step)
{
    if (mine == BIT(c))
    {
        for (int o = RULES_CAST - 1; o >= 0; o--)
            if (!(mine & BIT(o)))
                step = pair(w, c, o, step);
        return step;
    }
    u8 cyh = (u8)(w->y[c] + HEIGHT[c]);
    u8 cy = (u8)(cyh - stack_h(mine));
    for (int o = RULES_CAST - 1; o >= 0; o--)
    {
        if (mine & BIT(o))
            continue;
        if (w->y[o] >= cyh || (u8)(w->y[o] + HEIGHT[o]) <= cy)
            continue;           // above or below the whole stack
        for (int m = RULES_CAST - 1; m >= 0; m--)
            if (mine & BIT(m))
                step = pair(w, m, o, step);
    }
    return step;
}

// GateCheck: the gate is held open. If the stick points at the gate's
// edge, one of them stands against it and all of them are below the
// gate's top, they go through (a room change, left to the caller).
static int gate_check(const rules_world *w, int c, unsigned mine, int input)
{
    const rules_room *r = w->room;
    if (!(input & (r->gate_side ? RULES_RIGHT : RULES_LEFT)))
        return 0;
    if ((u8)(w->y[c] + HEIGHT[c] - stack_h(mine)) < r->gate_top)
        return 0;
    for (int m = RULES_CAST - 1; m >= 0; m--)
        if ((mine & BIT(m)) && w->x[m] == (r->gate_side ? max_x(w, m) : r->x_min))
            return 1;
    return 0;
}

// ReadInput's stack walk: Flicker's stack moves as one, as far as every
// one of it can go. A stack moves 2 px at most, so all that matters is
// the gap to the nearest edge ahead of each member.
static int stack_walk(rules_world *w, u8 step, int input)
{
    const rules_room *r = w->room;
    for (int c = RULES_CAST - 1; c >= 0; c--)
    {
        if (!(w->fused & BIT(c)))
            continue;
        if (step & 0x80)
        {
            u8 room = (u8)(r->x_min - w->x[c]); // never above 0
            if (room == 0)
                goto gate;      // against the wall: nobody moves
            if (room >= step)
                step = room;
        }
        else
        {
            u8 room = (u8)(max_x(w, c) - w->x[c]);
            if (room < step)
                step = room;
        }
        u8 cy = w->y[c];
        if (cy >= r->solid_bot)
            continue;
        u8 cyh = (u8)(cy + HEIGHT[c]);
        if (cyh <= r->solid_top)
            continue;
        for (const u8 *s = r->solids; *s != 255; s++)
        {
            int b = *s;
            if (r->top[b] >= cyh || r->bot[b] <= cy)
                continue;
            if (step & 0x80)
            {
                if (w->x[c] < r->right[b])
                    continue;   // not to the left
                u8 gap = (u8)(w->x[c] - r->right[b]);
                if ((u8)(0 - step) <= gap)
                    continue;
                step = (u8)(0 - gap);
            }
            else
            {
                u8 edge = (u8)(w->x[c] + WIDTH[c]);
                if (r->left[b] < edge)
                    continue;   // not to the right
                u8 gap = (u8)(r->left[b] - edge);
                if (gap >= step)
                    continue;
                step = gap;
            }
        }
    }
    if (w->fused != 0x0F)       // friends outside the stack stop it too
        step = block_step(w, w->froot, w->fused, step);
    if (step)
    {
        for (int c = RULES_CAST - 1; c >= 0; c--)
            if (w->fused & BIT(c))
                w->x[c] = (u8)(w->x[c] + step);
        w->moved |= w->fused;
    }
gate:
    if (w->on_sw && gate_check(w, w->froot, w->fused, input))
        return RULES_JOB_GATE;
    return RULES_JOB_NONE;
}

// ReadInput's walk: the held character, or the bottom of Flicker's
// stack if it is in it, at the walker's pace. Right wins over left.
static int walk(rules_world *w, int input)
{
    int a = w->active;
    int walker = (w->fused & BIT(a)) ? w->froot : a;
    u8 step = 0;
    if (input & RULES_LEFT)
    {
        step = (u8)(0 - walk_speed(w, walker));
        w->face[a] = 0;
    }
    if (input & RULES_RIGHT)
    {
        step = walk_speed(w, walker);
        w->face[a] = 1;
    }
    if (!step)
        return RULES_JOB_NONE;
    if (w->fused & BIT(a))
        return stack_walk(w, step, input);
    step = try_step(w, a, step);            // as far as it can go alone
    step = block_step(w, a, BIT(a), step);  // and no further than a friend
    w->x[a] = (u8)(w->x[a] + step);
    w->moved |= BIT(a);
    if (w->on_sw && gate_check(w, a, BIT(a), input))
        return RULES_JOB_GATE;
    return RULES_JOB_NONE;
}

// ---------------------------------------------------------------- stacks

// Riders: anyone standing on a member of Flicker's stack is in it, up a
// tower, pass by pass until a pass adds nobody.
static void riders(rules_world *w)
{
    u8 was;
    do
    {
        was = w->fused;
        for (int c = RULES_CAST - 1; c >= 0; c--)
        {
            u8 o = w->on_head[c];
            if (!(o & 0x80) && (w->fused & BIT(o)))
                w->fused |= BIT(c);
        }
    } while (w->fused != was);
}

// from c down the heads it stands on to the bottom, cut at four steps
// so that a loop (two each on the other) can never hang
static int bottom_of(const rules_world *w, int c)
{
    for (int n = RULES_CAST; n; n--)
    {
        u8 o = w->on_head[c];
        if (o & 0x80)
            break;
        c = o;
    }
    return c;
}

// FindStacks: the bottom of Flicker's stack, and who is in it: everyone
// whose walk down ends where Flicker's does.
static void find_stacks(rules_world *w)
{
    u8 all = 0xFF;
    for (int c = RULES_CAST - 1; c >= 0; c--)
    {
        w->heads[c] = w->on_head[c];
        all &= w->on_head[c];
    }
    if (all == 0xFF)
    {
        w->froot = RULES_FLICKER;   // nobody on anybody: Flicker alone
        w->fused = BIT(RULES_FLICKER);
        return;
    }
    w->froot = (u8)bottom_of(w, RULES_FLICKER);
    w->fused = 0;
    for (int c = RULES_CAST - 1; c >= 0; c--)
        if (bottom_of(w, c) == w->froot)
            w->fused |= BIT(c);
}

// NewStacks: Flicker's stack kept up to date when footings change. One
// of its own members' footing changed: the full search. Someone landed
// on a member: it joins, with anyone on it. Anything else is noted.
static void new_stacks(rules_world *w)
{
    for (int c = RULES_CAST - 1; c >= 0; c--)
    {
        u8 o = w->on_head[c];
        if (o == w->heads[c])
            continue;
        if (w->fused & BIT(c))
        {
            find_stacks(w);
            return;
        }
        if (!(o & 0x80) && (w->fused & BIT(o)))
        {
            w->fused |= BIT(c);
            riders(w);
        }
        w->heads[c] = o;
    }
}

// StackFollow: the carried move up or down by as much as the bottom
// did, and stand when it stands. Anyone who landed on the stack this
// frame landed where it was, so joins it first and moves with it.
static void stack_follow(rules_world *w, u8 y0, u8 g0)
{
    int root = w->froot;
    if (w->y[root] == y0 && w->on_ground[root] == g0)
        return;                 // walking on the level, or standing
    u8 was = w->fused;
    riders(w);
    u8 joined = (u8)(w->fused ^ was);
    for (int c = 0; c < RULES_CAST; c++)
        if (joined & BIT(c))
            w->heads[c] = w->on_head[c];    // as NewStacks would note it
    u8 g = w->on_ground[root];
    u8 dy = (u8)(w->y[root] - y0);
    for (int c = RULES_CAST - 1; c >= 0; c--)
    {
        if (c == root || !(w->fused & BIT(c)))
            continue;
        w->on_ground[c] = g;
        w->y[c] = (u8)(w->y[c] + dy);
    }
}

// ---------------------------------------------------------------- the static

// TouchOne: if c touches the static, back to its last lamp, standing.
static void touch_one(rules_world *w, int c)
{
    const rules_room *r = w->room;
    if (w->y[c] >= r->cor_bot || (u8)(w->y[c] + HEIGHT[c]) <= r->cor_top)
        return;
    if (w->x[c] >= r->cor_r || (u8)(w->x[c] + WIDTH[c]) <= r->cor_l)
        return;
    w->x[c] = w->check_x[c];
    w->y[c] = w->check_y[c];
    w->ylo[c] = 0;
    w->vy[c] = 0;
    w->on_ground[c] = 1;
    w->on_head[c] = RULES_NOBODY;
    w->moved |= BIT(c);
    w->back_n++;
}

// TouchStatic: Flicker's stack phases through the static; anyone else
// in it goes back.
static void touch_static(rules_world *w)
{
    if (!w->room->has_static)
        return;
    for (int c = RULES_CAST - 1; c >= 0; c--)
        if (!(w->fused & BIT(c)))
            touch_one(w, c);
}

// ---------------------------------------------------------------- the buttons

// ReadInput's down and fire: the next one in the cast. One in the other
// room takes the view there, which is a room change.
static int hand_over(rules_world *w)
{
    int c = w->active;
    do
        c = (c + 1) & (RULES_CAST - 1);
    while (!(w->cast & BIT(c)));
    w->active = (u8)c;
    return (w->here & BIT(c)) ? RULES_JOB_NONE : RULES_JOB_GATE;
}

// ReadInput's fire: a fresh press jumps, or with down hands over. In
// Flicker's stack the stack is one body: fire jumps it from its bottom,
// whoever pressed it, and only the top can leave, jumping off alone.
static int button(rules_world *w, int input)
{
    int a = w->active;
    if (!(input & RULES_FIRE))
    {
        w->fire_prev = 0x80;
        return RULES_JOB_NONE;
    }
    if (!(w->fire_prev & 0x80))
        return RULES_JOB_NONE;  // still held from the last press
    w->fire_prev = 0;
    if (input & RULES_DOWN)
        return hand_over(w);
    if (!w->on_ground[a])
        return RULES_JOB_NONE;
    int c = a;
    if (w->fused & BIT(a))
    {
        int top = !(w->on_head[a] & 0x80);     // the bottom is not the top
        for (int o = RULES_CAST - 1; o >= 0; o--)
            if (w->on_head[o] == a)
                top = 0;        // someone stands on it
        if (!top)
            c = w->froot;
        else
        {
            // off the stack at once, so it no longer phases: if it is
            // in the static it goes back now, before the jump can carry
            // it clear, and does not jump
            w->on_head[a] = RULES_NOBODY;
            find_stacks(w);
            if (w->room->has_static)
            {
                u8 n = w->back_n;
                touch_one(w, a);
                if (w->back_n != n)
                    return RULES_JOB_NONE;
            }
        }
    }
    w->vy[c] = JUMP_VY[c];
    w->on_ground[c] = 0;
    return RULES_JOB_NONE;
}

// ReadInput: the held character walks, jumps, or hands over. A fresh
// press of fire (not with down) by one in Flicker's stack skips the
// walk: a jump lifts the whole stack, or the top off it.
static int read_input(rules_world *w, int input)
{
    int fresh = (input & RULES_FIRE) && (w->fire_prev & 0x80);
    if (!(fresh && !(input & RULES_DOWN) && (w->fused & BIT(w->active))))
    {
        int job = walk(w, input);
        if (job)
            return job;
    }
    return button(w, input);
}

// ---------------------------------------------------------------- physics
//
// The fall axis. Everything below falls down the frame: y grows, a
// landing is on a box's top or a head, a bump is a solid's bottom. That
// is all there is to it. The rules never learn which way the frame lies
// on the screen: a room that falls another way is the same table seen
// through another frame (gravity, at the end of this file). grav is
// kept per character for the day some fall against their room, which
// is a change here and not a frame (#103's split gravity); it is not
// read.

// gravity, then the move, for each of a frame's steps: velocity first,
// so a step from standing still moves already (vy += g; y += vy)
static void fall(rules_world *w, int c, int steps)
{
    while (steps--)
    {
        uint16_t v = (uint16_t)(w->vy[c] + GRAV_LO);
        if (!(v & 0x8000) && v >= MAX_FALL)
            v = MAX_FALL;
        w->vy[c] = (int16_t)v;
        uint32_t sum = (uint32_t)((w->y[c] << 8) | w->ylo[c]) + v;
        if ((v & 0x8000) && !(sum & 0x10000))
        {
            w->y[c] = 0;        // rose past the room's top: stop there
            w->ylo[c] = 0;
            w->vy[c] = 0;
        }
        else
        {
            w->y[c] = (u8)(sum >> 8);
            w->ylo[c] = (u8)sum;
        }
    }
}

// falling: the first box top the feet reached since prev_feet, then any
// friend's head between where the feet were and there (the highest
// wins). Only a friend who stands: one in the air may still move this
// frame. Nothing: c is in the air.
static void land(rules_world *w, int c, u8 prev_feet)
{
    const rules_room *r = w->room;
    u8 feet = (u8)(w->y[c] + HEIGHT[c]);
    u8 end = r->band_start[(feet >> 3) + 1];
    u8 top = 0;
    int on_box = 0;
    for (u8 b = r->band_start[prev_feet >> 3]; b < end; b++)
    {
        u8 t = r->top[b];
        if (t < prev_feet)
            continue;           // above where the feet started
        if (t > feet)
            break;              // past the feet, and so is every later box
        if (!over_box(w, c, b))
            continue;
        top = t;
        feet = t;
        on_box = 1;
        break;
    }
    int head = -1;
    for (int o = RULES_CAST - 1; o >= 0; o--)
    {
        if (o == c)
            continue;
        u8 t = w->y[o];
        if (t < prev_feet || t > feet || !w->on_ground[o])
            continue;
        if (w->x[c] >= (u8)(w->x[o] + WIDTH[o]) || (u8)(w->x[c] + WIDTH[c]) <= w->x[o])
            continue;
        top = t;                // under the feet: the highest so far
        feet = t;
        head = o;
    }
    if (head >= 0)
        w->on_head[c] = (u8)head;
    else if (!on_box)
    {
        w->on_ground[c] = 0;
        return;
    }
    w->y[c] = (u8)(top - HEIGHT[c]);
    w->ylo[c] = 0;
    w->vy[c] = 0;
    w->on_ground[c] = 1;
}

// rising: a bump on a solid's underside. For the bottom of Flicker's
// stack the head is the stack's top, and the solid is over it if it is
// over any of them: the stack's outline has to fit the gap going up.
static void bump(rules_world *w, int c, u8 prev_feet)
{
    const rules_room *r = w->room;
    u8 above = 0;               // how far the stack reaches above c's top
    if (c == w->froot)
        above = (u8)(stack_h(w->fused) - HEIGHT[c]);
    u8 prev_top = (u8)(prev_feet - HEIGHT[c] - above);
    for (const u8 *s = r->solids; *s != 255; s++)
    {
        int b = *s;
        u8 bot = r->bot[b];
        if (prev_top < bot)
            continue;           // already above it
        if ((u8)(w->y[c] - above) >= bot)
            continue;           // not up to it yet
        int hit = 0;
        if (!above)
            hit = over_box(w, c, b);
        else
            for (int m = RULES_CAST - 1; m >= 0 && !hit; m--)
                hit = (w->fused & BIT(m)) && over_box(w, m, b);
        if (hit)
        {
            w->y[c] = (u8)(bot + above);
            w->ylo[c] = 0;
            w->vy[c] = 0;
            return;
        }
    }
}

// UpdatePhysics. The held character and Flicker's stack move every
// frame. Anyone nobody holds moves every other frame, two frames' worth
// at once (Game 3's decision #64): it only falls or finishes a jump, so
// it lands where it would have. One standing still on a box, or on a
// friend standing still, is skipped: nothing can have changed.
static void update_physics(rules_world *w)
{
    u8 defer = 0;
    for (int c = RULES_CAST - 1; c >= 0; c--)
    {
        if ((w->fused & BIT(c)) && !(w->on_head[c] & 0x80))
            continue;           // carried: StackFollow moves it
        if (w->on_ground[c] && !(w->moved & BIT(c)))
        {
            u8 o = w->on_head[c];
            if (o & 0x80)
                continue;       // standing on a box
            if (!(w->moved & BIT(o)) && w->on_ground[o])
                continue;       // on a friend who stands still
        }
        int steps = 1;
        if (c != w->active && !(w->fused & BIT(c)))
        {
            if ((c ^ w->frame) & 1)
            {
                defer |= BIT(c);    // its turn waits: next frame it must
                continue;           // not look like one standing still
            }
            steps = 2;
        }
        w->on_head[c] = RULES_NOBODY;   // until it lands on someone
        u8 prev_feet = (u8)(w->y[c] + HEIGHT[c]);
        fall(w, c, steps);
        if (w->vy[c] >= 0)
            land(w, c, prev_feet);
        else
            bump(w, c, prev_feet);
    }
    w->moved = defer;
}

// ---------------------------------------------------------------- homes

// AtHome: c stands on its home
static int at_home(const rules_world *w, int c)
{
    const rules_room *r = w->room;
    return w->on_ground[c] && w->y[c] == r->home_y[c]
        && w->x[c] < r->home_r[c] && (u8)(w->x[c] + WIDTH[c]) > r->home_l[c];
}

// MarkLamps, one character a frame in turn: standing home, its home is
// where the static sends it back to, and everyone home at once finishes
// the room. Then the switch: does it stand on this room's? One in the
// other room keeps the answer it had when it left.
static void mark_lamps(rules_world *w)
{
    const rules_room *r = w->room;
    int c = w->frame & (RULES_CAST - 1);
    w->home_mask &= (u8)~BIT(c);
    if (at_home(w, c))
    {
        w->home_mask |= BIT(c);
        w->check_x[c] = w->x[c];
        w->check_y[c] = w->y[c];
        u8 need = r->done_mask & w->cast;
        if ((w->home_mask & need) == need)
            w->done = DONE_T;
    }
    if (!(w->here & BIT(c)))
        return;
    w->on_sw &= (u8)~BIT(c);
    if (!w->on_ground[c] || (r->sw_flick && c != RULES_FLICKER))
        return;
    if ((u8)(w->y[c] + HEIGHT[c]) != r->sw_top)
        return;
    if (w->x[c] >= r->sw_r || (u8)(w->x[c] + WIDTH[c]) <= r->sw_l)
        return;
    w->on_sw |= BIT(c);
}

// ---------------------------------------------------------------- a frame

void rules_init(rules_world *w, const rules_room *room)
{
    w->room = room;
    for (int c = 0; c < RULES_CAST; c++)
    {
        w->vy[c] = 0;
        w->x[c] = 0;
        w->y[c] = 0;
        w->ylo[c] = 0;
        w->on_ground[c] = 1;
        w->face[c] = 1;
        w->on_head[c] = RULES_NOBODY;
        w->heads[c] = RULES_NOBODY;
        w->check_x[c] = 0;
        w->check_y[c] = 0;
        w->grav[c] = RULES_GRAV_DOWN;
    }
    w->active = 0;
    w->fire_prev = 0x80;
    w->frame = 0;
    w->moved = 0;
    w->fused = BIT(RULES_FLICKER);
    w->froot = RULES_FLICKER;
    w->home_mask = 0;
    w->on_sw = 0;
    w->here = 0x0F;
    w->cast = 0x0F;
    w->back_n = 0;
    w->done = 0;
}

// Game 3's overscan, one player: the frame counts first (as VSYNC
// does), then ReadInput, UpdatePhysics, StackFollow, NewStacks,
// TouchStatic and MarkLamps. While the room glows nothing moves.
int rules_frame(rules_world *w, int input)
{
    w->frame++;
    if (w->done)
    {
        w->done--;
        return w->done ? RULES_JOB_NONE : RULES_JOB_NEXT;
    }
    int job = read_input(w, input);
    if (job)
        return job;
    int root = w->froot;        // (a jump off the stack may have moved it)
    u8 y0 = w->y[root], g0 = w->on_ground[root];
    update_physics(w);
    stack_follow(w, y0, g0);
    new_stacks(w);
    touch_static(w);
    mark_lamps(w);
    return RULES_JOB_NONE;
}

// ---------------------------------------------------------------- gravity
//
// The frame on the screen (rules.h, "gravity"). Four ways to lay the
// same x, y, w and h onto a rectangle of the screen, each the inverse
// of the other. Shifts only: the ARM has no divide.

int rules_rect_to_screen(int grav, const rules_screen *s, u8 x, u8 y, u8 w, u8 h,
                         u16 *sx, u16 *sy, u8 *sw, u8 *sh)
{
    u16 across = (u16)(2 * y + 2 * h);    // from the far wall to the feet
    u16 tall = (u16)(2 * h);              // along gravity
    switch (grav)
    {
    case RULES_GRAV_UP:
        *sx = x; *sy = (u16)(s->h - across); *sw = w; *sh = (u8)tall;
        break;
    case RULES_GRAV_LEFT:
        *sx = (u16)(s->w - across); *sy = x; *sw = (u8)tall; *sh = w;
        break;
    case RULES_GRAV_RIGHT:
        *sx = (u16)(2 * y); *sy = (u16)(s->h - x - w); *sw = (u8)tall; *sh = w;
        break;
    default:
        *sx = x; *sy = (u16)(2 * y); *sw = w; *sh = (u8)tall;
        break;
    }
    return *sx + *sw <= s->w && *sy + *sh <= s->h;
}

int rules_rect_from_screen(int grav, const rules_screen *s, u16 sx, u16 sy, u8 sw, u8 sh,
                           u8 *x, u8 *y, u8 *w, u8 *h)
{
    u16 twice_y, twice_h;                 // from the ceiling to the top; the height
    if (sx + sw > s->w || sy + sh > s->h)
        return 0;
    switch (grav)
    {
    case RULES_GRAV_UP:
        *x = (u8)sx; *w = sw; twice_y = (u16)(s->h - sy - sh); twice_h = sh;
        break;
    case RULES_GRAV_LEFT:
        *x = (u8)sy; *w = sh; twice_y = (u16)(s->w - sx - sw); twice_h = sw;
        break;
    case RULES_GRAV_RIGHT:
        *x = (u8)(s->h - sy - sh); *w = sh; twice_y = sx; twice_h = sw;
        break;
    default:
        *x = (u8)sx; *w = sw; twice_y = sy; twice_h = sh;
        break;
    }
    *y = (u8)(twice_y >> 1);
    *h = (u8)(twice_h >> 1);
    return !(twice_y & 1) && !(twice_h & 1) && *x + *w < 256 && *y + *h < 256;
}

// The room mirrored within [y_top, y_bot]: boxes into their place in
// order of top, then everything that hangs off their numbers.
void rules_flip_room(rules_room *dst, const rules_room *src, u8 y_top, u8 y_bot)
{
    u8 sum = (u8)(y_top + y_bot);
    u8 top[RULES_MAX_BOXES], bot[RULES_MAX_BOXES], left[RULES_MAX_BOXES], right[RULES_MAX_BOXES];
    u8 was[RULES_MAX_BOXES];              // was[i]: the box at i in src
    u8 map[RULES_MAX_BOXES];              // map[b]: where src's box b went
    int n = src->band_start[RULES_BANDS], count = 0;
    for (int b = 0; b < n; b++)
    {
        u8 t = (u8)(sum - src->bot[b]);   // its underside is its top now
        int at = count;                   // in order of top; equals keep their order
        while (at > 0 && top[at - 1] > t)
        {
            top[at] = top[at - 1]; bot[at] = bot[at - 1];
            left[at] = left[at - 1]; right[at] = right[at - 1];
            was[at] = was[at - 1];
            at--;
        }
        top[at] = t;
        bot[at] = (u8)(sum - src->top[b]);
        left[at] = src->left[b];
        right[at] = src->right[b];
        was[at] = (u8)b;
        count++;
    }
    for (int i = 0; i < count; i++)
    {
        dst->top[i] = top[i];
        dst->bot[i] = bot[i];
        dst->left[i] = left[i];
        dst->right[i] = right[i];
        map[was[i]] = (u8)i;
    }
    int k = 0;
    for (int band = 0; band < RULES_BANDS; band++)
    {
        while (k < count && top[k] < (u8)(8 * band))
            k++;
        dst->band_start[band] = (u8)k;
    }
    dst->band_start[RULES_BANDS] = (u8)count;

    int ns = 0;
    u8 highest = 0, lowest = 0;           // this room's own solids, tightly
    for (const u8 *s = src->solids; *s != 255; s++)
    {
        int i = map[*s];
        dst->solids[ns++] = (u8)i;
        if (ns == 1 || top[i] < highest)
            highest = top[i];
        if (ns == 1 || bot[i] > lowest)
            lowest = bot[i];
    }
    dst->solids[ns] = 0xFF;
    dst->solid_top = ns ? highest : 0xFF; // with none, every test ends early
    dst->solid_bot = ns ? lowest : 0;

    dst->has_static = src->has_static;
    dst->cor_top = (u8)(sum - src->cor_bot);
    dst->cor_bot = (u8)(sum - src->cor_top);
    dst->cor_l = src->cor_l;
    dst->cor_r = src->cor_r;
    for (int c = 0; c < RULES_CAST; c++)
    {
        dst->home_l[c] = src->home_l[c];
        dst->home_r[c] = src->home_r[c];
        dst->home_y[c] = (src->home_l[c] | src->home_r[c]) ? (u8)(sum - src->home_y[c] - HEIGHT[c]) : 0;
    }
    dst->sw_top = src->sw_top ? (u8)(sum - src->sw_top) : 0;
    dst->sw_l = src->sw_l;
    dst->sw_r = src->sw_r;
    dst->sw_flick = src->sw_flick;
    dst->done_mask = src->done_mask;
    dst->gate_side = src->gate_side;
    dst->gate_top = (u8)(sum - src->gate_top);
    dst->x_min = src->x_min;
    dst->x_max = src->x_max;
}

void rules_flip_world(rules_world *w, const rules_room *room, u8 y_top, u8 y_bot)
{
    u8 sum = (u8)(y_top + y_bot);
    w->room = room;
    for (int c = 0; c < RULES_CAST; c++)
    {
        u16 p = (u16)((u8)(sum - HEIGHT[c]) * 256 - ((w->y[c] << 8) | w->ylo[c]));
        w->y[c] = (u8)(p >> 8);
        w->ylo[c] = (u8)p;
        w->vy[c] = (int16_t)(0 - (int32_t)w->vy[c]);
        w->on_ground[c] = 0;              // until the next frame puts it down
        w->on_head[c] = RULES_NOBODY;
        w->check_y[c] = (u8)(sum - w->check_y[c] - HEIGHT[c]);
    }
    for (int c = 0; c < RULES_CAST; c++)
        w->heads[c] = w->on_head[c];
    find_stacks(w);
}
