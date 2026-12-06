// Stella Was Aware, prototype 3: a room whose down points at a wall
// (decisions #103, #110).
//
// The four play by Game 3's rules (src/arm/rules.c, matched to its ROM
// frame by frame) in a room whose floor is the left wall, or the right:
// SELECT changes which. The rules never learn it: they run in a frame
// where down is down, and the frame is turned onto the screen. On screen
// the four turn with their room, feet to the wall (#110), and the sky
// stays at the top.
//
// Turned, every character is columns 2 pixels wide (a du along gravity is
// two pixels): a sprite at double width draws one exactly. Stella is nine
// columns, so her sprite draws eight and its missile, at 2 pixels, the
// ninth, her crown, which is solid. Standing on a wall the four line up
// one above another, and the two sprites are shared out down the screen
// as in Game 3, moved between characters on a free line. A third
// character on the same lines as two others has to wait for a frame: the
// one that has waited longest goes first. tools/check_proto3.py counts
// how often.
//
// The stick: up and down walk along the wall, fire jumps away from it,
// and the stick pushed across, either way, with fire takes the next
// character (Game 3's down and fire). Across is never a walk here, so
// either way will do, and nobody has to work out which way the floor is. The left difficulty switch at A runs the
// day 16 times as fast; the right at A plays the stick at random, for
// the checks.

#include "kernel.h"
#include "rules.h"

#define SCREEN_H 192

enum { STELLA, ALEX, MARCUS, FLICKER, CAST };

// the rules' sizes: width along the floor in pixels, height along
// gravity in du (src/arm/rules.c)
static const unsigned char TW[CAST] = {8, 16, 8, 6};
static const unsigned char TH[CAST] = {9, 3, 6, 4};
static const unsigned char COLOUR[CAST] = {0x38, 0xCE, 0x84, 0x66};

// eyes (#23): two dark pixels when held, one when not, facing either way
static const unsigned char EYES[4] = {0xAF, 0xF5, 0xBF, 0xFD};
static const unsigned char FLICK_EYES[4] = {0xAC, 0xD4, 0xBC, 0xF4};
#define FLICK_BODY 0xFC
#define FLICK_RIM 0x78

#define SIZES 0x15              // NUSIZ: a sprite twice as wide, its missile 2 px

// The room, in the rules' frame: down is down, x along the floor in
// pixels (a scanline on the screen), y toward the floor in du (two pixels
// across the screen). The floor is 16 px thick against the wall; the
// ceiling mirrors it, as the playfield mirrors every room (#108), and so
// do the two steps.
static const rules_room ROOM = {
    //        ceiling  steps hanging    steps standing   floor
    .top   = {0,       8,   8,          56,  64,         72},
    .bot   = {8,       24,  16,         72,  72,         80},
    .left  = {0,       40,  120,        40,  120,        0},
    .right = {192,     72,  140,        72,  140,        192},
    // the first box whose top is in band b (8 du) or below
    .band_start = {0, 1, 3, 3, 3, 3, 3, 3, 4, 5, 6, 6, 6, 6, 6, 6, 6,
                   6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6},
    .solids = {0, 1, 2, 3, 4, 5, 0xFF},
    .solid_top = 0,
    .solid_bot = 80,
    .x_min = 0,
    .x_max = SCREEN_H,
    .done_mask = 0x0F,          // homes nobody can reach: never done
    .home_y = {255, 255, 255, 255},
};

// set by init(): the build allows no initialised variables (arm.ld)
static rules_world world;
static int grav;                // RULES_GRAV_LEFT or RULES_GRAV_RIGHT
static int frames, last_select;
static unsigned int seed;
static int sx[CAST], sy[CAST], sw[CAST], sh[CAST];  // on the screen
static int drawn[CAST], wait[CAST];
static int stat_blinks;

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
    return line >= sy[c] && line < sy[c] + sh[c];
}

// a character's row, upright, as Game 3 draws it: row 0 the head
static unsigned char upright(int c, int row)
{
    int look = (c == world.active ? 0 : 2) + world.face[c];
    if (c == FLICKER)
    {
        if (row == 0 || row == 3)
            return FLICK_RIM;
        return row == 1 ? FLICK_EYES[look] : FLICK_BODY;
    }
    return row == 1 ? EYES[look] : 0xFF;
}

