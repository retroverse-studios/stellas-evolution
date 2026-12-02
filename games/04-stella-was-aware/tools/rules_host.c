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
//     static         has top bot left right
//     homes          y left right, for each of the four
//     switch         top left right flick
//     done           done_mask
//     gate           side top
//   case NAME
//     each of the four: x y ylo vy on_ground face on_head heads check_x check_y
//     then: active fire_prev frame moved fused froot home_mask on_sw here
//           cast back_n done
//     frames N       then N inputs (RULES_ bits)
//
// For each case it prints "case NAME", then a line a frame: the job,
// each character's ten numbers as above, then active fire_prev frame
// moved fused froot home_mask on_sw back_n done. A frame that asks for
// a room change ends the case.
//
//   cc -O2 -Wall -Wextra -Isrc/arm -o build/rules_host tools/rules_host.c

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../src/arm/rules.c"

static rules_room room;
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
    word("frames");
    int n = num();
    printf("case %s\n", name);
    int over = 0;
    for (int f = 0; f < n; f++)
    {
        int input = num();
        if (over)
            continue;
        int job = rules_frame(&w, input);
        printf("%d", job);
        for (int c = 0; c < RULES_CAST; c++)
            printf(" %d %d %d %d %d %d %d %d %d %d", w.x[c], w.y[c], w.ylo[c], w.vy[c],
                   w.on_ground[c], w.face[c], w.on_head[c], w.heads[c], w.check_x[c], w.check_y[c]);
        printf(" %d %d %d %d %d %d %d %d %d %d\n", w.active, w.fire_prev, w.frame, w.moved,
               w.fused, w.froot, w.home_mask, w.on_sw, w.back_n, w.done);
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
        else
        {
            fprintf(stderr, "rules_host: \"%s\"?\n", what);
            return 2;
        }
    }
    return 0;
}
