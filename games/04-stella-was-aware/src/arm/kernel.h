// Stella Was Aware: the event kernel's ARM side (decision #105). It writes
// each line's list of writes, as src/kernel.asm runs them: a jump to the
// next fragment in the jump stream, and the byte it writes in the value
// stream. Cycle numbers are counted from the start of a line, where
// LineStart's HMOVE begins.
#ifndef KERNEL_H
#define KERNEL_H

#include "cdfj.h"

#define VALUES 0                // stream DS0: the bytes written
#define PLACES 1                // stream DS1: the frame's start positions
#define JUMPS 33                // stream DSJMP1: the fragments, in order

#define LINES 192
#define FIRST_FREE 21           // LineStart's writes end; events begin
#define LAST_START 73           // the next LineStart must begin by here

// a write fragment's address: the register's first slot, then pre-delays
// 2, 3 and 4 in the next three 16-byte slots
#define FRAG(reg) (_FR_##reg)

static unsigned char *kv;       // the next value
static unsigned char *kj;       // the next jump
static int kt;                  // the cycle the next fragment starts at
static int kline;               // lines begun this frame
static int kfail;               // writes that did not fit this frame

static void k_jump(unsigned int addr)
{
    kj[0] = addr & 0xFF;
    kj[1] = addr >> 8;
    kj += 2;
}

static void k_begin(void)
{
    kv = RAM + _VALS;
    kj = RAM + _JUMPS;
    kline = 0;
    kfail = 0;
    kt = LAST_START;
    set_stream(VALUES, _VALS);
    set_stream(JUMPS, _JUMPS);
}

// room left in the streams for this line's writes, keeping enough for
// every LineStart still to come
static int k_room(void)
{
    int lines_left = LINES - kline + 1;
    return kv + 2 + 3 * lines_left < RAM + _VALS_END
        && kj + 8 + 2 * lines_left < RAM + _JUMPS_END;
}

// the next line: the sky's colour and both sprite colours, written in
// the horizontal blank
static void k_line(int sky, int col0, int col1)
{
    k_jump(_LINE_START);
    kv[0] = sky;
    kv[1] = col0;
    kv[2] = col1;
    kv += 3;
    kt = FIRST_FREE;
    kline++;
}

static void k_end(void)
{
    k_jump(_KERNEL_DONE);
}

// waste w cycles (0, 3, or 5 and up) with wait fragments
static void k_wait(int w)
{
    while (w > 0)
    {
        int k = w > 16 ? 16 : w;
        if (w == 3)
            k = 3;
        else
            while (k > 5 && w - k != 0 && w - k != 3 && w - k < 5)
                k--;
        k_jump(k == 3 ? _WAIT_3 : _WAIT_5 + 16 * (k - 5));
        w -= k;
    }
}

// Write value with fragment frag so the store finishes between cycles
// smin and smax, as early as it can. Writes on a line must be asked for
// in the order they happen. Returns the cycle, or -1 if it can't fit.
static int k_write(unsigned int frag, int value, int smin, int smax)
{
    int s = kt + 5;
    if (s < smin)
        s = smin;
    if (s - 5 - kt == 1)        // a 1-cycle gap can't be made
        s++;
    if (s > smax || s + 3 > LAST_START || !k_room())
    {
        kfail++;
        return -1;
    }
    int g = s - 5 - kt;
    int p = 0;
    if (g >= 2 && g <= 4)
        p = g;
    else
        k_wait(g);
    k_jump(frag + (p ? 16 * (p - 1) : 0));
    *kv++ = value;
    kt = s + 3;
    return s;
}

#endif
