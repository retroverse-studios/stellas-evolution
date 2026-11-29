; ---------------------------------------------------------------
; Stella Was Alone — game 1 of 4, Stella's Evolution
; Atari 2600, 4K ROM, no bankswitching
;
; v1.0-rc3-dev: PLACE AND HOLD (decision #26) — the series' unified
; goal mechanic, backported from Game 2. Characters no longer exit
; when they touch their goal; a level completes when everyone
; present STANDS on their own goal at the same time. All the pieces
; stay in play, so any order can be re-solved; the old exit-order
; locks are gone (the booster naturally finishes last, because the
; boosted one is standing on the result). Goal markers are HOME
; LAMPS (decision #27): steady while held, blinking while vacant —
; fast for the character you control, slow for the other — so the
; blinking is the to-do list and no colour vision is needed.
; Character luma is ordered (Alex always brighter than Stella, in
; both active and idle states) for the same reason.
;
; v1.0-rc2.1: honest walls, no clipping — every drawn slab is a
; solid box spanning its full drawn band (sides block, undersides
; bonk, no shelves, no body/slab overlap); mid ledges are crossed
; over the top now, and perch goals sit flush so boost levels
; can't be grabbed mid-air.
;
; v0.4: ten solver-verified levels, in-game narration screens (the
; 4K script), character stacking, a rising level drone, timed mode
; on the left difficulty switch, alternate goal spots for variety,
; and a certain blue square waiting at the end.
;
; Build runs tools/check_levels.py: every level and goal variant is
; proven completable (including boost order) or the build fails.
;
; 2026-11-25 (decision #35): every level redrawn so that what is
; drawn is solid on BOTH sides of the mirror - five levels drew
; blocks that were not there, and L3 and L5 only "solved" through
; the pushes a body inside a slab gets. L8 and L10 are RELAYS: each
; shape's home can only be reached from where the other one ends
; up. The checker runs five proofs now, among them the floor rule
; #33 wrote down and a joint search that plays a level start to
; finish. None of this has been playtested yet.
;
; Also 2026-11-25: channel 1 plays a TUNE (src/tune.inc) in place of
; the four-note drone: the lament, chosen from three drafts. It is
; struck, not held, and it runs twice as fast when the clock is close. The four inline fire-button edge detectors became
; one routine to pay for it. tools/headless.py runs this ROM through
; every screen (`make headless`).
;
; Also 2026-11-25 (decision #36): eight rooms have a SKY - hollow
; windows and arches drawn above the highest point any body can reach,
; where the checker fails the build if they could ever be reached - and
; two rooms climb into the top half: 5 Ascent, a floating stair to
; du 24, and 10 The Exit, a relay to a cap at du 32. The sky is also
; DIM now: GameKernel colours each band from BandColr, so scenery
; reads as distance and not as a platform you cannot reach.
;
; Also 2026-11-25, after an audit of the whole file: the title
; silences channel 0 too (RESET during a sound left it sounding
; until play began), and a SELECT restart is the whole of its frame
; (with the rest of the logic on top, the reload ran past the
; vertical blank in level 3).
;
; Engine code: MIT (see repository LICENSE).
; Story/characters: CC BY-NC-SA 4.0 (see repository LICENSE-DOCS).
;
; Controls:
;   Left/Right  move active character
;   Fire        jump (on title: start game)
;   Down+Fire   switch character (levels with both characters)
; ---------------------------------------------------------------

        processor 6502
        include "vcs.h"

; ---------------------------------------------------------------
; Constants. The 192 visible scanlines are 96 double-lines ("du");
; all vertical positions/physics are in du with 8.8 fixed point.
; ---------------------------------------------------------------

SCREEN_DU   = 96
STELLA_H    = 9         ; tall red rectangle: 8px wide, 18 scanlines
ALEX_H      = 3         ; flat green rectangle: 16px wide, 6 scanlines
GOAL_H      = 3         ; a level record's home y is this far above
                        ; the surface the character stands on (it
                        ; was the top of a pad three du deep)
GOAL_D      = 8         ; a home is drawn set INTO its platform: 8px
                        ; wide, from the standing surface down one
                        ; band. A piece of the world in your colour,
                        ; as Games 2 and 3 have it (decision #68)

GRAV_LO     = $30       ; gravity 0.1875 du/frame^2
MAXFALL     = 3         ; terminal fall speed, du/frame

MIN_X       = 4         ; outer walls are 4px, handled by clamping
NUM_PLATS   = 6         ; collision boxes per level (pad with $FF)
NUM_LEVELS  = 10
HIDE_Y      = $70       ; a du the kernel can never match: hides things.
                        ; GameKernel's X runs 160 ahead and the bodies'
                        ; draw heights are stored 160 high to match; this
                        ; one hides either way (see PlayExtras)

STATE_TITLE = 0
STATE_PLAY  = 1
STATE_DONE  = 2         ; level-complete pause
STATE_WIN   = 3         ; finished all levels
STATE_STORY = 4         ; narration screen

LOGO_TOP    = 24        ; title logo: du 24-79, 7 rows of 8 du
LOGO_H      = 56

; THE WORLD IS GREYSCALE; COLOUR MEANS AGENCY (decision #27). Hue 0 is
; the neutral ramp and the world lives there, so every hue on screen
; belongs to something with a will: Stella, Alex, and their goal
; markers (the missiles take COLUP0/COLUP1, so the lamps inherit it).
; Game 1's world was already a black void — this only costs it the
; title rainbow, which is saved for Game 4 (decision #28).
COL_PF      = $0A       ; platforms: the one luma no character owns.
                        ; They were WHITE ($0E) — the same luma as
                        ; active Alex ($CE), so he vanished into every
                        ; platform he stood on the moment he was the
                        ; one you controlled. Same bug the Game 2
                        ; repaint found between tan ground and idle
                        ; Alex; the luma budget catches both.
COL_SKY      = $06       ; the sky: the world's grey two steps dimmer,
                        ; so what nothing can reach reads as distance.
                        ; It is idle Stella's luma, but grey where she
                        ; is red, and the checker keeps every body out
                        ; of the bands that use it. One constant: tune
                        ; it by eye ($08 is one step dim, $04 is two).
COL_GLOW    = $10       ; gold: the glow when every light is held
DONE_T      = 79        ; frames of glow after a room (luma 9 > 3 = 8)
TURN_T      = 127       ; and before the world turns over (luma 14)
COL_TEXT    = $0E       ; narration + the title's word: still WHITE.
                        ; Decision #28 keeps the narrator's voice
                        ; unchanged in all four games — it is the one
                        ; thing that must not evolve.
COL_LOGO    = $0A       ; title logo: neutral (the rainbow is spent in
                        ; Game 4, when the world itself gains colour)

; Level record layout (73 bytes each):
;   +0  12 bytes PF0 per band     +36  6 bytes box top (du)
;   +12 12 bytes PF1 per band     +42  6 bytes box bottom (du)
;   +24 12 bytes PF2 per band     +48  6 bytes box left x
;                                 +54  6 bytes box right x (excl)
;   +60 charCount, +61 SX, +62 SY, +63 AX, +64 AY,
;   +65 G0X, +66 G0Y, +67 G1X, +68 G1Y   (primary goal spots)
;   +69 G0X, +70 G0Y, +71 G1X, +72 G1Y   (alternate goal spots)
; (rc3 byte diet: a 74th byte, the touch-and-exit era's exit-order
; lock, was dead from the moment place-and-hold landed — decision #26
; needs no order — and is deleted. 10 bytes back toward #28's
; deferred ALONE subtitle.)
; One of the two goal layouts is picked at level load for variety;
; both must pass tools/check_levels.py. A box with top==bottom is
; one-way (land on top, pass sideways and from below). top=$FF is
; an unused pad entry.
;
; RC2 visual honesty rule: every drawn slab is a SOLID box (sides
; block, undersides bonk). Since v1.0-rc2 no level uses a one-way
; shelf; since v1.0-rc2.1 every box spans its FULL drawn band, so
; no body ever overlaps a slab: band-9 ledges (du 72-80) are true
; walls to grounded Stella (head at 79) — she crosses them over
; the top — while Alex (3 du) still clears them and the raised
; pillars with visible daylight.

; ---------------------------------------------------------------
; RAM ($80-$FF). Character arrays: index 0 = Stella, 1 = Alex.
; ---------------------------------------------------------------

        SEG.U VARS
        ORG $80

CharX       ds 2        ; x pixel of left edge
CharY       ds 2        ; y du of top edge
CharYLo     ds 2
CharVYHi    ds 2        ; signed du/frame
CharVYLo    ds 2
OnGround    ds 2
GoalX       ds 2        ; goal boxes (8px wide, GOAL_H du tall)
GoalY       ds 2
GoalDY      ds 2        ; y used by the kernel, stored 160 high (FlipG);
                        ; HIDE_Y hides a marker
GoalDone    ds 2        ; rc3: recomputed every frame — 1 while the
                        ; character is STANDING on its goal (held)
Active      ds 1
FirePrev    ds 1
State       ds 1
StateTimer  ds 1
Level       ds 1
CharCount   ds 1
FrameCtr    ds 1
SoundId     ds 1        ; 1=jump 2=land 3=goal
SoundT      ds 1
PF0Ptr      ds 2        ; -> level record base (PF0 bands)
PF1Ptr      ds 2
PF2Ptr      ds 2
PlatPtr     ds 2        ; -> collision boxes
BandLine    ds 1        ; title row counter (the game kernel keeps its
                        ; place in X instead)
PrevFeet    ds 1        ; physics scratch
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
TPtr        ds 12       ; story kernel: six playfield plane pointers
TextEnd     ds 1        ; index of the blank byte in each plane
TextTop     ds 1        ; first du of the text block
StoryAfter  ds 1        ; 0 = play Level next, 1 = the win screen
TimerSec    ds 1        ; timed mode
TimerFrm    ds 1
TimedFlag   ds 1        ; SELECT: 0 = story game, 1 = endless game
SelPrev     ds 1
Rand        ds 1        ; endless mode's level shuffler
EndCnt      ds 1        ; endless levels survived (binary, capped)
Quest       ds 1        ; 0 first run; 1 = the world turned over
CharDrawY   ds 2        ; kernel y for each character: flipped in Q2,
                        ; and stored 160 high, to match GameKernel's X
Band0       ds 1        ; kernel: first playfield band (0 or 11)
BandStep    ds 1        ; kernel: band direction (+1 or -1)
TFrm        ds 1        ; run clock: frames, then seconds in digits
SecOnes     ds 1
SecTens     ds 1
SecHund     ds 1
SqCol       ds 1        ; the epilogue square's breathing color
PFn0        ds 1        ; rc3: next band's PF bytes, prefetched one
PFn1        ds 1        ; line early so the boundary line's writes
PFn2        ds 1        ; land inside hblank (no more ground tear)
AloneFade   ds 1        ; the title's word: 0 = ALONE, 1-14 fading
                        ; out once the stranger has been met, 15 =
                        ; gone. Survives console RESET (Restart);
                        ; only power-on brings the word back
TuneStep    ds 1        ; the tune's step counter (src/tune.inc)

; ---------------------------------------------------------------
; Code
; ---------------------------------------------------------------

        SEG CODE
        ORG $F000

Reset:
        ldy #0                  ; power-on: she has met no one yet
Restart:                        ; console RESET arrives here with Y =
        SUBROUTINE              ; AloneFade, which the clear spares
        sei
        cld
        ldx #0
        txa
.clear:
        dex
        txs
        pha
        bne .clear      ; clears the STACK page, leaves SP=$FF and X=0
        ldx #$7F        ; and the RIOT RAM, which those pushes cannot
.clrRAM:                ; reach. They never could: the comment used to
        sta $80,x       ; say this cleared RAM, and the title relied on
        dex             ; State being 0 at power-on. Real hardware does
        bpl .clrRAM     ; not promise that (nor does Stella with its
                        ; RAM randomising on): with anything else in
                        ; there the machine drew the game kernel from
                        ; random pointers, RESET did nothing, and only
                        ; fire reached the title. Game 2 sets State
                        ; outright for the same reason.

        sty AloneFade           ; X and A cleared RAM; Y never moved
        lda #$80
        sta FirePrev
        ; State = STATE_TITLE (0) from the RAM clear; NUSIZ, VDEL
        ; and colors are all (re)set by the title and LoadLevel

; ---------------------------------------------------------------
; Frame loop
; ---------------------------------------------------------------

MainLoop:
        SUBROUTINE
        sta WSYNC       ; VSYNC from a line's start, so the frame is
        lda #2          ; the same length wherever in its line the
        sta VBLANK      ; overscan timer ran out
        sta VSYNC
        sta WSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta VSYNC
        lda #47         ; 40 lines of vertical blank. Three timer
        sta TIM64T      ; ticks came from overscan, which only waits:
                        ; the endless game's heaviest frame had none
                        ; to spare (decision #68)

        inc FrameCtr
        lda SWCHB       ; console RESET switch restarts
        lsr
        bcs .noReset
        ldy AloneFade           ; RESET forgets everything but this
        jmp Restart
.noReset:

        lda State
        beq .doTitle
        cmp #STATE_PLAY
        beq .doPlay
        cmp #STATE_DONE
        beq .doDone
        cmp #STATE_STORY
        beq .doStory
        jsr WinLogic
        jmp .logicDone
.doTitle:
        jsr TitleLogic
        jmp .logicDone
.doStory:
        jsr StoryLogic
        jmp .logicDone
.doPlay:
        lda SWCHB               ; console SELECT restarts the level
        and #2
        bne .noSel
        jsr LoadLevel           ; a reload is the whole of its frame.
        jmp .noInput            ; With the rest of the logic on top of it
.noSel:                         ; the frame took 2,843 cycles of the
        jsr ReadInput           ; 2,816 the blank allows, in level 3
        jsr UpdatePhysics
        jsr CheckGoals
.noInput:
        jsr UpdateSound
        jsr PositionSprites
        jsr PlayExtras
        jmp .logicDone
.doDone:
        jsr DoneLogic
.logicDone:

.waitVB:
        bit TIMINT      ; wait on the timer's underflow FLAG, not on
        bpl .waitVB     ; INTIM: once the timer underflows it counts
                        ; down every CYCLE from 255 while an `lda INTIM
                        ; / bne` spin samples every 7, so it misses zero
                        ; ~6 times in 7 and waits another 256 cycles —
                        ; turning a ONE LINE overrun into tens of lines
                        ; and rolling the picture. Game 2 hit this for
                        ; real. Game 1's logic fits today; this is so a
                        ; future overrun costs only what it overspends.
        lda #0
        sta WSYNC
        sta VBLANK      ; A=0: beam on

        lda State
        beq .titleK
        cmp #STATE_STORY
        beq .storyK
        cmp #STATE_WIN
        bne .gameK
        jsr WinKernel
        jmp Overscan
.gameK:
        lda #1
        sta CTRLPF      ; mirrored playfield in-game
        lda #COL_SKY
        sta COLUPF      ; band 0's colour, for the scanline the kernel
                        ; is entered on; every band writes its own
        jsr GameKernel
        jmp Overscan
.storyK:
        lda #0
        sta CTRLPF      ; asymmetric playfield for text
        lda #COL_TEXT
        sta COLUPF      ; the narrator's white, unchanged (#28)
        jsr StoryKernel
        jmp Overscan
.titleK:
        lda #0
        sta CTRLPF      ; asymmetric playfield for the logo
        lda #COL_LOGO
        sta COLUPF
        jsr TitleKernel

Overscan:
        sta WSYNC       ; finish the last visible line cleanly —
        lda #2          ; blanking mid-line truncated the ground's
        sta VBLANK      ; final scanline on the right
        lda #0
        sta GRP0
        sta GRP1
        sta ENAM0
        sta ENAM1
        sta PF0         ; and the playfield — the kernel's last band
        sta PF1         ; used to survive into the next frame, and the
        sta PF2         ; beam is already on for the ~40 cycles of
                        ; kernel setup before the first WSYNC, so it
                        ; printed across the top of the screen
        lda #30         ; 26 lines with the WSYNC that opens the
        sta TIM64T      ; frame: 3 + 40 + 193 + 26 = 262 (#68)
.waitOS:
        bit TIMINT
        bpl .waitOS
        jmp MainLoop

; ---------------------------------------------------------------
; Title: big "STELLA" logo, fire starts the game
; ---------------------------------------------------------------

TitleLogic:
        SUBROUTINE
        lda AloneFade           ; once she has met someone, ALONE
        beq .alone              ; fades: a step every 16 frames, about
        cmp #15                 ; four seconds, and then it is gone
        bcs .alone
        lda FrameCtr
        and #15
        bne .alone
        inc AloneFade
.alone:
        lda #0
        sta AUDV0              ; RESET during a jump, a landing or the
        sta AUDV1              ; fanfare used to leave channel 0 sounding
                               ; through the title: nothing here wrote it,
                               ; and a console does not promise silence
                               ; at power-on either
        lda #5                  ; point the text kernel at this game's
        jsr LoadStory           ; one word: ALONE, set small beneath the
                                ; mark (decision #28). TPtr is free on
                                ; the title — only the epilogue digits
                                ; and the narration screens contend for
                                ; it, and neither runs here.
        lda SWCHB               ; SELECT toggles the game variation
        and #2
        bne .selUp
        lda SelPrev
        beq .selHeld
        lda TimedFlag
        eor #1
        sta TimedFlag
.selHeld:
        lda #0
        sta SelPrev
        beq .selDone
.selUp:
        lda #2
        sta SelPrev
.selDone:
        lda #0                  ; ember background = timed
        ldy TimedFlag
        beq .bg
        lda #$20
.bg:
        sta COLUBK
        jsr FireEdge
        bcs .done
        lda #0
        sta Level
        sta Quest               ; a fresh run, clock/count zeroed
        sta TFrm
        sta SecOnes
        sta SecTens
        sta SecHund
        sta EndCnt
        lda FrameCtr
        ora #1
        sta Rand                ; seed from the player's timing
        lda TimedFlag
        beq .story
        jsr NextRandom          ; endless: straight into the shuffle
        jsr LoadLevel
        lda #STATE_PLAY
        sta State
        rts
.story:
        jsr EnterLevel
.done:
        rts

; ---------------------------------------------------------------
; NextRandom: endless mode — pick a random level and a random
; orientation (upright or upside-down) for the next round.
; ---------------------------------------------------------------

NextRandom:
        SUBROUTINE
        lda Rand
        lsr
        bcc .noEor
        eor #$B4                ; 8-bit LFSR
.noEor:
        sta Rand
        and #$40                ; bit 6, not bit 0: the level below is
        sta Quest               ; Rand mod 10, and 10 is even, so bit 0
                                ; would turn over only even levels. And
                                ; never bit 0: LoadLevel reads bit 0 as
                                ; "the story's remix lights"
        lda Rand
.mod:
        cmp #NUM_LEVELS
        bcc .got
        sbc #NUM_LEVELS
        jmp .mod
.got:
        sta Level
        rts

; ---------------------------------------------------------------
; EnterLevel: show the level's narration screen first, if it has
; one; otherwise drop straight into play.
; ---------------------------------------------------------------

EnterLevel:
        SUBROUTINE
        lda Quest               ; quest 2 skips the narration
        bne .direct
        ldx Level
        lda LvlStory,x
        cmp #$FF
        beq .direct
        jsr LoadStory
        lda #0
        sta StoryAfter
        lda #STATE_STORY
        sta State
        rts
.direct:
        jsr LoadLevel
        lda #STATE_PLAY
        sta State
        rts

; ---------------------------------------------------------------
; StoryLogic: hold on the text until fire, then continue.
; ---------------------------------------------------------------

StoryLogic:
        SUBROUTINE
        lda #0
        sta COLUBK
        sta AUDV1
        jsr FireEdge
        bcs .done
        lda StoryAfter
        beq .playNext
        cmp #2
        beq .quest2
        ora AloneFade           ; 1: the stranger is waiting. A is 1:
        sta AloneFade           ; start ALONE fading, or leave it gone
        jsr EnterWin
        rts
.quest2:                        ; 2: the world turns over. First the
        lda #0                  ; first room once more, the right way
        sta Level               ; up and still, in a glow that fades;
        jsr LoadLevel           ; then DoneLogic's advance takes Level
        inc Quest               ; $FF to 0 and loads it again upside
        dec Level               ; down, with its remix lights. The
        lda #STATE_DONE         ; run clock does not run in the pause
        sta State
        lda #TURN_T
        sta StateTimer
        rts
.playNext:
        jsr LoadLevel
        lda #STATE_PLAY
        sta State
.done:
        rts

; ---------------------------------------------------------------
; EnterWin: the final screen — a question mark, the run's number
; (seconds in the story game, levels survived in endless), and a
; small blue square, breathing.
; ---------------------------------------------------------------

EnterWin:
        SUBROUTINE
        lda #HIDE_Y             ; everyone has gone on ahead...
        sta GoalDY
        sta GoalDY+1
        lda #76
        sta GoalX+1             ; ...a small blue square waits
        lda #48
        sta CharX
        lda #56
        sta CharX+1
        lda #$03
        sta NUSIZ0              ; three close copies of each player
        lda #$33
        sta NUSIZ1              ; (and keep the 8px missile square)
        lda #1
        sta VDELP0
        sta VDELP1
        lda #11                 ; glyph pointers: ? _ H T O _
        ldx #0
        jsr SetGlyph
        lda #10
        ldx #2
        jsr SetGlyph
        lda SecHund
        ldx #4
        jsr SetGlyph
        lda SecTens
        ldx #6
        jsr SetGlyph
        lda SecOnes
        ldx #8
        jsr SetGlyph
        lda #10
        ldx #10
        jsr SetGlyph
        lda #60                 ; a beat before fire is accepted
        sta StateTimer
        lda #STATE_WIN
        sta State
        rts

; SetGlyph: A = digit (10 = blank), X = TPtr slot offset
SetGlyph:
        SUBROUTINE
        sta Temp
        asl
        asl
        asl
        sec
        sbc Temp                ; A = digit * 7
        clc
        adc #<DigitFont
        sta TPtr,x
        lda #>DigitFont
        adc #0
        sta TPtr+1,x
        rts

; ---------------------------------------------------------------
; LoadStory: A = screen id. Points the six plane pointers at the
; generated text data and centers the block vertically.
; ---------------------------------------------------------------

LoadStory:
        SUBROUTINE
        tay
        lda StoryLo,y
        sta TPtr
        lda StoryHi,y
        sta TPtr+1
        lda StoryLen,y
        sta TextEnd
        lda StoryStride,y
        sta Temp
        ldx #0
.mk:
        lda TPtr,x
        clc
        adc Temp
        sta TPtr+2,x
        lda TPtr+1,x
        adc #0
        sta TPtr+3,x
        inx
        inx
        cpx #10
        bne .mk
        lda #96
        sec
        sbc TextEnd
        lsr
        sta TextTop
        rts

; ---------------------------------------------------------------
; Level-complete pause, then next level (or the win screen)
; ---------------------------------------------------------------

DoneLogic:
        SUBROUTINE
        jsr UpdateSound
        lda #0                  ; the tune stops for the beat, so the
        sta AUDV1               ; fanfare has the floor to itself
        lda StateTimer          ; a warm glow that fades, where a grey
        lsr                     ; strobe used to blink: gold, its luma
        lsr                     ; StateTimer / 8. A room's 79 frames
        lsr                     ; start at $18, under the platforms'
        and #$0E                ; $0A so a black-and-white set keeps
        ora #COL_GLOW           ; them; the turn's 127 start at $1E
        sta COLUBK
        dec StateTimer
        beq .advance
        rts
.advance:
        lda #0
        sta COLUBK
        lda TimedFlag
        beq .storyAdv
        jsr IncDigits           ; endless: one more level survived
        lda EndCnt              ; ...and the clock tightens
        cmp #17
        bcs .capped
        inc EndCnt
.capped:
        jsr NextRandom
        jsr LoadLevel
        lda #STATE_PLAY
        sta State
        rts
.storyAdv:
        inc Level
        lda Level
        cmp #NUM_LEVELS
        bcs .ending
        jsr EnterLevel
        rts
.ending:
        lda #4                  ; "THE WORLD SHIFTED. CHANGED." ...
        jsr LoadStory
        lda #2                  ; ...and then it literally does
        ldy Quest
        beq .after
        lda #1                  ; both worlds done: the stranger
.after:
        sta StoryAfter
        lda #STATE_STORY
        sta State
        rts

WinLogic:
        SUBROUTINE
        jsr UpdateSound
        lda #0
        sta AUDV1
        sta COLUBK
        lda #$33
        sta NUSIZ1              ; the kernel drops this to $30 for
                                ; the square; digits need it back
        lda FrameCtr            ; the stranger, breathing quietly
        lsr
        lsr
        lsr
        lsr
        and #3
        ora #$84
        sta SqCol
        jsr PositionSprites
        lda StateTimer
        beq .fireCheck
        dec StateTimer
        rts
.fireCheck:                     ; linger until the player is ready
        jsr FireEdge
        bcs .done
        lda #0
        sta Quest
        lda #STATE_TITLE
        sta State
.done:
        rts

; ---------------------------------------------------------------
; LoadLevel: point the kernel and collision code at the level
; record, then place characters and goals.
; ---------------------------------------------------------------

LoadLevel:
        SUBROUTINE
        lda #$30
        sta NUSIZ0              ; undo the epilogue's text setup
        lda #$35
        sta NUSIZ1
        lda #0
        sta VDELP0
        sta VDELP1
        sta SoundId
        sta SoundT
        ldx #Active-CharYLo     ; CharYLo through Active, in RAM order:
.zero:                          ; motion, OnGround, the goals, GoalDone,
        sta CharYLo,x           ; Active. The goals are read below, and
        dex                     ; OnGround is 1 the line after
        bpl .zero
        ldy #1
        sty OnGround
        sty OnGround+1
        ldx Quest               ; quest 2: the world turned over.
        beq .upright            ; A = 0, Y = 1 already: band 0, down
        lda #11                 ; or band 11, up
        ldy #$FF
.upright:
        sta Band0
        sty BandStep

        ldx Level               ; the four record pointers, 12 bytes
        lda LvlPtrLo,x          ; apart: PF0, PF1, PF2, then the boxes
        ldy LvlPtrHi,x          ; (PF0Ptr..PlatPtr are adjacent in RAM)
        ldx #0
.ptr:
        sta PF0Ptr,x
        sty PF0Ptr+1,x
        clc
        adc #12
        bcc .samePage
        iny
.samePage:
        inx
        inx
        cpx #8
        bcc .ptr

        ldy #60
        lda (PF0Ptr),y          ; charCount
        sta CharCount
        ldx #0                  ; then each shape's x and y (61-64)
.chars:
        iny
        lda (PF0Ptr),y
        sta CharX,x
        iny
        lda (PF0Ptr),y
        sta CharY,x
        inx
        cpx #2
        bcc .chars

        lda Quest               ; the remix lights once the story's
        lsr                     ; world turns over (Quest = 1). The
        bcc .primary            ; endless game turns over with bit 6
                                ; ($40, see NextRandom), so its carry is
                                ; always clear: the remixes are too
                                ; long for its clock
        ldy #68                 ; remix at 69-72; primary straight on
.primary:                       ; from the shapes, at 65-68
        ldx #0
.goals:
        iny
        lda (PF0Ptr),y
        sta GoalX,x
        iny
        lda (PF0Ptr),y
        sta GoalY,x
        jsr FlipG               ; leaves X and Y alone
        sta GoalDY,x
        inx
        cpx #2
        bcc .goals

        lda #60
        sta TimerFrm
        ldy TimedFlag
        beq .storyTime          ; the story game gets a full minute
        lda #45                 ; endless: 45s, two fewer for every
        sec                     ; level survived, floored at 12
        sbc EndCnt
        sbc EndCnt
        cmp #12
        bcs .setTime
        lda #12
        bne .setTime
.storyTime:
        lda #60
.setTime:
        sta TimerSec

        lda CharCount
        cmp #2
        beq .twoChars
        lda #HIDE_Y
        sta GoalDY+1            ; hide Alex's goal marker
        sta CharY+1             ; park Alex offscreen
.twoChars:
        jmp DrawPos             ; which the kernel draws this very frame

; IncDigits: bump the three-digit number (run seconds, or levels
; survived in endless mode), pegged at 999.
IncDigits:
        SUBROUTINE
        inc SecOnes
        lda SecOnes
        cmp #10
        bcc .out
        lda #0
        sta SecOnes
        inc SecTens
        lda SecTens
        cmp #10
        bcc .out
        lda #0
        sta SecTens
        inc SecHund
        lda SecHund
        cmp #10
        bcc .out
        lda #9
        sta SecHund
        sta SecTens
        sta SecOnes
.out:
        rts

; FetchLR: Y = box index + 6 (the bottom slot). Loads the box's
; left and right edges into LV/RV.
FetchLR:
        SUBROUTINE
        tya
        clc
        adc #6
        tay
        lda (PlatPtr),y
        sta LV
        tya
        clc
        adc #6
        tay
        lda (PlatPtr),y
        sta RV
        rts

; FlipG: A = a goal's y — returns the y the kernel should draw it
; at, which in quest 2 is mirrored top-for-bottom, and always 160
; high, because GameKernel compares it with an X that runs 160 ahead.
; MUST preserve X and Y: LoadLevel calls it mid-way through walking
; the level record with Y (that clobber put every Alex goal at the
; playfield-data bytes — the floating-marker bug).
FlipG:
        SUBROUTINE
        sta Temp
        lda Quest
        beq .out
        lda #160+96-GOAL_H-GOAL_D
        sec
        sbc Temp
        rts
.out:
        lda Temp
        clc
        adc #160+GOAL_H         ; the standing surface: the home's top
        rts

; FireEdge: one fire-button edge detector for the title, the story
; screens, the epilogue and play (was four inline copies). Returns
; C=0 on a NEW press this frame (and records it), C=1 otherwise.
; X and Y are preserved.
FireEdge:
        SUBROUTINE
        lda INPT4
        and #$80
        cmp FirePrev
        beq .same
        sta FirePrev
        cmp #$80               ; 0 = pressed, $80 = released
        rts
.same:
        sec
        rts

; ---------------------------------------------------------------
; ReadInput: move the active character (with solid-box blocking),
; fire jumps, down+fire switches when both characters are present.
; ---------------------------------------------------------------

ReadInput:
        SUBROUTINE
        ldx Active
        lda ColP0Tbl,x
        sta COLUP0
        lda ColP1Tbl,x
        sta COLUP1

        lda CharX,x
        sta NewX
        lda #$FF
        sta MoveDir
        lda SWCHA
        and #%01000000          ; left (active low)
        bne .noLeft
        lda #0
        sta MoveDir
        lda NewX
        sec
        sbc SpeedTbl,x
        sta NewX
.noLeft:
        lda SWCHA
        and #%10000000          ; right
        bne .noRight
        lda #1
        sta MoveDir
        lda NewX
        clc
        adc SpeedTbl,x
        sta NewX
.noRight:
        lda MoveDir
        cmp #$FF
        beq .noMove
        jsr ClampBoxes          ; solid walls block sideways motion
        lda NewX
        cmp #MIN_X
        bcs .okMin
        lda #MIN_X
.okMin:
        cmp MaxXTbl,x
        bcc .okMax
        lda MaxXTbl,x
.okMax:
        sta CharX,x
.noMove:

        jsr FireEdge
        bcs .done
        lda SWCHA
        and #%00100000          ; holding down?
        beq .switch
        lda OnGround,x          ; fire alone: jump if grounded
        beq .pressed
        lda JumpHiTbl,x
        sta CharVYHi,x
        lda JumpLoTbl,x
        sta CharVYLo,x
        lda #0
        sta OnGround,x
        lda SoundT              ; jump sound (don't cut a fanfare)
        beq .jsnd
        lda SoundId
        cmp #3
        beq .pressed
.jsnd:
        lda #1
        sta SoundId
        lda #10
        sta SoundT
        jmp .pressed
.switch:
        lda CharCount
        cmp #2
        bne .pressed            ; no one to switch to yet
        lda Active              ; rc3: always switchable — nobody
        eor #1                  ; exits under place-and-hold
        sta Active
.pressed:
.done:
        rts

; ---------------------------------------------------------------
; ClampBoxes: block horizontal movement into solid boxes.
; In: X = char, NewX = proposed x, MoveDir = 0 left / 1 right.
; ---------------------------------------------------------------

ClampBoxes:
        SUBROUTINE
        lda CharY,x
        sta CY
        clc
        adc HeightTbl,x
        sta CYH
        lda #NUM_PLATS-1
        sta BoxIdx
.loop:
        ldy BoxIdx
        lda (PlatPtr),y         ; top
        sta TopV
        tya
        clc
        adc #6
        tay
        lda (PlatPtr),y         ; bottom
        sta BotV
        cmp TopV
        beq .next               ; one-way (or pad): never blocks
        ; vertical overlap: CY < bottom and CYH > top
        lda BotV
        cmp CY
        bcc .next
        beq .next
        lda TopV
        cmp CYH
        bcs .next
        ; horizontal overlap with the proposed position
        jsr FetchLR
        lda NewX
        cmp RV
        bcs .next
        lda NewX
        clc
        adc WidthTbl,x
        cmp LV
        bcc .next
        beq .next
        ; blocked: push back against the box edge
        lda MoveDir
        beq .fromRight
        lda LV
        sec
        sbc WidthTbl,x
        sta NewX
        jmp .next
.fromRight:
        lda RV
        sta NewX
.next:
        dec BoxIdx
        bpl .loop
        rts

; ---------------------------------------------------------------
; UpdatePhysics: gravity + vertical motion for each present
; character; head bonks against solid boxes while rising, swept
; landing on box tops while falling.
; ---------------------------------------------------------------

UpdatePhysics:
        SUBROUTINE
        ldx CharCount
        dex
.charLoop:
        lda CharY,x             ; where the feet started
        clc
        adc HeightTbl,x
        sta PrevFeet

        lda CharVYLo,x          ; vy += gravity
        clc
        adc #GRAV_LO
        sta CharVYLo,x
        lda CharVYHi,x
        adc #0
        sta CharVYHi,x

        bmi .applyVel           ; rising: no fall clamp
        cmp #MAXFALL
        bcc .applyVel
        lda #MAXFALL
        sta CharVYHi,x
        lda #0
        sta CharVYLo,x
.applyVel:
        lda CharYLo,x           ; y += vy
        clc
        adc CharVYLo,x
        sta CharYLo,x
        lda CharY,x
        adc CharVYHi,x
        sta CharY,x

        bpl .phase              ; clamp at the top of the screen
        lda #0
        sta CharY,x
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
.phase:
        lda CharVYHi,x
        bpl .landPhase
        jmp .bonkPhase

; --- falling: swept landing on box tops -------------------------
.landPhase:
        lda CharY,x
        clc
        adc HeightTbl,x
        sta NewFeet
        lda #NUM_PLATS-1
        sta BoxIdx
.landLoop:
        ldy BoxIdx
        lda (PlatPtr),y         ; top
        sta TopV
        cmp PrevFeet
        bcc .landNext           ; surface above where we started
        cmp NewFeet
        beq .landHit
        bcs .landNext           ; feet haven't reached it yet
.landHit:
        tya
        clc
        adc #6
        tay
        jsr FetchLR
        lda CharX,x
        cmp RV
        bcs .landNext
        lda CharX,x
        clc
        adc WidthTbl,x
        cmp LV
        bcc .landNext
        beq .landNext
.doLand:
        ; landed. thump if this was a real fall
        lda OnGround,x
        bne .noSnd
        lda CharVYHi,x
        cmp #1
        bcc .noSnd
        lda SoundT
        beq .lsnd
        lda SoundId
        cmp #3
        beq .noSnd
.lsnd:
        lda #2
        sta SoundId
        lda #4
        sta SoundT
.noSnd:
        lda TopV
        sec
        sbc HeightTbl,x
        sta CharY,x
        lda #0
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
        lda #1
        sta OnGround,x
        jmp .nextChar
.landNext:
        dec BoxIdx
        bpl .landLoop
        ; no box caught us — maybe the other character's head did
        lda CharCount
        cmp #2
        bne .airborne
        txa
        eor #1
        tay                     ; Y = the other character
        lda CharY,y             ; their head as a one-way surface
        sta TopV
        cmp PrevFeet
        bcc .airborne
        cmp NewFeet
        beq .headHit
        bcs .airborne
.headHit:
        lda CharX,y
        clc
        adc WidthTbl,y
        sta RV
        lda CharX,x
        cmp RV
        bcs .airborne
        lda CharX,x
        clc
        adc WidthTbl,x
        cmp CharX,y
        bcc .airborne
        beq .airborne
        jmp .doLand             ; standing on a friend
.airborne:
        lda #0
        sta OnGround,x
        jmp .nextChar

; --- rising: bonk the head on solid box bottoms -----------------
.bonkPhase:
        lda PrevFeet
        sec
        sbc HeightTbl,x
        sta PrevTop
        lda #NUM_PLATS-1
        sta BoxIdx
.bonkLoop:
        ldy BoxIdx
        lda (PlatPtr),y         ; top
        sta TopV
        tya
        clc
        adc #6
        tay
        lda (PlatPtr),y         ; bottom
        sta BotV
        cmp TopV
        beq .bonkNext           ; one-way / pad
        lda PrevTop
        cmp BotV
        bcc .bonkNext           ; head already above the underside
        lda CharY,x
        cmp BotV
        bcs .bonkNext           ; hasn't reached it
        jsr FetchLR
        lda CharX,x
        cmp RV
        bcs .bonkNext
        lda CharX,x
        clc
        adc WidthTbl,x
        cmp LV
        bcc .bonkNext
        beq .bonkNext
        lda BotV                ; bonk: stop under the box
        sta CharY,x
        lda #0
        sta CharYLo,x
        sta CharVYHi,x
        sta CharVYLo,x
        jmp .nextChar
.bonkNext:
        dec BoxIdx
        bpl .bonkLoop

.nextChar:
        dex
        bmi .doneChars
        jmp .charLoop
.doneChars:
        rts

; ---------------------------------------------------------------
; CheckGoals: PLACE AND HOLD (decision #26), and now Game 2's EXACT
; home rule too (the #31 convergence). GoalDone,x is "is this
; character STANDING on its own goal right now" — recomputed from
; scratch every frame, so stepping off un-does it and any order can
; be re-solved. The level completes the frame everyone present
; holds their goal at once. Nobody exits.
;
; ONE RULE FOR THE SERIES, matching Game 2's AtHome: grounded, plus
; a horizontal overlap, plus the character's top at EXACTLY the home
; height. The old test was a BOX OVERLAP against the 3du pad, which
; accepted any standing height inside an 11du window — eleven
; different surfaces could each count as home, and only the level
; data kept that honest. That is precisely the fragility AtHome was
; written to kill, and leaving it here would have kept #26's "one
; goal mechanic" claim false in the one game a player meets first.
;
; The pad is drawn with its BOTTOM on the standing surface, so the
; one height that counts is GoalY + GOAL_H - height. That keeps every
; level record byte meaning exactly what it meant before (the pad's
; top) — no data migration — while the test tightens from a window
; to a single value. Two compares become one; this SAVES bytes.
; ---------------------------------------------------------------

CheckGoals:
        SUBROUTINE
        ldx CharCount
        dex
.gloop:
        lda #0
        sta GoalDone,x
        lda OnGround,x          ; held means STOOD on, not flown
        beq .gnext              ; through (the grounded rule)
        lda GoalX,x
        clc
        adc #8
        sta Temp
        lda CharX,x
        cmp Temp
        bcs .gnext
        lda CharX,x
        clc
        adc WidthTbl,x
        cmp GoalX,x
        bcc .gnext
        beq .gnext
        lda GoalY,x             ; the one home height: the pad's top
        clc                     ; plus its depth, less this body
        adc #GOAL_H
        sec
        sbc HeightTbl,x
        cmp CharY,x
        bne .gnext              ; exact equality — Game 2's AtHome
        lda #1                  ; holding it
        sta GoalDone,x
.gnext:
        dex
        bpl .gloop

        lda GoalDone
        beq .out
        lda CharCount
        cmp #2
        bne .complete
        lda GoalDone+1
        beq .out
.complete:
        lda #3                  ; together: one fanfare for the floor
        sta SoundId
        lda #16
        sta SoundT
        lda #STATE_DONE
        sta State
        lda #DONE_T
        sta StateTimer
.out:
        rts

; ---------------------------------------------------------------
; UpdateSound: tiny one-channel effect engine.
; ---------------------------------------------------------------

UpdateSound:
        SUBROUTINE
        lda SoundT
        bne .active
        lda #0
        sta AUDV0
        sta SoundId
        rts
.active:
        dec SoundT
        lda SoundId
        cmp #1
        beq .jump
        cmp #2
        beq .land
        ; goal fanfare: low note then high note
        lda #12
        sta AUDC0
        lda SoundT
        cmp #8
        bcs .note1
        lda #11
        bne .setf
.note1:
        lda #15
.setf:
        sta AUDF0
        lda #8
        sta AUDV0
        rts
.jump:
        lda #4
        sta AUDC0
        lda #8
        clc
        adc SoundT              ; falling timer = rising pitch
        sta AUDF0
        lda #6
        sta AUDV0
        rts
.land:
        lda #6
        sta AUDC0
        lda #25
        sta AUDF0
        lda #8
        sta AUDV0
        rts

; ---------------------------------------------------------------
; PlayExtras: the tune on channel 1 (src/tune.inc; twice as fast
; under time pressure), the run clock, and timed mode (left
; difficulty switch A: one minute per level, the background
; creeping red near the end).
; ---------------------------------------------------------------

; DrawPos: the kernel draw position of each shape, from where it
; stands. Flipped in quest 2 (the view, not the world) and 160 high,
; to match GameKernel's X. The bias goes on first, so the flip is
; written against it: 160 less the biased top is 96 less the top.
; LoadLevel ends in it, so the frame a level loads in - the first of
; a quest-2 level, say - already draws it the right way up.

DrawPos:
        SUBROUTINE
        ldx #1
.dy:
        lda CharY,x
        clc
        adc #160
        ldy Quest
        beq .keepY
        sta Temp
        lda #160
        sec
        sbc Temp
        sec
        sbc HeightTbl,x
.keepY:
        sta CharDrawY,x
        dex
        bpl .dy
        rts

PlayExtras:
        SUBROUTINE
        lda TimedFlag           ; endless: the digits count levels,
        bne .clock              ; not seconds
        inc TFrm                ; story: the run clock
        lda TFrm
        cmp #60
        bcc .clock
        lda #0
        sta TFrm
        jsr IncDigits
.clock:

        jsr DrawPos            ; kernel draw positions, for this frame

        lda SWCHB               ; timed if left difficulty A, or
        and #$40                ; playing the endless game
        bne .timed
        lda TimedFlag
        bne .timed
        lda #0
        beq .setT
.timed:
        lda #1
.setT:
        sta Temp

        ; THE TUNE, channel 1 (decision #16, amended 2026-11-25). One
        ; struck note per step from the table in tune.inc: TEMPO and
        ; STRIKE there say how long a step is and how many frames of it
        ; a note is loud. A byte with its top bit set is a rest.
        ; TuneStep counts steps: an 8-bit frame counter shifted right
        ; five times only counts to seven, which was all the old
        ; four-note drone ever needed, and the tune has 32. HURRY
        ; doubles the frame counter while the clock is low, so the tune
        ; plays twice as fast: the signal the drone used to give. When
        ; the music runs, run with it. DoneLogic releases channel 1 for
        ; the completion beat.
        lda #12
        sta AUDC1
        lda FrameCtr
        ldx Temp
        IF HURRY
        beq .calm
        ldy TimerSec
        cpy #16
        bcs .calm
        asl
        ENDIF
.calm:
        and #15                 ; 0 on the first frame of a step
        tax                     ; X = frames into the step
        bne .same
        inc TuneStep
.same:
        lda TuneStep
        and #31
        tay
        lda Tune,y
        bpl .note               ; top bit set: a rest
        lda #0
        beq .setv               ; (zero is loaded, so BEQ always taken)
.note:
        sta AUDF1
        cpx #STRIKE
        lda #5
        bcc .setv
        lda #2
.setv:
        sta AUDV1

        lda #0
        sta COLUBK
        lda Temp
        beq .noTimer
        dec TimerFrm
        bne .creep
        lda #60
        sta TimerFrm
        dec TimerSec
        bne .creep
        lda TimedFlag
        beq .again
        jsr EnterWin            ; endless: the run ends here
        rts
.again:
        jsr LoadLevel           ; time's up — the level starts over
        rts
.creep:
        lda TimerSec
        cmp #16
        bcs .noTimer
        lda FrameCtr            ; PULSE the red, don't hold it: 16
        and #$10                ; frames on, 16 off (~1.9 Hz, under the
        bne .noTimer            ; 3-per-second photosensitivity limit;
                                ; bit 3 would be 7.5 Hz and unsafe).
                                ; A held tint parks the background on
                                ; Stella's exact luma twice during the
                                ; sweep — she is hue $3, the tint hue
                                ; $4, one step apart and therefore the
                                ; same thing to red/green colour vision
                                ; — and she vanishes for about a second
                                ; each time, in the mode least able to
                                ; afford it. A pulse cannot do that,
                                ; and flashing reads as MORE urgent
                                ; than a wash, not less.
        lda #16
        sec
        sbc TimerSec
        ora #$40
        sta COLUBK              ; red creeps in as time runs out
.noTimer:

        ; HOME LAMPS (decision #27, colour-blind-safe goal feedback):
        ; a held goal shows steady; a vacant one blinks — FAST if it
        ; belongs to the character you're controlling, slow otherwise.
        ; The blinking is the to-do list; the fast blink answers
        ; "which one is mine?" with no colour needed.
        ldx CharCount
        dex
.lamp:
        lda GoalDone,x          ; held: steady
        bne .steady
        cpx Active              ; vacant: blink
        beq .fast
        lda FrameCtr
        and #$40                ; slow: still to do (0.47 Hz)
        jmp .test
.fast:
        lda FrameCtr
        and #$10                ; fast: this one is yours (1.88 Hz —
                                ; was 3.75, over the 3-per-second
                                ; photosensitivity limit)
.test:
        bne .steady
        lda #HIDE_Y             ; off-phase
        sta GoalDY,x
        jmp .lnext
.steady:
        lda GoalY,x
        jsr FlipG
        sta GoalDY,x
.lnext:
        dex
        bpl .lamp
        rts

; ---------------------------------------------------------------
; PositionSprites: players and goal missiles, during vblank.
; ---------------------------------------------------------------

PositionSprites:
        SUBROUTINE
        lda CharX               ; The TIA draws a player 3 pixels right
        sec                     ; of where SetHorizPos is asked, a
        sbc #3                  ; double-width one 4, and a missile 2.
        ldx #0                  ; Until decision #68 nothing allowed for
        jsr SetHorizPos         ; it, and everyone was drawn that far
        lda CharX+1             ; right of where they stood
        sec
        sbc #4
        ldx #1
        jsr SetHorizPos
        lda GoalX
        ldx #2
        jsr MisPos
        lda GoalX+1
        ldx #3
        jsr MisPos
        sta WSYNC
        sta HMOVE
        ldx #6                  ; HMCLR must wait 24+ cycles
.wait:
        dex
        bne .wait
        sta HMCLR
        rts

; MisPos: a missile, 2 pixels left. A home at the left wall comes
; round from the right edge. Falls into SetHorizPos.
MisPos:
        sec
        sbc #2
        bcs SetHorizPos
        adc #160
; A = x pixel (0-159), X = object (0=P0 1=P1 2=M0 3=M1)
SetHorizPos:
        SUBROUTINE
        sta WSYNC
        sec
.div:
        sbc #15
        bcs .div
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0,x
        sta RESP0,x
        rts

; ---------------------------------------------------------------
; GameKernel: 96 double-lines. Line 1 of each pair handles the
; playfield band switch (inside hblank) and goal marker 0; line 2
; draws both characters and goal marker 1.
;
; X RUNS 160 AHEAD. It counts 160 to 255 and wraps to 0 on the 96th
; du, which is how the loop ends, and its low three bits say where a
; du sits in its band. Line 2's tail adds one and branches on them:
; 0, the next du opens a band; 7, this is a band's last du. The plain
; line reads what the tail left in A. So X can be compared against
; them, CharDrawY and GoalDY are stored 160 high too (PlayExtras and
; FlipG add it). HIDE_Y needs no bias: it is out of range either way.
;
; THE SKY IS DIM (decision #36). A band line writes its colour from
; BandColr before its bytes, in the hblank the band countdown used
; to spend, so colour and pattern change on the same scanline.
;
; THE BUDGET is 73 cycles of code from one WSYNC to the next. The
; lines use 70 (line 2 with everything visible, 71 at a band edge),
; 70 (a band's last du), 64 (a band's first), 39 (any other).
; `make headless` measures every line of every screen.
; ---------------------------------------------------------------

GameKernel:
        SUBROUTINE
        ldx #160                ; 160 + du: 0 again after du 95
        ldy Band0               ; quest 2 walks the bands backwards
        lda (PF0Ptr),y          ; band 0 goes into the prefetch bytes:
        sta PFn0                ; du 0 opens a band like any other,
        lda (PF1Ptr),y          ; and the band line below draws it
        sta PFn1
        lda (PF2Ptr),y
        sta PFn2
        ; NO pre-loop prefetch of band 1. Y stays on band 0, and the
        ; loop does every fetch: the prefetch at du 7 pulls band 1,
        ; the band line at du 8 stores it. Priming PFn* with band 1
        ; here as well looked harmless but was not — du 7's prefetch
        ; OVERWROTE it with band 2 before du 8's line could consume
        ; it, so band 1 was never drawn and every band after it
        ; appeared 8 du early. The last 8 du then fell off the end of
        ; the 12-byte arrays and drew band "12": PF2Ptr[12] is the
        ; record's first collision-box TOP (88 = $58), so the bottom
        ; of every screen wore four ghost blocks in the shape of a
        ; number. The leftovers also bled into the next frame's first
        ; line (see Overscan).
.band:                          ; ---- line 1 of a band's first du
        sta WSYNC
        lda BandColr,y          ; @4, in hblank
        sta COLUPF
        lda PFn0                ; the fix for the ground tear: these
        sta PF0                 ; stores land @15/@22/@29, all before
        lda PFn1                ; their register's display window —
        sta PF1                 ; the old indexed loads landed mid-
        lda PFn2                ; line and drew one ragged scanline
        sta PF2                 ; per band edge
        jsr .marker0
        jmp .line2
.prefetch:                      ; ---- line 1 of a band's last du
        jsr .marker0            ; M0 at its usual cycle, then pull the
        tya                     ; next band's bytes into RAM (Y rests
        clc                     ; on the next band; the band line
        adc BandStep            ; only stores)
        tay
        lda (PF0Ptr),y
        sta PFn0
        lda (PF1Ptr),y
        sta PFn1
        lda (PF2Ptr),y
        sta PFn2
.line2:
        sta WSYNC               ; ---- line 2
        txa                     ; Stella
        sec
        sbc CharDrawY
        cmp #STELLA_H
        bcs .np0
        lda #$FF
        bne .sp0
.np0:
        lda #0
.sp0:
        sta GRP0
        txa                     ; Alex
        sec
        sbc CharDrawY+1
        cmp #ALEX_H
        bcs .np1
        lda #$FF
        bne .sp1
.np1:
        lda #0
.sp1:
        sta GRP1
        txa                     ; goal marker 1 (missile 1)
        sec
        sbc GoalDY+1
        cmp #GOAL_D
        bcs .nm1
        lda #2
        bne .sm1
.nm1:
        lda #0
.sm1:
        sta ENAM1
        inx
        beq .kdone              ; X wrapped: 96 dus are drawn
        txa
        and #7
        beq .band               ; the next du opens a band; anything
                                ; else falls into its line 1
.plain:                         ; ---- line 1 of any other du
        sta WSYNC
        cmp #7                  ; A = du and 7, from the tail above
        beq .prefetch
        jsr .marker0
        jmp .line2
.kdone:
        rts

.marker0:
        txa                     ; goal marker 0 (missile 0)
        sec
        sbc GoalDY
        cmp #GOAL_D
        bcs .nm0
        lda #2
        bne .sm0
.nm0:
        lda #0
.sm0:
        sta ENAM0
        rts

; ---------------------------------------------------------------
; TitleKernel: asymmetric 40-bit playfield spelling STELLA, with the
; game's one word set small beneath it (decision #28's title system).
; Line 1 rewrites all six PF bytes at fixed cycles; line 2 works
; out which logo row the next pair falls in (row 7 = blank).
;
; Five zones, 40+112+8+12+20 = 192 scanlines — the SAME proportions
; Game 2's title uses, so the mark sits in the same place on screen in
; both games. Only the backdrop differs, and that is the point: Game 1
; is a black void (4K, existence), Game 2 a dusk gradient sky. The mark
; never changes; the world behind it does.
; ---------------------------------------------------------------

TitleKernel:
        SUBROUTINE
        lda #0
        sta PF0
        sta PF1
        sta PF2
        ldx #39                 ; the void above the mark (one line less
        jsr BlankLines          ; than forty: a line below runs long)
        ldy #0                  ; seven logo rows, 8 du each
        lda #8
        sta BandLine
        ldx #56
.tloop:
        sta WSYNC               ; ---- line 1: cycle-anchored writes
        lda LogoColr,y          ; per-row rainbow
        sta COLUPF              ; @7
        lda LogoPF0L,y
        sta PF0                 ; @15
        lda LogoPF1L,y
        sta PF1                 ; @22
        lda LogoPF2L,y
        sta PF2                 ; @29
        nop
        nop
        nop
        lda LogoPF0R,y
        sta PF0                 ; @42
        lda LogoPF1R,y
        sta PF1                 ; @49
        nop
        lda LogoPF2R,y
        sta PF2                 ; @58
        sta WSYNC               ; ---- line 2: the same six writes —
        lda LogoPF0L,y          ; asymmetric playfields need feeding
        sta PF0                 ; every single scanline
        lda LogoPF1L,y
        sta PF1
        lda LogoPF2L,y
        sta PF2
        nop
        nop
        nop
        lda LogoPF0R,y
        sta PF0
        lda LogoPF1R,y
        sta PF1
        nop
        lda LogoPF2R,y
        sta PF2
        dec BandLine
        bne .hold
        lda #8
        sta BandLine
        iny
.hold:
        dex
        bne .tloop
        lda #0                  ; clear the playfield below the logo
        sta PF0
        sta PF1
        sta PF2
        ldx #8                  ; a beat between the mark and the word
        jsr BlankLines
        ; --- the game's word, small and white: 12 scanlines ---------
        lda #COL_TEXT|1         ; white — the narration voice's colour,
        sec                     ; because this is the narrator naming it
        sbc AloneFade           ; — dimming once the stranger is met
        and #$0E
        beq .noWord
        sta COLUPF
        ldy #0                  ; rows 0-5 of story screen 5
.sub:
        ldx #2                  ; each row is a double-line, and an
.subline:                       ; asymmetric playfield must be re-fed
        sta WSYNC               ; on EVERY scanline or the right half
        lda (TPtr),y            ; bleeds into the left on the next one.
        sta PF0                 ; @8   The story kernel open-codes both
        lda (TPtr+2),y          ; lines because it does per-line row
        sta PF1                 ; @16  bookkeeping between them; this
        lda (TPtr+4),y          ; one has none, so it loops instead —
        sta PF2                 ; @24  the dex/bne land at ~52, well
        lda (TPtr+6),y          ; clear of the next WSYNC.
        sta PF0                 ; @32
        lda (TPtr+8),y
        sta PF1                 ; @40
        nop
        lda (TPtr+10),y
        sta PF2                 ; @50
        dex
        bne .subline
        iny
        cpy #6
        bne .sub
        ldx #20                 ; row 5 of a one-row screen is the
        jsr BlankLines          ; blank separator, so the playfield is
        rts                     ; already clear — no clear needed here
.noWord:
        ldx #12+20              ; the word's twelve lines, then the same
        jmp BlankLines          ; twenty: a frame the same height

; ---------------------------------------------------------------
; WinKernel: the epilogue. A void, the run time in the classic
; 48-pixel six-glyph display (three close-spaced copies of each
; player, VDEL-cascaded), and below it a small blue square.
; 30 + 14 + 76 + 8 + 64 = 192 scanlines.
; ---------------------------------------------------------------

WinKernel:
        SUBROUTINE
        lda #0
        sta PF0
        sta PF1
        sta PF2
        sta GRP0
        sta GRP1
        sta ENAM0
        sta ENAM1
        ldx #30
        jsr BlankLines
        jsr DigitBlock          ; the run time, in white
        ldx #76
        jsr BlankLines
        lda #$30                ; single 8px missile — the digits'
        sta NUSIZ1              ; three-copy mode was tripling him
        lda SqCol               ; the stranger
        sta COLUP1
        lda #2
        sta ENAM1
        ldx #8
        jsr BlankLines
        lda #0
        sta ENAM1
        ldx #63                 ; (a line less than the header's sum: the
        jsr BlankLines          ; digits' block runs a line over)
        rts

; BlankLines: X = how many scanlines of nothing
BlankLines:
        SUBROUTINE
.b:
        sta WSYNC
        dex
        bne .b
        rts

; ---------------------------------------------------------------
; DigitBlock: fourteen scanlines of six-glyph 48px sprite text
; (VDEL cascade, three close copies per player), rows from the
; TPtr glyph pointers. Used by the epilogue clock and the title
; caption.
; ---------------------------------------------------------------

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
        sta GRP0
        sta GRP1
        rts

; ---------------------------------------------------------------
; StoryKernel: narration text on the asymmetric playfield. Line 1
; of each pair rewrites all six PF bytes at fixed cycles from the
; generated plane data; line 2 picks the next row index (TextEnd
; is a blank byte, used for every non-text line).
; ---------------------------------------------------------------

StoryKernel:
        SUBROUTINE
        ldx #0
        ldy TextEnd             ; blank row until the text block starts
.sloop:
        sta WSYNC               ; ---- line 1: cycle-anchored writes
        lda (TPtr),y
        sta PF0                 ; @8
        lda (TPtr+2),y
        sta PF1                 ; @16
        lda (TPtr+4),y
        sta PF2                 ; @24
        lda (TPtr+6),y
        sta PF0                 ; @32
        lda (TPtr+8),y
        sta PF1                 ; @40
        nop
        lda (TPtr+10),y
        sta PF2                 ; @50
        sta WSYNC               ; ---- line 2: the same six writes —
        lda (TPtr),y            ; an asymmetric playfield must be
        sta PF0                 ; re-fed on EVERY scanline or the
        lda (TPtr+2),y          ; right-half values bleed into the
        sta PF1                 ; left half of alternate lines
        lda (TPtr+4),y
        sta PF2
        lda (TPtr+6),y
        sta PF0
        lda (TPtr+8),y
        sta PF1
        nop
        lda (TPtr+10),y
        sta PF2
        inx
        cpx TextTop
        bne .noStart
        ldy #$FF                ; so the iny below lands on row 0.
        bne .hold               ; This line was the one line in the ROM
.noStart:                       ; at its full 76 cycles; the branch
        cpy TextEnd
        beq .hold               ; stay on the blank row
        iny
.hold:
        cpx #SCREEN_DU-1        ; one du less than the screen: two of
        bne .sloop              ; its lines run long, each a line more
        rts

; Per-band playfield colour, in record order (band 0 at the top), so
; it reads the same forwards and backwards. The top three bands are
; the sky, dim; the rest are the world. check_levels.py fails the
; build if a body could ever stand in a band this table dims.
BandColr:   .byte COL_SKY,COL_SKY,COL_SKY
            .byte COL_PF,COL_PF,COL_PF,COL_PF,COL_PF,COL_PF,COL_PF,COL_PF,COL_PF

; ---------------------------------------------------------------
; Character data (index 0 = Stella, 1 = Alex)
; ---------------------------------------------------------------

HeightTbl:  .byte STELLA_H, ALEX_H
WidthTbl:   .byte 8, 16
SpeedTbl:   .byte 1, 2              ; Stella slow, Alex fast
MaxXTbl:    .byte 156-8, 156-16
JumpHiTbl:  .byte $FD, $FE          ; Stella -2.875 du/fr, Alex -1.9375
JumpLoTbl:  .byte $20, $10          ; Stella clears 16 du (24 needs Alex's
                                    ; back); Alex clears 10 — enough to
                                    ; board Stella's head (9) but nowhere
                                    ; near the 16 du ledges
; SERIES PALETTE (decision #27) — the SAME bytes as Game 2's, which is
; the point: a character keeps its colour across the boxed set. Stella
; is hue $3 (the red design-document.md specifies as $30), Alex hue $C.
; Both tables are indexed by ACTIVE, not by character, so each entry is
; "this character's colour while THAT one is being controlled":
;   active Stella -> Stella $38 (luma 8), Alex $CC (C)
;   active Alex   -> Stella $36 (luma 6), Alex $CE (E)
; Alex is brighter than Stella in both, so brightness alone tells them
; apart with no colour vision at all; the goal missiles take COLUP0 /
; COLUP1, so the home lamps inherit it for free. Game 2 adds Marcus
; below Stella on the same ladder — Game 1 simply has no bottom tier,
; because it has no Marcus.
ColP0Tbl:   .byte $38, $36          ; Stella red, brighter when active
ColP1Tbl:   .byte $CC, $CE          ; Alex green, brighter when active

; 8x7 digit glyphs for the epilogue clock, rows stored BOTTOM-UP
; (the win kernel walks its row counter 6 -> 0). Glyph 10 = blank.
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
        .byte $18,$00,$18,$0C,$06,$66,$3C   ; 11: ?

        include "tune.inc"

LvlStory:   .byte 0,1,2,$FF,$FF,3,$FF,$FF,$FF,$FF ; narration screens

; ---------------------------------------------------------------
; Title logo: "STELLA", 5x7 font on the 40-column playfield.
; Row 7 is blank (used for all non-logo lines).
; ---------------------------------------------------------------

; The seven logo rows (blank padding now lives in the kernel's
; section loops). 8-byte tables can't cross a page.
        ALIGN 8
LogoPF0L:   .byte $80,$40,$40,$80,$00,$40,$80
            ds 1
LogoPF1L:   .byte $CF,$22,$02,$C2,$22,$22,$C2
            ds 1
LogoPF2L:   .byte $7D,$04,$04,$3C,$04,$04,$7C
            ds 1
LogoPF0R:   .byte $10,$10,$10,$10,$10,$10,$F0
            ds 1
LogoPF1R:   .byte $20,$20,$20,$20,$20,$20,$BE
            ds 1
LogoPF2R:   .byte $0E,$11,$11,$1F,$11,$11,$11
            ds 1
; Per-row logo shading — the neutral ramp, brightest through the middle
; rows, which is the rainbow's per-row banding transposed into the
; channel every player can see. The Atari rainbow itself is NOT spent
; here: under #27's colour-means-agency rule a rainbow mark is colour
; used as decoration, the exact habit the rule breaks. It arrives in
; Game 4, when the world gains colour — the mark changes exactly once,
; at the end (decision #28).
LogoColr:   .byte $08,$0A,$0C,$0E,$0C,$0A,$08

; ---------------------------------------------------------------
; Levels. Bands are 16 scanlines; the playfield is mirrored.
; Walls: PF0 $10 (4px each side). Ground: band 11, solid.
; ---------------------------------------------------------------

LvlPtrLo:   .byte <Level1, <Level2, <Level3, <Level4, <Level5
            .byte <Level6, <Level7, <Level8, <Level9, <Level10
LvlPtrHi:   .byte >Level1, >Level2, >Level3, >Level4, >Level5
            .byte >Level6, >Level7, >Level8, >Level9, >Level10

; --- Level 1 "Awakening": Stella alone; jump onto the block. The
;     primary light sits on the low step. The alternate used to sit
;     on the ground far right - a first level with no jump in it,
;     half of the time - so the block grew a column and the
;     alternate light sits on top of that: 24 du, one jump short
;     from the ground, so the step has to be used as a step -------
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     ..###........#######
;     ..#.#........#.....#
;     ..###........#######
Level1:
        .byte $D0,$50,$D0,$10,$10,$10,$10,$10,$10,$10,$10,$F0
        .byte $80,$80,$80,$00,$00,$00,$00,$00,$00,$00,$00,$FF
        .byte $FE,$82,$FE,$00,$00,$00,$00,$00,$C0,$C0,$FC,$FF
        .byte 88, 64, 80, 80, $FF,$FF     ; box tops
        .byte 96, 88, 88, 88, $FF,$FF     ; box bottoms
        .byte 0,  72, 56, 88, 0,  0      ; box left
        .byte 160,88, 72, 104,0,  0      ; box right
        .byte 1                           ; Stella only
        .byte 20, 88-STELLA_H             ; Stella start
        .byte 80, 85                      ; (Alex unused)
        .byte 56, 77                      ; Stella's goal: on the low step
        .byte 80, $FF                     ; (no second goal)
        .byte 76, 61, 80,85               ; alt: the column top

; --- Level 2 "Exploration": climb wide ledges to the high perch.
;     Far above, out of any reach, hang structures she can only
;     look at — there had to be more --------------------------- --
;     The two far-off blocks that used to hang at du 16-24 are the
;     hanging windows now (decision #36): same idea, more of it.
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     ....####....######..
;     ....#..#....#....#..
;     ....####....######..
Level2:
        .byte $10,$10,$10,$10,$10,$10,$10,$30,$10,$10,$10,$F0
        .byte $F0,$90,$F0,$00,$00,$00,$00,$00,$00,$1F,$00,$FF
        .byte $3F,$21,$3F,$00,$00,$00,$00,$00,$00,$00,$00,$FF
        .byte 88, 72, 72, 56, 56, $FF
        .byte 96, 80, 80, 64, 64, $FF     ; rc2.1: solid, full band
        .byte 0,  28, 112,0,  152,0
        .byte 160,48, 132,8,  160,0
        .byte 1
        .byte 74, 88-STELLA_H
        .byte 80, 85
        .byte 0,  53                      ; goal on the left perch
        .byte 80, $FF
        .byte 152,53, 80,85               ; alt: the right perch

; --- Level 3 "Discovery": Alex appears; only he fits under the
;     pillar (8 du gap; Stella is 9 du tall). His goal sits on a
;     corner step: jump at the far wall and it catches you.
;     REDRAWN (decision #35): the shelf is a shelf on BOTH sides of
;     the pillar. It used to be solid on the left and a drawn ghost
;     on the right, the low block was solid on the right and a ghost
;     on the left, and Stella woke a double-line inside the shelf and
;     the pillar at once - her first press pushed her through one of
;     them, and that push was the level's only solution --------
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     ..###...####...#####
;     ..#.#...#..#...#...#
;     ..###...####...#####
Level3:
        .byte $D0,$50,$D0,$10,$10,$10,$10,$10,$10,$10,$70,$F0
        .byte $8F,$89,$8F,$00,$00,$00,$00,$00,$00,$03,$00,$FF
        .byte $F8,$88,$F8,$00,$00,$E0,$E0,$E0,$E0,$EF,$00,$FF
        .byte 88,40,80,80,72,72               ; box tops
        .byte 96,80,88,88,80,80               ; box bottoms
        .byte 0,68,4,148,40,96                ; box lefts
        .byte 160,92,12,156,64,120            ; box rights (excl)
        .byte 2
        .byte 20, 88-STELLA_H                ; Stella start: clear of the shelf
        .byte 30, 88-ALEX_H
        .byte 48,69                      ; Stella: the left shelf
        .byte 146,77                     ; Alex: the far corner step
        .byte 40, 69, 112,69  ; REMIX (upside down): Alex up on the far shelf, a climb from his corner step

; --- Level 4 "Connection": Stella climbs to her high ledge while
;     Alex slips under the pillar to his corner step. REDESIGNED:
;     Alex's home sat on the floor in both variants (decision #33's
;     open item), so his half of the split route led nowhere. The
;     wall perches are gone; each side of the pillar is now the same
;     two-part lesson - a corner step anyone can reach, and a 16 du
;     climb from it only Stella can make. His home is the step,
;     hers is the ledge above it ---------------------------------
;     The pillar reaches du 32 now (decision #36). At 40 its top was
;     exactly one of Alex's-head boosts from the ledge, so a shape could
;     stand on it, and no sky at all was allowed in this room.
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     .#####..###....#####
;     .#...#..#.#....#...#
;     .#####..###....#####
Level4:
        .byte $F0,$30,$F0,$10,$10,$10,$10,$10,$10,$10,$F0,$F0
        .byte $CE,$4A,$CE,$00,$00,$00,$00,$00,$0F,$00,$80,$FF
        .byte $F8,$88,$F8,$00,$E0,$E0,$E0,$E0,$E0,$E0,$00,$FF
        .byte 88, 32, 64, 64, 80, 80      ; box tops
        .byte 96, 80, 72, 72, 88, 88      ; box bottoms
        .byte 0,  68, 32, 112,4,  140     ; box lefts
        .byte 160,92, 48, 128,20, 156     ; box rights (excl)
        .byte 2
        .byte 20, 88-STELLA_H
        .byte 30, 88-ALEX_H
        .byte 32, 61                      ; Stella: the left high ledge
        .byte 144,77                      ; Alex: the right corner step
        .byte 12, 77, 40, 61  ; REMIX (upside down): roles swapped: Stella on the corner step, Alex on her ledge, off her head

; --- Level 5 "Ascent": the highest place in the game. A floating
;     stair of four slabs, each centred (so each is ONE box) and each
;     a 16 du step - one jump, for Stella alone: base, 2nd, 3rd, top,
;     from du 72 up to du 24. Her light is on the top slab. Alex's is
;     on the base: 16 du, one Alex too high for his own jump, so he
;     rides her head onto it and then walks the length of it. (The
;     base floats 8 du above the ground, so he can still slip under
;     the stair to change sides.)
;     REDRAWN TWICE (decision #35, then #36). The first redraw fixed
;     drawn-but-not-solid wall blocks and a "solution" that stood Alex
;     inside a ledge. No scenery in this room: a shape can get into
;     every band of it.
Level5:
        .byte $10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$F0
        .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$03,$00,$FF
        .byte $00,$00,$00,$80,$00,$E0,$00,$FC,$00,$FF,$00,$FF
        .byte 88, 24, 40, 56, 72, $FF     ; box tops
        .byte 96, 32, 48, 64, 80, $FF     ; box bottoms
        .byte 0,  76, 68, 56, 40, 0       ; box lefts
        .byte 160,84, 92, 104,120,0       ; box rights (excl)
        .byte 2
        .byte 12, 88-STELLA_H             ; both wake on the ground, clear
        .byte 20, 88-ALEX_H               ; of the base slab's side
        .byte 76, 21                      ; Stella: the top slab (24) - a
                                          ; 16 du step from the third, alone
        .byte 100,69                     ; Alex: the base slab (72). He rises
                                          ; 10 against its 16: he needs her
                                          ; head, from the ground beside it
        .byte 84, 37, 76, 21  ; REMIX (upside down): Alex on the top slab, Stella one below: a leapfrog all the way up

; --- Level 6 "Boost": the ledges are beyond Alex's jump — he has
;     to leap from Stella's head. Under place-and-hold the order is
;     not a rule, it just falls out: Stella has to still be standing
;     there to be jumped from, so she settles onto her own goal last.
;     The fourth ledge (decision #35) is the mirror of the right-hand
;     one: it was drawn and not there, a slab a shape could stand in -
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     ...#####.....#####..
;     ...#...#.....#...#..
;     ...#####.....#####..
Level6:
        .byte $90,$90,$90,$10,$10,$10,$10,$10,$10,$10,$10,$F0
        .byte $F0,$10,$F0,$00,$00,$00,$00,$00,$00,$F3,$00,$FF
        .byte $3E,$22,$3E,$00,$00,$00,$00,$00,$00,$00,$00,$FF
        .byte 88, 72, 72, 72, 72, $FF        ; box tops
        .byte 96, 80, 80, 80, 80, $FF        ; box bottoms
        .byte 0,  112,40, 128,16, 0          ; box lefts
        .byte 160,120,48, 144,32, 0          ; box rights (excl)
        .byte 2
        .byte 80, 88-STELLA_H
        .byte 60, 88-ALEX_H
        .byte 40,69                      ; Stella: ON the du-72 step at 40,
                                          ; not the floor at 20. She rises
                                          ; ~21 so this one is hers alone —
                                          ; she is still the stepstool for
                                          ; Alex, she just has somewhere to
                                          ; end up. The step at 128 is the
                                          ; alternate's mirror of it
        .byte 110,69                     ; Alex: the high right ledge
        .byte 136,69, 24, 69  ; REMIX (upside down): the outer ledges, one each side

; --- Level 7 "Lift": the perch is above even Stella's jump — she
;     needs the extra height from Alex's back, so he is the one who
;     goes home last ------------------------------------------------
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     ...####......#####..
;     ...#..#......#...#..
;     ...#..#......#...#..
Level7:
        .byte $90,$90,$90,$10,$10,$10,$10,$10,$10,$10,$10,$F0
        .byte $E0,$20,$20,$00,$00,$00,$00,$00,$03,$00,$78,$FF
        .byte $3E,$22,$22,$00,$00,$00,$00,$00,$00,$00,$00,$FF
        .byte 88, 64, 64, 80, 80, $FF        ; box tops
        .byte 96, 72, 72, 88, 88, $FF    ; box bottoms (rc2: perches solid)
        .byte 0,  112,40, 20, 124,0      ; box lefts
        .byte 160,120,48, 36, 140,0      ; box rights (excl)
        .byte 2
        .byte 60, 88-STELLA_H
        .byte 80, 88-ALEX_H
        .byte 112,61                     ; Stella: the high right perch
                                          ; (rc2: flush on the perch —
                                          ; no more mid-air solo grab)
        .byte 24,77                      ; Alex: ON the new step (80).
                                          ; His home was the floor at 20,
                                          ; which made "he is the one who
                                          ; goes home last" — the level's
                                          ; own note — mean nothing: last
                                          ; to a floor you walk to. 8du is
                                          ; all he rises, so this is his
                                          ; alone; the puzzle is hers.
        .byte 132,77, 40, 61  ; REMIX (upside down): a relay: Stella reaches a corner step only by stepping off a perch, and Alex flies off her head across the room to the far perch

; --- Level 8 "Patience": Stella's perch needs Alex's back before
;     he goes on to his own goal beyond the pillar.
;     REDRAWN (decision #35): Alex's step stood just beyond the
;     pillar, and the mirror drew it a second time beside the left
;     perch, where it was not solid. Making it solid would have
;     handed Stella a staircase to her perch and ended the level's
;     puzzle, so the steps are corner steps now, and the perches sit
;     a double-line nearer the pillar. A shape can stand on a ledge
;     with ONE pixel of overlap, so the step's last pixel is where
;     her longest jump is measured from: it falls 6px short --------
;     The pillar reaches du 32 now, for the reason in level 4.
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     ..###..#.....###....
;     ..#.#..#.....#.#....
;     ..###........###....
Level8:
        .byte $D0,$50,$D0,$10,$10,$10,$10,$10,$10,$10,$F0,$F0
        .byte $90,$90,$80,$00,$00,$00,$00,$00,$00,$00,$00,$FF
        .byte $0E,$0A,$0E,$00,$E0,$E0,$E0,$E0,$EC,$E0,$00,$FF
        .byte 88, 32, 64, 64, 80, 80      ; box tops
        .byte 96, 80, 72, 72, 88, 88      ; box bottoms
        .byte 0,  68, 56, 96, 4,  144     ; box lefts
        .byte 160,92, 64, 104,16, 156     ; box rights (excl)
        .byte 2
        .byte 30, 88-STELLA_H
        .byte 50, 88-ALEX_H
        .byte 56, 61                      ; Stella: the left perch, lifted
                                          ; from Alex's back, flush on it
        .byte 148,77                      ; Alex: the right corner step
                                          ; (80). He rises 10, so the 8 du
                                          ; is his own — once he is under
                                          ; the pillar, which only he fits
        .byte 8,  77, 56, 61  ; REMIX (upside down): roles swapped: Stella on the corner step, Alex up on her perch

; --- Level 9 "Steps": a RELAY. Each one's home can only be reached
;     from where the other one ends up. Alex's home is the beam
;     (16 du: he rides Stella's head up to it). Stella's home is the
;     perch at the end of the beam, 24 du up - one Alex too high
;     from the beam alone - so he has to be standing home before she
;     can climb on him and finish. Nothing else in the room stands
;     higher than the beam, so there is no other way up. Neither
;     can do without the other. Nothing is locked; this is just the
;     only way. (A taller tower was tried first: from its top Stella
;     could reach the perch alone, and the level was no relay.)
;     SKY: far off, and out of reach by construction - the checker
;     fails the build if a body could ever enter these bands. The left
;     half in 4-px columns (mirrored), one row per band from the top:
;     .#..#..#..#..#..#..#
Level9:
        .byte $30,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$F0
        .byte $92,$00,$00,$00,$00,$00,$0F,$00,$00,$00,$00,$FF
        .byte $92,$00,$00,$00,$00,$00,$00,$00,$00,$F8,$00,$FF
        .byte 88, 72, 48, 48, $FF,$FF     ; box tops
        .byte 96, 80, 56, 56, $FF,$FF     ; box bottoms
        .byte 0,  60, 32, 112,0,  0       ; box lefts
        .byte 160,100,48, 128,0,  0       ; box rights (excl)
        .byte 2
        .byte 10, 88-STELLA_H
        .byte 20, 88-ALEX_H
        .byte 120,45                     ; Stella: the right perch
        .byte 88, 69                     ; Alex: the right end of the beam
        .byte 120,45, 60, 69  ; REMIX (upside down): Alex at the other end of the beam: Stella crosses on his head

; --- Level 10 "The Exit": a relay to the top of the world. Alex's
;     home is the tower top (du 56): two of Stella's heads, one from
;     the ground to a low step and one from the step, because he rises
;     16 du a lift and the tower is 32 above the floor. Stella's is
;     the cap above it (du 32), 24 du up from the tower top - one
;     Alex too high from the tower alone - so he has to be standing
;     home before she can climb on him and finish. Neither can do
;     without the other, and she crosses OVER the tower while he can
;     still go UNDER it.
;     REDRAWN TWICE (decision #35, then #36). The first redraw made
;     the room symmetric (#33's version drew a second tower, shelf and
;     step that were not there) and moved the homes to the far wall;
;     this one takes them up instead of across, and there is no room
;     for scenery: a shape can get into every band of it.
Level10:
        .byte $10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$F0
        .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$07,$00,$FF
        .byte $00,$00,$00,$00,$80,$00,$00,$F0,$F0,$F1,$00,$FF
        .byte 88, 32, 56, 72, 72, $FF     ; box tops
        .byte 96, 40, 80, 80, 80, $FF     ; box bottoms
        .byte 0,  76, 64, 36, 108,0       ; box lefts
        .byte 160,84, 96, 52, 124,0       ; box rights (excl)
        .byte 2
        .byte 8,  88-STELLA_H
        .byte 20, 88-ALEX_H
        .byte 76, 29                      ; Stella: the cap (32)
        .byte 88, 53                      ; Alex: the tower top (56)
        .byte 76, 29, 116,69  ; REMIX (upside down): Alex's home is the low step: he has to come down after lifting her

; ---------------------------------------------------------------
; Narration text (generated by tools/gentext.py)
; ---------------------------------------------------------------

        include "text.inc"

; ---------------------------------------------------------------
; Vectors
; ---------------------------------------------------------------

        ORG $FFFA
        .word Reset             ; NMI (unused on the 2600)
        .word Reset             ; RESET
        .word Reset             ; IRQ (unused)
