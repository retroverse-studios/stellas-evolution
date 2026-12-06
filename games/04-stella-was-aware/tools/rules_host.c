// rules_host: src/arm/rules.c on the Mac, for tools/check_rules.py.
//
// Reads words and numbers on stdin and prints each frame's state. A
// room comes first, then any number of cases in it, then another room,
// and so on:
//
//   room
//     boxes N        then N lines of top bot left right
//     bands          33 numbers: band_start
//     solids K       then K box numbers
//     limits         solid_top solid_bot
//     walls          x_min x_max
//     static         has top bot left right
//     homes          y left right, for each of the four
//     switch         top left right flick
//     done           done_mask
//     gate           side top
//   case NAME
//     each of the four: x y ylo vy on_ground face on_head heads check_x check_y
//     then: active fire_prev frame moved fused froot home_mask on_sw here
//           cast back_n done
//     flipat K T B   any number of these, each before "frames": before
//                    frame K (from 1) the room turns over within [T, B]
//                    (rules_flip_room, rules_flip_world)
//     frames N       then N inputs (RULES_ bits)
//   flip T B         the current room turned over: printed as "R " lines,
//                    in the room's own format above
//   rect G W H x y w h
//                  a rectangle of frame G on a screen W by H, and back:
//                  "rect G sx sy sw sh x y w h to back same"
//
// For each case it prints "case NAME", then a line a frame: the job,
// each character's ten numbers as above, then active fire_prev frame
// moved fused froot home_mask on_sw back_n done. A frame that asks for
// a room change ends the case. Where the room turns over it prints
// first "flip" and the same numbers without the job: the cast as the
// turn left it, before that frame's physics.
//
//   cc -O2 -Wall -Wextra -Isrc/arm -o build/rules_host tools/rules_host.c

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../src/arm/rules.c"

static rules_room room, flipped[2];
static rules_world w;

static int num(void)
{
    int v;
    if (scanf("%d", &v) != 1)
    {
        fprintf(stderr, "rules_host: a number was expected\n");
        exit(2);
    }
    return v;
}

static void word(const char *want)
{
    char got[32];
    if (scanf("%31s", got) != 1 || strcmp(got, want))
    {
        fprintf(stderr, "rules_host: \"%s\" was expected\n", want);
        exit(2);
    }
}

static void print_room(const rules_room *r, const char *tag)
{
    int n = r->band_start[RULES_BANDS];
    printf("%s room\n%s boxes %d\n", tag, tag, n);
    for (int b = 0; b < n; b++)
        printf("%s %d %d %d %d\n", tag, r->top[b], r->bot[b], r->left[b], r->right[b]);
    printf("%s bands", tag);
    for (int b = 0; b <= RULES_BANDS; b++)
        printf(" %d", r->band_start[b]);
    int k = 0;
    while (r->solids[k] != 0xFF)
        k++;
    printf("\n%s solids %d", tag, k);
    for (int s = 0; s < k; s++)
        printf(" %d", r->solids[s]);
    printf("\n%s limits %d %d\n", tag, r->solid_top, r->solid_bot);
    printf("%s walls %d %d\n", tag, r->x_min, r->x_max);
    printf("%s static %d %d %d %d %d\n", tag, r->has_static, r->cor_top, r->cor_bot, r->cor_l, r->cor_r);
    printf("%s homes", tag);
    for (int c = 0; c < RULES_CAST; c++)
        printf(" %d %d %d", r->home_y[c], r->home_l[c], r->home_r[c]);
    printf("\n%s switch %d %d %d %d\n", tag, r->sw_top, r->sw_l, r->sw_r, r->sw_flick);
    printf("%s done %d\n%s gate %d %d\n", tag, r->done_mask, tag, r->gate_side, r->gate_top);
}

static void print_state(void)
{
    for (int c = 0; c < RULES_CAST; c++)
        printf(" %d %d %d %d %d %d %d %d %d %d", w.x[c], w.y[c], w.ylo[c], w.vy[c],
               w.on_ground[c], w.face[c], w.on_head[c], w.heads[c], w.check_x[c], w.check_y[c]);
    printf(" %d %d %d %d %d %d %d %d %d %d\n", w.active, w.fire_prev, w.frame, w.moved,
           w.fused, w.froot, w.home_mask, w.on_sw, w.back_n, w.done);
}