// Turned: on line i of a character, column k from the left (2 px each)
// is the upright row it came from and the upright pixel is the line. A
// floor on the left puts the feet at the left (column 0 the last row) and
// the frame's left at the top; on the right, the other way round. The
// sprite's eight bits come back, and *crown is Stella's ninth column.
static unsigned char turned(int c, int line, int *crown)
{
    int i = line - sy[c], h = TH[c], w = TW[c];
    int u = grav == RULES_GRAV_LEFT ? i : w - 1 - i;    // the upright pixel
    int b = c == ALEX ? u >> 1 : u;                      // Alex is twice as wide
    unsigned char g = 0;
    *crown = 0;
    for (int k = 0; k < h; k++)
    {
        int row = grav == RULES_GRAV_LEFT ? h - 1 - k : k;
        if (!(upright(c, row) >> (7 - b) & 1))
            continue;
        int col = k;
        if (c == STELLA)
        {
            // the crown, row 0, is the missile's: at the right on a left
            // floor, at the left on a right one
            if (row == 0)
            {
                *crown = 1;
                continue;
            }
            if (grav == RULES_GRAV_RIGHT)
                col = k - 1;
        }
        g |= (unsigned char)(0x80 >> col);
    }
    return g;
}

// where a character's sprite is drawn, and Stella's missile
static int sprite_x(int c)
{
    return c == STELLA && grav == RULES_GRAV_RIGHT ? sx[c] + 2 : sx[c];
}

static int crown_x(void)
{
    return grav == RULES_GRAV_LEFT ? sx[STELLA] + 16 : sx[STELLA];
}

