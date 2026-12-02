// CDFJ, the ARM's side: the 4K of display data both processors share, and
// the streams' pointers and steps. These are the format's addresses,
// written out for this game.
#ifndef CDFJ_H
#define CDFJ_H

// the display data: offsets in it are the 6507's labels (prefixed _)
#define RAM ((unsigned char *)0x40000800)

#define STREAM_PTR ((unsigned int *)0x40000098)
#define STREAM_STEP ((unsigned int *)0x40000124)

// point stream n at an offset in the display data
static inline void set_stream(int n, unsigned int offset)
{
    STREAM_PTR[n] = offset << 20;
}

// how far stream n moves on each read: whole bytes and 256ths
static inline void set_step(int n, unsigned int whole, unsigned int frac)
{
    STREAM_STEP[n] = (whole << 8) | frac;
}

// No division in the game's C: the ARM7 has no divide instruction, and
// the compiler's helper for it is ARM-mode code, which Stella and the
// browser player cannot run (they run Thumb only). tools/build.sh fails if
// one is linked in.
static inline unsigned int udiv(unsigned int n, unsigned int d)
{
    unsigned int q = 0;
    while (n >= d)
    {
        n -= d;
        q++;
    }
    return q;
}

#endif
