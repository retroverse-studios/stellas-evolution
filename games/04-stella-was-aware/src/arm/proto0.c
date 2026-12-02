// Stella Was Aware, prototype 0: the pipeline (decision #102). The ARM's
// half: it moves Stella by the stick, moves Alex on his own, and draws
// the frame into the display data a line at a time.

#include "cdfj.h"

#define SKY_LINES 176           // the floor is the last 16 lines
#define STELLA_H 36
#define ALEX_H 12
#define FLOOR_Y (SKY_LINES - 1) // the line the characters stand on

// set by init(): the build allows no initialised variables (arm.ld)
static int drift;               // the sky's slow drift, 0 to SKY_LINES-1
static int drift_wait;
static int stella_x;
static int alex_x;
static int alex_wait;

static void init(void)
{
    extern unsigned char __bss_start[], __bss_end[];
    for (unsigned char *p = __bss_start; p < __bss_end; p++)
        *p = 0;
    stella_x = 60;
    alex_x = 100;
    for (int i = 0; i < 6; i++)
        set_step(i, 1, 0);      // every stream moves a byte a read
}

static void move(void)
{
    // the stick moves Stella (SWCHA: bit 7 right, bit 6 left, 0 pressed)
    unsigned char stick = RAM[_SWCHA];
    if (!(stick & 0x80) && stella_x < 140)
        stella_x++;
    if (!(stick & 0x40) && stella_x > 30)
        stella_x--;

    // nobody holds Alex: he follows Stella, a step every other frame,
    // and stops beside her
    if (++alex_wait >= 2)
    {
        alex_wait = 0;
        int gap = stella_x + 12 - alex_x;
        if (gap > 0 && alex_x < 140)
            alex_x++;
        else if (gap < -24 && alex_x > 30)
            alex_x--;
    }

    if (++drift_wait >= 4)
    {
        drift_wait = 0;
        if (++drift >= SKY_LINES)
            drift = 0;
    }
}

// A character a line at a time: its shape, with two dark eyes looking out
// (#23), and its colour, darker towards the feet, as if lit from above.
static void draw(int shape, int colour, int height, int hue, int eyes)
{
    int top = FLOOR_Y - height + 1;
    for (int i = 0; i < height; i++)
    {
        int lum = 12 - 2 * (int)udiv(i * 4, height);    // 12 down to 6
        RAM[shape + top + i] = (i == eyes || i == eyes + 1) ? 0xDB : 0xFF;
        RAM[colour + top + i] = (hue << 4) | lum;
    }
}

static void paint(void)
{
    // the sky: dusk blue overhead to turquoise and green, a gold horizon,
    // its bands drifting slowly; then a grey floor
    for (int i = 0; i < 192; i++)
    {
        unsigned char c = 0x06;
        if (i < SKY_LINES)
        {
            int band = i + drift;
            if (band >= SKY_LINES)
                band -= SKY_LINES;
            int hue = 8 + udiv(band * 6, SKY_LINES);
            if (i > SKY_LINES - 24)
                hue = 1;
            int lum = 2 + udiv(i * 8, SKY_LINES);
            c = (hue << 4) | (lum & 0x0E);
        }
        RAM[_BUF_SKY + i] = c;
        RAM[_BUF_GRP0 + i] = 0;
        RAM[_BUF_GRP1 + i] = 0;
    }
    draw(_BUF_GRP0, _BUF_COLP0, STELLA_H, 3, 6);    // Stella, red
    draw(_BUF_GRP1, _BUF_COLP1, ALEX_H, 0xC, 3);    // Alex, green

    RAM[_BUF_XPOS] = stella_x;
    RAM[_BUF_XPOS + 1] = alex_x;
    set_stream(0, _BUF_SKY);
    set_stream(1, _BUF_GRP0);
    set_stream(2, _BUF_COLP0);
    set_stream(3, _BUF_GRP1);
    set_stream(4, _BUF_COLP1);
    set_stream(5, _BUF_XPOS);
}

int main(void)
{
    if (RAM[_RUN_FUNC] == _FN_INIT)
        init();
    else
    {
        move();
        paint();
    }
    return 0;
}
