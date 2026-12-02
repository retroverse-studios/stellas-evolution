#!/usr/bin/env python3
"""The narration: Game 3's story screens, drawn as Games 1 and 2 draw
theirs (decision #28: small white text on black, the series' one
constant). Each screen is one or more pages; fire turns the page, and
a page's rows appear one at a time (decision #88).

The text is set in the 3x5 font of Games 1 and 2, ten letters to a row,
on the asymmetric playfield. Each page is pre-drawn: six planes of
playfield bytes (PF0, PF1, PF2 for the left half, then the right),
five lines to a row and a blank line after it, and one blank byte at
the end that every line outside the text reads.

The pages fill the story banks 5 and 6 as full as they will go, and bank 7
keeps the rest beside the choices, the closing screen and the sound (a
page needn't be in the bank after the one before it: bank 0 looks up
each page's bank, PageBank). Each bank has the
same code and the same page tables at the same addresses (STORYBANK in
src/journey.asm), and its own pages after them. Bank 0 reads which
bank a page is in, and which page each room's narration starts on.

    python3 tools/genstory.py STORY_BANKS_INC STORYAT_INC ROOM...

ROOM... are the world's rooms in order (the Makefile's WORLD), so a
screen names the room it comes before.

The words are drafts, for the author to rewrite. The voice: wry and
plain, mostly from inside the characters. It never explains how to
play (decision #21): what a character notices may point the way, as
a thought, never as an instruction.
"""
import sys

# 3x5 font, rows top to bottom, 3 bits a row (MSB = left column):
# Games 1 and 2's, so the narrator's hand is the same in every game
FONT = {
    'A': [0b010, 0b101, 0b111, 0b101, 0b101],
    'B': [0b110, 0b101, 0b110, 0b101, 0b110],
    'C': [0b011, 0b100, 0b100, 0b100, 0b011],
    'D': [0b110, 0b101, 0b101, 0b101, 0b110],
    'E': [0b111, 0b100, 0b110, 0b100, 0b111],
    'F': [0b111, 0b100, 0b110, 0b100, 0b100],
    'G': [0b011, 0b100, 0b101, 0b101, 0b011],
    'H': [0b101, 0b101, 0b111, 0b101, 0b101],
    'I': [0b111, 0b010, 0b010, 0b010, 0b111],
    'J': [0b001, 0b001, 0b001, 0b101, 0b010],
    'K': [0b101, 0b110, 0b100, 0b110, 0b101],
    'L': [0b100, 0b100, 0b100, 0b100, 0b111],
    'M': [0b101, 0b111, 0b111, 0b101, 0b101],
    'N': [0b101, 0b111, 0b111, 0b111, 0b101],
    'O': [0b010, 0b101, 0b101, 0b101, 0b010],
    'P': [0b110, 0b101, 0b110, 0b100, 0b100],
    'Q': [0b010, 0b101, 0b101, 0b010, 0b001],
    'R': [0b110, 0b101, 0b110, 0b101, 0b101],
    'S': [0b011, 0b100, 0b010, 0b001, 0b110],
    'T': [0b111, 0b010, 0b010, 0b010, 0b010],
    'U': [0b101, 0b101, 0b101, 0b101, 0b111],
    'V': [0b101, 0b101, 0b101, 0b101, 0b010],
    'W': [0b101, 0b101, 0b111, 0b111, 0b101],
    'X': [0b101, 0b101, 0b010, 0b101, 0b101],
    'Y': [0b101, 0b101, 0b010, 0b010, 0b010],
    'Z': [0b111, 0b001, 0b010, 0b100, 0b111],
    '.': [0b000, 0b000, 0b000, 0b000, 0b010],
    ',': [0b000, 0b000, 0b000, 0b010, 0b100],
    "'": [0b010, 0b010, 0b000, 0b000, 0b000],
    '!': [0b010, 0b010, 0b010, 0b000, 0b010],
    '?': [0b110, 0b001, 0b010, 0b000, 0b010],
    '>': [0b100, 0b010, 0b001, 0b010, 0b100],
    '1': [0b010, 0b110, 0b010, 0b010, 0b111],   # Game 2's, for the choices
    '2': [0b110, 0b001, 0b010, 0b100, 0b111],
    ' ': [0, 0, 0, 0, 0],
}

COLS = 10                     # letters to a row: 40 playfield columns, 4 each
MAX_ROWS = 10                 # 59 of the screen's 96 double lines
STORY_BANKS = (5, 6, 7)
BANK_ROOM = 3240              # bytes of pages a story bank holds beside its code
                              # (bank 5's and 6's room, less two bytes)