// where a sprite is put: the TIA draws a stretched sprite one pixel
// right of where it is placed
static int aim(int c)
{
    return sprite_x(c) - 1;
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

static struct seg segs[2][CAST];
static int nsegs[2];
static int crown_reg;           // the sprite drawing Stella, whose missile is her crown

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

static int moves_on(int p, int line)
{
    for (int i = 1; i < nsegs[p]; i++)
        if (segs[p][i].move == line)
            return i;
    return -1;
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

// the segment of sprite p on a line, or -1
static int seg_at(int p, int line)
{
    for (int i = 0; i < nsegs[p]; i++)
        if (line >= segs[p][i].top && line < segs[p][i].end)
            return i;
    return -1;
}

// Each character to a sprite, the one that has waited longest first. One
// that finds no sprite free waits for the next frame.
static void plan(void)
{
    nsegs[0] = nsegs[1] = 0;
    int order[CAST];
    for (int c = 0; c < CAST; c++)
        order[c] = c;
    for (int a = 1; a < CAST; a++)          // by wait, longest first
        for (int b = a; b > 0 && wait[order[b]] > wait[order[b - 1]]; b--)
        {
            int t = order[b];
            order[b] = order[b - 1];
            order[b - 1] = t;
        }
    crown_reg = -1;
    for (int k = 0; k < CAST; k++)
    {
        int c = order[k];
        int p = add_seg(0, c, sy[c], sy[c] + sh[c]) ? 0
              : add_seg(1, c, sy[c], sy[c] + sh[c]) ? 1 : -1;
        drawn[c] = p >= 0;
        if (p >= 0)
            wait[c] = 0;
        else
        {
            wait[c]++;
            stat_blinks++;
        }
        if (c == STELLA && p >= 0)
            crown_reg = p;
    }
    for (int p = 0; p < 2; p++)
        for (int i = 1; i < nsegs[p]; i++)
            segs[p][i].move = move_line(p, i);
}

// ---------------------------------------------------------------- the sky
// Bands all game long, the time of day running on the time played (#106,
// #107), clouds the background colour changed mid-line. As prototype 1,
// without the stars: here the playfield is the room's.

enum { DAY, DUSK, NIGHT, DAWN };

static const unsigned char BANDS[4][12] = {
    {0x92, 0x94, 0x96, 0xA6, 0xA8, 0xB6, 0xB8, 0xD8, 0x28, 0x2A, 0x1A, 0x1C},
    {0x72, 0x62, 0x54, 0x44, 0x46, 0x36, 0x28, 0x2A, 0x2C, 0x1C, 0x1E, 0x1E},
    {0x00, 0x00, 0x80, 0x80, 0x80, 0x90, 0x90, 0x70, 0x70, 0x72, 0x62, 0x62},
    {0x82, 0x72, 0x74, 0x64, 0x56, 0x48, 0x4A, 0x3A, 0x2C, 0x1C, 0x1E, 0x1E}};
static const unsigned char CLOUD_COLOUR[4] = {0x0E, 0x3C, 0x04, 0x4C};

#define FADE 600
struct part
{
    unsigned char from, to;
    unsigned short frames;
};
static const struct part CYCLE[8] = {
    {DAY, DAY, 3600}, {DAY, DUSK, FADE}, {DUSK, DUSK, 900}, {DUSK, NIGHT, FADE},
    {NIGHT, NIGHT, 3000}, {NIGHT, DAWN, FADE}, {DAWN, DAWN, 900}, {DAWN, DAY, FADE}};

static int part, part_time;
static unsigned char band_colour[12], cloud_colour;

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

// nothing behind the four takes their colour, nor the room's grey
static int not_cast(int c)
{
    for (int k = 0; k < CAST; k++)
        if (c == COLOUR[k])
            c += 2;
    if (c == 0x06)
        c += 2;
    return c;
}

static void time_of_day(int steps)
{
    part_time += steps;
    while (part_time >= CYCLE[part].frames)
    {
        part_time -= CYCLE[part].frames;
        part = part == 7 ? 0 : part + 1;
    }
    struct part p = CYCLE[part];
    int to_night = p.to == NIGHT || p.to == DUSK;
    for (int b = 0; b < 12; b++)
    {
        int c = BANDS[p.from][b];
        if (p.from != p.to)
        {
            int order = to_night ? b : 11 - b;
            int t = part_time - order * (FADE / 24);
            int q = t <= 0 ? 0 : t >= FADE / 2 ? 256 : (t * 874) >> 10;
            c = fade(BANDS[p.from][b], BANDS[p.to][b], q);
        }
        band_colour[b] = not_cast(c);
    }
    int q = p.from == p.to ? 256 : (part_time * 437) >> 10;
    cloud_colour = not_cast(p.from == p.to ? CLOUD_COLOUR[p.from]
                                           : fade(CLOUD_COLOUR[p.from], CLOUD_COLOUR[p.to], q));
}

static int sky(int line)
{
    return band_colour[line >> 4];
}

#define CLOUDS 3
static const unsigned char CLOUD_TOP[CLOUDS] = {8, 34, 60};
// Parallax: the higher a cloud, the further off it is, so it is
// smaller, thinner and slower; the low one is near, wide and quick.
static const unsigned char CLOUD_W[CLOUDS] = {36, 48, 64};
static const unsigned char CLOUD_ROW[CLOUDS] = {2, 3, 4};    // lines a row
static const unsigned char CLOUD_IN0[CLOUDS] = {7, 10, 12};  // the top row's inset
static const unsigned char CLOUD_IN3[CLOUDS] = {4, 5, 6};    // and the bottom's
static const unsigned char CLOUD_SPEED[CLOUDS] = {8, 18, 36};  // 256ths of a pixel a frame
static int cloud_x[CLOUDS];

static void drift(void)
{
    for (int k = 0; k < CLOUDS; k++)
    {
        cloud_x[k] += CLOUD_SPEED[k];
        if (cloud_x[k] >= 160 << 8)
            cloud_x[k] -= 160 << 8;
    }
}

static int cloud_on(int line, int *x1, int *x2)
{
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

static unsigned char busy[LINES + 1];
#define CLOUDY 2

static int cloud_writes(int line, int *start, int colour[4], int at[4])
{
    int x1, x2, sky_c = sky(line), n = 0;
    *start = sky_c;
    if (!(busy[line] & CLOUDY) || !cloud_on(line, &x1, &x2))
        return 0;
    int cc = cloud_colour;
    int spans[2][2], ns = 0;
    if (x2 > 160 + 10)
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
        for (int i = m > 0 ? m : 1; i < n; i++)
            if (at[i] - at[i - 1] < 8)
            {
                n = m;
                break;
            }
    }
    return n;
}

// ---------------------------------------------------------------- the room
// The room on the screen, as the mirrored playfield: the left half's
// PF0, PF1, PF2 on each line, from the room's boxes turned onto the
// screen. PF0 (the walls) is the same all the way down: it is set in
// vertical blank and never written again, since a line's PF0 can't be
// written in time. Only the lines where PF1 or PF2 change are kept.

#define MAX_ROWS 16
static unsigned char row_line[MAX_ROWS], row_pf[MAX_ROWS][3];
static int nrows;

static void room_picture(void)
{
    static const rules_screen screen = {160, SCREEN_H};
    int bx[RULES_MAX_BOXES], by[RULES_MAX_BOXES], bw[RULES_MAX_BOXES], bh[RULES_MAX_BOXES];
    int n = ROOM.band_start[RULES_BANDS];
    for (int b = 0; b < n; b++)
    {
        uint16_t x, y;
        uint8_t w, h;
        rules_rect_to_screen(grav, &screen, ROOM.left[b], ROOM.top[b],
                             (uint8_t)(ROOM.right[b] - ROOM.left[b]),
                             (uint8_t)(ROOM.bot[b] - ROOM.top[b]), &x, &y, &w, &h);
        bx[b] = x;
        by[b] = y;
        bw[b] = w;
        bh[b] = h;
    }
    unsigned char last[3] = {0xFF, 0xFF, 0xFF};
    nrows = 0;
    for (int line = 0; line < SCREEN_H && nrows < MAX_ROWS; line++)
    {
        unsigned int bits = 0;              // the left half, bit 0 leftmost
        for (int b = 0; b < n; b++)
            if (line >= by[b] && line < by[b] + bh[b] && bx[b] < 80)
            {
                int end = bx[b] + bw[b] > 80 ? 80 : bx[b] + bw[b];
                for (int p = bx[b] >> 2; p < (end + 3) >> 2; p++)
                    bits |= 1u << p;
            }
        static const unsigned char REVERSE[16] = {0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15};
        unsigned char pf[3];
        pf[0] = (unsigned char)((bits & 15) << 4);
        pf[1] = (unsigned char)(REVERSE[(bits >> 4) & 15] << 4 | REVERSE[(bits >> 8) & 15]);
        pf[2] = (unsigned char)(bits >> 12);
        if (pf[0] != last[0] || pf[1] != last[1] || pf[2] != last[2])
        {
            row_line[nrows] = line;
            for (int k = 0; k < 3; k++)
                row_pf[nrows][k] = last[k] = pf[k];
            nrows++;
        }
    }
}

// ---------------------------------------------------------------- the lines

enum { K_RESP, K_HMP, K_HMCLEAR, K_GRP, K_ENAM, K_CLOUD, K_PF1, K_PF2 };

struct ev
{
    unsigned short frag;
    unsigned char value, smin, smax, pri, kind, obj;
    signed char s;
};

#define MAXEV 16
static struct ev evs[MAXEV];
static int nev;
static int placed[MAXEV + 1];
static int nplaced;

static int stat_late, stat_resp, stat_cloud, stat_room;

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

static int before(int x)
{
    return (int)div3(x + 68) - 1;
}

static int after(int x, int w)
{
    return (int)div3(x + w + 68 + 2) + 1;
}

// what each object shows on a line
static void wanted(int line, int grp[2], int enam[2], int who[2])
{
    for (int p = 0; p < 2; p++)
    {
        int i = line < LINES ? seg_at(p, line) : -1;
        int c = i >= 0 ? segs[p][i].c : -1, crown = 0;
        who[p] = c;
        grp[p] = c >= 0 ? turned(c, line, &crown) : 0;
        enam[p] = c == STELLA && crown ? 2 : 0;
    }
}

// the room's PF0, PF1, PF2 on a line
static const unsigned char *room_row(int line)
{
    int r = 0;
    while (r + 1 < nrows && row_line[r + 1] <= line)
        r++;
    return row_pf[r];
}

// the objects' registers as the TIA will have them, line by line
static int grp[2], enam[2], px[2], hm_dirty[2], pf[3];

static void draw_start(void)
{
    grp[0] = grp[1] = enam[0] = enam[1] = hm_dirty[0] = hm_dirty[1] = 0;
    unsigned char *pos = RAM + _POS;
    for (int p = 0; p < 2; p++)
    {
        int c = nsegs[p] ? segs[p][0].c : -1;
        px[p] = c >= 0 ? aim(c) : 0;
    }
    pos[0] = SIZES;
    pos[1] = SIZES;
    pos[2] = 0x01;              // CTRLPF: the playfield mirrored
    pos[3] = 0x06;              // the room's grey
    pos[4] = px[0];
    pos[5] = px[1];
    pos[6] = crown_x() + 1;     // both missiles at Stella's crown: whichever
    pos[7] = crown_x() + 1;     // sprite draws her, its missile is it
    int wg[2], we[2], who[2];
    wanted(0, wg, we, who);
    for (int k = 0; k < 2; k++)
    {
        pos[8 + k] = grp[k] = wg[k];
        pos[10 + k] = enam[k] = we[k];
    }
    for (int k = 0; k < 3; k++)
        pos[12 + k] = pf[k] = row_pf[0][k];
    set_stream(PLACES, _POS);
    stat_late = stat_resp = stat_cloud = stat_room = 0;
    k_begin();
}

static void draw_lines(int from, int to)
{
    for (int line = from; line < to; line++)
    {
        // the room: this line's row and the next's. A new row's PF1 and
        // PF2 are written at the end of the line before (mirrored, the
        // right half draws PF2 till pixel 111 and PF1 till 143), or if
        // that found no room, at the start of the line, before the left
        // half draws them (PF1 from pixel 16, PF2 from 48).
        const unsigned char *now = room_row(line), *soon_pf = room_row(line + 1);
        int room_late = now[1] != pf[1] || now[2] != pf[2];
        int room_next = line + 1 < LINES && (soon_pf[1] != now[1] || soon_pf[2] != now[2]);

        if (!((busy[line] & 1) | grp[0] | grp[1] | enam[0] | enam[1] | hm_dirty[0] | hm_dirty[1]
              | room_late | room_next))
        {
            int start, colour[4], at[4];
            int n = cloud_writes(line, &start, colour, at);
            k_line(start, 0, 0);
            for (int i = 0; i < n; i++)
                k_write(FRAG(COLUBK), colour[i], at[i] - 1, at[i] + 1);
            continue;
        }

        int wg[2], we[2], who[2], ng[2], ne[2], nwho[2];
        wanted(line, wg, we, who);
        wanted(line + 1, ng, ne, nwho);
        nev = 0;
        nplaced = 0;

        // 1. sprites moved on this line: a strobe first, the rest around it
        int resp_s[2] = {-1, -1}, to[2] = {-1, -1}, soon[2] = {0, 0};
        for (int p = 0; p < 2; p++)
        {
            int i = moves_on(p, line);
            if (i < 0)
                continue;
            to[p] = segs[p][i].c;
            soon[p] = segs[p][i].top == line + 1;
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
        for (int p = 0; p < 2; p++)
            if (resp_s[p] >= 0)
            {
                int v = 3 * resp_s[p] - 63 - aim(to[p]);
                ev_add(FRAG(HMP0) + p * 64, (v & 15) << 4, 27, 70, 2, K_HMP, p);
                if (soon[p])
                {
                    int from_s = after(px[p], 16);
                    if (from_s > resp_s[p] + 1)
                        from_s = resp_s[p] + 1;
                    ev_add(FRAG(GRP0) + p * 64, ng[p], from_s, 70, 2, K_GRP, p);
                }
            }

        // 2. a sprite moved on the line before stops moving
        for (int p = 0; p < 2; p++)
            if (hm_dirty[p] && resp_s[p] < 0)
                ev_add(FRAG(HMP0) + p * 64, 0, 27, 70, 2, K_HMCLEAR, p);

        // 3. the colours: a register draws one character a line here
        int col[2];
        for (int r = 0; r < 2; r++)
            col[r] = who[r] >= 0 ? COLOUR[who[r]] : 0;

        // 4. writes the line before missed: now, before the object
        for (int p = 0; p < 2; p++)
            if (grp[p] != wg[p] && resp_s[p] < 0)
                ev_add(FRAG(GRP0) + p * 64, wg[p], 26, before(px[p]), 3, K_GRP, p);
        for (int m = 0; m < 2; m++)
            if (enam[m] != we[m])
                ev_add(FRAG(ENAM0) + m * 64, we[m], 26, before(crown_x()), 3, K_ENAM, m);

        // 5. the next line's changes, after the object's place on this one
        for (int p = 0; p < 2; p++)
            if (resp_s[p] < 0 && ng[p] != wg[p] && line + 1 < LINES)
                ev_add(FRAG(GRP0) + p * 64, ng[p], after(px[p], 16), 70, 4, K_GRP, p);
        for (int m = 0; m < 2; m++)
            if (ne[m] != we[m] && line + 1 < LINES)
                ev_add(FRAG(ENAM0) + m * 64, ne[m], after(crown_x(), 2), 70, 4, K_ENAM, m);

        // 6. the room: first, before the characters' next pictures
        if (room_late)
        {
            if (now[1] != pf[1])
                ev_add(FRAG(PF1), now[1], 26, 28, 1, K_PF1, 0);
            if (now[2] != pf[2])
                ev_add(FRAG(PF2), now[2], 26, 38, 1, K_PF2, 0);
        }
        if (room_next)
        {
            if (soon_pf[2] != now[2])
                ev_add(FRAG(PF2), soon_pf[2], 60, 62, 1, K_PF2, 0);
            if (soon_pf[1] != now[1])
                ev_add(FRAG(PF1), soon_pf[1], 70, 70, 1, K_PF1, 0);
        }

        // 7. a cloud, if there's time: its writes all or none
        int start, colour[4], at[4];
        int ncloud = cloud_writes(line, &start, colour, at);
        for (int i = 0; i < ncloud; i++)
            ev_add(FRAG(COLUBK), colour[i], at[i] - 1, at[i] + 1, 5, K_CLOUD, i);

        for (int pri = 1; pri <= 5; pri++)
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
                    e->s = -2;
                    if (e->kind == K_PF1 || e->kind == K_PF2)
                        stat_room++;
                    else if (pri == 2 || pri == 3)
                        stat_late++;
                }
            }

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
                case K_ENAM: enam[o] = next->value; break;
                case K_RESP: px[o] = aim(to[o]); break;
                case K_HMP: hm_dirty[o] = 1; break;
                case K_HMCLEAR: hm_dirty[o] = 0; break;
                case K_PF1: pf[1] = next->value; break;
                case K_PF2: pf[2] = next->value; break;
                }
            }
            next->s = -1;
        }
    }
}