static void read_room(void)
{
    memset(&room, 0, sizeof room);
    word("boxes");
    int n = num();
    if (n > RULES_MAX_BOXES)
    {
        fprintf(stderr, "rules_host: %d boxes, more than %d\n", n, RULES_MAX_BOXES);
        exit(2);
    }
    for (int b = 0; b < n; b++)
    {
        room.top[b] = num();
        room.bot[b] = num();
        room.left[b] = num();
        room.right[b] = num();
    }
    word("bands");
    for (int b = 0; b <= RULES_BANDS; b++)
        room.band_start[b] = num();
    word("solids");
    int k = num();
    if (k > RULES_MAX_SOLIDS)
    {
        fprintf(stderr, "rules_host: %d solids, more than %d\n", k, RULES_MAX_SOLIDS);
        exit(2);
    }
    for (int s = 0; s < k; s++)
        room.solids[s] = num();
    room.solids[k] = 0xFF;
    word("limits");
    room.solid_top = num();
    room.solid_bot = num();
    word("walls");
    room.x_min = num();
    room.x_max = num();
    word("static");
    room.has_static = num();
    room.cor_top = num();
    room.cor_bot = num();
    room.cor_l = num();
    room.cor_r = num();
    word("homes");
    for (int c = 0; c < RULES_CAST; c++)
    {
        room.home_y[c] = num();
        room.home_l[c] = num();
        room.home_r[c] = num();
    }
    word("switch");
    room.sw_top = num();
    room.sw_l = num();
    room.sw_r = num();
    room.sw_flick = num();
    word("done");
    room.done_mask = num();
    word("gate");
    room.gate_side = num();
    room.gate_top = num();
}

static void run_case(void)
{
    char name[64];
    if (scanf("%63s", name) != 1)
        exit(2);
    rules_init(&w, &room);
    for (int c = 0; c < RULES_CAST; c++)
    {
        w.x[c] = num();
        w.y[c] = num();
        w.ylo[c] = num();
        w.vy[c] = num();
        w.on_ground[c] = num();
        w.face[c] = num();
        w.on_head[c] = num();
        w.heads[c] = num();
        w.check_x[c] = num();
        w.check_y[c] = num();
    }
    w.active = num();
    w.fire_prev = num();
    w.frame = num();
    w.moved = num();
    w.fused = num();
    w.froot = num();
    w.home_mask = num();
    w.on_sw = num();
    w.here = num();
    w.cast = num();
    w.back_n = num();
    w.done = num();
    int at[8] = {0}, yt[8], yb[8], turns = 0;
    char what[32];
    for (;;)
    {
        if (scanf("%31s", what) != 1)
            exit(2);
        if (!strcmp(what, "frames"))
            break;
        if (strcmp(what, "flipat"))
        {
            fprintf(stderr, "rules_host: \"flipat\" or \"frames\" was expected, not \"%s\"\n", what);
            exit(2);
        }
        if (turns == 8)
        {
            fprintf(stderr, "rules_host: more than eight turns in a case\n");
            exit(2);
        }
        at[turns] = num();
        yt[turns] = num();
        yb[turns] = num();
        turns++;
    }
    int n = num();
    printf("case %s\n", name);
    int over = 0, done = 0;
    for (int f = 0; f < n; f++)
    {
        int input = num();
        if (over)
            continue;
        while (done < turns && at[done] == f + 1)      // the room turns before this frame
        {
            rules_room *dst = (w.room == &flipped[0]) ? &flipped[1] : &flipped[0];
            rules_flip_room(dst, w.room, (uint8_t)yt[done], (uint8_t)yb[done]);
            rules_flip_world(&w, dst, (uint8_t)yt[done], (uint8_t)yb[done]);
            printf("flip");
            print_state();
            done++;
        }
        int job = rules_frame(&w, input);
        printf("%d", job);
        print_state();
        over = job != RULES_JOB_NONE;
    }
}

int main(void)
{
    char what[32];
    while (scanf("%31s", what) == 1)
    {
        if (!strcmp(what, "room"))
            read_room();
        else if (!strcmp(what, "case"))
            run_case();
        else if (!strcmp(what, "flip"))
        {
            int t = num(), b = num();
            rules_flip_room(&flipped[0], &room, (uint8_t)t, (uint8_t)b);
            print_room(&flipped[0], "R");
        }
        else if (!strcmp(what, "rect"))
        {
            rules_screen s;
            int g = num();
            s.w = (uint16_t)num();
            s.h = (uint16_t)num();
            int x = num(), y = num(), w_ = num(), h = num();
            uint16_t sx, sy;
            uint8_t sw, sh, bx, by, bw, bh;
            int to = rules_rect_to_screen(g, &s, (uint8_t)x, (uint8_t)y, (uint8_t)w_, (uint8_t)h, &sx, &sy, &sw, &sh);
            int back = rules_rect_from_screen(g, &s, sx, sy, sw, sh, &bx, &by, &bw, &bh);
            printf("rect %d %d %d %d %d %d %d %d %d %d %d %d\n", g, sx, sy, sw, sh,
                   bx, by, bw, bh, to, back, bx == x && by == y && bw == w_ && bh == h);
        }
        else
        {
            fprintf(stderr, "rules_host: \"%s\"?\n", what);
            return 2;
        }
    }
    return 0;
}
