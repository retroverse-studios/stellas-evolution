// Stella Was Aware, prototype 1: four steady bodies (decision #105).
//
// Stella, Alex, Marcus and Flicker on one screen, each its own colour,
// each with eyes, none blinking. The TIA has two sprites (P0, P1) and two
// missiles (M0, M1); each missile shares its sprite's colour register.
//
//   - Alex (16 px wide) and Flicker (rounded) need a sprite on every line.
//   - Stella and Marcus are plain 8 px blocks: a missile each, all frame.
//   - Their eyes need a sprite: for those two lines a free sprite is moved
//     to them (a strobe on the line before, HMOVE for the last pixels).
//     If no sprite is free, their eyes are closed for that frame: a blink,
//     not a flicker.
//   - Where a sprite's character and a missile's character share a colour
//     register on the same line, the colour is changed mid-line, between
//     them.
//
// Every write is placed on its line to the cycle (src/arm/kernel.h).
//
// The stick moves the held character (up and down too, to test every
// overlap); fire changes who is held. The sky goes from day to night and
// back on a clock of time played (#106, #107): SELECT skips to the next
// fade, the left difficulty switch at A runs the clock 16 times as fast.
// The right difficulty switch at A shuffles everyone at random, for
// tools/check_proto1.py.

#include "kernel.h"

#define FLOOR 176               // the first line of the floor
#define XMIN 10                 // clear of HMOVE's black bar
#define XMAX 150                // a character's right edge stays left of this

enum { STELLA, ALEX, MARCUS, FLICKER, CAST };

static const unsigned char HEIGHT[CAST] = {18, 6, 12, 8};      // lines
static const unsigned char WIDTH[CAST] = {8, 16, 8, 6};        // as seen
static const unsigned char COLOUR[CAST] = {0x38, 0xCE, 0x84, 0x66};

// eyes (#23): two dark pixels when held, one when not, facing either way
static const unsigned char EYES[4] = {0xAF, 0xF5, 0xBF, 0xFD};
static const unsigned char FLICK_EYES[4] = {0xAC, 0xD4, 0xBC, 0xF4};
#define FLICK_BODY 0xFC
#define FLICK_RIM 0x78

#define MISSILE_8 0x30          // NUSIZ: missiles 8 px wide
#define DOUBLE 0x05             // NUSIZ: a sprite twice as wide (Alex)

// set by init(): the build allows no initialised variables (arm.ld)
static int cx[CAST], cy[CAST], face[CAST];
static int held, frames;
static int last_fire, last_select;
static unsigned int seed;
static int shuffle_dx[CAST], shuffle_dy[CAST];
static const signed char STEP[4] = {-1, 0, 1, 0};

static unsigned int div3(unsigned int n)        // exact for n < 256
{
    return (n * 171) >> 9;
}

