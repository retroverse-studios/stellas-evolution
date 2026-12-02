; ---------------------------------------------------------------
; Stella's Journey
; Game 3 of 4, Stella's Evolution. Atari 2600, 32K, F4 (8 x 4K banks)
; with the Superchip: 128 bytes more RAM on the cartridge (F4SC)
;
; THE GAME. Its engine is the four prototypes' (decisions #61 to #67):
; rooms taller than the screen, four characters on two sprites, the
; static, Flicker's stack, bodies that block, gates and switches. This
; file began as src/proto4.asm, where each of those is explained where
; it happens.
;
; THE BANKS (decisions #72, #84, #85):
;   0  the frame: vertical sync and blank, who is drawn where, the view
;   1  the rules, run in overscan, and half the rooms' boxes each: the
;   4  same code in both, and the rules run in the bank the room is in
;   2  the drawing loop, the characters' pictures, and five rooms'
;   3  playfields each: the loop runs in the bank its room is in
;   5  the narration: the same code in each, and the pages in order
;   6  (decision #88)
;   7
;
; What is the game's own, so far:
;
;   * THE OPENING (#15: a game opens where the last one closed). Game 2
;     closed on its last floor, the totem, with all three standing
;     home. This opens on that picture, held. Then the totem's lamps go
;     out, the room grows a ladder and new homes, and the view climbs
;     to show them: the first scroll in the series, and the story's
;     first beat, "A Bigger World". It comes back down to the cast and
;     the stick is live. Fire skips it.
;   * A CAST OF THREE, until Flicker is met. Flicker waits in room 1,
;     and down and fire passes over anyone not yet in the cast.
;   * A STAGE OF TWO ROOMS is joined by a gate (GateTo). The cast
;     starts in its first room and its homes are in its second, so
;     everyone has to get through.
;   * ROOMS IN ORDER (tools/genroom.py). A room is finished when
;     everyone in the cast stands home at once (#26), as in Games 1
;     and 2: the lamps hold, the sky glows gold and fades, and the next
;     room loads with the cast at its start.
;   * THE SERIES' SHAPE (decision #76), as Games 1 and 2:
;       - THE TITLE is the series' mark (#92). Fire begins. SELECT
;         steps through one player, two, the endless game (an ember
;         sky) with one, and with two (#93).
;       - THE STORY: after the last room the world turns over and the
;         rooms come again. After the last one the second time, the
;         run's time, in seconds.
;       - THE ENDLESS GAME: stages at random, either way up, on a
;         clock: 45 seconds, two fewer each stage, never fewer than
;         the stage's own least. In the last sixteen the sky pulses
;         ember. When the clock runs out, the stages finished and the
;         run's time.
;
;   * THE SOUND (decision #89): the journey, Game 1's lament that
;     climbs on where it used to stop, over Game 2's bass; a note for
;     each home reached, and the homecoming, with a rest where
;     Flicker's note was when it stays behind; jumps, landings, the
;     static and the gates.
;   * THE CHOICES (decision #90): the stick on the title. The game
;     (story, endless, or just reading: the narration scrolling up the
;     screen alone), the sound (on, no music, off), the words (on, off).
;   * THE NARRATION (decision #88): pages of small white text on
;     black, as in Games 1 and 2, after the title's fire, before the
;     first room of most stages, and after the epilogue. Rows appear one
;     at a time; fire shows the rest, then turns the page. The story
;     only, the first time through.
;   * TWO PLAYERS (decision #93): SELECT's four, Game 2's. The view
;     holds both held characters; down and fire takes the next one in
;     view that neither holds, or lets go.
;
; Controls: left and right walk, fire jumps, down and fire changes
; character, console RESET starts again. The second player the same,
; on the right joystick.
;
; Engine code: MIT (see repository LICENSE).
; Story/characters: CC BY-NC-SA 4.0 (see repository LICENSE-DOCS).
; ---------------------------------------------------------------

        processor 6502
        include "vcs.h"

BANK0HOT    = $FFF4     ; F4: reading $1FF4-$1FFB maps bank 0-7
BANK3HOT    = $FFF7
BANK7HOT    = $FFFB
PHYS_BANK   = 1         ; for the harness: where the physics tables are
GFX_BANK    = 2         ; ...and the characters' pictures

; THE SUPERCHIP (decision #62). 128 bytes of RAM on the cartridge, in
; the first 256 bytes of every bank: write at $F000-$F07F, read the
; same byte back at $F080-$F0FF. Reading the write half writes
; whatever is on the bus, so nothing ever does. Code starts at $F100.
SC_W        = $F000
SC_R        = $F080
LampW       = SC_W + 0  ; COLUPF for each of the room's 32 bands: grey,
LampR       = SC_R + 0  ; the static's colour, or a home's lamp. Made
                        ; once at power-on; each frame rewrites only
                        ; the four homes' bands. The kernel reads it
                        ; through PFColPtr, offset to the view like
                        ; the playfield. (Prototype 1 rebuilt the 13
                        ; bands in view every frame, in zero page.)
CheckXW     = SC_W + 32 ; each character's last lamp: where the static
CheckXR     = SC_R + 32 ; sends it back to
CheckYW     = SC_W + 36
CheckYR     = SC_R + 36
HeadsW      = SC_W + 40 ; OnHead as FindStacks last saw it: when nobody's
HeadsR      = SC_R + 40 ; footing has changed, there's nothing to find
GateMW      = SC_W + 44 ; the ball's enable mask: 2 shows the gate, 0
GateMR      = SC_R + 44 ; hides it (an open gate blinks)
RoomW       = SC_W + 45 ; the room in view; $FF until the first overscan
RoomR       = SC_R + 45 ; has set room 0 up
RoomHiW     = SC_W + 46 ; the page of the room's tables
RoomHiR     = SC_R + 46
HereW       = SC_W + 47 ; a bit per character in the room in view
HereR       = SC_R + 47
InBW        = SC_W + 48 ; a bit per character in room 1
InBR        = SC_R + 48
OnSwW       = SC_W + 49 ; a bit per character standing on its room's
OnSwR       = SC_R + 49 ; switch: any held holds the gate open
AwayXW      = SC_W + 50 ; where each character in the other room stood,
AwayXR      = SC_R + 50 ; and whether it stood (it waits at PARK_X)
AwayGW      = SC_W + 54
AwayGR      = SC_R + 54
SolidAtW    = SC_W + 58 ; where the room's solids begin in SolidsAll
SolidAtR    = SC_R + 58
JobW        = SC_W + 59 ; a room to set up, which bank 0 does when the
JobR        = SC_R + 59 ; rules come back (RoomJob): JOB_FIRST, _NEXT, _GATE
RndW        = SC_W + 60 ; an 8-bit LFSR for the static
RndR        = SC_R + 60
StackG0W    = SC_W + 61 ; whether the bottom of Flicker's stack stood,
StackG0R    = SC_R + 61 ; before physics
FlipW       = SC_W + 62 ; $1F with the world turned over, 0 the right
FlipR       = SC_R + 62 ; way up: a band's number, turned over
ModeW       = SC_W + 63 ; bit 7: the endless game. Bit 6: two players.
ModeR       = SC_R + 63 ; Bits 5-0: stages finished in it (to 63)
RunLoW      = SC_W + 64 ; the run's clock, in seconds of 64 frames (as
RunLoR      = SC_R + 64 ; Game 2's): it counts while the stick is live
RunHiW      = SC_W + 65
RunHiR      = SC_R + 65
ClockW      = SC_W + 66 ; seconds left in this stage; $FF: no clock
ClockR      = SC_R + 66
TitleW      = SC_W + 67 ; 1 on the title: the opening's first picture,
TitleR      = SC_R + 67 ; held until fire
SelW        = SC_W + 68 ; bit 7: SELECT released since its last press
SelR        = SC_R + 68
StageW      = SC_W + 69 ; the endless game's last stage: never the same
StageR      = SC_R + 69 ; one twice running. The story's: its first room,
                        ; where its clock running out begins it again
EmberW      = SC_W + 70 ; the sky is the endless game's ember: $FF all
EmberR      = SC_R + 70 ; the time (its title), $10 pulsing (a stage's
                        ; last seconds), 0 not
RulesBankW  = SC_W + 71 ; the bank the room's rules run in: 1 or 4
RulesBankR  = SC_R + 71 ; (decision #85)
StoryW      = SC_W + 72 ; the narration page on screen (1-NUM_PAGES),
StoryR      = SC_R + 72 ; 0 none (decision #88)
ShownW      = SC_W + 73 ; how many of its rows are shown so far
ShownR      = SC_R + 73
RevealTW    = SC_W + 74 ; frames until the next row
RevealTR    = SC_R + 74
PageW       = SC_W + 75 ; the page last set up: a new one starts empty
PageR       = SC_R + 75
TuneStepW   = SC_W + 76 ; the sound (decision #89): the music's step,
TuneStepR   = SC_R + 76
SoundIdW    = SC_W + 77 ; the effect on channel 0, and its frames left
SoundIdR    = SC_R + 77
SoundTW     = SC_W + 78
SoundTR     = SC_R + 78
HomePrevW   = SC_W + 79 ; last frame's HomeMask, BackN, OnSw, and the
HomePrevR   = SC_R + 79 ; held character and whether it stood: what
BackPrevW   = SC_W + 80 ; changed since is what sounds
BackPrevR   = SC_R + 80
SwPrevW     = SC_W + 81
SwPrevR     = SC_R + 81
GroundPrevW = SC_W + 82
GroundPrevR = SC_R + 82
MusicFCW    = SC_W + 83 ; the frame the music last saw, in its steps'
MusicFCR    = SC_R + 83 ; units: a step crossed since is a step on
ChoicesW    = SC_W + 84 ; the choices (decision #90): CH_READ, the
ChoicesR    = SC_R + 84 ; sound (CH_SOUND), CH_NOWORDS. Kept through
                        ; RESET, as Mode is
MenuCurW    = SC_W + 85 ; the choices' row, counted down: 2 the game,
MenuCurR    = SC_R + 85 ; 1 the sound, 0 the words
MenuPrevW   = SC_W + 86 ; the stick last frame (SWCHA's high nibble), on
MenuPrevR   = SC_R + 86 ; the title and the choices
ScrollW     = SC_W + 87 ; just reading: the page's top double line, from
ScrollR     = SC_R + 87 ; SCROLL_TOP up past the top (signed)
MenuRowsW   = SC_W + 88 ; the choices' rows this frame, last first (9)
MenuRowsR   = SC_R + 88
Active2W    = SC_W + 97 ; TWO PLAYERS (decision #93): the second's held
Active2R    = SC_R + 97 ; character ($FF: nobody, and always with one
FirePrev2W  = SC_W + 98 ; player) and its FirePrev, in Active and
FirePrev2R  = SC_R + 98 ; FirePrev's order: SwapPlayer swaps the pairs
CastW       = SC_W + 100 ; a bit per character in the cast so far
CastR       = SC_R + 100
OpenW       = SC_W + 101 ; the opening: 1 holding on Game 2's picture,
OpenR       = SC_R + 101 ; 2 the view climbing, 3 skipped, 0 over
PlainW      = SC_W + 102 ; which version of the playfield a room
PlainR      = SC_R + 102 ; without static shows; $FF in a room with it
HomeYW      = SC_W + 103 ; the room's homes, copied here when it loads:
HomeYR      = SC_R + 103 ; the CharY each stands at, the ledge's left
HomeLW      = SC_W + 107 ; and right, and its band (255: no home)
HomeLR      = SC_R + 107
HomeRW      = SC_W + 111
HomeRR      = SC_R + 111
HomeBandW   = SC_W + 115
HomeBandR   = SC_R + 115
DoneW       = SC_W + 119 ; the room is finished: frames of glow left
DoneR       = SC_R + 119
CorTopW     = SC_W + 120 ; the room's static: one box, top, bottom,
CorTopR     = SC_R + 120 ; left and right (nothing touches it in a
CorBotW     = SC_W + 121 ; room without any)
CorBotR     = SC_R + 121
CorLW       = SC_W + 122
CorLR       = SC_R + 122
CorRW       = SC_W + 123
CorRR       = SC_R + 123
JOB_FIRST   = 1         ; the first frame: room 0, with Game 2's homes lit
JOB_NEXT    = 2         ; the glow is over: the next room
JOB_GATE    = 3         ; a gate was gone through: the room it leads to
JOB_PICK    = 4         ; the endless game begins: its first stage
JOB_OUT     = 5         ; the clock ran out: the endless game's score,
                        ; or the story's stage again (and SELECT, #97)
DrawBankW   = SC_W + 125 ; the bank the room's picture is in: 2 or 3
DrawBankR   = SC_R + 125

; vertical units are du, a double scanline, with 8.8 fixed point for
; speed, as in Games 1 and 2. A room's y runs 0-255, top to bottom.
SCREEN_DU   = 96
ROOM_BANDS  = 32
VIEW_MAX    = ROOM_BANDS*8 - SCREEN_DU     ; 160: the view's lowest top

NUM_CHARS   = 4         ; 0 Stella, 1 Alex, 2 Marcus, 3 Flicker
FLICKER     = 3
STELLA_H    = 9         ; heights in du, widths in pixels. tools/
ALEX_H      = 3         ; genroom.py reads these, so the room's homes
MARCUS_H    = 6         ; agree with the characters standing on them
FLICKER_H   = 4
STELLA_W    = 8
ALEX_W      = 16
MARCUS_W    = 8
FLICKER_W   = 6

EYES_L      = %10101111 ; Games 1 and 2: two dark pixels each way,
EYES_R      = %11110101 ; one when the character is not held
EYES_LSQ    = %10111111
EYES_RSQ    = %11111101
FLICK_BODY  = %11111100 ; Flicker: 6 px wide, rounded top and bottom
FLICK_RIM   = %01111000
FLICK_L     = %10101100
FLICK_R     = %11010100
FLICK_LSQ   = %10111100
FLICK_RSQ   = %11110100

GRAV_LO     = $30       ; gravity 0.1875 du/frame^2
MAXFALL     = 3         ; du/frame
MIN_X       = 4         ; the walls are 4 px, and x is clamped to them

CAM_DEAD    = 12        ; the held character can drift this far from
CAM_STEP    = 3         ; the middle before the view moves, at most 3
PAN_STEP    = 2         ; du a frame (the fastest fall); 2 for the pan
PAN_HOLD    = 90        ; frames on the homes before the pan
DONE_T      = 95        ; frames of glow when everyone is home: gold,
                        ; fading in three steps (Game 1's glow, #40)
OPEN_HOLD   = 60        ; frames on Game 2's last picture after the
                        ; title's fire, before the room grows
START_CLOCK = 45        ; the endless game's first clock, in seconds
CLOCK_LESS  = 2         ; ...and how much less each stage after
CLOCK_LOW   = 16        ; the sky pulses ember under this many
STORY_CLOCK = 60        ; the story's clock, with the left difficulty
                        ; switch on A: a minute a stage (decision #95)
EMBER       = $22       ; the endless game's colour (Game 1's, #22)
SCORE_TOP   = 88        ; the score: blank lines, 15 of digits, blank:
SCORE_BOTTOM = 90       ; 193 drawn, as the game's own frame
LEAVE_TIM   = 141       ; the score's last frame: what is left of it
                        ; after the digits, 90 lines and overscan, in
                        ; which the title is set up (WarmInit)
PAN_TOP     = 16        ; where the opening's climb stops: the new
                        ; homes, and what is out of reach above them

PFA_COLOR   = $0A       ; platforms: the luma no character owns (#27)
CORRUPT_COL = $1C       ; the static: gold, luma C. The first colour that
                        ; is nobody's (#27), and a brightness no
                        ; character has, so Flicker shows inside it
LAMP_OFF    = $02
SW_FLICK    = $62       ; Flicker's switch, held by nobody: Flicker's hue,
                        ; dark
PARK_X      = 200       ; where a character in the other room waits: off
                        ; the right edge, past every box, home and head
BLINK       = $10       ; an open gate blinks at 1.9 Hz
COL_TEXT    = $0E       ; the narration: white on black (decision #28)
REVEAL_T    = 24        ; frames between its rows appearing
CH_READ     = $01       ; the choices (decision #90): just reading,
CH_SOUND    = $06       ; the sound (0 on, CH_NOMUSIC, CH_QUIET),
CH_NOMUSIC  = $02
CH_QUIET    = $04
CH_NOWORDS  = $08       ; and the narration off
SCROLL_TOP  = 94        ; just reading: a page starts one line on screen
MENU_ROWS   = 9         ; the choices: the thought, a gap, three rows
MENU_TOP    = (192 - MENU_ROWS * 12) / 2
LATE_TICKS  = 6         ; two players: the static and the lamps' worst
                        ; (TouchStatic, MarkLamps), and the way back
CAM_TICKS   = 5         ; the view's worst (about 130 cycles), the
                        ; sound's test and DrawFrame's way in, and
                        ; a tick for the turned-over world's worst
SOUND_TICKS = 7         ; the sound's worst (278 cycles, and SELECT's 35
                        ; before it) and DrawFrame's way in (about 70),
                        ; in 64-cycle ticks, rounded up

VS_TIM      = 25        ; VSYNC: 25 x 8 cycles from cycle 13 of its first
                        ; line ends at cycle 213 of 228 in its third,
                        ; with time for the wait's last poll and the
                        ; WSYNC (221). It was 23 until the clocks came
                        ; (decision #76): the work was never the limit,
                        ; the three lines are
VB_TIM      = 42        ; about 35 lines of vertical blank, 193 drawn,
OS_TIM      = 35        ; about 29.5 of overscan. Prototype 2 had 48 and
                        ; 29: VSYNC now does the static and the room's
                        ; tables, and the lamps go one a frame, so six
                        ; ticks moved to overscan for bodies that block.
                        ; Both waits end near the middle of a line (at
                        ; cycles 28 and 36), far from either end: a
                        ; wait ending near a line's end gave frames of
                        ; 263 lines

; ---------------------------------------------------------------
; RAM
; ---------------------------------------------------------------

        SEG.U VARS
        ORG $80

CharX       ds 4        ; left edge, pixels
CharY       ds 4        ; top edge, room du
CharYLo     ds 4
CharVYHi    ds 4        ; signed du/frame
CharVYLo    ds 4
OnGround    ds 4
CharFace    ds 4        ; 0 left, 1 right
SquashT     ds 4        ; landing squash, frames left

Active      ds 1        ; the held character
FirePrev    ds 1        ; bit 7: fire released since the last press
FrameCtr    ds 1
ViewY       ds 1        ; the room du at the top of the screen
PanT        ds 1        ; frames left holding on the homes
CamStep     ds 1        ; how far the view may move this frame

PF0Ptr      ds 2        ; the room's tables, each offset to the band
PF1Ptr      ds 2        ; at the top of the view, so the kernel
PF2Ptr      ds 2        ; counts bands from 0 whatever the scroll
SkyPtr      ds 2
PFColPtr    ds 2        ; -> LampR, in the Superchip

; --- the kernel's inputs, rebuilt each vertical blank
BandLine    ds 1        ; du left in this band
KBand       ds 1        ; band index within the view
P0Top       ds 1        ; P0: top on screen (mod 256), height, and a
P0Hgt       ds 1        ; pointer to this frame's picture
P0Gfx       ds 2
P1Top       ds 1        ; P1's current tenant, the same
P1Hgt       ds 1
P1Gfx       ds 2
RepoDU      ds 1        ; the du P1 moves to its next tenant ($FF never)
Hop2        ds 1        ; ...and the du after that
Q1Pos       ds 1        ; P1's second tenant: where (HopPosTbl), top,
Q1Top       ds 1        ; height, picture, colour, size
Q1Hgt       ds 1
Q1Gfx       ds 1
Q1Col       ds 1
Q1Nu        ds 1
Q2Pos       ds 1        ; ...and its third
Q2Top       ds 1
Q2Hgt       ds 1
Q2Gfx       ds 1
Q2Col       ds 1
Q2Nu        ds 1
DrawY       ds 4        ; each character's top on screen, mod 256: a
                        ; little above the view is 250-255
DrawH       ds 4        ; drawn height (squash and stretch)
GfxLo       ds 4        ; this frame's picture (facing, eyes, blink)
Age         ds 4        ; frames since each was last drawn
Chain       ds 3        ; P1's tenants this frame, top to bottom
OnHead      ds 4        ; whose head each stands on, $FF for none
Fused       ds 1        ; a bit per character in Flicker's stack: they
                        ; phase, and move as one
Static      ds 1        ; which version of the playfield: the static
BandP       ds 2        ; -> the room's BandStart, in the rules' bank
BackN       ds 1        ; how many times the static has sent someone
                        ; back (for the harness)
Moved       ds 1        ; a bit per character the stick moved this
                        ; frame: physics skips one standing still
HomeMask    ds 1        ; a bit per character standing home, one
                        ; character a frame (MarkLamps)
FRoot       ds 1        ; the bottom of Flicker's stack
StackY0     ds 1        ; its y before physics: the carried move by
                        ; however far it moved
Steps       = BotV      ; UpdatePhysics: frames' worth this update
Mine        = NewFeet   ; BlockStep: the walker's own stack
Other       = PrevFeet  ; BlockStep: the friend being tried
Defer       ds 1        ; UpdatePhysics: who waits for its turn
FireIn      = Defer     ; ReadInput, before physics: the player's fire
                        ; button. Bank 0 reads INPT4 into it in
                        ; vertical blank; the second player's turn
                        ; reads INPT5 (decision #93)

; --- scratch
PrevFeet    ds 1
NewFeet     ds 1
PrevTop     ds 1
TopV        ds 1
BotV        ds 1
LV          ds 1
RV          ds 1
BoxIdx      ds 1
CY          ds 1
CYH         ds 1
NewX        ds 1
MoveDir     ds 1
Temp        ds 1
RamEnd

; The kernel's band prefetch slots are physics scratch: physics runs
; in overscan, the kernel after vertical blank, and they never meet.
KSky        = PrevFeet
KPF0        = NewFeet
KPF1        = PrevTop
KPF2        = TopV
KCol        = BotV
KEn         = LV        ; the next band's ball enable: the gate
; PrepSprites' working bytes, physics scratch too
Own0        = PrevFeet  ; P0's character this frame, $FF for none
ChN         = NewFeet   ; how many tenants P1 has
Cand        = PrevTop   ; a bit per character still to place
Cnd         = BotV      ; the one being tried
BandTop     = MoveDir   ; the room band at the top of the view
P1XA        = BoxIdx    ; P1's first tenant's x
BandPhase   = CYH       ; what HopAfter adds to a du to find where in
                        ; its band it is: ViewY, or, the world turned
                        ; over, -ViewY
Pad         = PrevTop   ; ReadInput: SWCHA, read once
; The score's, the narration's and the choices' (no play in them)
TPtr        = Q1Pos             ; twelve bytes: Q1Pos to Q2Nu
Glyph       = DrawY             ; six: DrawY and half of DrawH
TextTop     = RepoDU            ; the narration's: the double line its
TextEnd     = Hop2              ; text starts on, and its last shown line
TextStart   = CY                ; ...and its first (just reading scrolls
                                ; the page up past the top)
TextBot     = CYH               ; ...and one more than the blank double
                                ; lines below it
MenuRow     = NewX              ; the choices' kernel: the row, counted down

        IF RamEnd > $F6
          ECHO "RAM: variables end at ", RamEnd, ", leaving too little stack"
          ERR
        ENDIF

; ===============================================================
; BANK 0
; ===============================================================

        SEG BANK0
        ORG $0000
        RORG $F000
        ds 256, 0               ; the Superchip's window. Zeros: a bank
                                ; whose first 128 bytes repeat as its
                                ; next 128 is how Stella and Gopher2600
                                ; recognise a Superchip cartridge

; The reset stub. Banks 1-3 carry the same bytes at the same address,
; so whichever bank the console powers up in, the switch to bank 0
; happens inside this stub and the jmp is fetched from bank 0.
ColdStart:
        sei
        cld
        lda BANK0HOT
        jmp Bank0Init

; Game 1's digit font (rows bottom-up), for the score. In one page: a
; page-crossing (TPtr),y costs a cycle and would push the stores off
; their pixels. Here, at the bank's start, it is in one whatever the
; rooms' tables come to.
DigitFont:
        .byte $3C,$66,$66,$66,$66,$66,$3C   ; 0
        .byte $7E,$18,$18,$18,$18,$38,$18   ; 1
        .byte $7E,$60,$30,$0C,$06,$66,$3C   ; 2
        .byte $3C,$66,$06,$1C,$06,$66,$3C   ; 3
        .byte $0C,$0C,$7E,$6C,$3C,$1C,$0C   ; 4
        .byte $3C,$66,$06,$06,$7C,$60,$7E   ; 5
        .byte $3C,$66,$66,$7C,$60,$66,$3C   ; 6
        .byte $30,$30,$30,$18,$0C,$06,$7E   ; 7
        .byte $3C,$66,$66,$3C,$66,$66,$3C   ; 8
        .byte $3C,$66,$06,$3E,$66,$66,$3C   ; 9
        .byte $00,$00,$00,$00,$00,$00,$00   ; 10: blank
DigitLast = DigitFont+76
        IF >DigitLast != >DigitFont
          ECHO "the digits cross a page"
          ERR
        ENDIF

; A = x pixel (0-159), X = object (0 P0, 1 P1). Its loop is timed to
; the cycle, so it must not cross a page: a branch that does takes a
; cycle more each time round. (Prototype 2 found this the hard way:
; code added elsewhere pushed the loop over a page, and P0 drew 9 px
; right.) The assembly fails if it ever crosses again.
SetHorizPos:
        SUBROUTINE
        sta WSYNC
        sec
.div:
        sbc #15
        bcs .div
        IF >* != >.div
          ECHO "SetHorizPos: the loop crosses a page"
          ERR
        ENDIF
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0,x
        sta RESP0,x
        rts

Bank0Init:
        SUBROUTINE
        ldy #0                  ; power-on: the story
ResetInit:                      ; console RESET: Y is the Mode to keep, so
        lda #1                  ; SELECT's choice survives (a period game
        sta TIM64T              ; remembers it). No frame to finish: the
                                ; wait at the end falls straight through
WarmInit:                       ; the score's fire: Y likewise, and the
        ldx #0                  ; timer already set to the frame's end,
        txa                     ; so the title's first frame follows a
                                ; whole one
.clear:
        dex
        txs
        pha
        bne .clear              ; TIA and RAM to 0, SP = $FF
        ldx #127                ; the Superchip powers up with noise
.clearSC:
        sta SC_W,x              ; (A = 0 from the clear above)
        dex
        bpl .clearSC
        tya
        and #$7F                ; the choices ride in Y's other bits
        sta ChoicesW
        tya
        and #$C0                ; (the endless game, two players)
        sta ModeW
        bpl .story
        lda #$FF                ; the endless game's title is ember
        sta EmberW
.story:
        lda #$FF
        sta ClockW              ; no clock, until the endless game sets one
        sta StageW
        lda #$80
        sta SelW
        lda #1
        sta TitleW
        lda #>GfxPage2
        sta P0Gfx+1
        sta P1Gfx+1
        lda #>LampR             ; the room's colours, its switch, its
        sta PFColPtr+1          ; gate and its solids are set up by the
        lda #$FF                ; first overscan, in bank 1 (EnterRoom)
        sta RoomW
        lda #>Room0PF0
        sta RoomHiW
        lda #ROOM0_BANK
        sta DrawBankW
        lda #ROOM0_RULES
        sta RulesBankW
        lda #$07                ; the three start in room 0, and are the
        sta HereW               ; cast; Flicker waits in room 1
        sta CastW
        lda #1<<FLICKER
        sta InBW
        lda #1                  ; the opening, holding on Game 2's
        sta OpenW               ; picture: the playfield's version 0
        lda #2                  ; (A = 2 from here)
        sta GateMW
        ldx #NUM_CHARS-1
.spawn:
        lda SpawnX,x
        sta CharX,x
        lda SpawnY,x
        sta CharY,x
        lda SpawnX,x            ; the first lamp is where it starts
        sta CheckXW,x
        lda SpawnY,x
        sta CheckYW,x
        lda #$FF
        sta OnHead,x
        lda #1
        sta OnGround,x
        sta CharFace,x
        dex
        bpl .spawn
        ldx #NUM_CHARS-1
.heads:
        lda #$FF
        sta HeadsW,x
        dex
        bpl .heads
        lda #PARK_X             ; Flicker, on room 1's floor
        sta CharX+FLICKER
        lda #248-FLICKER_H
        sta CharY+FLICKER
        lda #76
        sta AwayXW+FLICKER
        lda #1
        sta AwayGW+FLICKER
        lda #1<<FLICKER         ; Flicker, alone, is its own stack
        sta Fused
        lda #FLICKER
        sta FRoot
        lda #$A5
        sta RndW
        lda #OPEN_HOLD
        sta PanT
        lda #VIEW_MAX           ; the view on the room's bottom screen:
        sta ViewY               ; Game 2's last floor
        lda #PAN_STEP
        sta CamStep
        lda #$80
        sta FirePrev
.frame:
        bit TIMINT              ; (the clear reaches the TIA and the
        bpl .frame              ; console's memory, not the timer)

; ---------------------------------------------------------------
; The frame: 3 lines of VSYNC, vertical blank (the view, the sprites),
; 192 drawn, overscan (the stick, physics).
; ---------------------------------------------------------------

MainLoop:
        SUBROUTINE
        sta WSYNC               ; VSYNC from a line's start: otherwise the
        lda #2                  ; frame's length depends on where in its
        sta VBLANK              ; line the overscan timer ran out, and
        sta VSYNC               ; moving a tick between the two halves
                                ; gave frames of 261 and 263 lines
        lda #VS_TIM             ; VSYNC's three lines do work:
        sta TIM8T               ; the static, and the room's tables.
        inc FrameCtr            ; A timer ends them, so their length
        lda #$21                ; never depends on the work
        sta CTRLPF              ; mirrored playfield and a 4-pixel ball
                                ; (every frame, so a picture of any one
                                ; frame knows it)
        lda SWCHB               ; console RESET: the title again
        lsr
        bcs .noReset
        jsr KeepY
        jmp ResetInit
.noReset:
        jsr VsyncJobs
.vs:
        bit TIMINT
        bpl .vs
        sta WSYNC
        lda #0
        sta VSYNC
        lda #VB_TIM
        sta TIM64T
        lda DoneR               ; the room finished: the sky is the glow,
        beq .noGlow             ; brightest first (95-64, 63-32, 31-1)
        and #$60
        clc
        adc #<GlowSky2          ; (the same place in both drawing banks)
        sta SkyPtr
        lda #>GlowSky2
        adc #0
        sta SkyPtr+1
.noGlow:
        jsr PrepSprites
        ; The view's first band and how much of it shows (the band
        ; itself is set up in the room's bank, where its tables are:
        ; DrawFrame). KBand counts bands down the screen from here, and
        ; the drawing turns it over with FlipR: the right way up it
        ; starts at the band at the view's top; upside down, at 31 less
        ; the band at the view's bottom, which FlipR turns into that
        ; band, and the next one down the screen into the one above.
        lda FlipR
        bne .over
        lda BandTop
        sta KBand
        lda ViewY
        and #7
        eor #$FF
        clc
        adc #9                  ; 8 - (ViewY mod 8): the du left in the
        bne .first              ; first band, which counts down to 0
.over:
        lda ViewY
        clc
        adc #SCREEN_DU-1        ; the view's last du, at the screen's top
        tax
        lsr
        lsr
        lsr
        eor #$1F
        sta KBand
        txa
        and #7
        clc
        adc #1                  ; and how much of its band is above it
.first:
        sta BandLine
        lda INPT4               ; the first player's button, for the
        sta FireIn              ; rules (decision #93)
        lda INTIM               ; the view moves for the next frame, if
        cmp #CAM_TICKS          ; there is time: on the heaviest frames it
        bcc .still              ; waits a frame, as the sound does (two
        jsr UpdateCamera        ; players, decision #93)
.still:
        lda INTIM               ; the sound, in bank 7, last in vertical
        cmp #SOUND_TICKS        ; blank and only if there is time for it:
        bcc .hush               ; on the heaviest frames it waits a frame
        jsr SoundTramp          ; and catches up (decision #89)
.hush:
        ldx DrawBankR           ; the room's bank draws it: its tables
        lda TitleR              ; and the drawing loop are there. It
        beq .room               ; comes back with overscan begun: its
        ldx #ROOM0_RULES        ; first line, the timer and the blanking.
.room:                          ; The title is bank 1's (TitleFrame)
        jsr DrawTramp           ; (it comes back with the players and
        jsr Overscan            ; the playfield cleared), then the
                                ; game's rules, in bank 1 or 4
        lda JobR                ; and a room to set up, if they asked
        beq FrameEnd
        jsr RoomJob
FrameEnd:                       ; (a narration frame comes back here)
        ldy StoryR              ; a narration page: its bank draws the
        beq .wo                 ; next frame, from waiting out this one's
        cpy #MENU_PAGE          ; overscan to the end of its own work
        bcs .tramp              ; (decision #88). Or the choices, or the
        lda #0                  ; closing screen, in bank 7 (decision
                                ; #90). A page is drawn
        sta TextStart           ; from its first line, unless
        lda ChoicesR
        lsr                     ; (CH_READ)
        bcs .read
        and #CH_NOWORDS / 2     ; the words off: no page, ever (the one
        beq .tramp              ; place that decides: the story asks for
        lda #0                  ; its pages as it always did)
        sta StoryW
        beq .wo
.read:
        jsr Reading             ; just reading: it scrolls
        tya
        beq .wo                 ; (the last page gone: the title)
.tramp:
        ldx PageBank-1,y
        jmp StoryTramp
.wo:
        bit TIMINT
        bpl .wo
        jmp MainLoop

; ---------------------------------------------------------------
; Reading: just reading (decision #90), Y = the page. Every page of
; the narration in turn rises up the screen, a double line a frame,
; from SCROLL_TOP until its last line is gone past the top; then the
; next, across the story banks. Fire: the next page now. After the
; last, the title again (Y = 0). Sets the story kernel's lines:
; TextTop blank double lines, then the page's lines TextStart to
; TextEnd, and TextBot, one more than the blank ones below.
; ---------------------------------------------------------------
Reading:
        SUBROUTINE
        cpy PageR               ; a new page: from the bottom
        beq .old
        sty PageW
        lda #SCROLL_TOP
        sta ScrollW
.old:
        lda INPT4
        bmi .release
        bit FirePrev
        bpl .move
        lda #0
        sta FirePrev
        beq .next
.release:
        lda #$80
        sta FirePrev
.move:
        lda ScrollR             ; up a double line
        sec
        sbc #1
        sta ScrollW
        bpl .draw               ; its top still on the screen
        clc
        adc PageLen-1,y
        beq .next               ; its last line gone past the top
        bpl .draw
.next:
        iny
        cpy #MENU_PAGE          ; the last page gone: the title
        bcc .new
        ldy #0
        sty StoryW
        rts
.new:
        sty StoryW
        sty PageW
        lda #SCROLL_TOP
        sta ScrollW
.draw:
        lda ScrollR
        bmi .above
        sta TextTop             ; S blank lines, then as many of its
        lda #SCREEN_DU - 1      ; lines as fit above the last (the
        sec                     ; kernel's line that clears the
        sbc TextTop             ; playfield)
        cmp PageLen-1,y
        bcc .clip
        lda PageLen-1,y
.clip:
        sta TextEnd
        clc
        adc TextTop
        bcc .rest               ; (always)
.above:
        eor #$FF                ; past the top: its lines from -S
        clc
        adc #1
        sta TextStart
        lda PageLen-1,y
        sta TextEnd
        lda #0
        sta TextTop
        lda ScrollR             ; S + L of it left
        clc
        adc PageLen-1,y
.rest:
        eor #$FF                ; 96 less the lines above them
        sec
        adc #SCREEN_DU
        sta TextBot
        rts

; ---------------------------------------------------------------
; UpdateCamera: the view follows the held character. It moves only
; when the character drifts more than CAM_DEAD du from the middle,
; and never past the top or bottom of the room.
; ---------------------------------------------------------------

UpdateCamera:
        SUBROUTINE
        lda OpenR
        beq .play
        cmp #2
        beq .climb
        bcs .grow               ; 3: skipped
        ldx TitleR              ; 1: holding on Game 2's picture: for as
        bne .held               ; long as it is the title, then a second
        dec PanT
        bne .held
        lda #2                  ; ...then the room grows, and the view
        .byte $2C               ; climbs to see it (bit abs: skips the lda)
.grow:
        lda #0
        sta OpenW
        ldx #2                  ; Game 2's homes are homes no longer
.old:
        ldy OldBand,x
        lda #PFA_COLOR
        sta LampW,y
        dex
        bpl .old
        lda #1                  ; the room as it is now
        sta PlainW
.held:
        rts
.climb:
        dec ViewY               ; a du a frame
        lda ViewY
        cmp #PAN_TOP
        bne .held
        lda #0                  ; there: hold on the new homes, then the
        sta OpenW               ; pan down to the cast, as prototype 1
        lda #PAN_HOLD
        sta PanT
        rts
.play:
        lda PanT
        beq .follow
        dec PanT
        rts
.follow:
        ldx Active              ; the held character's middle. Two
        bpl .f1                 ; players (decision #93): halfway between
        ldx Active2R            ; the two held, or the one held, and with
        bmi .settled            ; nobody held the view stays
.f1:
        lda CharY,x
        clc
        adc HalfHTbl,x
        ldx Active2R
        bmi .f2
        sta Temp
        lda CharY,x
        clc
        adc HalfHTbl,x
        clc
        adc Temp
        ror
.f2:
        ldy #CAM_DEAD           ; the dead zone, unless the view is up
                                ; against the top or bottom of the room:
                                ; there it goes all the way, so the
                                ; floor and the ceiling come into view
        sec
        sbc #SCREEN_DU/2
        bcs .c1
        lda #0
.c1:
        cmp #VIEW_MAX
        bcc .c2
        lda #VIEW_MAX
.c2:
        cmp #0
        beq .edge
        cmp #VIEW_MAX
        bne .mid
.edge:
        ldy #0
.mid:
        sty Temp
        sec
        sbc ViewY               ; where the view wants to be, from here
        beq .settled
        bcc .up
        cmp Temp
        beq .settled
        bcc .settled
        sbc Temp                ; (carry set) the distance past the dead
        cmp CamStep             ; zone, at most a step
        bcc .down
        lda CamStep
.down:
        clc
        adc ViewY
        sta ViewY
        rts
.up:
        eor #$FF                ; (carry clear) negate
        adc #1
        cmp Temp
        beq .settled
        bcc .settled
        sbc Temp
        cmp CamStep
        bcc .up2
        lda CamStep
.up2:
        sta Temp
        lda ViewY
        sec
        sbc Temp
        sta ViewY
        rts
.settled:
        lda #CAM_STEP           ; the pan is over: full speed from now
        sta CamStep
        rts

; ---------------------------------------------------------------
; RoomJob: A = a room to set up (JobR), which the rules asked for.
; It runs in overscan when they come back, in the time physics would
; have had: a frame that changes room does nothing else.
;   JOB_FIRST  the first frame: every band grey, Game 2's homes lit in
;              their owners' colours for the opening, room 0
;   JOB_NEXT   the glow is over: the room left goes grey, and the cast
;              stands at the next room's start with the view on its
;              homes, to pan down to them as the opening does. After
;              the last room comes the first again, without its opening
;              (there is no ending yet)
;   JOB_GATE   a gate was gone through (the rules' ChangeRoom has moved
;              everyone): the room left goes grey
; Then the room itself: its homes and static into the Superchip, its
; tables' page and bank, where physics finds its BandStart and solids,
; its static's colour, and the gate's ball moved to its edge.
; The code and its tables were in the rules' bank until decision #74.
; ---------------------------------------------------------------

; TurnBack: two players, and the second's turn (an odd frame): its
; held character and FirePrev were swapped in for the rules, and a
; gate ended them before they were swapped back (ChangeRoom). Back now
; (decision #93).
TurnBack:
        SUBROUTINE
        bit ModeR
        bvc .one
        lda FrameCtr
        lsr
        bcc .one
        ldx #1
.sw:
        lda Active,x
        ldy Active2R,x
        sta Active2W,x
        sty Active,x
        dex
        bpl .sw
.one:
        rts

RoomJob:
        SUBROUTINE
        ldy #0
        sty JobW
        cmp #JOB_GATE
        beq .gate
        cmp #JOB_NEXT
        beq .next
        cmp #JOB_PICK
        beq .pick
        bcc .first
        bit ModeR               ; JOB_OUT: the clock ran out
        bpl .again
        jmp ScoreStart          ; the endless game's: the score
.again:                         ; the story's: the stage again, from its
        ldx RoomR               ; first room, with no words this time
        jsr GreyRoom            ; (decision #95)
        ldx StageR
        stx RoomW
        jmp .clock
.pick:
        sty OpenW               ; the endless game has no opening: the
        ldx #2                  ; totem's lamps out, and a stage
.po:
        ldy OldBand,x
        lda #PFA_COLOR
        sta LampW,y
        dex
        bpl .po
        bmi .draw
.first:
        ldy #ROOM_BANDS-1       ; the first frame
        lda #PFA_COLOR
.g:
        sta LampW,y
        dey
        bpl .g
        ldx #2
.old:
        ldy OldBand,x
        lda ColTbl,x
        sta LampW,y
        dex
        bpl .old
        ldx #0
        stx RoomW
        jmp .enter
.gate:
        jsr TurnBack
        ldx RoomR               ; the room come from
        lda GateTo0,x
        tax
        jsr GreyRoom
        ldx RoomR
        jmp .enter
.next:
        ldx RoomR
        jsr GreyRoom
        bit ModeR
        bmi .endless
        ldx RoomR
        inx
        cpx #NUM_ROOMS
        bcc .more
        lda FlipR               ; after the last room the world turns
        beq .turn               ; over and the first comes again, as Game
        jmp ScoreStart          ; 1's do; after the last the second time,
.turn:                          ; the run's time
        lda #$1F
        sta FlipW
        lda #STORY_CLOSE        ; the closing words, before the world
        sta StoryW              ; comes again turned over
        ldx #0
        beq .more
.endless:
        lda ModeR               ; one more stage finished (to 63)
        and #$3F
        cmp #$3F
        bcs .draw
        lda ModeR
        adc #1                  ; (carry clear)
        sta ModeW
.draw:
        ; A stage at random, never the one just played, and a way up.
        ; The dice: the static's LFSR and the frame the player finished
        ; on.
        lda RndR
        eor FrameCtr
        sta Temp
        ldy #0
        and #$40
        beq .way
        ldy #$1F
.way:
        sty FlipW
        lda Temp
        and #$0F
.mod:
        cmp #NUM_STAGES
        bcc .got
        sbc #NUM_STAGES         ; (carry set)
        bcs .mod
.got:
        cmp StageR
        bne .new
        adc #0                  ; (carry set) the next one
        cmp #NUM_STAGES
        bcc .new
        lda #0
.new:
        sta StageW
        tax
        lda ModeR               ; its clock: 45 seconds less two for each
        and #$3F                ; stage finished, never less than the
        asl                     ; stage's own least (which the solver's
        sta Temp                ; route is held to)
        lda #START_CLOCK
        sec
        sbc Temp
        bcc .least
        cmp StageClock,x
        bcs .its
.least:
        lda StageClock,x
.its:
        sta ClockW
        lda #0
        sta EmberW
        lda StageRooms,x
        tax
.more:
        stx RoomW
        bit ModeR               ; the room's narration, if it has one:
        bmi .told               ; the story's, the first time through
        stx StageW
        lda FlipR
        bne .clock
        lda StoryAt,x
        sta StoryW
.clock:                         ; the story's clock: a minute, with the
        lda #$FF                ; left difficulty switch on A, read as
        bit SWCHB               ; each stage begins (decision #95)
        bvc .noClock
        lda #STORY_CLOCK
.noClock:
        sta ClockW
        lda #0
        sta EmberW
.told:
        txa
        asl
        asl
        tay                     ; the room's four spawns
        lda RoomCast,x          ; and its cast: Flicker joins when a room
        sta CastW               ; has a place for it
        sta HereW
        ldx #0
.c:
        lda CastR
        and BitTbl,x
        bne .in
        lda #PARK_X             ; not in this room's cast: off the edge
        sta CharX,x
        bne .stand
.in:
        lda SpawnXs,y
        sta CharX,x
        sta CheckXW,x
        lda SpawnYs,y
        sta CharY,x
        sta CheckYW,x
        lda #0
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
        sta SquashT,x
.stand:
        lda #1
        sta OnGround,x
        sta CharFace,x
        lda #$FF
        sta OnHead,x
        sta HeadsW,x
        iny
        inx
        cpx #NUM_CHARS
        bne .c
        lda #0
        sta HomeMask
        sta Active
        sta Moved
        ldy #$FF                ; the second player holds Alex at a
        bit ModeR               ; stage's start, as in Game 2; with one
        bvc .one                ; player, nobody (decision #93)
        ldy #1
.one:
        sty Active2W
        sta InBW                ; a stage begins with everyone in its
        sta OnSwW               ; first room
        lda #1<<FLICKER         ; no stack but Flicker's own
        sta Fused
        lda #FLICKER
        sta FRoot
        ldx RoomR
        lda PanTops,x           ; the view on the homes, held, then down
        sta ViewY
        lda #PAN_HOLD
        sta PanT
        lda #PAN_STEP
        sta CamStep
.enter:                         ; X = the room, already in RoomW
        txa
        asl
        asl
        tay
        ldx #0
.h:                             ; its homes, where AtHome and the lamps
        lda HomeYs,y            ; read them
        sta HomeYW,x
        lda HomeLs,y
        sta HomeLW,x
        lda HomeRs,y
        sta HomeRW,x
        lda HomeBands,y
        sta HomeBandW,x
        iny
        inx
        cpx #NUM_CHARS
        bne .h
        ldx RoomR
        lda CorTops,x           ; its static, where TouchOne reads it
        sta CorTopW
        lda CorBots,x
        sta CorBotW
        lda CorLs,x
        sta CorLW
        lda CorRs,x
        sta CorRW
        lda RoomHiTbl1,x
        sta RoomHiW
        lda RoomBank,x
        sta DrawBankW
        lda RulesBank,x         ; and the bank its rules and boxes are in
        sta RulesBankW
        lda BandPLo,x
        sta BandP
        lda BandPHi,x
        sta BandP+1
        lda SolidsAt,x
        sta SolidAtW
        ldy CorBandsAt,x        ; which version of its block's playfield:
        lda CorBands,y          ; a room with static shows all four in
        bpl .hasStatic          ; turn ($FF); one without (its list is
        lda OpenR               ; empty) shows its own, RoomSlot. The
        cmp #1                  ; opening holds room 0's version 0, the
        beq .k                  ; room before it grows, until it does
        lda RoomSlot,x
        bpl .plain
.hasStatic:
        lda #$FF
.plain:
        sta PlainW
.k:                             ; the static's colour (Y is at its bands)
        ldx CorBands,y
        bmi .kd
        lda #CORRUPT_COL
        sta LampW,x
        iny
        bne .k
.kd:
        ldx RoomR               ; the ball to the gate's edge: object 4,
        lda GateBallX,x         ; which the TIA places a pixel left of a
        ldx #4                  ; player at the same time
        jsr SetHorizPos
        sta WSYNC
        sta HMOVE
        ldx #6                  ; HMCLR waits 24 cycles after HMOVE
.hm:
        dex
        bne .hm
        sta HMCLR
        rts

; GreyRoom: X = a room being left. Its coloured bands (static, switch,
; homes) go grey again.
GreyRoom:
        SUBROUTINE
        ldy SpecialAt,x
.gr:
        ldx SpecialBands,y
        bmi .grd
        lda #PFA_COLOR
        sta LampW,x
        iny
        bne .gr
.grd:
        rts

; VsyncJobs: what VSYNC's three lines have time for, all of it the
; same length whatever the frame: the static's next version and the
; room's tables offset to the view. (The view
; moves at the end of vertical blank, so this frame is drawn where
; the view was when the frame began.)
VsyncJobs:
        SUBROUTINE
        lda FrameCtr            ; the static moves 15 times a second:
        and #3                  ; every fourth frame it takes another
        bne .still              ; of the four versions, never the same
        lda RndR                ; one twice running
        asl
        bcc .lfsr
        eor #$1D
.lfsr:
        sta RndW
        and #3
        cmp Static
        bne .take
        eor #1
.take:
        sta Static
.still:
        lda PlainR              ; no static here: the version the room
        bmi .static             ; is at (0 before it grows, then 1)
        sta Static
.static:
; THE WORLD TURNED OVER (decision #74). Only the picture turns: the
; rules know nothing of it, so every room's proof holds either way up.
; FlipR says which: the story sets it after its last room, the endless
; game throws for it (RoomJob).
        ldx #>GfxPage2          ; the pictures, and upside down
        lda FlipR
        beq .upright
        ldx #>GfxFlip2
.upright:
        stx P0Gfx+1
        stx P1Gfx+1
; THE CLOCKS, a second every 64 frames while the stick is live: not on
; the title, in the opening, in a room's hold on its homes, or in the
; glow. The run's counts up. The stage's, if there is one, counts down,
; and a tick that finds it at nothing ends the run (the tick after, if
; a gate's job took this one's place). VSYNC has three lines and no
; more, so the two take a frame each, and neither is a frame the static
; moves on (every fourth).
        lda FrameCtr
        and #63
        cmp #1
        beq .tick
        cmp #2
        bne .noTick
.tick:
        tay                     ; 1: the run's, 2: the stage's
        lda OpenR               ; (the title is the opening's hold)
        ora DoneR
        ora PanT
        bne .noTick
        dey
        bne .stage
        lda RunLoR
        clc
        adc #1
        sta RunLoW
        bcc .noTick
        lda RunHiR
        adc #0                  ; (carry set)
        sta RunHiW
        jmp RoomPtrs
.stage:
        lda ClockR
        bmi .noTick             ; no clock
        bne .count
        lda #JOB_OUT
        sta JobW
        bne .noTick
.count:
        sec
        sbc #1
        sta ClockW
        cmp #CLOCK_LOW          ; its last seconds: the sky pulses ember,
        bcs .noTick             ; 16 frames on and 16 off, as Game 1's red
        lda #$10
        sta EmberW
.noTick:
        jmp RoomPtrs


; RoomPtrs: the room's tables. The drawing indexes them by a band's
; number in the room, which FlipR turns over (decision #74), so they
; are no longer offset to the view's top band. Run in
; VSYNC, so it must stay short. A room's tables are a page-aligned
; block (tools/genroom.py): PF0, PF1 128 bytes on, PF2 a page on, the
; skies a page and a half on, 32 bytes for each version (decision
; #91). So the room's page number finds them all, and the version's
; sky has PF1's low byte.
RoomPtrs:
        SUBROUTINE
        lda ViewY
        lsr
        lsr
        lsr
        sta BandTop
        lda #$80
        sta PFColPtr
        lda Static              ; the version's 32 bands: Static x 32
        lsr
        ror
        ror
        ror
        sta PF0Ptr
        sta PF2Ptr
        ora #$80                ; PF1, half a page on (96 + 128 + a
        sta PF1Ptr              ; band's 31 never leaves the page), and
        sta SkyPtr              ; the version's sky, a page on from it
        ldx RoomHiR
        stx PF0Ptr+1
        stx PF1Ptr+1
        inx
        stx PF2Ptr+1
        stx SkyPtr+1
        ; The sky is the room's, unless the endless game has it (EmberR):
        ; ember on its title, pulsing ember in a stage's last seconds.
        ; The glow, in MainLoop, comes after and wins.
        lda EmberR
        beq .skyDone
        bmi .ember
        and FrameCtr
        beq .skyDone
.ember:
        lda #<EmberSky
        sta SkyPtr
        lda #>EmberSky
        sta SkyPtr+1
.skyDone:
        rts

; ---------------------------------------------------------------
; PrepSprites: everything the kernel needs, rebuilt each vertical
; blank.
;   1. The room's tables, offset to the view's top band.
;   2. The lamps of the homes in view.
;   3. Each character's top on screen, height and picture.
;   4. Who is drawn: P0 is the held character if it is in view this
;      frame. P1 takes up to three more, top to bottom, wherever one
;      ends at least two du (plus a nudge off the band lines) before
;      the next begins. A character that fits nowhere waits; the one
;      that has waited longest is placed first.
;   5. P0 and P1's first tenant are positioned.
; ---------------------------------------------------------------

PrepSprites:
        SUBROUTINE
; ---- the lamps. A home's band in its owner's colour: steady with its
; owner on it, blinking without, fast for the held character's own.
        lda OpenR               ; Not while the opening holds on
        cmp #1                  ; Game 2's
        beq .noLamp
        lda FrameCtr            ; one a frame, so each is redone every
        and #3                  ; fourth frame: the blinks' edges fall
        tax                     ; on multiples of 16 frames, so each
        lda CastR               ; lamp's lag is the same every time
        and BitTbl,x
        beq .noLamp             ; (not in the cast yet: no home)
        ldy HomeBandR,x
        bmi .noLamp             ; (no home in this room)
        lda HomeMask
        and BitTbl,x
        bne .lit
        cpx Active
        beq .fast
        cpx Active2R            ; (either player's)
        beq .fast
        lda FrameCtr
        and #$40                ; slow, 0.47 Hz: still to do
        jmp .test
.fast:
        lda FrameCtr
        and #$10                ; fast, 1.88 Hz: this one is yours
.test:
        bne .lit
        lda PanT                ; while the view shows the homes off,
        ora OpenR               ; climbing to them or holding on them,
        bne .lit                ; they are all lit
        lda #LAMP_OFF
        bne .put
.lit:
        lda ColTbl,x
.put:
        sta LampW,y
.noLamp:

; ---- each character: top on screen, height, picture. Two copies of
; the loop, from one macro: the right way up, and the world turned
; over (decision #74), so that neither pays for the other. Vertical
; blank has no time to test which, four times a frame.
;
; Turned over, a character's top is as far from the screen's bottom as
; it was from the top, less one du: a sprite shows a line and a half
; below its du, which stands it on a ledge the right way up and would
; hang it two lines clear of one upside down. Its picture is the other
; page's, whose rows run the other way: that page has a picture's
; height + 1 rows, so one drawn shorter starts a row or two in.
        MAC EACHCHAR            ; {1} = 1 for the world turned over
        ldx #NUM_CHARS-1
.each:
        lda HeightTbl,x
        sta Temp
        lda CharY,x
        sta CY
        lda SquashT,x
        beq .noSquash
        dec SquashT,x
        inc CY                  ; landing: 1 du shorter, feet planted
        dec Temp
        jmp .eyes
.noSquash:
        lda CharVYHi,x
        bpl .eyes
        lda CY                  ; rising: 1 du taller
        beq .eyes
        dec CY
        inc Temp
.eyes:
        lda Temp
        sta DrawH,x
        lda CY
        IF {1}
        clc                     ; (95 + ViewY) - (its top + its height)
        adc Temp
        eor #$FF
        sec
        adc RV
        ELSE
        sec
        sbc ViewY
        ENDIF
        sta DrawY,x
        lda FrameCtr            ; blink: 4 frames in every 128
        and #$7F
        cmp #4
        bcc .blink
        lda CharFace,x
        cpx Active
        beq .pick
        cpx Active2R
        beq .pick
        ora #2                  ; not held: narrowed eyes
        bne .pick
.blink:
        lda #4
.pick:
        clc
        adc Mul5,x
        tay
        IF {1}
        lda HeightTbl,x         ; its height + 1 - the height drawn,
        sec                     ; rows into its picture
        sbc Temp
        sec
        adc GfxLoTbl,y
        ELSE
        lda GfxLoTbl,y
        ENDIF
        sta GfxLo,x
        dex
        bpl .each
        ENDM

        lda FlipR
        bne PrepTurned
        lda ViewY
        sta BandPhase
        EACHCHAR 0
        jmp PrepSeen
PrepTurned:
        lda #0
        sec
        sbc ViewY
        sta BandPhase
        lda ViewY
        clc
        adc #SCREEN_DU-1
        sta RV
        SUBROUTINE              ; (the macro's labels, a second time)
        EACHCHAR 1
        SUBROUTINE
PrepSeen:

; ---- who is in view this frame: a bit each in Cand
        lda #0
        sta Cand
        ldx #NUM_CHARS-1
.vis:
        cpx #FLICKER
        bne .there
        lda FrameCtr            ; Flicker is there on even frames only
        lsr
        bcs .hidden
.there:
        lda DrawY,x
        cmp #SCREEN_DU
        bcc .seen
        clc                     ; below the view, or above it: seen
        adc DrawH,x             ; only if it pokes down past the top
        bcc .hidden
        beq .hidden
.seen:
        sec
        bcs .roll
.hidden:
        clc
.roll:
        rol Cand
        dex
        bpl .vis
        lda Cand                ; and only who is in this room
        and HereR
        sta Cand

; ---- P0: the held character if it is there; otherwise whoever has
; waited longest (Flicker's off frames, or a pan away from the held)
        ldx Active              ; (nobody: the second player's, decision
        bpl .mine               ; #93, or with nobody there either, the
        ldx Active2R            ; oldest)
        bmi .oldest
.mine:
        lda Cand
        and BitTbl,x
        bne .own
.oldest:
        jsr PickOldest
.own:
        stx Own0
        txa
        bmi .p1
        lda BitTbl,x
        eor #$FF
        and Cand
        sta Cand

; ---- P1's tenants: oldest first, each kept if P1 can reach it
.p1:
        lda #0
        sta ChN
.try:
        jsr PickOldest
        txa
        bmi .chained
        lda BitTbl,x
        eor #$FF
        and Cand
        sta Cand
        stx Cnd
        lda ChN
        beq .keep
        lda Chain
        jsr Separable
        bcc .try
        lda ChN
        cmp #2
        bcc .keep
        lda Chain+1
        jsr Separable
        bcc .try
.keep:
        ldy ChN
        lda Cnd
        sta Chain,y
        inc ChN
        bne .try
.chained:
        lda ChN                 ; top to bottom
        cmp #2
        bcc .sorted
        ldy #0
        jsr OrderPair
        lda ChN
        cmp #3
        bcc .sorted
        ldy #1
        jsr OrderPair
        ldy #0
        jsr OrderPair
.sorted:

; ---- ages: everyone waits a frame longer, except who is drawn
        ldx #NUM_CHARS-1
.age:
        lda Age,x
        cmp #$FF
        beq .old
        inc Age,x
.old:
        dex
        bpl .age
        lda #0
        ldx Own0
        bmi .z1
        sta Age,x
.z1:
        ldy ChN
.z2:
        dey
        bmi .z3
        ldx Chain,y
        sta Age,x
        jmp .z2
.z3:

; ---- fill P1's slots
        lda #$FF
        sta RepoDU
        sta Hop2
        lda #0
        sta P1Hgt
        sta P1XA
        lda ChN
        beq .p1done
        ldx Chain
        lda DrawY,x
        sta P1Top
        lda DrawH,x
        sta P1Hgt
        lda GfxLo,x
        sta P1Gfx
        lda ColTbl,x
        sta COLUP1
        lda NusizTbl,x
        sta NUSIZ1
        lda CharX,x
        sec
        sbc PosFixTbl,x
        sta P1XA
        lda ChN
        cmp #2
        bcc .p1done
        jsr HopAfter
        sta RepoDU
        ldx Chain+1
        lda CharX,x             ; (Alex, drawn double, a pixel less)
        sec
        sbc WideTbl,x
        tay
        lda HopPosTbl,y
        sta Q1Pos
        lda DrawY,x
        sta Q1Top
        lda DrawH,x
        sta Q1Hgt
        lda GfxLo,x
        sta Q1Gfx
        lda ColTbl,x
        sta Q1Col
        lda NusizTbl,x
        sta Q1Nu
        lda ChN
        cmp #3
        bcc .p1done
        jsr HopAfter
        sta Hop2
        ldx Chain+2
        lda CharX,x
        sec
        sbc WideTbl,x
        tay
        lda HopPosTbl,y
        sta Q2Pos
        lda DrawY,x
        sta Q2Top
        lda DrawH,x
        sta Q2Hgt
        lda GfxLo,x
        sta Q2Gfx
        lda ColTbl,x
        sta Q2Col
        lda NusizTbl,x
        sta Q2Nu
.p1done:

; ---- P0
        lda #0
        sta P0Hgt
        ldx Own0
        bmi .p0none
        lda DrawY,x
        sta P0Top
        lda DrawH,x
        sta P0Hgt
        lda GfxLo,x
        sta P0Gfx
        lda ColTbl,x
        sta COLUP0
        lda NusizTbl,x
        sta NUSIZ0
        lda CharX,x
        sec
        sbc PosFixTbl,x
        jmp .p0at               ; (not bpl: x is 128 or more on the right)
.p0none:
        lda #0
.p0at:
        ldx #0
        jsr SetHorizPos
        lda P1XA
        ldx #1
        jmp SetHorizPos         ; (their fine shift, HMOVE, is on the
                                ; picture's first line: DrawFrame)

; PickOldest: X = the character in Cand that has waited longest (the
; lowest index on a tie), or $FF if Cand is empty.
PickOldest:
        SUBROUTINE
        ldx #$FF
        lda Cand
        beq .none
        ldy #NUM_CHARS-1
.l:
        lda Cand
        and BitTbl,y
        beq .n
        cpx #$FF
        beq .take
        lda Age,y
        cmp Age,x
        bcc .n
.take:
        tya
        tax
.n:
        dey
        bpl .l
.none:
        rts

; Separable: A = a tenant already kept, Cnd = a candidate. Carry set
; if P1 can draw both in one frame: the upper one's hop, nudged off the
; band lines, plus the two du a hop takes, ends at or before the lower
; one's top. Compared with every top shifted 16 down, so a character
; poking in from above the view (top 250-255) sorts first.
Separable:
        SUBROUTINE
        tax                     ; X = kept
        ldy Cnd                 ; Y = candidate
        lda DrawY,x
        clc
        adc #16
        sta LV
        lda DrawY,y
        clc
        adc #16
        cmp LV
        bcs .keptUpper
        tya                     ; the candidate is the upper one; LV
        tax                     ; already holds the lower one's top
        jmp .test
.keptUpper:
        sta LV                  ; the candidate is the lower one
.test:
        jsr HopAfter            ; X = the upper one
        clc
        adc #16+2
        cmp LV
        beq .yes
        bcc .yes
        clc
        rts
.yes:
        sec
        rts

; HopAfter: X = a tenant. A = the du P1 can move away from it: one
; past its bottom on screen, nudged so that neither du of the hop is a
; band's prefetch line or boundary line, which the hop has no time
; for. The du past the bottom is there because the hop's first line
; still shows the du before it: a hop right at the bottom would move
; P1 while the last row was on screen and cut its second line.
HopAfter:
        lda DrawY,x
        sec                     ; +1
        adc DrawH,x
        sta TopV
        clc                     ; where in its band: (du + ViewY) mod 8,
        adc BandPhase           ; or, the world turned over, where bands
        and #7                  ; begin on other lines, (du - ViewY) mod 8:
        tay                     ; PrepSprites sets BandPhase to either.
                                ; (Decision #74: without the second, a
                                ; hop fell on a band's line, and the
                                ; drawing never fetched another band)
        lda TopV
        clc
        adc NudgeTbl,y
        rts
NudgeTbl:   .byte 1, 0, 0, 0, 0, 0, 3, 2

; OrderPair: Y = i. Puts Chain[i] and Chain[i+1] top to bottom.
OrderPair:
        SUBROUTINE
        ldx Chain,y
        lda DrawY,x
        clc
        adc #16
        sta LV
        ldx Chain+1,y
        lda DrawY,x
        clc
        adc #16
        cmp LV
        bcs .ok
        lda Chain,y
        stx Chain,y
        sta Chain+1,y
.ok:
        rts


; ---------------------------------------------------------------
; GameKernel: 96 du, two lines each.
;
; Line 1 of a du keeps the bands. On a band's last line 1 it fetches
; the next band's sky, playfield and colour (indexed loads); that du's
; line 2 draws, and runs straight into the new band's first line,
; which stores all five inside horizontal blank. (Prototype 1 found out
; whether a du was a band's first by counting at the top of line 1,
; and its colour store fell at pixel 46.) Line 2 draws P0 and P1 from
; their pictures.
;
; Where P1 hops to its next tenant, the hop takes two du: line 1
; moves P1, line 2 draws P0 and gives P1 the new tenant's top, height,
; picture, colour and size, line 3 moves the queue up, line 4 draws
; P0. P1 draws nothing for those two du, which is why tenants need a
; gap. PrepSprites keeps a hop off the band lines.
; ---------------------------------------------------------------

; ---------------------------------------------------------------
; Character data: 0 Stella, 1 Alex, 2 Marcus, 3 Flicker
; ---------------------------------------------------------------

HeightTbl:  .byte STELLA_H, ALEX_H, MARCUS_H, FLICKER_H
HalfHTbl:   .byte STELLA_H/2, ALEX_H/2, MARCUS_H/2, FLICKER_H/2
ColTbl:     .byte $38, $CE, $84, $66    ; luma 8, E, 4 and 6: four steps
                                        ; of brightness, none of them the
                                        ; platforms' A (#27)
NusizTbl:   .byte $00, $05, $00, $00    ; Alex is drawn double width
Mul5:       .byte 0, 5, 10, 15
; Where SetHorizPos is asked to put each character: three pixels left
; of where it stands, four for Alex. The TIA draws a player three
; pixels right of the place the routine was written for, and a
; double-width player a pixel further. Prototypes 1 to 3 left this out,
; and drew everyone three pixels right of their bodies; Gopher2600 and
; a second emulator showed it, and the harness's picture model had the
; same error, so it never disagreed (decision #67).
POS_FIX     = 3
PosFixTbl:  .byte POS_FIX, POS_FIX+1, POS_FIX, POS_FIX
WideTbl:    .byte 0, 1, 0, 0

; HopPosTbl[x]: how a hop puts P1 at x. The low nibble is a count n:
; the hop counts it down in a five-cycle loop and strikes RESP1 on
; cycle 5n+1, which puts P1 at 15n-57, or at 3 when that cycle is still
; in horizontal blank (n = 4). (15n-60 in prototypes 1 to 3, whose
; characters are drawn three pixels right of where they stand: see
; PosFixTbl.) The high nibble is HMP1's shift for the
; rest of the way, -7 to +7. A table, because the hop's line has no
; time to divide, and vertical blank has little more: SetHorizPos
; strikes RESP1 at cycle 74 for x 150, and the hop's next WSYNC would
; land on the line after.
HopPosTbl:
HX      SET 0
        REPEAT 160
HN      SET (HX + 64) / 15
HT      SET HX + 64 - HN * 15
HV      SET 7 - HT
        .byte ((HV & $0F) << 4) | HN
HX      SET HX + 1
        REPEND
BitTbl:     .byte 1, 2, 4, 8

        include "world.inc"
        include "storyat.inc"

GfxLoTbl:   .byte 0, 10, 20, 30, 40
            .byte 50, 54, 58, 62, 66
            .byte 70, 77, 84, 91, 98
            .byte 105, 110, 115, 120, 125

; ---------------------------------------------------------------
; THE SCORE (decision #76): Games 1 and 2's, six glyphs of 48-pixel
; sprite text. The story shows its time, "  312 ": seconds for the
; rooms both ways up. The endless game shows the stages it finished and
; its time, "14 312", on ember. After a beat, fire is the title again.
; Its frame is bank 7's closing screen (closing.asm, decision #91):
; ScoreStart works the six glyph pointers out once (TPtr: nothing of
; the game is drawn, so the kernel's inputs hold them), and bank 7
; calls back for the players' places (ScorePlace) and the number
; (DigitBlock).
; ---------------------------------------------------------------
; (TPtr, Glyph and the narration's bytes are named with zero page)

; KeepY: what a RESET keeps, in Y: the game (Mode's bit 7) and the
; choices (decision #90)
KeepY:
        lda ModeR
        and #$80
        ora ChoicesR
        tay
        rts

ScoreStart:
        SUBROUTINE
        ldx #$FF                ; nothing to go back to
        txs
        inx
        stx AUDV0               ; the score is quiet
        stx AUDV1
        stx FirePrev
        stx Hop2                ; not leaving yet
        lda #60                 ; a beat before fire counts
        sta PanT
        ; --- the six glyphs
        lda RunLoR              ; seconds, to 999
        sta CY
        lda RunHiR
        sta CYH
        ldy #0                  ; hundreds
.hund:
        cpy #10
        bcs .cap
        lda CY
        sec
        sbc #100
        tax
        lda CYH
        sbc #0
        bcc .hDone
        sta CYH
        stx CY
        iny
        bne .hund
.cap:
        ldy #9
        lda #99
        sta CY
.hDone:
        lda #10                 ; blank
        sta Glyph+0
        sta Glyph+1
        sta Glyph+2
        sta Glyph+5
        tya
        ldx #2                  ; the story: "  HTO "
        bit ModeR
        bpl .place
        ldx #3                  ; endless:   "SS HTO"
.place:
        sta Glyph,x
        lda CY
        jsr Tens
        sty Glyph+1,x
        sta Glyph+2,x
        bit ModeR
        bpl .glyphs
        lda ModeR               ; stages finished, no leading zero
        and #$3F
        jsr Tens
        sta Glyph+1
        tya
        bne .tens
        lda #10
.tens:
        sta Glyph+0
.glyphs:
        ldx #10
.glyph:
        txa
        lsr
        tay
        lda Glyph,y
        sta Temp
        asl
        asl
        asl
        sec
        sbc Temp                ; glyph * 7
        clc
        adc #<DigitFont
        sta TPtr,x
        lda #>DigitFont
        sta TPtr+1,x
        dex
        dex
        bpl .glyph
        lda #SCORE_PAGE         ; bank 7 draws it from the next frame on
        sta StoryW              ; (Bank7Entry)
        jmp FrameEnd

; ScoreLeave: bank 7's closing screen, done (fire or RESET), in a frame
; it has darkened and timed to its end: the title, the same game chosen
ScoreLeave:
        jsr KeepY
        jmp WarmInit

; ScorePlace: the score's 48 pixels, set up in each of its frames'
; vertical blanks (bank 7's PlaceTramp): three close copies of each
; player, delayed, at 48 and 56
ScorePlace:
        lda #$03
        sta NUSIZ0
        sta NUSIZ1
        lda #1
        sta VDELP0
        sta VDELP1
        lda #48
        ldx #0
        jsr SetHorizPos
        lda #56
        ldx #1
        jsr SetHorizPos
        sta WSYNC
        sta HMOVE
        rts

; Tens: A = 0..99. Returns Y = tens, A = ones.
Tens:
        SUBROUTINE
        ldy #0
.t:
        cmp #10
        bcc .done
        sbc #10
        iny
        bne .t
.done:
        rts

; DigitBlock: fourteen scanlines of six-glyph 48px sprite text and a
; line to clear it, rows from the TPtr glyph pointers. Game 1's, by way
; of Game 2: its stores land where the copies are drawn only with the
; players at 48 and 56. Bank 7's closing screen calls it (DigitTramp).
DigitBlock:
        SUBROUTINE
        lda #$0E
        sta COLUP0
        sta COLUP1
        lda #6
        sta BoxIdx              ; glyph row (stored bottom-up)
.drow:
        ldy BoxIdx
        lda (TPtr),y
        sta GRP0                ; VDEL: pending until GRP1 write
        sta WSYNC               ; ---- row, first scanline
        lda (TPtr+2),y
        sta GRP1
        lda (TPtr+4),y
        sta GRP0
        lda (TPtr+6),y
        sta Temp
        lda (TPtr+8),y
        tax
        lda (TPtr+10),y
        tay
        lda Temp
        sta GRP1
        stx GRP0
        sty GRP1
        sta GRP0
        ldy BoxIdx
        lda (TPtr),y
        sta GRP0
        sta WSYNC               ; ---- row, second scanline
        lda (TPtr+2),y
        sta GRP1
        lda (TPtr+4),y
        sta GRP0
        lda (TPtr+6),y
        sta Temp
        lda (TPtr+8),y
        tax
        lda (TPtr+10),y
        tay
        lda Temp
        sta GRP1
        stx GRP0
        sty GRP1
        sta GRP0
        dec BoxIdx
        bpl .drow
        lda #0
        sta WSYNC
        sta GRP0
        sta GRP1
        sta GRP0
        rts

Bank0End:
        ECHO "bank 0:", ($FFC0 - Bank0End), "bytes free"
        IF Bank0End > $FFC0
          ECHO "bank 0 runs into StoryTramp"
          ERR
        ENDIF

; StoryTramp: the call into the page's bank, X = 5, 6 or 7, at the end
; of a frame's overscan work. The read of its hotspot switches banks,
; so the next fetch, at $FFC3, is that bank's jmp to StoryFrame. It
; waits out the overscan, draws a frame, does its own overscan work and
; ends with a read of bank 0's hotspot at $FFC6, so the fetch at $FFC9
; is this jmp, back to the end of a frame (decision #88).
        ORG $0FC0
        RORG $FFC0
StoryTramp:
        lda BANK0HOT,x
        ds 6, $EA               ; the story bank's, never run from here
        jmp FrameEnd
        jmp ScoreLeave          ; from bank 7's ScoreHome, at $FFC9

; DrawTramp: the call into the room's bank, X = 2 or 3. The read of
; its hotspot switches banks, so the next fetch, at $FFD3, is that
; bank's: a jsr to its DrawFrame, then a read of bank 0's hotspot, so
; the fetch at $FFD9 is this rts.
        ORG $0FD0
        RORG $FFD0
DrawTramp:
        lda BANK0HOT,x
        jsr DigitBlock          ; the drawing bank's, never run from here;
        bit BANK7HOT            ; but bank 7's DigitTramp lands here: the
        rts                     ; score's number, and back to its rts

; Overscan: the call into the room's rules bank, 1 or 4. The read of
; its hotspot switches banks, so the next fetch, at $FFE3, is that
; bank's: it jumps to the jobs, they jump back to its own bit, which
; switches back, so the fetch at $FFE9 is this rts.
        ORG $0FDD
        RORG $FFDD
Overscan:
        ldx RulesBankR
        lda BANK0HOT,x
        jsr ScorePlace          ; the rules bank's, never run from here;
        bit BANK7HOT            ; but bank 7's PlaceTramp lands here: the
        rts                     ; score's players, and back to its rts

; SoundTramp: the call into bank 7's UpdateSound, a frame's sound. The
; bit switches banks, so the next fetch, at $FFED, is bank 7's jsr; it
; comes back to bank 7's own bit, which switches back, so the fetch at
; $FFF3 is this rts (decision #89).
        ORG $0FEA
        RORG $FFEA
SoundTramp:
        bit BANK7HOT
        ds 6, $EA               ; bank 7's, never run from here
        rts

        ORG $0FF4
        RORG $FFF4
        .byte 0, 0, 0, 0, 0, 0, 0, 0        ; the hotspots: never code, never data
        .word ColdStart         ; RESET
        .word ColdStart         ; IRQ/BRK

; ===============================================================
; BANKS 1 AND 4: the rules. Everything overscan does: the stick,
; physics, Flicker's stack, the static, the lamps. Bank 0 draws.
; Physics reads the room's boxes every frame, so it runs in the bank
; they are in. The two banks are the same code at the same addresses
; (RULESBANK, twice), each with the boxes of half the rooms
; (worldp.inc, worldp4.inc: tools/genroom.py pads both to the same
; length, so what follows them lines up too). Bank 0 calls whichever
; holds the room (Overscan), as it does the drawing (decision #85).
; ===============================================================

        MAC RULESBANK
        SEG BANK{1}
        ORG {1}*$1000
        RORG $F000
        ds 256, 0               ; the Superchip's window, as bank 0
        sei                     ; ColdStart's bytes, at its address
        cld
        lda BANK0HOT
        jmp Bank0Init

OverscanJobs:
        lda RoomR               ; the first frame: room 0 is still to set
        bpl .on                 ; up, and nothing else happens
        lda #JOB_FIRST
        sta JobW
        jmp OverscanBack
.on:
        lda JobR                ; a job set before the rules (the story's
        bne .glow               ; clock ran out in VSYNC, #95, or SELECT
                                ; in the sound, #97): its setting up is
                                ; the frame's work, and nothing moves
        lda DoneR               ; the room is finished: nothing moves
        beq .play               ; while it glows, then the next room
        sec
        sbc #1
        sta DoneW
        bne .glow
        lda #JOB_NEXT
        sta JobW
.glow:
        jmp OverscanBack
.play:
        lda SWCHA               ; the left stick, in SWCHA's top half (its
        sta Pad                 ; button is in FireIn: bank 0 read it in
        bit ModeR               ; vertical blank, where there was time)
        bvs .two
        jsr ReadInput           ; the stick, then physics: the same order
        jsr UpdatePhysics       ; as reading it at the top of the frame,
        jsr StackFollow         ; and vertical blank needs the room. The
        jsr NewStacks           ; carried sit on whoever carries them,
.static:                        ; and who is in Flicker's stack now.
        jsr TouchStatic         ; Anyone else in the static goes back
        jmp Annex3              ; and a home stood on is the new lamp,
                                ; and a switch stood on holds the gate:
                                ; MarkLamps, in bank 3, then back
                                ; (a jmp each way, not a jsr: the stack
                                ; has no two bytes to spare)
.two:                           ; Two players (decision #93) take turns,
        lda FrameCtr            ; a frame each, and walk two frames'
        lsr                     ; worth (WalkSpeed): overscan has room
        bcc .even               ; for one walker a frame, not two. On
        jsr SwapPlayer          ; odd frames the second: the right
        lda SWCHA               ; stick, moved to the top half, and its
        asl                     ; button, with its held character and
        asl                     ; FirePrev swapped in (and a gate gone
        asl                     ; through comes back by ChangeRoom,
        asl                     ; which swaps back itself). On the
        sta Pad                 ; title either button begins
        lda INPT5
        sta FireIn
        jsr ReadInput2
        jsr SwapPlayer
        jmp .hide
.even:
        jsr ReadInput2
.hide:
        lda Active              ; And physics as if nobody held anyone:
        eor #$80                ; both players' characters every other
        sta Active              ; frame, two frames' worth, as nobody's
        jsr UpdatePhysics       ; are (Active with bit 7 flipped is no
        lda Active              ; character). Two in the air in one
        eor #$80                ; frame was more than overscan holds.
        sta Active              ; And on a frame two players still make
        jsr StackFollow         ; too heavy, the static and the lamps
        jsr NewStacks           ; wait a frame: a frame late to send
        lda INTIM               ; someone back, or to light a lamp, is
        cmp #LATE_TICKS         ; not seen. One player's frames never
        bcs .static             ; need it
        jmp OverscanBack


; ---------------------------------------------------------------
; ReadInput: the held character walks, jumps, or hands over. Pad and
; FireIn are the player's stick and button, set by the caller: the
; second player is the first with Active and FirePrev swapped
; (SwapPlayer). Two players come in by ReadInput2, which keeps one
; who holds nobody (Active $FF) out of it (decision #93).
; ---------------------------------------------------------------

; SwapPlayer: the second player's held character and FirePrev into
; Active and FirePrev, and the first's out to the Superchip. Twice is
; as before.
SwapPlayer:
        SUBROUTINE
        ldx #1
.s:
        lda Active,x
        ldy Active2R,x
        sta Active2W,x
        sty Active,x
        dex
        bpl .s
        rts

ReadInput:
        SUBROUTINE
        lda PanT
        ora OpenR
        beq .live
        lda TitleR              ; (the title is the opening's hold, so
        beq .hold               ; live play never asks)
        jmp TitleInput
.hold:
        lda FireIn             ; a fresh press of fire (not the title's,
        bmi .rearm              ; still held) cuts the opening, or a
        bit FirePrev            ; hold, short
        bpl .wait
        lda #0
        sta PanT
        sta FirePrev            ; and is not also a jump
        lda OpenR
        beq .wait
        lda #3                  ; the camera ends the opening next frame
        sta OpenW
.wait:
        rts
.rearm:
        lda #$80
        sta FirePrev
        rts
.live:
        ldx Active              ; about to jump with Flicker's stack, or
        lda FireIn              ; off it? Then no walk this frame: a jump
        bmi .walk               ; off has a stack to re-find and the
        bit FirePrev            ; static to check, a jump lifts the whole
        bpl .walk               ; stack, and the walk would move all of
        lda Pad                 ; it first. A stack's heaviest frames
        and #%00100000          ; were a walk and a jump together
        beq .walk               ; (decisions #63, #66)
        lda Fused
        and BitTbl1,x
        beq .walk
        jmp .noMove
.walk:
        lda Fused               ; the walker: the held character, or the
        and BitTbl1,x            ; base of Flicker's stack if it is in it
        beq .walker
        ldy Active2R            ; Two players in one stack: the lower
        bmi .drive              ; held member walks it (decision #93),
        lda Fused               ; and the other's stick does nothing
        and BitTbl1,y
        beq .drive
        lda CharY,y
        cmp CharY,x
        bcs .still              ; (unless the other is above)
.drive:
        ldx FRoot
.walker:
        lda #0
        sta Temp                ; the step, signed
        lda Pad
        and #%01000000          ; left (active low)
        bne .noLeft
        jsr WalkSpeed
        eor #$FF
        clc
        adc #1
        sta Temp
        ldy Active
        lda #0
        sta CharFace,y
.noLeft:
        lda Pad
        and #%10000000          ; right
        bne .noRight
        jsr WalkSpeed
        sta Temp
        ldy Active
        lda #1
        sta CharFace,y
.noRight:
        lda Temp
        bne .stepping
.still:
        jmp .noMove
.stepping:
        ldx Active
        lda Fused
        and BitTbl1,x
        bne .stackWalk
        jsr TryStep             ; alone: as far as it can go
        sta Temp
        lda BitTbl1,x
        sta Mine
        jsr BlockStep           ; and no further than a friend's edge
        ldx Active
        lda Temp
        clc
        adc CharX,x
        sta CharX,x
        lda Moved
        ora BitTbl1,x
        sta Moved
        lda OnSwR               ; the gate open: through it?
        beq .shut
        lda BitTbl1,x
        sta Mine
        jsr GateCheck
.shut:
        jmp .noMove
.stackWalk:                     ; together: as far as every one of
        ldx #NUM_CHARS-1        ; them can go. Its own test, not TryStep:
.sw1:                           ; a stack moves 2 px at most, so all
        lda Fused               ; that matters is the gap to the
        and BitTbl1,x            ; nearest edge ahead, and TryStep for
        bne .member             ; each member was the costliest thing
        jmp .sw2                ; in a frame (decision #63)
.member:
        lda Temp                ; the screen's edges
        bmi .eL
        lda MaxXTbl,x           ; room on the right: MaxX - x, never < 0
        sec
        sbc CharX,x
        cmp Temp
        bcs .solids
        sta Temp
        jmp .solids
.eL:
        lda #MIN_X              ; room on the left: MIN_X - x, never > 0
        sec
        sbc CharX,x
        beq .stuck
        cmp Temp                ; both below 0: the larger is the nearer
        bcc .solids
        sta Temp
        jmp .solids
.solids:
        lda CharY,x             ; beside no solid: done with this one
        cmp #SOLID_BOT
        bcs .sw2
        sta CY
        clc
        adc HeightTbl1,x
        cmp #SOLID_TOP
        bcc .sw2
        beq .sw2
        sta CYH
        ldy SolidAtR
.sb:
        lda SolidsAll,y
        cmp #255                ; the list's end. Not BMI: a solid can be
        beq .sw2               ; box 128 or later in its bank (Headroom's
                                ; ceiling is 148), #109
        sty BoxIdx
        tay
        lda BoxTop,y
        cmp CYH
        bcs .sn                 ; top at or below the feet
        lda BoxBot,y
        cmp CY
        bcc .sn                 ; bottom at or above the head
        beq .sn
        lda Temp
        bmi .sL
        lda CharX,x             ; walking right: the box's left edge,
        clc                     ; if it is to the right
        adc WidthTbl,x
        sta RV
        lda BoxL,y
        sec
        sbc RV
        bcc .sn
        cmp Temp
        bcs .sn
        sta Temp
        jmp .sn
.sL:
        lda CharX,x             ; walking left: the box's right edge, if
        sec                     ; it is to the left
        sbc BoxR,y
        bcc .sn
        sta LV                  ; the gap
        lda #0
        sec
        sbc Temp                ; the step's size
        cmp LV
        bcc .sn
        beq .sn
        lda #0
        sec
        sbc LV
        sta Temp
.sn:
        ldy BoxIdx
        iny
        bne .sb
.sw2:
        dex
        bmi .sw2done
        jmp .sw1
.stuck:
        jmp .gate
.sw2done:
        lda Fused               ; friends outside the stack stop it too.
        cmp #$0F                ; (All four in it: nobody is outside.)
        beq .sw2b
        sta Mine
        ldx FRoot
        jsr BlockStep
.sw2b:
        lda Temp
        beq .gate
        ldx #NUM_CHARS-1
.sw3:
        lda Fused
        and BitTbl1,x
        beq .sw4
        lda CharX,x
        clc
        adc Temp
        sta CharX,x
.sw4:
        dex
        bpl .sw3
        lda Moved
        ora Fused
        sta Moved
.gate:
        lda OnSwR               ; the gate open: through it?
        beq .noMove
        lda Fused
        sta Mine
        ldx FRoot
        jsr GateCheck
.noMove:
        ldx Active
        lda FireIn
        bmi .release
        bit FirePrev
        bpl .done               ; still held from the last press
        lda #0
        sta FirePrev
        lda Pad
        and #%00100000          ; down and fire: the next character
        beq .switch
        lda OnGround,x
        beq .done
        lda Fused               ; in Flicker's stack, the stack is one
        and BitTbl1,x            ; body: fire jumps it, from its bottom,
        beq .jump               ; whoever pressed it. Only the top can
        ldy #NUM_CHARS-1        ; leave: it jumps off alone
.onMe:
        txa
        cmp OnHead,y
        beq .whole              ; someone stands on it: not the top
        dey
        bpl .onMe
        lda OnHead,x
        bmi .whole              ; the bottom
        lda #$FF                ; the top, jumping off
        sta OnHead,x
        jsr FindStacks          ; at once: the stack without it. And off
        ldx Active              ; the stack it no longer phases: if it
        lda PlainR              ; (a room without static)
        bpl .jump
        lda BackN               ; is in the static, it goes back now,
        pha                     ; before its jump can carry it clear
        jsr TouchOne
        pla
        cmp BackN
        bne .done
        beq .jump
.whole:
        ldx FRoot
.jump:
        lda JumpHiTbl,x
        sta CharVYHi,x
        lda JumpLoTbl,x
        sta CharVYLo,x
        lda #0
        sta OnGround,x
        rts
.switch:
        bit ModeR
        bvs TakeNext
.next:                          ; the next one, wherever it is, as in
        inx                     ; Game 2 (#47). The view follows the held
        txa                     ; character, so one in the other room
        and #NUM_CHARS-1        ; takes the view there: nobody goes
        tax                     ; through, and the room changes. Anyone
        lda CastR               ; not yet in the cast is passed over
        and BitTbl1,x
        beq .next
        stx Active
        lda HereR
        and BitTbl1,x
        bne .here
        lda #0
        sta Mine
        jmp ChangeRoom
.here:
        rts
.release:
        lda #$80
        sta FirePrev
.done:
        rts
TakeNext:                       ; two players (decision #93): the next
        ldy #NUM_CHARS          ; one in view that neither holds; with
.t:                             ; none, let go and hold nobody. Itself
        inx                     ; is passed over, so a press with nobody
        txa                     ; else in view lets go
        and #NUM_CHARS-1
        tax
        cpx Active
        beq .tn
        cpx Active2R
        beq .tn
        lda CastR
        and HereR
        and BitTbl1,x
        beq .tn
        lda CharY,x             ; in view: its top on the screen
        sec
        sbc ViewY
        cmp #SCREEN_DU
        bcs .tn
        stx Active
        rts
.tn:
        dey
        bne .t
        lda #$FF
        sta Active
        rts

; ReadInput2: two players' way in (decision #93). One who holds nobody
; has down and fire alone, to take someone (TakeNext); one who holds
; someone is ReadInput's. (One player always holds someone, so the
; test is here and not in ReadInput.)
ReadInput2:
        SUBROUTINE
        ldx Active
        bmi .nobody
        jmp ReadInput
.nobody:
        lda FireIn
        bmi .release
        bit FirePrev
        bpl .done
        lda #0
        sta FirePrev
        lda Pad
        and #%00100000          ; down
        beq TakeNext
.done:
        rts
.release:
        lda #$80
        sta FirePrev
        rts

; TryStep: X = char, Temp = a step (signed). A = how much of it X can
; take: walls and solid boxes stop it, and the answer is never past
; the step or behind it.
TryStep:
        SUBROUTINE
        lda CharX,x
        clc
        adc Temp
        sta NewX
        ldy #1
        lda Temp
        bpl .dir
        ldy #0
.dir:
        sty MoveDir
        jsr ClampBoxes
        lda NewX
        cmp #MIN_X
        bcs .a
        lda #MIN_X
.a:
        cmp MaxXTbl,x
        bcc .b
        lda MaxXTbl,x
.b:
        sec
        sbc CharX,x
        sta LV
        lda Temp
        bmi .neg
        lda LV
        bmi .zero
        cmp Temp
        bcc .ok
        lda Temp
.ok:
        rts
.neg:
        lda LV
        bpl .zero
        cmp Temp
        bcs .ok
        lda Temp
        rts
.zero:
        lda #0
        rts

; BlockStep: X = the walker, or the bottom of a stack; Mine = the
; bits of the walker or its stack; Temp = the step (signed). A friend
; outside it, beside it and overlapping it up and down, takes the step
; down to the gap between them. One it already overlaps doesn't: two
; who overlap can walk apart. Nobody pushes (#53).
BlockStep:
        SUBROUTINE
        lda Mine
        cmp BitTbl1,x
        bne .stack
        ldy #NUM_CHARS-1        ; alone: each friend, once
.a:
        lda Mine
        and BitTbl1,y
        bne .an
        jsr Pair
.an:
        dey
        bpl .a
        rts
.stack:                         ; a stack: first the whole of its
        lda CharY,x             ; height, its bottom's feet up by the
        clc                     ; sum of its heights, so a friend above
        adc HeightTbl1,x        ; or below all of it costs one test
        sta CYH
        ldy Mine
        sec
        sbc StackHTbl,y
        sta CY
        ldy #NUM_CHARS-1
.o:
        lda Mine
        and BitTbl1,y
        bne .no
        lda CharY,y
        cmp CYH
        bcs .no                 ; its top at or below the feet
        adc HeightTbl1,y        ; (carry clear) its feet
        cmp CY
        bcc .no
        beq .no                 ; its feet at or above the top
        ldx #NUM_CHARS-1        ; level with the stack: each member
.i:
        lda Mine
        and BitTbl1,x
        beq .ni
        jsr Pair
.ni:
        dex
        bpl .i
.no:
        dey
        bpl .o
        rts

; Pair: X = a walker, Y = a friend, Temp = the step; X and Y kept.
; The friend ahead and closer than the step, and level with the
; walker: the step goes no further than the gap. Sideways first: a
; step is two pixels at most, so nearly every friend is out at once.
Pair:
        lda Temp
        bmi .l
        lda CharX,x             ; walking right: its left edge, at or
        clc                     ; past our right edge, by less than
        adc WidthTbl,x          ; the step
        sta RV
        lda CharX,y
        sec
        sbc RV
        bcc .r
        cmp Temp
        bcs .r
        sta LV                  ; the step it leaves
        bcc .level
.l:
        lda CharX,y             ; walking left: its right edge, at or
        clc                     ; before our left edge, by less than
        adc WidthTbl,y          ; the step
        sta RV
        lda CharX,x
        sec
        sbc RV
        bcc .r
        sta LV
        clc
        adc Temp                ; gap + step, under 0: too close
        bcs .r                  ; (a carry: gap + step >= 0)
        lda #0
        sec
        sbc LV
        sta LV                  ; the step it leaves, negative
.level:
        lda CharY,x             ; and level with us?
        clc
        adc HeightTbl1,x
        sta RV                  ; our feet
        lda CharY,y
        cmp RV
        bcs .r                  ; its top at or below them
        adc HeightTbl1,y        ; (carry clear) its feet
        cmp CharY,x
        bcc .r
        beq .r                  ; at or above our top
        lda LV
        sta Temp
.r:
        rts

; WalkSpeed: X = char. A = this frame's step. Marcus and Flicker walk
; 1.5 px a frame: an extra pixel every other frame. A stack walks at
; its base's pace.
WalkSpeed:
        SUBROUTINE
        bit ModeR
        bvs .two
        lda FrameCtr            ; the half step on odd frames
        and SpeedHalfTbl,x
        and #1
        clc
        adc SpeedTbl,x
        rts
.two:                           ; two players walk every other frame, so
        lda SpeedHalfTbl,x      ; two frames' worth: the half step every
        and #1                  ; time, and the whole step twice (#93)
        clc
        adc SpeedTbl,x
        adc SpeedTbl,x
        rts

; ClampBoxes: X = char, NewX = where it would walk, MoveDir = 0 left,
; 1 right. A solid box in the way stops it at the box's edge.
ClampBoxes:
        SUBROUTINE
        lda CharY,x
        cmp #SOLID_BOT          ; above or below every solid: nothing to
        bcs .done               ; walk into
        sta CY
        clc
        adc HeightTbl1,x
        cmp #SOLID_TOP
        bcc .done
        beq .done
        sta CYH
        ldy SolidAtR
.loop:
        lda SolidsAll,y
        cmp #255                ; the list's end. Not BMI: a solid can be
        beq .done               ; box 128 or later in its bank (Headroom's
                                ; ceiling is 148), #109
        sty BoxIdx
        tay
        lda BoxTop,y
        cmp CYH
        bcs .next               ; top at or below the feet
        lda BoxBot,y
        cmp CY
        bcc .next               ; bottom at or above the head
        beq .next
        lda NewX
        cmp BoxR,y
        bcs .next
        clc
        adc WidthTbl,x
        cmp BoxL,y
        bcc .next
        beq .next
        lda MoveDir
        beq .fromRight
        lda BoxL,y
        sec
        sbc WidthTbl,x
        sta NewX
        jmp .next
.fromRight:
        lda BoxR,y
        sta NewX
.next:
        ldy BoxIdx
        iny
        bne .loop
.done:
        rts

; ---------------------------------------------------------------
; UpdatePhysics: gravity, then a swept landing on box tops or a
; friend's head while falling, or a bump on a solid box's underside
; while rising. As Game 2, with four characters and a taller room:
; the landing only looks at boxes whose tops are in the bands the
; feet passed through (BandStart), and the bump only at solids.
; ---------------------------------------------------------------

UpdatePhysics:
        SUBROUTINE
        lda #0
        sta Defer
        ldx FRoot
        lda CharY,x
        sta StackY0
        lda OnGround,x
        sta StackG0W
        ldx #NUM_CHARS-1
.charLoop:
        lda Fused               ; carried in Flicker's stack: its base
        and BitTbl1,x            ; moves it (StackFollow)
        beq .free
        lda OnHead,x
        bmi .free
        jmp .nextChar
.free:
        lda OnGround,x          ; standing still, on a box or on a friend
        beq .phys               ; who is standing still: nothing can
        lda Moved               ; have changed, so nothing to work out.
        and BitTbl1,x           ; (A friend who walked, fell, jumped or
        bne .phys               ; was sent back: then it can.)
        ldy OnHead,x
        bmi .idle
        lda Moved
        and BitTbl1,y
        bne .phys
        lda OnGround,y
        beq .phys
.idle:
        jmp .nextChar
.phys:
        cpx Active              ; held, or in Flicker's stack (which the
        beq .one                ; player drives): every frame. (The
                                ; held characters, with two players, as
                                ; nobody's: .play hides them, #93)
        lda Fused
        and BitTbl1,x
        bne .one
        txa                     ; nobody holds it: every other frame,
        eor FrameCtr            ; two frames' worth at once (decision
        lsr                     ; #64). It only falls, or finishes a
        bcc .two                ; jump: no stick moves it, so it lands
        lda Defer               ; where it would have, and the landing
        ora BitTbl1,x            ; sweeps the whole way. Its turn waits:
        sta Defer               ; next frame it must not look like one
        jmp .nextChar           ; standing still on a box
.two:
        lda #2
        bne .steps
.one:
        lda #1
.steps:
        sta Steps
        lda #$FF                ; on nobody, until it lands on someone
        sta OnHead,x
        lda CharY,x
        clc
        adc HeightTbl1,x
        sta PrevFeet
.step:
        lda CharVYLo,x          ; vy += gravity
        clc
        adc #GRAV_LO
        sta CharVYLo,x
        lda CharVYHi,x
        adc #0
        sta CharVYHi,x
        bmi .apply
        cmp #MAXFALL
        bcc .apply
        lda #MAXFALL
        sta CharVYHi,x
        lda #0
        sta CharVYLo,x
.apply:
        lda CharYLo,x           ; y += vy
        clc
        adc CharVYLo,x
        sta CharYLo,x
        lda CharY,x
        adc CharVYHi,x
        ldy CharVYHi,x
        bpl .store              ; falling
        bcs .store              ; rising, still in the room
        lda #0                  ; rose past the room's top: stop there
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
.store:
        sta CharY,x
        dec Steps
        bne .step
        lda CharVYHi,x
        bpl .land
        jmp .bump

; --- falling: the first box top the feet reached
.land:
        lda CharY,x
        clc
        adc HeightTbl1,x
        sta NewFeet
        lsr
        lsr
        lsr
        tay
        iny
        lda (BandP),y
        sta BoxIdx              ; one past the last box to look at
        lda PrevFeet
        lsr
        lsr
        lsr
        tay
        lda (BandP),y
        tay
.landLoop:
        cpy BoxIdx
        bcs .heads
        lda BoxTop,y
        cmp PrevFeet
        bcc .landNext           ; above where the feet started
        cmp NewFeet
        beq .reach
        bcs .heads              ; past the feet, and so is every later box
.reach:
        sta TopV
        lda CharX,x
        cmp BoxR,y
        bcs .landNext
        clc
        adc WidthTbl,x
        cmp BoxL,y
        bcc .landNext
        beq .landNext
        lda TopV                ; a box: the first the feet reached. A
        sta NewFeet             ; head above it still wins, so look for
        lda #1                  ; one between where the feet were and
        bne .scan               ; the box
.landNext:
        iny
        bne .landLoop
.heads:                         ; no box: maybe a friend's head
        lda #0
.scan:
        sta PrevTop             ; 1: a box at TopV
        lda #$FF
        sta NewX                ; the highest head reached, if any
        stx CYH
        ldy #NUM_CHARS-1
.head:                          ; (HeadTest, inline: called three
        cpy CYH                 ; times for every character in the
        beq .headNext           ; air, its jsr and rts were worth
        lda CharY,y             ; saving)
        cmp PrevFeet
        bcc .headNext           ; the head is above where the feet were
        cmp NewFeet
        beq .hHit
        bcs .headNext           ; the feet haven't reached it
.hHit:
        sta BotV
        lda OnGround,y          ; only on a friend who stands: one in the
        beq .headNext           ; air may still move this frame, and a
        lda CharX,y             ; landing on it would land on where it was
        clc
        adc WidthTbl,y
        sta RV
        lda CharX,x
        cmp RV
        bcs .headNext
        clc
        adc WidthTbl,x
        cmp CharX,y
        bcc .headNext
        beq .headNext
        lda BotV                ; under the feet: the highest so far,
        sta TopV                ; and only a higher one can beat it
        sta NewFeet
        sty NewX
.headNext:
        dey
        bpl .head
        ldy NewX
        bpl .onHead
        lda PrevTop
        bne .doLand             ; no head: the box
        lda #0
        sta OnGround,x
        jmp .nextChar
.onHead:
        tya
        sta OnHead,x
.doLand:
        lda OnGround,x
        bne .quiet
        lda CharVYHi,x
        cmp #1
        bcc .quiet
        lda #4
        sta SquashT,x
.quiet:
        lda TopV
        sec
        sbc HeightTbl1,x
        sta CharY,x
        lda #0
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
        lda #1
        sta OnGround,x
        jmp .nextChar

; --- rising: bump the head on a solid box's underside. For the bottom
; of Flicker's stack, the head is the stack's top, and the box is over
; it if it is over any of them: the riders are carried, and until
; decision #78 they rose through a ceiling the bottom passed under. The
; stack's outline has to fit the gap going up, as it does walking.
.bump:
        lda #0                  ; LV: how far the stack reaches above
        cpx FRoot               ; this one's own top (0 alone)
        bne .rise
        ldy Fused
        lda StackHTbl,y
        sec
        sbc HeightTbl1,x
.rise:
        sta LV
        lda PrevFeet
        sec
        sbc HeightTbl1,x
        sec
        sbc LV
        sta PrevTop             ; the top before the move
        ldy SolidAtR
.bumpLoop:
        lda SolidsAll,y
        cmp #255                ; the list's end. Not BMI: a solid can be
        beq .nextChar               ; box 128 or later in its bank (Headroom's
                                ; ceiling is 148), #109
        sty BoxIdx
        tay
        lda BoxBot,y
        sta BotV
        lda PrevTop
        cmp BotV
        bcc .bumpNext           ; the head was already above it
        lda CharY,x
        sec
        sbc LV                  ; the top now
        cmp BotV
        bcs .bumpNext           ; not up to it yet
        lda LV
        bne .stackUnder
        jsr OverBox             ; alone: is it under the box?
        bcc .bumpNext
.hit:
        lda BotV
        clc
        adc LV
        sta CharY,x
        lda #0
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
        jmp .nextChar
.stackUnder:                    ; a stack: is any of it under the box?
        stx NewX
        ldx #NUM_CHARS-1
.member:
        lda Fused
        and BitTbl1,x
        beq .memberNext
        jsr OverBox
        bcs .stackHit
.memberNext:
        dex
        bpl .member
        ldx NewX
.bumpNext:
        ldy BoxIdx
        iny
        bne .bumpLoop
.stackHit:
        ldx NewX
        jmp .hit

.nextChar:
        dex
        bmi .done
        jmp .charLoop
.done:
        lda Defer               ; who waits for its turn stays "moved"
        sta Moved
        rts

; OverBox: X = a character, Y = a box. Carry set if they overlap from
; side to side. Keeps X and Y.
OverBox:
        lda CharX,x
        cmp BoxR,y
        bcs .obNo
        clc
        adc WidthTbl,x
        cmp BoxL,y
        bcc .obNo
        beq .obNo
        sec
        rts
.obNo:
        clc
        rts

; StackFollow: the carried in Flicker's stack move up or down by as
; much as its bottom did, and stand when it stands. They move as one
; body, so one pass does it. Standing only when the bottom stands is
; the rule of Games 1 and 2, where nobody jumps in mid-air: a rider
; can jump off a stack that stands, not one that is falling or rising.
StackFollow:
        SUBROUTINE
        ldx FRoot
        lda CharY,x
        cmp StackY0
        bne .follow             ; the bottom moved up or down, or
        lda OnGround,x          ; took off or landed: follow it.
        cmp StackG0R            ; Otherwise (walking on the level,
        beq .done               ; standing) there is nothing to do
.follow:
        lda Fused               ; the stack as it was, and anyone who
        sta Temp                ; landed on it this frame: they landed
        jsr Riders              ; where it was, so they join it now and
        lda Fused               ; move with it (decision #66). Their new
        eor Temp                ; footing is noted, as NewStacks would,
        beq .none               ; so NewStacks has nothing more to do
        sta Temp
        ldx #0
.j:
        lsr Temp
        bcc .jn
        lda OnHead,x
        sta HeadsW,x
.jn:
        inx
        cpx #NUM_CHARS
        bne .j
.none:
        ldx FRoot
        lda OnGround,x
        sta RV
        lda CharY,x
        sec
        sbc StackY0
        sta LV
        ldx #NUM_CHARS-1
.m:
        cpx FRoot               ; the bottom itself: by its index, not by
        beq .n                  ; standing on nobody, since it may have
        lda Fused               ; just landed on a friend
        and BitTbl1,x
        beq .n
        lda RV
        sta OnGround,x
        lda CharY,x
        clc
        adc LV
        sta CharY,x
.n:
        dex
        bpl .m
.done:
        rts

; NewStacks: keeps Flicker's stack up to date when footings change.
; A stack that only walks or falls keeps its shape, and finding it
; again cost a four-high tower four lines of overscan a frame. So:
;   - one of its own members' footing changed (the top jumped off, or
;     the bottom landed on someone): FindStacks, the full search;
;   - someone landed on one of its members: it joins, with anyone
;     standing on it, and the bottom is the same (no search);
;   - anything else (Stella landing on Alex, with Flicker apart) is
;     noted, and nothing more.
NewStacks:
        SUBROUTINE
        ldx #NUM_CHARS-1
.cmp:
        lda OnHead,x
        cmp HeadsR,x
        beq .same
        lda Fused               ; one of the stack's own
        and BitTbl1,x
        bne FindStacks
        ldy OnHead,x            ; landed on one of the stack's own:
        bmi .note               ; it joins
        lda Fused
        and BitTbl1,y
        beq .note
        lda Fused
        ora BitTbl1,x
        sta Fused
        jsr Riders
.note:
        lda OnHead,x
        sta HeadsW,x
.same:
        dex
        bpl .cmp
        rts

; Riders: anyone standing on a member of Flicker's stack is in it, up
; a tower, pass by pass until a pass adds nobody. Keeps X.
Riders:
        SUBROUTINE
        stx RV
.again:
        lda Fused
        sta LV
        ldy #NUM_CHARS-1
.r:
        ldx OnHead,y
        bmi .n
        lda Fused
        and BitTbl1,x
        beq .n
        lda Fused
        ora BitTbl1,y
        sta Fused
.n:
        dey
        bpl .r
        lda Fused
        cmp LV
        bne .again
        ldx RV
        rts

; FindStacks: the bottom of Flicker's stack, and who is in it. Nobody
; can stand on someone who stands on them, so every walk down should
; end; each is cut at four steps all the same, because a hang is the
; worst way to find out otherwise. (The harness found one, by placing
; characters by hand: two each recorded as standing on the other.)
FindStacks:
        SUBROUTINE
        ldx #NUM_CHARS-1
.save:
        lda OnHead,x
        sta HeadsW,x
        dex
        bpl .save
        lda OnHead              ; nobody on anybody: Flicker's stack is
        and OnHead+1            ; Flicker
        and OnHead+2
        and OnHead+3
        cmp #$FF
        bne .some
        lda #FLICKER
        sta FRoot
        lda #1<<FLICKER
        sta Fused
        rts
.some:
        ldy #FLICKER
        lda #NUM_CHARS
        sta LV
.f:
        lda OnHead,y
        bmi .fr
        tay
        dec LV
        bne .f
.fr:
        sty FRoot
        lda #0
        sta Fused
        ldx #NUM_CHARS-1
.c:
        txa
        tay
        lda #NUM_CHARS
        sta LV
.e:
        lda OnHead,y
        bmi .b
        tay
        dec LV
        bne .e
.b:
        cpy FRoot
        bne .n
        lda Fused
        ora BitTbl1,x
        sta Fused
.n:
        dex
        bpl .c
        rts

; TouchStatic: anyone not in Flicker's stack who touches the static
; goes back to its last lamp.
TouchStatic:
        SUBROUTINE
        lda PlainR              ; a room without static
        bpl .done
        ldx #NUM_CHARS-1
.c:
        lda Fused
        and BitTbl1,x
        bne .next
        jsr TouchOne
.next:
        dex
        bpl .c
.done:
        rts

; TouchOne: X = a character not in Flicker's stack. If it touches the
; static, back to its last lamp. Keeps X.
TouchOne:
        SUBROUTINE
        lda CharY,x
        cmp CorBotR
        bcs .no                 ; its top is below the static
        clc
        adc HeightTbl1,x
        cmp CorTopR
        bcc .no                 ; its feet are above it
        beq .no
        lda CharX,x
        cmp CorRR
        bcs .no
        clc
        adc WidthTbl,x
        cmp CorLR
        bcc .no
        beq .no
        lda CheckXR,x           ; back to the lamp
        sta CharX,x
        lda CheckYR,x
        sta CharY,x
        lda #0
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
        sta SquashT,x
        lda #1
        sta OnGround,x
        lda #$FF
        sta OnHead,x
        lda Moved
        ora BitTbl1,x
        sta Moved
        inc BackN
.no:
        rts

; ---------------------------------------------------------------
; Character data for the rules. HeightTbl and BitTbl are bank 0's
; tables again, for this bank's code.
; ---------------------------------------------------------------

HeightTbl1: .byte STELLA_H, ALEX_H, MARCUS_H, FLICKER_H
BitTbl1:    .byte 1, 2, 4, 8
StackHTbl:                      ; the heights of the characters in a mask
SM      SET 0
        REPEAT 16
        .byte (SM&1)*STELLA_H + (SM>>1&1)*ALEX_H + (SM>>2&1)*MARCUS_H + (SM>>3&1)*FLICKER_H
SM      SET SM + 1
        REPEND
WidthTbl:   .byte STELLA_W, ALEX_W, MARCUS_W, FLICKER_W
SpeedTbl:   .byte 1, 2, 1, 1
SpeedHalfTbl: .byte 0, 0, 1, 1
MaxXTbl:    .byte 156-STELLA_W, 156-ALEX_W, 156-MARCUS_W, 156-FLICKER_W
JumpHiTbl:  .byte $FD, $FE, $FD, $FD    ; Stella -2.875 (rise 21 du),
JumpLoTbl:  .byte $20, $10, $80, $80    ; Alex -1.94 (10), Marcus -2.5
                                        ; (16); Flicker as Marcus for now

        IF {1} == 1
        include "worldp.inc"
        ELSE
        include "worldp4.inc"
        ENDIF

RulesEnd{1}:
        IF {1} == ROOM0_RULES
; ---------------------------------------------------------------
; TitleInput: the title. SELECT changes between the story and the
; endless game; fire begins. The story carries on from the hold the
; title was: a second more of it, then the room grows. The endless
; game asks bank 0 for its first stage.
;
; It runs only on the title, and the title is always room 0, whose
; rules are in bank ROOM0_RULES (1): so it is in that bank alone, after
; the rules, and bank 4 has the room it would take (for two players).
; ---------------------------------------------------------------
TitleInput:
        SUBROUTINE
        lda SWCHB
        and #2                  ; SELECT, active low
        bne .selUp
        bit SelR
        bpl .fire               ; still held
        lda #0
        sta SelW
        lda ModeR               ; one player, two, endless one, endless
        clc                     ; two: Game 2's four (decision #93)
        adc #$40
        and #$C0
        sta ModeW
        asl                     ; ember for the endless game: bit 7 into
        lda #0                  ; every bit
        sbc #0
        eor #$FF
        sta EmberW
        lda ChoicesR            ; the story or the endless game: not
        and #~CH_READ & $FF     ; just reading
        sta ChoicesW
        jmp .fire
.selUp:
        lda #$80
        sta SelW
        lda SWCHA               ; the stick, a fresh push any way: the
        and #$F0                ; choices (decision #90), on their top row
        tax
        eor #$F0
        and MenuPrevR
        stx MenuPrevW
        beq .fire
        lda #2
        sta MenuCurW
        lda #MENU_PAGE
        sta StoryW
        rts
.fire:
        lda INPT4
        bmi .up
        bit FirePrev
        bpl .out
        lda #0
        sta FirePrev
        sta RunLoW
        sta RunHiW
        lda ChoicesR            ; just reading: the narration, and the
        lsr                     ; title after it
        bcc .play
        lda #0
        sta PageW
        lda #1
        sta StoryW
        rts
.play:
        ldy #$FF                ; the second player holds Alex from the
        bit ModeR               ; start, as in Game 2; with one, nobody
        bvc .one                ; (decision #93)
        ldy #1
.one:
        sty Active2W
        lda #0
        sta TitleW
        sta EmberW
        bit ModeR
        bmi .pick
        sta StageW              ; A = 0: the story's first stage is room
        lda #$FF                ; 0, and its clock is set here, as bank
        bit SWCHB               ; 0's RoomJob sets each one after it: a
        bvc .noClock            ; minute with the left difficulty switch
        lda #STORY_CLOCK        ; on A (decision #95)
.noClock:
        sta ClockW
        lda #STORY_OPEN         ; the story: its first words, then the
        sta StoryW              ; hold goes on (decision #88)
        rts
.pick:
        lda #JOB_PICK
        sta JobW
.out:
        rts
.up:
        lda #$80
        sta FirePrev
        rts
        include "title.asm"     ; the title (decisions #92, #93): bank 1's
        ELSE                    ; alone, as its input is
; ---------------------------------------------------------------
; THE GATES, in bank 4 alone: every room with a gate has its rules in
; bank 4 (tools/genroom.py checks it), so bank 1 has the title in their
; place (decision #93). Bank 1's copy of the rules never calls them: no
; room of its has a switch to open a gate, or a member of the cast in
; another room to hand over to.
; ---------------------------------------------------------------

; GateCheck: X = the walker, or the bottom of Flicker's stack; Mine =
; who walks (one, or the stack). The gate is open (the caller looked).
; If the stick points at this room's gate, any of them is against that
; edge, and all of them are inside the gate's height, they go through.
GateCheck:
        SUBROUTINE
        ldy RoomR
        lda GateSide,y
        beq .left
        lda Pad
        and #%10000000          ; right (active low)
        bne .no
        beq .high
.left:
        lda Pad
        and #%01000000          ; left
        bne .no
.high:
        lda CharY,x             ; the top of them all: the bottom's feet,
        clc                     ; up by the sum of their heights
        adc HeightTbl1,x
        ldy Mine
        sec
        sbc StackHTbl,y
        cmp #GATE_TOP
        bcc .no
        ldy #NUM_CHARS-1        ; and one of them against the edge
.m:
        lda Mine
        and BitTbl1,y
        beq .mn
        ldx RoomR
        lda GateSide,x
        beq .ml
        lda MaxXTbl,y
        .byte $2C               ; (skips the lda #MIN_X: a read of RAM)
.ml:
        lda #MIN_X
        cmp CharX,y
        beq ChangeRoom
.mn:
        dey
        bpl .m
.no:
        rts

; ChangeRoom: Mine = who goes through (nobody, when the hand-over takes
; the view to the other room). They come in at the far edge of the
; other room, as far from it as they were from this one's (a stack
; keeps its shape). Whoever stays behind waits off the room's edge,
; and whoever is in the other room comes back to where it stood. The
; rest of the frame's rules wait a frame: the room is set up instead.
ChangeRoom:
        SUBROUTINE
        ldx RoomR
        lda GateSide,x
        beq .inRight
        lda #255                ; out on the right, in on the left: the
        sta LV                  ; leftmost of them to MIN_X
        ldy #NUM_CHARS-1
.ml:
        lda Mine
        and BitTbl1,y
        beq .mln
        lda CharX,y
        cmp LV
        bcs .mln
        sta LV
.mln:
        dey
        bpl .ml
        lda #MIN_X
        sec
        sbc LV
        jmp .shift
.inRight:
        lda #255                ; out on the left, in on the right: the
        sta LV                  ; one nearest the right edge, to it
        ldy #NUM_CHARS-1
.mr:
        lda Mine
        and BitTbl1,y
        beq .mrn
        lda MaxXTbl,y
        sec
        sbc CharX,y
        cmp LV
        bcs .mrn
        sta LV
.mrn:
        dey
        bpl .mr
        lda LV
.shift:
        sta RV                  ; how far they all move
        ldy #NUM_CHARS-1
.c:
        lda BitTbl1,y
        and Mine
        beq .stay
        lda CharX,y             ; through: to the other room
        clc
        adc RV
        sta CharX,y
        lda InBR
        eor BitTbl1,y
        sta InBW
        ldx OnHead,y            ; on someone who stays: it falls
        bmi .cn
        lda Mine
        and BitTbl1,x
        bne .cn
        lda #$FF
        sta OnHead,y
        lda #0
        sta OnGround,y
        beq .cn
.stay:
        lda HereR
        and BitTbl1,y
        beq .back
        lda CharX,y             ; stays behind: waits off the edge
        sta AwayXW,y
        lda OnGround,y
        sta AwayGW,y
        ldx OnHead,y            ; on someone who went: it will fall
        bmi .park
        lda Mine
        and BitTbl1,x
        beq .park
        lda #$FF
        sta OnHead,y
        lda #0
        sta AwayGW,y
.park:
        cpy Active2R            ; two players: the other's, left behind,
        bne .pk                 ; is let go (decision #93)
        lda #$FF
        sta Active2W
.pk:
        lda #PARK_X
        sta CharX,y
        lda #1                  ; standing, and nobody's moved it: no
        sta OnGround,y          ; rule looks at it
        bne .cn
.back:
        lda AwayXR,y            ; in the other room: back where it was
        sta CharX,y             ; (two rooms: the other room is the one
        lda AwayGR,y            ; we go to)
        sta OnGround,y
.cn:
        dey
        bpl .c
        lda Mine                ; those who went are on no switch
        eor #$FF
        and OnSwR
        sta OnSwW
        ldx RoomR
        stx CYH                 ; the room left
        lda GateTo,x            ; the room its gate leads to
        sta RoomW
        tax
        lda InBR                ; who is here now: InB is who is in the
        cpx CYH                 ; further room of the two, the one with
        bcs .h1                 ; the higher number
        eor #$0F
        and CastR
.h1:
        sta HereW
        and Moved               ; nobody away has a move to finish
        sta Moved
        lda #0
        sta HomeMask
        lda #JOB_GATE           ; bank 0 sets the room up, this frame
        sta JobW
        ldx #$FD                ; out of every call, back to bank 0: the
        txs                     ; stack as OverscanJobs began (and on the
        jmp OverscanBack        ; second player's turn bank 0 swaps the
                                ; players back: TurnBack)
        ENDIF
BankEnd{1}:
        ECHO "bank", [{1}]d, ":", ($FFC4 - BankEnd{1}), "bytes free"
        IF BankEnd{1} > $FFC4
          ECHO "bank", [{1}]d, "runs into Annex3"
          ERR
        ENDIF

; Annex3: MarkLamps, which is in bank 3 to leave this bank room for the
; rooms' tables (decision #81). The bit switches banks, so the next
; fetch, at $FFC7, is bank 3's jsr; it comes back to bank 3's read of
; this bank's hotspot, so the fetch at $FFD0 is this jmp. (Below
; $FFDD, where bank 0's Overscan begins: decisions #84, #85.)
        ORG {1}*$1000+$0FC4
        RORG $FFC4
Annex3:
        bit BANK3HOT
        ds 9, $EA               ; bank 3's, never run from here
        jmp OverscanBack

        IF {1} == ROOM0_RULES   ; bank 0's DrawTramp with X = 1: the title
        jsr TitleFrame          ; is drawn here, at $FFD3, in place of a
        lda BANK0HOT            ; room, and back to bank 0's rts at $FFD9
        ENDIF

        ORG {1}*$1000+$0FE0
        RORG $FFE0
        ds 3, $EA               ; bank 0's bit
        jmp OverscanJobs
OverscanBack:
        bit BANK0HOT
        ds 1, $EA               ; bank 0's rts

        ORG {1}*$1000+$0FF4
        RORG $FFF4
        .byte 0, 0, 0, 0, 0, 0, 0, 0
        .word ColdStart
        .word ColdStart
        ENDM

        RULESBANK 1

; ===============================================================
; BANKS 2 AND 3: the drawing. A room's playfield is read by the
; drawing loop as the beam crosses the screen, so the loop has to be in
; the bank the playfield is in. Each of these banks has the loop, the
; characters' pictures, the glow's sky and five rooms' blocks. The two
; copies are the same code at the same addresses (DRAWBANK, twice).
; Bank 0 calls whichever holds the room in view (DrawTramp).
; ===============================================================

        MAC DRAWBANK
        SEG BANK{1}
        ORG {1}*$1000
        RORG $F000
        ds 256, 0               ; the Superchip's window, as bank 0
        sei                     ; ColdStart's bytes, at its address
        cld
        lda BANK0HOT
        jmp Bank0Init

; DrawFrame: band 0 of the view, then the picture. Called at the end
; of vertical blank, a line before the first drawn line.
DrawFrame{1}:
        SUBROUTINE
        lda KBand
        eor FlipR
        tay
        lda (SkyPtr),y
        sta COLUBK
        lda (PFColPtr),y
        sta COLUPF
        lda (PF0Ptr),y
        sta PF0
        and GateMR              ; the gate: bit 1 of PF0
        sta ENABL
        lda (PF1Ptr),y
        sta PF1
        lda (PF2Ptr),y
        sta PF2
.wv:                            ; vertical blank's wait is here, after
        bit TIMINT              ; the way in and the first band, so what
        bpl .wv                 ; they take is not waited for twice
        lda #0
        sta WSYNC
        sta HMOVE               ; @3  the sprites' fine shift. It had a
        sta VBLANK              ; @6  line of vertical blank to itself,
        ldx #4                  ;     which vertical blank could not
.hd:                            ;     spare (decision #74). This line
        dex                     ;     draws nothing but the first band's
        bne .hd                 ;     sky and playfield
        sta HMCLR               ; @30 (24 cycles after HMOVE, or more)
.kloop:
        sta WSYNC               ; ---- line 1
        dec BandLine
        beq .prefetch
.line2:
        sta WSYNC               ; ---- line 2
        txa
        sec
        sbc P0Top
        cmp P0Hgt
        bcs .p0off
        tay
        lda (P0Gfx),y
        .byte $2C               ; skip the lda #0 (a read of $00A9: RAM)
.p0off:
        lda #0
        sta GRP0
        txa
        sec
        sbc P1Top
        cmp P1Hgt
        bcs .p1off
        tay
        lda (P1Gfx),y
        .byte $2C
.p1off:
        lda #0
        sta GRP1
        inx
        cpx RepoDU
        beq .hop
        cpx #SCREEN_DU
        bne .kloop
.toOver:
        jmp .over

.prefetch:                      ; a band's last line 1: fetch the next
        inc KBand               ; band's sky, playfield and colour
        lda KBand
        eor FlipR               ; (the world turned over: decision #74)
        tay
        lda (SkyPtr),y
        sta KSky
        lda (PF0Ptr),y
        sta KPF0
        and GateMR              ; the gate: bit 1 of PF0, the ball's
        sta KEn                 ; enable
        lda (PF1Ptr),y
        sta KPF1
        lda (PF2Ptr),y
        sta KPF2
        lda (PFColPtr),y
        sta KCol
        sta WSYNC               ; ---- its line 2, as .line2
        txa
        sec
        sbc P0Top
        cmp P0Hgt
        bcs .q0off
        tay
        lda (P0Gfx),y
        .byte $2C
.q0off:
        lda #0
        sta GRP0
        txa
        sec
        sbc P1Top
        cmp P1Hgt
        bcs .q1off
        tay
        lda (P1Gfx),y
        .byte $2C
.q1off:
        lda #0
        sta GRP1
        inx                     ; (never a hop on the next du: HopAfter
        cpx #SCREEN_DU          ; keeps hops off it)
        beq .toOver
        ldy KCol                ; two loaded before the line starts, so
        lda KSky                ; that six stores each come before the
        sta WSYNC               ; ---- the new band's line 1: first pixel
        sta COLUBK              ; @3  it changes, and a change shows on
        sty COLUPF              ; @6  the band's first line, whatever is
        lda KPF0                ;     drawn at its left
        sta PF0                 ; @12
        lda KEn
        sta ENABL               ; @18 (the gate at the left: pixel 0, @23)
        lda KPF1
        sta PF1                 ; @24 (pixel 16, @28)
        lda KPF2
        sta PF2                 ; @30 (pixel 32, @33)
        lda #7
        sta BandLine
        jmp .line2

.hop:                           ; (GRP1 is already 0: the du before
        lda Q1Pos               ; a hop is past the tenant's bottom)
        sta HMP1                ; the fine shift: the high nibble (the
        and #$0F                ; TIA ignores the low one)
        tay                     ; the coarse count
        sta WSYNC               ; ---- hop line 1: move P1
.hdly:
        dey
        bne .hdly
        IF >* != >.hdly
          ECHO "the hop's delay loop crosses a page"
          ERR
        ENDIF
        sta RESP1               ; lands on cycle 5n+1: 71 at x 150
        sta WSYNC               ; ---- hop line 2
        sta HMOVE
        dec BandLine            ; (line 1's count, skipped above)
        txa
        sec
        sbc P0Top
        cmp P0Hgt
        bcs .h0off
        tay
        lda (P0Gfx),y
        .byte $2C
.h0off:
        lda #0
        sta GRP0
        lda Q1Top               ; P1 becomes the next tenant
        sta P1Top
        lda Q1Hgt
        sta P1Hgt
        lda Q1Gfx
        sta P1Gfx
        lda Q1Col
        sta COLUP1
        lda Q1Nu
        sta NUSIZ1
        inx
        sta WSYNC               ; ---- hop line 3: the next du's line 1
        dec BandLine
        sta HMCLR
        lda Q2Pos               ; the queue moves up
        sta Q1Pos
        lda Q2Top
        sta Q1Top
        lda Q2Hgt
        sta Q1Hgt
        lda Q2Gfx
        sta Q1Gfx
        lda Q2Col
        sta Q1Col
        lda Q2Nu
        sta Q1Nu
        lda Hop2
        sta RepoDU
        sta WSYNC               ; ---- hop line 4
        txa
        sec
        sbc P0Top
        cmp P0Hgt
        bcs .h1off
        tay
        lda (P0Gfx),y
        .byte $2C
.h1off:
        lda #0
        sta GRP0
        inx
        jmp .kloop              ; (a hop never ends on the last du)
.over:                          ; the picture is done. Overscan begins
        sta WSYNC               ; here, in this bank: the way back to
        lda #2                  ; bank 0 is 16 cycles, and after the
        sta VBLANK              ; busiest last line it began a line late
        lda #0                  ; (a frame of 263 lines). The players
        sta GRP0                ; and PF0 cleared before the timer
        sta GRP1                ; starts, the rest after (not in bank
        sta PF0                 ; 0): overscan's 35 ticks begin at
        ldx #OS_TIM             ; cycle 22 of the line and end at 58,
        stx TIM64T              ; late enough to give the rules 16
        sta PF1                 ; cycles more, early enough that the
        sta PF2                 ; wait still ends mid-line. At 65 it
        sta ENABL               ; did not (decisions #64, #93)
        rts

; The pictures, one page so a pointer's high byte never changes. Each
; is a character's height plus one row, for the stretch of a jump.
; Five each: facing left, right, left narrowed, right narrowed, blink.
        ALIGN 256
GfxPage{1}:
        .byte $FF,EYES_L,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte $FF,EYES_R,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte $FF,EYES_LSQ,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte $FF,EYES_RSQ,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte $FF,EYES_L,$FF,$FF
        .byte $FF,EYES_R,$FF,$FF
        .byte $FF,EYES_LSQ,$FF,$FF
        .byte $FF,EYES_RSQ,$FF,$FF
        .byte $FF,$FF,$FF,$FF
        .byte $FF,EYES_L,$FF,$FF,$FF,$FF,$FF
        .byte $FF,EYES_R,$FF,$FF,$FF,$FF,$FF
        .byte $FF,EYES_LSQ,$FF,$FF,$FF,$FF,$FF
        .byte $FF,EYES_RSQ,$FF,$FF,$FF,$FF,$FF
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte FLICK_RIM,FLICK_L,FLICK_BODY,FLICK_RIM,0
        .byte FLICK_RIM,FLICK_R,FLICK_BODY,FLICK_RIM,0
        .byte FLICK_RIM,FLICK_LSQ,FLICK_BODY,FLICK_RIM,0
        .byte FLICK_RIM,FLICK_RSQ,FLICK_BODY,FLICK_RIM,0
        .byte FLICK_RIM,FLICK_BODY,FLICK_BODY,FLICK_RIM,0
GfxEnd{1}:
        IF >GfxEnd{1} != >GfxPage{1}
          ECHO "the pictures cross a page"
          ERR
        ENDIF

; The same pictures with their rows the other way, for the world
; turned over, in a page of their own.
        ALIGN 256
GfxFlip{1}:
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,EYES_L,$FF
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,EYES_R,$FF
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,EYES_LSQ,$FF
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,EYES_RSQ,$FF
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte $FF,$FF,EYES_L,$FF
        .byte $FF,$FF,EYES_R,$FF
        .byte $FF,$FF,EYES_LSQ,$FF
        .byte $FF,$FF,EYES_RSQ,$FF
        .byte $FF,$FF,$FF,$FF
        .byte $FF,$FF,$FF,$FF,$FF,EYES_L,$FF
        .byte $FF,$FF,$FF,$FF,$FF,EYES_R,$FF
        .byte $FF,$FF,$FF,$FF,$FF,EYES_LSQ,$FF
        .byte $FF,$FF,$FF,$FF,$FF,EYES_RSQ,$FF
        .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF
        .byte 0,FLICK_RIM,FLICK_BODY,FLICK_L,FLICK_RIM
        .byte 0,FLICK_RIM,FLICK_BODY,FLICK_R,FLICK_RIM
        .byte 0,FLICK_RIM,FLICK_BODY,FLICK_LSQ,FLICK_RIM
        .byte 0,FLICK_RIM,FLICK_BODY,FLICK_RSQ,FLICK_RIM
        .byte 0,FLICK_RIM,FLICK_BODY,FLICK_BODY,FLICK_RIM

; The glow's sky: three steps of gold, dimmest first, a room's 32 bands
; each (the glow fills the sky whatever the view).
GlowSky{1}:
        ds 32, $12
        ds 32, $14
        ds 32, $18
        ALIGN 32                ; (32 bytes from a multiple of 32 never
EmberSky{1}:                    ; cross a page)
        ds 32, EMBER            ; the endless game's sky (VsyncJobs)
        ENDM

        MAC DRAWEND
DrawEnd{1}:
        IF {1} == 3             ; the rules' Annex3, below the trampoline
        ECHO "bank", [{1}]d, ":", ($FFC4 - DrawEnd{1}), "bytes free"
        IF DrawEnd{1} > $FFC4
          ECHO "bank 3 runs into Annex3"
          ERR
        ENDIF
        ORG {1}*$1000+$0FC4
        RORG $FFC4
        ds 3, $EA               ; the rules bank's bit
        jsr MarkLamps
        ldx RulesBankR          ; back to whichever rules bank called
        lda BANK0HOT,x
        ELSE
        ECHO "bank", [{1}]d, ":", ($FFD0 - DrawEnd{1}), "bytes free"
        ENDIF
        ORG {1}*$1000+$0FD0
        RORG $FFD0
        ds 3, $EA               ; bank 0's read of this bank's hotspot
        jsr DrawFrame{1}
        lda BANK0HOT
        ds 1, $EA               ; bank 0's rts
        ORG {1}*$1000+$0FF4
        RORG $FFF4
        .byte 0, 0, 0, 0, 0, 0, 0, 0
        .word ColdStart
        .word ColdStart
        ENDM

        DRAWBANK 2
        include "world2.inc"
        DRAWEND 2
        DRAWBANK 3
; ---------------------------------------------------------------
; Bank 3's annex: the end of the rules' frame, moved here from bank 1
; (decision #81). Bank 1 calls it through Annex3, and its tables are
; copies of bank 1's.
; ---------------------------------------------------------------
; MarkLamps: who stands on their home, one character a frame in
; turn: its lamp steadies, and its home becomes the place the static
; sends it back to. Four frames late at most, a fifteenth of a second.
MarkLamps:
        SUBROUTINE
        lda FrameCtr
        and #NUM_CHARS-1
        tax
        lda BitTbl3,x
        eor #$FF
        and HomeMask
        sta HomeMask
        jsr AtHome
        bcc .sw
        lda HomeMask
        ora BitTbl3,x
        sta HomeMask
        lda CharX,x
        sta CheckXW,x
        lda CharY,x
        sta CheckYW,x
        ldy RoomR               ; everyone in the cast with a home here
        lda DoneMask,y          ; (all of them, but in the last room,
        and CastR               ; where Flicker has none: decision #82)
        sta Temp                ; home at once: the room is finished (#26)
        lda HomeMask
        and Temp
        cmp Temp
        bne .sw
        lda #DONE_T
        sta DoneW
; The switch, the same character: does it stand on this room's? One in
; the other room keeps the answer it had when it left: it stands where
; it stood.
.sw:
        lda HereR
        and BitTbl3,x
        beq .look
        ldy RoomR
        lda BitTbl3,x
        eor #$FF
        and OnSwR
        sta OnSwW
        lda OnGround,x
        beq .look
        lda SwFlick,y           ; only Flicker holds this one?
        beq .any
        cpx #FLICKER
        bne .look
.any:
        lda CharY,x
        clc
        adc HeightTbl3,x
        cmp SwTop,y
        bne .look
        lda CharX,x
        cmp SwR,y
        bcs .look
        adc WidthTbl3,x          ; (carry clear)
        cmp SwL,y
        bcc .look
        beq .look
        lda OnSwR
        ora BitTbl3,x
        sta OnSwW
; The switch lit in the colour of who holds it, and the gate: steady
; shut, blinking open. Either room's switch holds it open.
.look:
        ldy RoomR
        lda OnSwR
        and HereR
        beq .dark
        ldx #$FF                ; the first holder here
.who:
        inx
        lsr
        bcc .who
        lda ColTbl3,x
        bne .lamp
.dark:
        lda #LAMP_OFF
        ldx SwFlick,y
        beq .lamp
        lda #SW_FLICK
.lamp:
        ldx SwBand,y
        bmi .noSw               ; (a room without a switch)
        sta LampW,x
.noSw:
        lda #2                  ; shut: always drawn
        ldx OnSwR
        beq .gate
        lda FrameCtr            ; open: blinking
        and #BLINK
        lsr
        lsr
        lsr
.gate:
        sta GateMW
        rts

; AtHome: X = char. Carry set if it stands on its home.
AtHome:
        SUBROUTINE
        lda OnGround,x
        beq .no
        lda CharY,x
        cmp HomeYR,x
        bne .no
        lda CharX,x
        cmp HomeRR,x
        bcs .no
        clc
        adc WidthTbl3,x
        cmp HomeLR,x
        bcc .no
        beq .no
        sec
        rts
.no:
        clc
        rts

HeightTbl3: .byte STELLA_H, ALEX_H, MARCUS_H, FLICKER_H
BitTbl3:    .byte 1, 2, 4, 8
WidthTbl3:  .byte STELLA_W, ALEX_W, MARCUS_W, FLICKER_W
ColTbl3:    .byte $38, $CE, $84, $66    ; bank 0's ColTbl, for the switch

        include "world3.inc"
        DRAWEND 3

        RULESBANK 4             ; the rules again, with the other rooms
        IF RulesEnd1 != RulesEnd4
          ECHO "the two rules banks are not laid out alike"
          ERR
        ENDIF

; ===============================================================
; BANKS 5 TO 7: the narration (decision #88). Pages of small white
; text on black, the series' one constant (decision #28), drawn as Games
; 1 and 2 draw theirs: a 3x5 font, ten letters to a row, on the
; asymmetric playfield. tools/genstory.py writes the words, pre-drawn,
; and fills the banks in order. Each bank has the same code and page
; tables at the same addresses (STORYBANK, three times) and its own
; pages after them. A page's frame is the bank's own, from VSYNC to the
; end of overscan; bank 0 calls it (StoryTramp) at the top of its
; frame while a page is up, and it comes back there.
; ===============================================================

        MAC STORYBANK
        SEG BANK{1}
        ORG {1}*$1000
        RORG $F000
        ds 256, 0               ; the Superchip's window, as bank 0
        sei                     ; ColdStart's bytes, at its address
        cld
        lda BANK0HOT
        jmp Bank0Init
        include "story.inc"     ; every page's place, rows and top

Times6:     .byte 0, 6, 12, 18, 24, 30, 36, 42, 48, 54, 60, 66

; StoryFrame: one frame of the page StoryR, from the end of the last
; frame's overscan work to the end of its own. A new page starts empty and
; its rows appear one every REVEAL_T frames. Fire shows the rest of it,
; or, all shown, turns to the next page, or after the screen's last
; page, ends the narration (StoryR = 0) and the game goes on.
StoryFrame:
        SUBROUTINE
        ldy StoryR              ; the page, read once before the frame
        bne .w0                 ; begins, and kept in Y: whatever changes
        jmp StoryHome           ; StoryR, this frame draws it whole
.w0:
        bit TIMINT              ; the overscan before it, as MainLoop's
        bpl .w0
        sta WSYNC
        lda #2
        sta VBLANK
        sta VSYNC
        sta WSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta VSYNC
        lda #VB_TIM
        sta TIM64T              ; (FrameCtr stands still: who moves on
        lda #0                  ; which frame is the game's, page or no)
        sta AUDV0               ; the narration is quiet
        sta AUDV1
        lda ChoicesR            ; just reading (decision #90): bank 0 has
        lsr                     ; placed the page and turns them
        bcs .input
        cpy PageR
        beq .same
        sty PageW               ; a new page: its first row, and fire
        lda #1                  ; must be let go before it counts
        sta ShownW
        lsr
        sta RevealTW
        sta FirePrev
.same:
        lda ShownR              ; a row more every REVEAL_T frames
        cmp PageRows-1,y
        bcs .shown
        ldx RevealTR
        inx
        cpx #REVEAL_T
        bcc .tick
        adc #0                  ; (carry set) one more
        sta ShownW
        ldx #0
.tick:
        stx RevealTW
.shown:
        lda INPT4
        bmi .release
        bit FirePrev
        bpl .input
        lda #0
        sta FirePrev
        lda ShownR              ; fire: the rest of the page, or if it is
        cmp PageRows-1,y        ; all there, the next
        bcs .turn
        lda PageRows-1,y
        sta ShownW
        jmp .input
.turn:
        lda PageLast-1,y
        beq .nextPage
        lda #0                  ; the screen's last page: the game goes on
        sta StoryW
        beq .input
.nextPage:
        iny
        sty StoryW              ; (set up next frame)
        bne .input
.release:
        lda #$80
        sta FirePrev
.input:
        ldy PageR               ; this frame's page: six plane pointers,
        lda PageLo-1,y          ; each 6R+1 bytes after the last
        sta TPtr
        lda PageHi-1,y
        sta TPtr+1
        ldx PageRows-1,y
        lda Times6,x
        sta Temp                ; 6R: the blank at each plane's end
        ldx #0
.ptr:
        lda TPtr,x
        sec
        adc Temp
        sta TPtr+2,x
        lda TPtr+1,x
        adc #0
        sta TPtr+3,x
        inx
        inx
        cpx #10
        bcc .ptr
        lda ChoicesR            ; just reading: bank 0's lines
        lsr
        bcs .wv
        ldx ShownR              ; the rows shown: their planes' lines,
        lda Times6,x            ; from the page's top double line, and
        sta TextEnd             ; the blank double lines below them
        lda PageTop-1,y
        sta TextTop
        clc
        adc TextEnd
        eor #$FF
        sec
        adc #SCREEN_DU
        sta TextBot             ; 96 - top - lines
.wv:
        bit TIMINT
        bpl .wv
        lda #0
        sta WSYNC
        sta VBLANK
        sta CTRLPF              ; the playfield repeated, not mirrored:
        sta COLUBK              ; both halves written on every line
        lda #COL_TEXT
        sta COLUPF
        jsr StoryKernel         ; 192 lines
        sta WSYNC               ; and the 193rd, as the game's own frame
        lda #2
        sta VBLANK
        lda #OS_TIM
        sta TIM64T
        lda SWCHB               ; console RESET: the narration is over,
        lsr                     ; and bank 0's next frame sees it and
        bcs .home               ; goes to the title
        lda #0
        sta StoryW
.home:
        jmp StoryHome           ; to bank 0's FrameEnd

; StoryKernel: the text, Games 1 and 2's, in three loops: blank
; double lines down to TextTop, the text, and blank to the bottom.
; All six playfield bytes are written on every text line (an
; asymmetric playfield bleeds its right half into the left otherwise),
; each line of the font twice. The text loop does nothing else, so a
; line's reads can cross a page and still end before the next WSYNC.
StoryKernel:
        SUBROUTINE
        lda #0
        sta GRP0
        sta GRP1
        sta ENAM0
        sta ENAM1
        sta ENABL
        sta PF0
        sta PF1
        sta PF2
        ldx TextTop             ; (0 when a page scrolls past the top)
        beq .text
.top:
        sta WSYNC
        sta WSYNC
        dex
        bne .top
.text:
        ldy TextStart
.sloop:
        sta WSYNC               ; ---- line 1
        lda (TPtr),y
        sta PF0
        lda (TPtr+2),y
        sta PF1
        lda (TPtr+4),y
        sta PF2
        lda (TPtr+6),y
        sta PF0
        lda (TPtr+8),y
        sta PF1
        nop
        lda (TPtr+10),y
        sta PF2
        sta WSYNC               ; ---- line 2
        lda (TPtr),y
        sta PF0
        lda (TPtr+2),y
        sta PF1
        lda (TPtr+4),y
        sta PF2
        lda (TPtr+6),y
        sta PF0
        lda (TPtr+8),y
        sta PF1
        nop
        lda (TPtr+10),y
        sta PF2
        iny
        cpy TextEnd
        bne .sloop
        sta WSYNC
        lda #0
        sta PF0
        sta PF1
        sta PF2
        sta WSYNC
        ldx TextBot             ; (at least 1)
        dex
        beq .done
.rest:
        sta WSYNC
        sta WSYNC
        dex
        bne .rest
.done:
        rts

        IF {1} == 5
        include "story5.inc"
        ENDIF
        IF {1} == 6
        include "story6.inc"
        ENDIF
        IF {1} == 7
        include "story7.inc"
        include "sound.asm"
        include "menu.asm"
        include "closing.asm"
        ENDIF
StoryEnd{1}:
        ECHO "bank", [{1}]d, ":", ($FFC3 - StoryEnd{1}), "bytes free"
        IF StoryEnd{1} > $FFC3
          ECHO "bank", [{1}]d, "runs into its window"
          ERR
        ENDIF
        ORG {1}*$1000+$0FC3
        RORG $FFC3
        IF {1} == 7
        jmp Bank7Entry          ; from bank 0's StoryTramp: the choices too
        ELSE
        jmp StoryFrame          ; from bank 0's StoryTramp
        ENDIF
StoryHome:
        bit BANK0HOT            ; back: bank 0's fetch at $FFC9 is its jmp
        IF {1} == 7
ScoreHome:
        bit BANK0HOT            ; the closing screen, done: bank 0's fetch
                                ; at $FFCC is its jmp to ScoreLeave
        ORG {1}*$1000+$0FD0
        RORG $FFD0
DigitTramp:                     ; the closing screen's number: bank 0's
        bit BANK0HOT            ; fetch at $FFD3 is its jsr to DigitBlock,
        ds 6, $EA               ; and its bit back lands on this rts
        rts
        ORG {1}*$1000+$0FE0
        RORG $FFE0
PlaceTramp:                     ; its players: bank 0's fetch at $FFE3 is
        bit BANK0HOT            ; its jsr to ScorePlace, and back here
        ds 6, $EA
        rts
        ORG {1}*$1000+$0FED     ; bank 0's SoundTramp
        RORG $FFED
        jsr UpdateSound
        bit BANK0HOT            ; back: bank 0's fetch at $FFF3 is its rts
        ENDIF
        ORG {1}*$1000+$0FF4
        RORG $FFF4
        .byte 0, 0, 0, 0, 0, 0, 0, 0
        .word ColdStart
        .word ColdStart
        ENDM

        STORYBANK 5
        STORYBANK 6
        STORYBANK 7

GfxPage = GfxPage2              ; (for the harness)
EmberSky = EmberSky2
        IF GfxPage2 != GfxPage3 || GfxFlip2 != GfxFlip3 || GlowSky2 != GlowSky3 || EmberSky2 != EmberSky3 || DrawFrame2 != DrawFrame3
          ECHO "the two drawing banks are not laid out alike"
          ERR
        ENDIF