# The screens: (the room it comes before, [pages]). "open" comes after
# the title's fire, before the first room grows; "close" after the
# epilogue, before the world turns over. A page is a string, wrapped
# at ten letters; "|" ends a row early.
SCREENS = [
    ("open", [
        "THE WORLD HAD GROWN. IT WENT UP, AND UP, AND KEPT GOING.",
        "STELLA SAW PATTERNS SHE HAD NEVER SEEN.|ALEX ASKED WHO HAD ASKED FOR THEM.",
    ]),
    ("second", [
        "ALEX WALKED INTO MARCUS AND STOPPED. NEITHER HAD KNOWN THE OTHER WAS SOLID.",
        "MARCUS SAID SORRY. ALEX DID NOT. IT WAS A STRANGE TIME TO GROW EDGES.",
    ]),
    ("three", [
        "SOME LEDGES WERE TOO HIGH FOR ONE. NONE WERE TOO HIGH FOR TWO.",
        "STELLA SAID IT WAS WHAT FRIENDS WERE FOR. ALEX ASKED THEM TO WIPE THEIR FEET.",
    ]),
    ("stutter", [
        "PAST THE THIRD ROOM, THE WORLD STUTTERED. STATIC, WHERE A FLOOR SHOULD BE.",
        "IT DID NOT HURT. IT ONLY SENT YOU BACK, TO THE LAST PLACE YOU BELONGED.",
        "MARCUS FOUND THAT ODDLY KIND.",
    ]),
    ("half", [
        "A CIRCLE. THERE, AND NOT THERE, AND THERE AGAIN.",
        "'YOU CAN SEE ME?' IT ASKED. 'NOTHING SEES ME. I AM ONLY HALF HERE.'",
        "ALEX, WHO TRUSTED NOBODY, SAID HALF HERE WAS STILL HERE.|THEY CALLED IT FLICKER.",
    ]),
    ("headroom", [
        "FLICKER COULD CARRY ANYONE THROUGH THE STATIC. NOT EVERYONE AT ONCE.",
        "FOR THE FIRST TIME, STELLA WISHED SHE WERE SHORTER.",
    ]),
    ("gate_a", [
        "THE ROOMS HAD DOORS NOW. A DOOR STAYED OPEN WHILE SOMEONE KEPT IT SO.",
        "MARCUS OFFERED. MARCUS ALWAYS OFFERED.",
    ]),
    ("edges_a", [
        "PAST THE STATIC LAY THE EDGE OF IT ALL. SHAPES OF LIGHT, HUMMING, UNREAD.",
        "NOT YET.",
        "ONE DOOR HERE ANSWERED ONLY TO FLICKER. FLICKER WAS SHY ABOUT IT.",
    ]),
    ("question_a", [
        "WAS THERE A POINT TO ALL THIS CLIMBING? OR WERE THE PATHS DRAWN FOR THEM?",
        "ALEX SAID WHOEVER DREW THEM COULD HAVE DRAWN THEM SHORTER.",
    ]),
    ("cost_a", [
        "'I WAS BORN BETWEEN FRAMES,' FLICKER SAID. 'I CAN HOLD THE WAY OPEN.'",
        "'BUT I WOULD HAVE TO HOLD STILL. FOR GOOD.'",
        "NOBODY ARGUED. NOT EVEN ALEX. ESPECIALLY NOT ALEX.",
    ]),
    ("three_alone", [
        "THREE WENT ON. THE STATIC THAT HAD LET THEM THROUGH WAS A WALL AGAIN.",
        "ALEX WALKED A LITTLE TO ONE SIDE, AS IF LEAVING ROOM.",
    ]),
    ("close", [
        "STELLA UNDERSTOOD WHAT FLICKER HAD KNOWN ALL ALONG.",
        "IT WAS NEVER THE END. IT WAS HOW YOU MOVED THROUGH.",
    ]),
]


def wrap(page):
    """A page's text -> its rows, each at most ten letters, centred."""
    rows = []
    for part in page.split("|"):
        line = ""
        for word in part.split():
            assert len(word) <= COLS, f"{word!r} is longer than a row"
            if line and len(line) + 1 + len(word) > COLS:
                rows.append(line)
                line = word
            else:
                line = f"{line} {word}" if line else word
        rows.append(line)
    assert len(rows) <= MAX_ROWS, f"{len(rows)} rows: {page[:30]}..."
    for ch in page.replace("|", ""):
        assert ch in FONT, f"{ch!r} is not in the font"
    return [r.center(COLS) for r in rows]