static unsigned int rng(void)
{
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

// ---------------------------------------------------------------- the cast

static int present(int c, int line)
{
    return line >= cy[c] && line < cy[c] + HEIGHT[c];
}

static int eye_line(int c, int line)
{
    return present(c, line) && ((line - cy[c]) >> 1) == 1;
}

// a character's row on a line, as a sprite draws it
static unsigned char picture(int c, int line)
{
    int row = (line - cy[c]) >> 1;
    int look = (c == held ? 0 : 2) + face[c];
    if (c == FLICKER)
    {
        if (row == 0 || row == 3)
            return FLICK_RIM;
        return row == 1 ? FLICK_EYES[look] : FLICK_BODY;
    }
    return row == 1 ? EYES[look] : 0xFF;
}

static int overlaps(int c, int x, int y)
{
    for (int o = 0; o < CAST; o++)
        if (o != c && x < cx[o] + WIDTH[o] && cx[o] < x + WIDTH[c]
            && y < cy[o] + HEIGHT[o] && cy[o] < y + HEIGHT[c])
            return 1;
    return 0;
}

static void move(int c, int dx, int dy)
{
    if (dx)
        face[c] = dx > 0;
    int x = cx[c] + dx;
    if (dx && x >= XMIN && x + WIDTH[c] <= XMAX && !overlaps(c, x, cy[c]))
        cx[c] = x;
    int y = cy[c] + dy;
    if (dy && y >= 0 && y + HEIGHT[c] <= FLOOR && !overlaps(c, cx[c], y))
        cy[c] = y;
}

// ---------------------------------------------------------------- the plan
// Which character each sprite draws, line by line: a list of segments,
// lines [top, end). Between two segments a sprite needs a free line to
// be moved on.

struct seg
{
    int c, top, end;
    int move;                   // the line it is moved on (see move_line)
};

static struct seg segs[2][4];
static int nsegs[2];
static int missile[2];          // the character each missile draws
static int eyes_open[CAST];     // whether a sprite draws its eyes this frame

// where a sprite is put to draw a character: the TIA draws a stretched
// sprite one pixel right of where it is placed, so Alex is aimed one left
static int aim(int c)
{
    return c == ALEX ? cx[c] - 1 : cx[c];
}

// The line a sprite is moved on before segment i (not its first). If it
// has two lines or more free, a line where no character is drawn (nor on
// the next), so its strobe never takes the cycles a colour change needs;
// failing that, two lines before, so the move's writes have a line of
// their own and the new picture the next; else the line just before.
static int move_line(int p, int i)
{
    int top = segs[p][i].top, free = segs[p][i - 1].end;
    if (top - free < 2)
        return top - 1;
    for (int line = top - 2; line >= free; line--)
    {
        int crowded = 0;
        for (int c = 0; c < CAST; c++)
            crowded |= present(c, line) | present(c, line + 1);
        if (!crowded)
            return line;
    }
    return top - 2;
}

// the segment a sprite is moved to on this line, or -1 (the move lines
// are worked out once the plan is made)
static int moves_on(int p, int line)
{
    for (int i = 1; i < nsegs[p]; i++)
        if (segs[p][i].move == line)
            return i;
    return -1;
}

static void fix_moves(void)
{
    for (int p = 0; p < 2; p++)
        for (int i = 1; i < nsegs[p]; i++)
            segs[p][i].move = move_line(p, i);
}

static int valid(int p)
{
    for (int i = 1; i < nsegs[p]; i++)
    {
        if (segs[p][i - 1].end > segs[p][i].top - 1)
            return 0;           // no free line to move on
        int line = move_line(p, i);
        for (int j = 1; j < nsegs[1 - p]; j++)
            if (move_line(1 - p, j) == line)
                return 0;       // two strobes can't share a line's cycles
    }
    return 1;
}

// add a segment if the sprite is free for it, with a line to move on
// before it and before whatever follows
static int add_seg(int p, int c, int top, int end)
{
    int at = 0;
    for (int i = 0; i < nsegs[p]; i++)
        if (segs[p][i].top < top)
            at = i + 1;
    for (int i = nsegs[p]; i > at; i--)
        segs[p][i] = segs[p][i - 1];
    segs[p][at].c = c;
    segs[p][at].top = top;
    segs[p][at].end = end;
    nsegs[p]++;
    if (valid(p) && valid(1 - p))
        return 1;
    nsegs[p]--;
    for (int i = at; i < nsegs[p]; i++)
        segs[p][i] = segs[p][i + 1];
    return 0;
}

// lines where two characters on one colour register touch: their colour
// change would fall on a pixel boundary it can't hit exactly
static int touching(int a, int b)
{
    int top = cy[a] > cy[b] ? cy[a] : cy[b];
    int ea = cy[a] + HEIGHT[a], eb = cy[b] + HEIGHT[b];
    int end = ea < eb ? ea : eb;
    int gap = cx[a] < cx[b] ? cx[b] - cx[a] - WIDTH[a] : cx[a] - cx[b] - WIDTH[b];
    return end > top && gap < 3 ? end - top : 0;
}

// the plan as tables, made once a frame: each sprite's segment on every
// line, or -1; and which lines have anything to do (a character on it or
// the next, or a sprite moved on it)
static signed char seg_on[2][LINES + 1];
static unsigned char busy[LINES + 1];
#define CLOUDY 2


static void plan(void)
{
    nsegs[0] = nsegs[1] = 0;
    add_seg(0, ALEX, cy[ALEX], cy[ALEX] + HEIGHT[ALEX]);
    add_seg(1, FLICKER, cy[FLICKER], cy[FLICKER] + HEIGHT[FLICKER]);

    // Stella shares a colour register with Alex or with Flicker: whichever
    // way leaves fewer lines where two on one register touch
    int a = touching(STELLA, ALEX) + touching(MARCUS, FLICKER);
    int b = touching(STELLA, FLICKER) + touching(MARCUS, ALEX);
    missile[0] = a <= b ? STELLA : MARCUS;
    missile[1] = a <= b ? MARCUS : STELLA;

    // eyes for the two the missiles draw, the higher first; the sprite on
    // the missile's own register first, as its colour is already theirs
    int first = cy[STELLA] <= cy[MARCUS] ? STELLA : MARCUS;
    for (int k = 0; k < 2; k++)
    {
        int c = k == 0 ? first : STELLA + MARCUS - first;
        int m = missile[0] == c ? 0 : 1;
        int e = cy[c] + 2;
        eyes_open[c] = add_seg(m, c, e, e + 2) || add_seg(1 - m, c, e, e + 2);
    }
    eyes_open[ALEX] = eyes_open[FLICKER] = 1;
    fix_moves();
}

// ---------------------------------------------------------------- the sky
// Bands, the look of Games 1 to 3, all game long; the time of day moves on
// as they wake (#104, #106): day with clouds drifting, dusk, then night
// with stars turning slowly overhead. Clouds are the background colour
// changed mid-line, two writes, behind everything; stars are playfield
// dots.

// The time of day runs on the time played, not the room (#107): a cycle
// of about three minutes, through the same rooms. Each part holds or fades
// into the next.

enum { DAY, DUSK, NIGHT, DAWN };

static const unsigned char BANDS[4][11] = {
    {0x92, 0x94, 0x96, 0xA6, 0xA8, 0xB6, 0xB8, 0xD8, 0x28, 0x2A, 0x1A},
    {0x72, 0x62, 0x54, 0x44, 0x46, 0x36, 0x28, 0x2A, 0x2C, 0x1C, 0x1E},
    {0x00, 0x00, 0x80, 0x80, 0x80, 0x90, 0x90, 0x70, 0x70, 0x72, 0x62},
    {0x82, 0x72, 0x74, 0x64, 0x56, 0x48, 0x4A, 0x3A, 0x2C, 0x1C, 0x1E}};
static const unsigned char CLOUD_COLOUR[4] = {0x0E, 0x3C, 0x04, 0x4C};

#define FADE 600                // 10 seconds; each band fades in half of it
struct part
{
    unsigned char from, to;     // the same when it holds
    unsigned short frames;
};
static const struct part CYCLE[8] = {
    {DAY, DAY, 3600}, {DAY, DUSK, FADE}, {DUSK, DUSK, 900}, {DUSK, NIGHT, FADE},
    {NIGHT, NIGHT, 3000}, {NIGHT, DAWN, FADE}, {DAWN, DAWN, 900}, {DAWN, DAY, FADE}};

static int part, part_time;     // where the clock is
static unsigned char band_colour[11], cloud_colour;
static int star_share;          // of 256: how many of night's stars are out

// one colour fading into another, q of 256: darker towards the middle,
// the hue changing at the darkest, so it reads as a fade through dusk
static int fade(int a, int b, int q)
{
    int la = (a >> 1) & 7, lb = (b >> 1) & 7;
    int low = (la < lb ? la : lb) - 1;
    if (low < 0)
        low = 0;
    int l = q < 128 ? (la * (128 - q) + low * q) >> 7
                    : (low * (256 - q) + lb * (q - 128)) >> 7;
    return (q < 128 ? a & 0xF0 : b & 0xF0) | (l << 1);
}

// the sky never takes a character's colour, or they would vanish into it
static int not_cast(int c)
{
    for (int k = 0; k < CAST; k++)
        if (c == COLOUR[k])
            c += 2;
    return c;
}

// this frame's colours, from the clock
static void time_of_day(int steps)
{
    part_time += steps;
    while (part_time >= CYCLE[part].frames)
    {
        part_time -= CYCLE[part].frames;
        part = part == 7 ? 0 : part + 1;
    }
    struct part p = CYCLE[part];
    int to_night = p.to == NIGHT || p.to == DUSK;   // darkening from the top
    for (int b = 0; b < 11; b++)
    {
        int c = BANDS[p.from][b];
        if (p.from != p.to)
        {
            // each band fades over half the fade, one after another: the
            // top first at nightfall, the horizon first at dawn
            int order = to_night ? b : 10 - b;
            int t = part_time - order * (FADE / 20);
            int q = t <= 0 ? 0 : t >= FADE / 2 ? 256 : (t * 874) >> 10;   // t * 256 / 300
            c = fade(BANDS[p.from][b], BANDS[p.to][b], q);
        }
        band_colour[b] = not_cast(c);
    }
    int q = p.from == p.to ? 256 : (part_time * 437) >> 10;              // * 256 / 600
    cloud_colour = not_cast(p.from == p.to ? CLOUD_COLOUR[p.from]
                                           : fade(CLOUD_COLOUR[p.from], CLOUD_COLOUR[p.to], q));
    star_share = p.from == NIGHT ? (p.to == NIGHT ? 256 : 256 - q) : p.to == NIGHT ? q : 0;
}

static int sky(int line)
{
    return line >= FLOOR ? (line == FLOOR ? 0x0A : 0x06) : band_colour[line >> 4];
}

// The playfield as 40 pixels a line, 4 px each: a left half and a right
// half of 20, as bits (bit 0 the leftmost).
static void set_span(unsigned int half[2], int x, int w)
{
    while (x >= 40)
        x -= 40;
    while (w > 0)
    {
        int h = x >= 20, at = h ? x - 20 : x;
        int n = 20 - at < w ? 20 - at : w;     // as much as fits in this half
        half[h] |= ((1u << n) - 1) << at;
        w -= n;
        x += n;
        if (x >= 40)
            x -= 40;
    }
}

// a byte's bits the other way round
static const unsigned char REVERSE[16] = {0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15};

// a half's 20 pixels as the TIA's PF0 (4, high bits), PF1 (8, high bit
// first) and PF2 (8, low bit first)
static void to_registers(unsigned int bits, unsigned char *r)
{
    r[0] = (unsigned char)((bits & 15) << 4);
    r[1] = (unsigned char)(REVERSE[(bits >> 4) & 15] << 4 | REVERSE[(bits >> 8) & 15]);
    r[2] = (unsigned char)(bits >> 12);
}

// clouds: three, drifting right at their own pace, each four rows of 4
// lines (narrower at the top and bottom); every row at least 24 px wide,
// the least two background writes can make
#define CLOUDS 3
static const unsigned char CLOUD_TOP[CLOUDS] = {8, 34, 60};
// Parallax: the higher a cloud, the further off it is, so it is
// smaller, thinner and slower; the low one is near, wide and quick.
static const unsigned char CLOUD_W[CLOUDS] = {36, 48, 64};
static const unsigned char CLOUD_ROW[CLOUDS] = {2, 3, 4};    // lines a row
static const unsigned char CLOUD_IN0[CLOUDS] = {7, 10, 12};  // the top row's inset
static const unsigned char CLOUD_IN3[CLOUDS] = {4, 5, 6};    // and the bottom's
static const unsigned char CLOUD_SPEED[CLOUDS] = {8, 18, 36};  // 256ths of a pixel a frame
static int cloud_x[CLOUDS];                                     // in 256ths of a pixel

static void drift(void)
{
    for (int k = 0; k < CLOUDS; k++)
    {
        cloud_x[k] += CLOUD_SPEED[k];
        if (cloud_x[k] >= 160 << 8)
            cloud_x[k] -= 160 << 8;
    }
}

// the cloud on a line, if any: its left and right edge, in pixels, right
// edge past the left, perhaps beyond 160 (it wraps)
static int cloud_on(int line, int *x1, int *x2)
{
    if (line >= FLOOR)
        return 0;
    for (int k = 0; k < CLOUDS; k++)
    {
        int d = line - CLOUD_TOP[k];
        if (d < 0)
            continue;
        int r = CLOUD_ROW[k] == 4 ? d >> 2 : CLOUD_ROW[k] == 2 ? d >> 1 : (int)div3((unsigned)d);
        if (r > 3)
            continue;
        int x = cloud_x[k] >> 8, w = CLOUD_W[k];
        if (r == 0)
        {
            x += CLOUD_IN0[k];
            w -= 2 * CLOUD_IN0[k];
        }
        else if (r == 3)
        {
            x += CLOUD_IN3[k];
            w -= 2 * CLOUD_IN3[k] + 2;
        }
        *x1 = x;
        *x2 = x + w;
        return 1;
    }
    return 0;
}

// A cloud's background writes on a line, in screen order: up to two
// spans (a cloud past the right edge comes round on the left), each a
// write to the cloud's colour at its left edge (or the line starts in it)
// and back to the sky at its right (or it runs off the edge). Returns how
// many writes, their colours and store cycles; *start is the colour the
// line starts with.
static int cloud_writes(int line, int *start, int colour[4], int at[4])
{
    int x1, x2, sky_c = sky(line), n = 0;
    *start = sky_c;
    if (!(busy[line] & CLOUDY) || !cloud_on(line, &x1, &x2))
        return 0;
    int cc = cloud_colour;
    int spans[2][2], ns = 0;
    if (x2 > 160 + 10)                  // the part come round on the left
    {
        spans[ns][0] = 0;
        spans[ns++][1] = x2 - 160;
    }
    if (x1 < 160 - 24)
    {
        spans[ns][0] = x1;
        spans[ns++][1] = x2;
    }
    for (int k = 0; k < ns; k++)
    {
        int a = spans[k][0], b = spans[k][1], m = n;
        if (a < 10)
            *start = cc;
        else
        {
            colour[n] = cc;
            at[n++] = div3(a + 68 + 2);
        }
        if (b < 142)
        {
            colour[n] = sky_c;
            at[n++] = div3(b + 68 + 2);
        }
        // writes on a line are 8 cycles apart at least: if this span's
        // crowd the last, leave it out
        for (int i = m > 0 ? m : 1; i < n; i++)
            if (at[i] - at[i - 1] < 8)
            {
                n = m;
                break;
            }
    }
    return n;
}

// the playfield a line wants: PF0, PF1, PF2 left, then right; kept for
// the row of lines it belongs to (two rows, as a line looks at the next)
static unsigned char pf_cache[2][6];
static int pf_row[2];

static const unsigned char NO_PLAYFIELD[6];

static const unsigned char *playfield(int line)
{
    if (!star_share)
        return NO_PLAYFIELD;
    int row = line >> 1;
    unsigned char *out = pf_cache[row & 1];
    if (row == pf_row[row & 1])
        return out;
    pf_row[row & 1] = row;
    unsigned int half[2] = {0, 0};
    if (line < FLOOR - 24)
    {
        // stars: up to two a pair of lines, turning right a pixel every 64
        // frames; each has its turn to come out (its rank, of 256) as
        // night falls, and goes in again at dawn
        unsigned int h = (unsigned int)(row + 1000) * 2654435761u;
        int turn = frames >> 6;
        if ((h >> 29) == 0 && (int)((h >> 3) & 255) < star_share)
            set_span(half, (int)((h >> 16) & 31) + turn, 1);
        if (((h >> 26) & 7) == 1 && (int)((h >> 11) & 255) < star_share)
            set_span(half, (int)((h >> 8) & 31) + 7 + turn, 1);
    }
    to_registers(half[0], out);
    to_registers(half[1], out + 3);
    return out;
}

static void tabulate(void)
{
    for (int p = 0; p < 2; p++)
    {
        for (int line = 0; line <= LINES; line++)
            seg_on[p][line] = -1;
        for (int i = 0; i < nsegs[p]; i++)
            for (int line = segs[p][i].top; line < segs[p][i].end; line++)
                seg_on[p][line] = i;
    }
    for (int line = 0; line <= LINES; line++)
        busy[line] = 0;
    for (int c = 0; c < CAST; c++)
    {
        int top = cy[c] > 0 ? cy[c] - 1 : 0;
        for (int line = top; line < cy[c] + HEIGHT[c]; line++)
            busy[line] = 1;
    }
    for (int p = 0; p < 2; p++)
        for (int i = 1; i < nsegs[p]; i++)
            busy[segs[p][i].move] = 1;
    for (int k = 0; k < CLOUDS; k++)    // CLOUDY: the lines a cloud is on
            for (int line = CLOUD_TOP[k]; line < CLOUD_TOP[k] + 4 * CLOUD_ROW[k]; line++)
                busy[line] |= CLOUDY;
}

// ---------------------------------------------------------------- the lines

#define PF_PRI 6                // stars: if there's time

enum { K_RESP, K_HMP, K_HMCLEAR, K_COLOUR, K_GRP, K_NUSIZ, K_ENAM, K_CLOUD, K_PF0, K_PF1, K_PF2 };

struct ev
{
    unsigned short frag;
    unsigned char value, smin, smax, pri, kind, obj;
    signed char s;              // its store cycle; -1 not yet placed, -2 no room
};

#define MAXEV 16
static struct ev evs[MAXEV];
static int nev;
static int placed[MAXEV + 1];   // store cycles taken, in order
static int nplaced;

static int stat_colour, stat_late, stat_resp, stat_eyes, stat_pf, stat_cloud;

static void ev_add(unsigned int frag, int value, int smin, int smax, int pri, int kind, int obj)
{
    if (nev == MAXEV)
        return;
    struct ev *e = &evs[nev++];
    e->frag = frag;
    e->value = value;
    e->smin = smin < 26 ? 26 : smin;
    e->smax = smax > 70 ? 70 : smax;
    e->pri = pri;
    e->kind = kind;
    e->obj = obj;
    e->s = -1;
}

// Find the earliest store cycle in [smin, smax] that fits among those
// placed (kept in order): 8 cycles from each neighbour, never 9 (a
// 1-cycle wait can't be made). LineStart's last write, at 18, is the
// first neighbour.
static int place(struct ev *e)
{
    int prev = 18;
    for (int i = 0; i <= nplaced; i++)
    {
        int next = i < nplaced ? placed[i] : 999;
        int lo = prev + 8, hi = next == 999 ? 70 : next - 8;
        if (lo < e->smin)
            lo = e->smin;
        if (hi > e->smax)
            hi = e->smax;
        for (int t = lo; t <= hi; t++)
            if (t - prev != 9 && (next == 999 || next - t != 9))
            {
                for (int j = nplaced; j > i; j--)
                    placed[j] = placed[j - 1];
                placed[i] = t;
                nplaced++;
                e->s = t;
                return 1;
            }
        if (next > e->smax)
            break;
        prev = next;
    }
    return 0;
}

// the window, in store cycles, before a span starts and after it ends
static int before(int x)
{
    return (int)div3(x + 68) - 1;
}

static int after(int x, int w)
{
    return (int)div3(x + w + 68 + 2) + 1;
}

// what each object shows on a line
static void wanted(int line, int grp[2], int nus[2], int enam[2], int who[2])
{
    for (int p = 0; p < 2; p++)
    {
        int i = line < LINES ? seg_on[p][line] : -1;
        int c = i >= 0 ? segs[p][i].c : -1;
        who[p] = c;
        grp[p] = c >= 0 ? picture(c, line) : 0;
        nus[p] = MISSILE_8 | (c == ALEX ? DOUBLE : 0);
    }
    for (int m = 0; m < 2; m++)
    {
        int c = missile[m];
        enam[m] = line < LINES && present(c, line) && !(eye_line(c, line) && eyes_open[c]) ? 2 : 0;
    }
}

// the objects' registers as the TIA will have them, line by line, kept
// between the two calls that write a frame's lines
static int grp[2], nus[2], enam[2], px[2], hm_dirty[2];
static int pf[3];               // PF0, PF1, PF2

// the frame's start: where everything is placed in vertical blank
static void draw_start(void)
{
    grp[0] = grp[1] = enam[0] = enam[1] = hm_dirty[0] = hm_dirty[1] = 0;
    pf[0] = pf[1] = pf[2] = 0;
    unsigned char *pos = RAM + _POS;

    for (int p = 0; p < 2; p++)
    {
        int c = nsegs[p] ? segs[p][0].c : -1;
        px[p] = c >= 0 ? aim(c) : XMIN;
        nus[p] = MISSILE_8 | (c == ALEX ? DOUBLE : 0);
    }
    pos[0] = nus[0];
    pos[1] = nus[1];
    pos[2] = 0x00;              // CTRLPF: the playfield not reflected
    pos[3] = 0x0C;              // the stars' colour
    pf_row[0] = pf_row[1] = -1;
    pos[4] = px[0];
    pos[5] = px[1];
    pos[6] = cx[missile[0]] + 1;        // the routine puts missiles 1 px left
    pos[7] = cx[missile[1]] + 1;
    {
        // the first line's pictures, set in vertical blank
        int wg[2], wn[2], we[2], who[2];
        wanted(0, wg, wn, we, who);
        for (int k = 0; k < 2; k++)
        {
            pos[8 + k] = grp[k] = wg[k];
            pos[10 + k] = enam[k] = we[k];
        }
        pos[12] = pos[13] = pos[14] = 0;        // no playfield on line 0
    }
    set_stream(PLACES, _POS);

    stat_colour = stat_late = stat_resp = stat_pf = stat_cloud = 0;
    k_begin();
}

// write lines [from, to) of the frame
static void draw_lines(int from, int to)
{
    for (int line = from; line < to; line++)
    {
        // A quiet line: nothing drawn on it or the next, nothing moving,
        // nothing left to write. Most lines are; they get the sky and
        // speckles at fixed cycles, and the planner only runs on the rest.
        if (!((busy[line] & 1) | grp[0] | grp[1] | enam[0] | enam[1] | hm_dirty[0] | hm_dirty[1]))
        {
            int start, colour[4], at[4];
            int n = cloud_writes(line, &start, colour, at);
            k_line(start, 0, 0);
            for (int i = 0; i < n; i++)
                k_write(FRAG(COLUBK), colour[i], at[i] - 1, at[i] + 1);
            // the playfield at fixed cycles: the left half's PF1 and PF2
            // before they are drawn, the right half's after the left's,
            // and the next line's PF0 once the right PF0 has passed
            const unsigned char *v = playfield(line);
            int n0 = playfield(line + 1)[0];
            if (v[1] != pf[1] && k_write(FRAG(PF1), v[1], 26, 26) >= 0)
                pf[1] = v[1];
            if (v[2] != pf[2] && k_write(FRAG(PF2), v[2], 34, 34) >= 0)
                pf[2] = v[2];
            if (v[3] != pf[0] && k_write(FRAG(PF0), v[3], 42, 42) >= 0)
                pf[0] = v[3];
            if (v[4] != pf[1] && k_write(FRAG(PF1), v[4], 50, 50) >= 0)
                pf[1] = v[4];
            if (v[5] != pf[2] && k_write(FRAG(PF2), v[5], 58, 58) >= 0)
                pf[2] = v[5];
            if (n0 != pf[0] && k_write(FRAG(PF0), n0, 66, 66) >= 0)
                pf[0] = n0;
            continue;
        }

        int wg[2], we[2], who[2], ng[2], nn[2], ne[2], nwho[2], wn[2];
        wanted(line, wg, wn, we, who);
        wanted(line + 1, ng, nn, ne, nwho);
        nev = 0;
        nplaced = 0;

        // 1. sprites moved on this line, to the character of their next
        //    segment: a strobe first, the rest around it
        int resp_s[2] = {-1, -1}, to[2] = {-1, -1}, soon[2] = {0, 0};
        for (int p = 0; p < 2; p++)
        {
            int i = moves_on(p, line);
            if (i < 0)
                continue;
            to[p] = segs[p][i].c;
            soon[p] = segs[p][i].top == line + 1;   // it draws on the next line
            {
                int x = aim(to[p]);
                ev_add(FRAG(RESP0) + p * 64, 0, div3(x - 8 + 63 + 2), div3(x + 7 + 63), 0, K_RESP, p);
                if (place(&evs[nev - 1]))
                    resp_s[p] = evs[nev - 1].s;
                else
                {
                    stat_resp++;
                    nev--;
                }
            }
        }
        for (int p = 0; p < 2; p++)
            if (resp_s[p] >= 0)
            {
                int c = to[p];
                int x = aim(c);
                int v = 3 * resp_s[p] - 63 - x;          // -8 to 7: HMOVE moves left by v
                int size = MISSILE_8 | (c == ALEX ? DOUBLE : 0);
                ev_add(FRAG(HMP0) + p * 64, (v & 15) << 4, 27, 70, 2, K_HMP, p);
                if (soon[p])
                {
                    // its picture and size now: once its old place has
                    // passed (it draws nothing there) or after the strobe
                    int from = after(px[p], nus[p] & DOUBLE ? 16 : 8);
                    if (from > resp_s[p] + 1)
                        from = resp_s[p] + 1;
                    ev_add(FRAG(GRP0) + p * 64, ng[p], from, 70, 2, K_GRP, p);
                    if (size != nus[p])
                        ev_add(FRAG(NUSIZ0) + p * 64, size, from, 70, 2, K_NUSIZ, p);
                }
                else if (size != nus[p])        // it draws nothing yet
                    ev_add(FRAG(NUSIZ0) + p * 64, size, 26, 70, 2, K_NUSIZ, p);
            }

        // 2. a sprite moved on the line before stops moving (every HMOVE
        //    moves it again until this is written)
        for (int p = 0; p < 2; p++)
            if (hm_dirty[p] && resp_s[p] < 0)
                ev_add(FRAG(HMP0) + p * 64, 0, 27, 70, 2, K_HMCLEAR, p);

        // 3. the colours: one register, two characters on this line, the
        //    left one's colour from the start, the other's from between them
        int col[2] = {0, 0};
        for (int r = 0; r < 2; r++)
        {
            int a = wg[r] ? who[r] : -1;
            int b = we[r] ? missile[r] : -1;
            if (a >= 0 && b >= 0 && a != b)
            {
                int l = cx[a] < cx[b] ? a : b, rt = a + b - l;
                col[r] = COLOUR[l];
                int lo = div3(cx[l] + WIDTH[l] + 68 + 2);  // the first pixel past the left one
                int hi = div3(cx[rt] + 68);                // the right one's first pixel
                if (lo > hi)
                {
                    int t = lo;
                    lo = hi;
                    hi = t;
                }
                ev_add(FRAG(COLUP0) + r * 64, COLOUR[rt], lo, hi, 1, K_COLOUR, r);
            }
            else if (a >= 0)
                col[r] = COLOUR[a];
            else if (b >= 0)
                col[r] = COLOUR[b];
        }

        // 4. writes the line before missed: now, before the object
        for (int p = 0; p < 2; p++)
            if (grp[p] != wg[p] && resp_s[p] < 0)
                ev_add(FRAG(GRP0) + p * 64, wg[p], 26, before(px[p]), 3, K_GRP, p);
        for (int m = 0; m < 2; m++)
            if (enam[m] != we[m])
                ev_add(FRAG(ENAM0) + m * 64, we[m], 26, before(cx[missile[m]]), 3, K_ENAM, m);

        // 5. the next line's changes: after the object's place on this line,
        //    whether it drew there or not (written before it, it would draw
        //    this line too)
        for (int p = 0; p < 2; p++)
            if (resp_s[p] < 0 && ng[p] != wg[p] && line + 1 < LINES)
                ev_add(FRAG(GRP0) + p * 64, ng[p], after(px[p], nus[p] & DOUBLE ? 16 : 8), 70, 4, K_GRP, p);
        for (int m = 0; m < 2; m++)
            if (ne[m] != we[m] && line + 1 < LINES)
                ev_add(FRAG(ENAM0) + m * 64, ne[m], after(cx[missile[m]], 8), 70, 4, K_ENAM, m);

        // 6. a cloud, if there's time: its writes all or none (a cloud's
        //    start without its end would run to the edge)
        int start, colour[4], at[4];
        int ncloud = cloud_writes(line, &start, colour, at);
        for (int i = 0; i < ncloud; i++)
            ev_add(FRAG(COLUBK), colour[i], at[i] - 1, at[i] + 1, 4, K_CLOUD, i);

        // 7. stars, if there's time: each write in its window
        {
            int n0 = playfield(line + 1)[0];
            const unsigned char *v = playfield(line);
            // the right half's writes go in whenever the left's do (if the
            // left's can't be placed, the right still must be)
            int l1 = v[1] != pf[1], l2 = v[2] != pf[2];
            if (l1)
                ev_add(FRAG(PF1), v[1], 26, 28, PF_PRI, K_PF1, 0);
            if (l2)
                ev_add(FRAG(PF2), v[2], 26, 38, PF_PRI, K_PF2, 0);
            if (v[3] != pf[0])
                ev_add(FRAG(PF0), v[3], 28, 49, PF_PRI, K_PF0, 0);
            if (l1 || v[4] != v[1])
                ev_add(FRAG(PF1), v[4], 39, 54, PF_PRI, K_PF1, 0);
            if (l2 || v[5] != v[2])
                ev_add(FRAG(PF2), v[5], 50, 65, PF_PRI, K_PF2, 0);
            if (n0 != v[3] || v[3] != pf[0])
                ev_add(FRAG(PF0), n0, 55, 70, PF_PRI, K_PF0, 0);
        }

        // place by priority, the narrowest window first within one (the
        //    strobes are placed already), then write in order of time:
        //    1 colour changes, 2 a move's other writes, 3 writes the line
        //    before missed, 4 a cloud and the next line's (the cloud's
        //    narrow windows first), 6 stars
        for (int pri = 1; pri <= 6; pri++)
            for (;;)
            {
                struct ev *e = 0;
                for (int i = 0; i < nev; i++)
                    if (evs[i].pri == pri && evs[i].s == -1
                        && (!e || evs[i].smax - evs[i].smin < e->smax - e->smin))
                        e = &evs[i];
                if (!e)
                    break;
                if (!place(e))
                {
                    e->s = -2;          // tried; it doesn't fit this line
                    if (e->kind == K_COLOUR)
                        stat_colour++;
                    else if (e->kind >= K_PF0)
                        stat_pf++;
                    else if (pri == 2 || pri == 3)
                        stat_late++;
                }
            }

        // a cloud with a write that found no room is left off this line
        for (int i = 0; i < nev; i++)
            if (evs[i].kind == K_CLOUD && evs[i].s < 0)
            {
                for (int j = 0; j < nev; j++)
                    if (evs[j].kind == K_CLOUD)
                        evs[j].s = -2;
                start = sky(line);
                stat_cloud++;
                break;
            }
        k_line(start, col[0], col[1]);
        for (;;)
        {
            struct ev *next = 0;
            for (int i = 0; i < nev; i++)
                if (evs[i].s >= 0 && (!next || evs[i].s < next->s))
                    next = &evs[i];
            if (!next)
                break;
            if (k_write(next->frag, next->value, next->s, next->s) >= 0)
            {
                int o = next->obj;
                switch (next->kind)
                {
                case K_GRP: grp[o] = next->value; break;
                case K_NUSIZ: nus[o] = next->value; break;
                case K_ENAM: enam[o] = next->value; break;
                case K_RESP: px[o] = aim(to[o]); break;
                case K_HMP: hm_dirty[o] = 1; break;
                case K_HMCLEAR: hm_dirty[o] = 0; break;
                case K_PF0: pf[0] = next->value; break;
                case K_PF1: pf[1] = next->value; break;
                case K_PF2: pf[2] = next->value; break;
                }
            }
            next->s = -1;
        }
    }
}

// ---------------------------------------------------------------- the frame

static void init(void)
{
    extern unsigned char __bss_start[], __bss_end[];
    for (unsigned char *p = __bss_start; p < __bss_end; p++)
        *p = 0;
    for (int i = 0; i < 35; i++)
        set_step(i, 1, 0);
    // level on the floor, apart
    cloud_x[0] = 12 << 8;
    cloud_x[1] = 88 << 8;
    cloud_x[2] = 124 << 8;
    cx[STELLA] = 30;
    cx[ALEX] = 52;
    cx[MARCUS] = 84;
    cx[FLICKER] = 110;
    for (int c = 0; c < CAST; c++)
        cy[c] = FLOOR - HEIGHT[c];
    face[ALEX] = face[MARCUS] = face[FLICKER] = 0;
    face[STELLA] = 1;
    seed = 0x2468ACE1;
}

static void play(void)
{
    unsigned char stick = RAM[_SWCHA];
    unsigned char sw = RAM[_SWCHB];
    int fire = !(RAM[_INPT4] & 0x80);
    int select = !(sw & 0x02);
    frames++;

    if (fire && !last_fire)
        held = held == CAST - 1 ? 0 : held + 1;
    // the time of day: SELECT skips to the next fade, and the left
    // difficulty switch at A runs the clock 16 times as fast (both for
    // trying it out)
    if (select && !last_select)
    {
        part = (part | 1) == part ? (part == 7 ? 1 : part + 2) : part + 1;
        part_time = 0;
    }
    time_of_day(sw & 0x40 ? 16 : 1);
    last_fire = fire;
    last_select = select;

    int dx = !(stick & 0x80) ? 1 : !(stick & 0x40) ? -1 : 0;
    int dy = !(stick & 0x20) ? 1 : !(stick & 0x10) ? -1 : 0;
    move(held, dx, dy);
    drift();

    if (sw & 0x80)              // right difficulty A: everyone shuffles
    {
        for (int c = 0; c < CAST; c++)
        {
            unsigned int r = rng();
            if ((r & 15) == 0)
                shuffle_dx[c] = STEP[(r >> 4) & 3];
            if (((r >> 8) & 15) == 0)
                shuffle_dy[c] = STEP[(r >> 12) & 3];
            move(c, shuffle_dx[c] * (1 + (r >> 20 & 1)), shuffle_dy[c] * (1 + (r >> 21 & 1)));
        }
        if ((rng() & 63) == 0)
            held = rng() & 3;
    }
}

static void report(void)
{
    unsigned char *info = RAM + _INFO;
    info[0] = kfail;
    info[1] = part;
    info[2] = held;
    info[3] = stat_colour;
    info[4] = stat_late;
    info[5] = stat_resp;
    info[6] = stat_eyes;
    info[7] = frames;
    for (int c = 0; c < CAST; c++)
    {
        info[8 + 4 * c] = cx[c];
        info[9 + 4 * c] = cy[c];
        info[10 + 4 * c] = face[c];
        info[11 + 4 * c] = eyes_open[c];
    }
    int v = kv - (RAM + _VALS), j = kj - (RAM + _JUMPS);
    info[24] = v & 0xFF;
    info[25] = v >> 8;
    info[26] = j & 0xFF;
    info[27] = j >> 8;
    info[28] = missile[0];
    info[29] = missile[1];
    info[30] = stat_pf;
    info[31] = stat_cloud;
}

// The ARM is called twice a frame (#106). In overscan, once the picture
// is drawn: the rules, the plan, and the top of the next frame's lines.
// In vertical blank: the rest of them. A busy line costs about ten quiet
// ones and a cloud's line three, so the split falls where half the
// frame's work is done.
static int split;

static void overscan(void)
{
    play();
    plan();
    tabulate();
    stat_eyes = !eyes_open[STELLA] + !eyes_open[MARCUS];
    static const unsigned char WORK[4] = {1, 10, 3, 10};
    int work = 0, done = 0;
    for (int line = 0; line < LINES; line++)
        work += WORK[busy[line]];
    for (split = 0; split < LINES && done * 2 < work; split++)
        done += WORK[busy[split]];
    draw_start();
    draw_lines(0, split);
}

int main(void)
{
    int fn = RAM[_RUN_FUNC];
    if (fn == _FN_INIT)
    {
        init();
        overscan();             // the first frame has no overscan before it
    }
    else if (fn == _FN_OVERSCAN)
        overscan();
    else
    {
        draw_lines(split, LINES);
        k_end();
        report();
    }
    return 0;
}
