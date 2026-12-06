// Stella Was Aware: the event kernel's calibration (decision #105).
// Lines 0-47: black, then white from a background write finishing at
// cycle 24 + line. Lines 50-145: P0 (a 1-pixel sprite) strobed at cycle
// 24 + k on line 50 + 2k, seen on the next line. Lines 146-191: M0 (a
// 1-pixel missile) strobed at cycle 24 + k on line 146 + 2k.
// tools/calibrate.py reads the picture and prints where each landed.

#include "kernel.h"

static void init(void)
{
    for (int i = 0; i < 35; i++)
        set_step(i, 1, 0);
}

static void frame(void)
{
    unsigned char *pos = RAM + _POS;
    pos[0] = 0x00;              // NUSIZ0: one copy, 1-pixel missile
    pos[1] = 0x00;
    pos[2] = 0x00;              // CTRLPF
    pos[3] = 0x00;              // COLUPF
    pos[4] = 80;                // P0, P1, M0, M1 x
    pos[5] = 80;
    pos[6] = 80;
    pos[7] = 80;
    pos[8] = pos[9] = pos[10] = pos[11] = 0;   // nothing drawn on line 0
    pos[12] = pos[13] = pos[14] = 0;           // nor any playfield
    set_stream(PLACES, _POS);

    k_begin();
    for (int line = 0; line < LINES; line++)
    {
        k_line(0x00, 0x0E, 0x00);
        if (line < 48)
        {
            k_write(FRAG(COLUBK), 0x0E, 24 + line, 24 + line);
            k_write(FRAG(COLUBK), 0x00, 72, 72);
        }
        else if (line < 50)
        {
            k_write(FRAG(GRP0), 0x80, 21, 70);
        }
        else if (line < 146)
        {
            if ((line - 50) % 2 == 0)
                k_write(FRAG(RESP0), 0, 24 + (line - 50) / 2, 24 + (line - 50) / 2);
        }
        else
        {
            if (line == 146)
            {
                k_write(FRAG(GRP0), 0x00, 21, 70);
                k_write(FRAG(ENAM0), 0x02, 30, 70);
            }
            if ((line - 146) % 2 == 0)
                k_write(FRAG(RESM0), 0, 24 + (line - 146) / 2, 24 + (line - 146) / 2);
        }
    }
    k_end();
    RAM[_INFO] = kfail;
}

int main(void)
{
    if (RAM[_RUN_FUNC] == _FN_INIT)
        init();
    else if (RAM[_RUN_FUNC] == _FN_FRAME)
        frame();
    return 0;
}