// ---------------------------------------------------------------- the frame

static void place_cast(void)
{
    static const rules_screen screen = {160, SCREEN_H};
    for (int c = 0; c < CAST; c++)
    {
        uint16_t x, y;
        uint8_t w, h;
        rules_rect_to_screen(grav, &screen, world.x[c], world.y[c], TW[c], TH[c], &x, &y, &w, &h);
        sx[c] = x;
        sy[c] = y;
        sw[c] = w;
        sh[c] = h;
    }
}

static void tabulate(void)
{
    for (int line = 0; line <= LINES; line++)
        busy[line] = 0;
    for (int c = 0; c < CAST; c++)
    {
        int top = sy[c] > 0 ? sy[c] - 1 : 0;
        for (int line = top; line < sy[c] + sh[c] && line < LINES; line++)
            busy[line] = 1;
    }
    for (int p = 0; p < 2; p++)
        for (int i = 1; i < nsegs[p]; i++)
            busy[segs[p][i].move] = 1;
    for (int k = 0; k < CLOUDS; k++)
        for (int line = CLOUD_TOP[k]; line < CLOUD_TOP[k] + 4 * CLOUD_ROW[k]; line++)
            busy[line] |= CLOUDY;
}

static void init(void)
{
    extern unsigned char __bss_start[], __bss_end[];
    for (unsigned char *p = __bss_start; p < __bss_end; p++)
        *p = 0;
    for (int i = 0; i < 35; i++)
        set_step(i, 1, 0);
    cloud_x[0] = 12 << 8;
    cloud_x[1] = 88 << 8;
    cloud_x[2] = 124 << 8;
    seed = 0x2468ACE1;
    grav = RULES_GRAV_LEFT;
    // the four on the floor, apart: Stella on the near step
    rules_init(&world, &ROOM);
    static const unsigned char X[CAST] = {48, 12, 92, 150};
    static const unsigned char FEET[CAST] = {56, 72, 72, 72};
    for (int c = 0; c < CAST; c++)
    {
        world.x[c] = X[c];
        world.y[c] = (uint8_t)(FEET[c] - TH[c]);
        world.check_x[c] = world.x[c];
        world.check_y[c] = world.y[c];
        world.grav[c] = RULES_GRAV_DOWN;    // the rules' frame: down is down
    }
    room_picture();
}