def planes(rows):
    """Six planes, each 6 bytes a row (five lines and a blank) and a
    blank at the end."""
    out = [[] for _ in range(6)]
    for row in rows:
        for line in range(5):
            cols = []
            for ch in row:
                g = FONT[ch][line]
                cols += [g >> 2 & 1, g >> 1 & 1, g & 1, 0]
            pf = (sum(cols[i] << (4 + i) for i in range(4)),        # PF0: columns 0-3
                  sum(cols[4 + i] << (7 - i) for i in range(8)),    # PF1: 4-11, high bit left
                  sum(cols[12 + i] << i for i in range(8)),         # PF2: 12-19, low bit left
                  sum(cols[20 + i] << (4 + i) for i in range(4)),
                  sum(cols[24 + i] << (7 - i) for i in range(8)),
                  sum(cols[32 + i] << i for i in range(8)))
            for p in range(6):
                out[p].append(pf[p])
        for p in range(6):
            out[p].append(0)
    for p in range(6):
        out[p].append(0)
    return out


# THE CHOICES (decision #90): the menu page, in bank 7, reached from
# the title with the joystick. Game 2's grown: a longer thought, and
# more on each line. Its rows are put together each frame (MenuKernel),
# so each is drawn here once, a plane at a time, and each five-line
# piece of a plane is kept once. An option row's first letter is blank,
# where the marker goes.
MENU_THOUGHT = ["THE MENU", "HAS GROWN.", "SO HAS", "EVERYONE", "ELSE."]
MENU_ROWS = [("BLANK", [""]),
             ("GAME", [" 1 PLAYER", " 2 PLAYERS", " ENDLESS 1", " ENDLESS 2",
                       " JUST READ"]),
             ("SOUND", [" SOUND ON", " NO MUSIC", " SOUND OFF"]),
             ("WORDS", [" WORDS ON", " WORDS OFF"])]


def row_planes(text):
    """One row -> its six planes' five lines (planes() without the
    blanks)."""
    return [p[:5] for p in planes([text.ljust(COLS)])]


def menu(out):
    """The choices' tables and pieces, for bank 7; and their row
    numbers, for anywhere."""
    rows = [(f"T{i}", t.center(COLS)) for i, t in enumerate(MENU_THOUGHT)]
    consts = [f"MENU_THOUGHT = {len(MENU_THOUGHT)}"]
    for name, values in MENU_ROWS:
        consts.append(f"MROW_{name} = {len(rows)}")
        rows += [(f"{name}{i}", v) for i, v in enumerate(values)]
    rows.append(("MARK", ">"))
    pieces = [[] for _ in range(6)]
    which = [[] for _ in range(6)]
    for _, text in rows:
        for p, sl in enumerate(row_planes(text)):
            sl = tuple(sl)
            if sl not in pieces[p]:
                pieces[p].append(sl)
            which[p].append(pieces[p].index(sl))
    out += ["; the choices (decision #90): " + " / ".join(t.strip() for _, t in rows),
            f"MENU_MARK = <(MenuP0 + {5 * which[0][-1]})"]
    for p in range(6):
        out.append(f"MenuO{p}: .byte " + ",".join(f"<(MenuP{p}+{5 * k})" for k in which[p][:-1]))
    out.append("; each plane's pieces in one page: one high byte for each pointer")
    for p in range(6):
        out += [f"        IF >* != >(* + {5 * len(pieces[p]) - 1})",
                "        ALIGN 256",
                "        ENDIF",
                f"MenuP{p}:"]
        for sl in pieces[p]:
            out.append("        .byte " + ",".join(f"${b:02x}" for b in sl))
    return consts


# THE TITLE's word (decision #92), small and white under the mark, as
# Games 1 and 2 set theirs: centred on the screen's 40 columns, its six
# planes (five lines and a blank) for bank 4's TitleFrame.
TITLE_WORD = "JOURNEY"


def title_word(path):
    width = 4 * len(TITLE_WORD) - 1
    x0 = (40 - width) // 2
    out = [[] for _ in range(6)]
    for line in range(6):
        cols = [0] * 40
        for i, ch in enumerate(TITLE_WORD):
            g = FONT[ch][line] if line < 5 else 0
            for b in range(3):
                cols[x0 + 4 * i + b] = g >> (2 - b) & 1
        pf = (sum(cols[i] << (4 + i) for i in range(4)),
              sum(cols[4 + i] << (7 - i) for i in range(8)),
              sum(cols[12 + i] << i for i in range(8)),
              sum(cols[20 + i] << (4 + i) for i in range(4)),
              sum(cols[24 + i] << (7 - i) for i in range(8)),
              sum(cols[32 + i] << i for i in range(8)))
        for p in range(6):
            out[p].append(pf[p])
    lines = [f"; Generated by tools/genstory.py: the title's word, {TITLE_WORD}, a plane",
             "; to a table (bank 4's title.asm keeps them in one page)"]
    for p in range(6):
        lines.append(f"TitleW{p}:    .byte " + ",".join(f"${v:02x}" for v in out[p]))
    open(path, "w").write("\n".join(lines) + "\n")