// the stick, turned into the rules' frame: along the wall is the rules'
// left and right, and across it, either way, their down
static int input(void)
{
    unsigned char stick = RAM[_SWCHA];
    if (RAM[_SWCHB] & 0x80)                 // right difficulty A: at random
        stick = (unsigned char)(rng() | 0x0F);
    int up = !(stick & 0x10), down = !(stick & 0x20);
    int left = !(stick & 0x40), right = !(stick & 0x80);
    int fire = !(RAM[_INPT4] & 0x80);
    if (RAM[_SWCHB] & 0x80)
        fire = (rng() & 31) == 0;
    int in = fire ? RULES_FIRE : 0;
    if (grav == RULES_GRAV_LEFT)
    {
        // the frame's left to right runs down the screen
        in |= (up ? RULES_LEFT : 0) | (down ? RULES_RIGHT : 0);
    }
    else
    {
        // on the right wall it runs up the screen
        in |= (up ? RULES_RIGHT : 0) | (down ? RULES_LEFT : 0);
    }
    if (left || right)
        in |= RULES_DOWN;
    return in;
}

static void play(void)
{
    int select = !(RAM[_SWCHB] & 0x02);
    frames++;
    if (select && !last_select)
    {
        // the other wall: the rules' frame is the same room either way,
        // so only the picture turns
        grav = grav == RULES_GRAV_LEFT ? RULES_GRAV_RIGHT : RULES_GRAV_LEFT;
        room_picture();
    }
    last_select = select;
    time_of_day(RAM[_SWCHB] & 0x40 ? 16 : 1);
    rules_frame(&world, input());
    drift();
    place_cast();
}

static void report(void)
{
    unsigned char *info = RAM + _INFO;
    info[0] = kfail;
    info[1] = grav;
    info[2] = world.active;
    info[3] = stat_room;
    info[4] = stat_late;
    info[5] = stat_resp;
    info[6] = stat_blinks;
    info[7] = frames;
    for (int c = 0; c < CAST; c++)
    {
        info[8 + 4 * c] = sx[c];
        info[9 + 4 * c] = sy[c];
        info[10 + 4 * c] = world.face[c];
        info[11 + 4 * c] = drawn[c];
    }
    int v = kv - (RAM + _VALS), j = kj - (RAM + _JUMPS);
    info[24] = v & 0xFF;
    info[25] = v >> 8;
    info[26] = j & 0xFF;
    info[27] = j >> 8;
    info[28] = crown_reg;
    info[29] = part;
    info[30] = stat_cloud;
    info[31] = world.on_ground[0] | world.on_ground[1] << 1 | world.on_ground[2] << 2
             | world.on_ground[3] << 3;
}

static int split;

static void overscan(void)
{
    play();
    stat_blinks = 0;
    plan();
    tabulate();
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
        overscan();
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