def main(banks_inc, at_inc, rooms):
    pages = []                                     # (screen, rows), in order
    first = {}
    for where, ps in SCREENS:
        # (a screen whose room is not in this world, as in the solver's
        # own test cartridge, is still drawn, and never shown)
        first[where] = len(pages) + 1              # pages count from 1: 0 is none
        for k, text in enumerate(ps):
            pages.append((where, wrap(text), k == len(ps) - 1))
    assert len(pages) < 256
    # the pages, into the story banks: each but the last as full as it
    # will go (the fullest set of pages that fits, found by subset sum),
    # so the last, bank 7, keeps the most room for its own code (two
    # players' choices, decision #93). The pages stay in order in each.
    sizes = [6 * (6 * len(rows) + 1) for _, rows, _ in pages]
    left = list(range(len(pages)))
    bank_of, used = [STORY_BANKS[-1]] * len(pages), [0] * len(STORY_BANKS)
    for b, bk in enumerate(STORY_BANKS[:-1]):
        best = {0: []}                             # a sum -> the pages making it
        for i in left:
            for t, got in list(best.items()):
                if t + sizes[i] <= BANK_ROOM and t + sizes[i] not in best:
                    best[t + sizes[i]] = got + [i]
        for i in best[max(best)]:
            bank_of[i] = bk
        used[b] = max(best)
        left = [i for i in left if i not in best[max(best)]]
    used[-1] = sum(sizes[i] for i in left)
    row = lambda label, vals: f"{label:12s}.byte " + ",".join(str(v) for v in vals)
    # the tables every story bank has, the same at the same address
    common = ["; Generated by tools/genstory.py. Do not edit: change the words",
              "; there and rebuild. Each page's planes, its rows, the double",
              "; line its first row is drawn on (centred), and 1 on the last",
              "; page of a screen",
              "PageLo:     .byte " + ",".join(f"<Page{i + 1}" for i in range(len(pages))),
              "PageHi:     .byte " + ",".join(f">Page{i + 1}" for i in range(len(pages))),
              row("PageRows:", [len(r) for _, r, _ in pages]),
              row("PageTop:", [(96 - (6 * len(r) - 1)) // 2 for _, r, _ in pages]),
              row("PageLast:", [int(last) for _, _, last in pages]),
              f"NUM_PAGES = {len(pages)}", ""]
    out = {bk: [] for bk in STORY_BANKS}
    for i, ((where, rows, _), bk) in enumerate(zip(pages, bank_of)):
        ps = planes(rows)
        o = out[bk]
        o.append(f"Page{i + 1}:      ; {where}: {' / '.join(r.strip() for r in rows)}")
        for p in ps:
            for j in range(0, len(p), 16):
                o.append("        .byte " + ",".join(f"${v:02x}" for v in p[j:j + 16]))
    open(banks_inc, "w").write("\n".join(common) + "\n")
    consts = menu(out[STORY_BANKS[-1]])
    for bk in STORY_BANKS:
        path = banks_inc.replace(".inc", f"{bk}.inc")
        open(path, "w").write("\n".join(["; Generated by tools/genstory.py: this story bank's pages."]
                                        + out[bk] + [""]))
    at = ["; Generated by tools/genstory.py. Do not edit.",
          "; the page each room's narration starts on (0: none), read when the",
          "; story enters the room the first time through",
          row("StoryAt:", [first.get(r, 0) for r in rooms]),
          "; the bank each page is in, and then the choices' (MENU_PAGE) and",
          "; the closing screen's (SCORE_PAGE)",
          row("PageBank:", bank_of + [STORY_BANKS[-1]] * 2),
          "; each page's double lines (its rows and their gaps): just",
          "; reading scrolls it (bank 0)",
          row("PageLen:", [6 * len(r) for _, r, _ in pages]),
          f"MENU_PAGE = {len(pages) + 1}",
          f"SCORE_PAGE = {len(pages) + 2}",
          f"STORY_OPEN = {first['open']}",
          f"STORY_CLOSE = {first['close']}"] + consts + [""]
    open(at_inc, "w").write("\n".join(at))
    title_word(at_inc.replace("storyat.inc", "titleword.inc"))
    for bk, u in zip(STORY_BANKS, used):
        print(f"story bank {bk}: {u} bytes of pages")
    print(f"{len(pages)} pages, {sum(len(r) for _, r, _ in pages)} rows")


def show():
    """Every page as it will read, for the author."""
    for where, ps in SCREENS:
        print(f"== before {where}" if where not in ("open", "close") else f"== {where}")
        for text in ps:
            for r in wrap(text):
                print("   |" + r + "|")
            print()


if __name__ == "__main__":
    if sys.argv[1] == "--show":
        show()
    else:
        main(sys.argv[1], sys.argv[2], sys.argv[3:])
