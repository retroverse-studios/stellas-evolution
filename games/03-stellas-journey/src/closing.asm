; ---------------------------------------------------------------
; THE CLOSING SCREEN (decisions #76 and #91), in bank 7 after the
; choices. The score, as Games 1 and 2 have it: six glyphs of 48-pixel
; sprite text. The story shows its time, "  312 ", the endless game
; the stages it finished and its time, "14 312", on ember. After a
; beat, fire is the title again; RESET is too.
;
; The story's also has what comes next:
;   the static, falling: the specks the cast has dodged all game,
;     every one falling the same way, slowly, a line at the static's
;     own rate (15 a second). Disorder has become weather. Game 4
;     opens on it.
;   a sliver of colour under the number, turquoise, brighter at the
;     bottom like a horizon: the first colour in the series that
;     belongs to nobody (#27), and Game 4's world. Game 1 ended on the
;     blue square, Game 2 on Flicker's dot.
;
; Bank 0's ScoreStart works the glyphs out and places the players once,
; and bank 0 draws the number (DigitBlock, by DigitTramp). The frame is
; bank 7's: bank 0's StoryTramp lands on Bank7Entry when StoryR is
; SCORE_PAGE, and it goes back to bank 0's FrameEnd (StoryHome), or to
; the title (ScoreHome, then bank 0's ScoreLeave).
; ---------------------------------------------------------------

Fall        = CY        ; how far the static has fallen, in lines
Cnt         = CYH       ; StaticLines: lines to the next row of specks
DIGITS_H    = 15        ; DigitBlock's lines
GAP_H       = 16        ; the static between the number and the sliver
SLIVER_H    = 8         ; the sliver's lines, and a line to clear it
SLIVER_PF   = $E0       ; PF2, mirrored: 24 pixels in the middle, as
                        ; wide as the story's three digits
REST_H      = SCORE_BOTTOM - GAP_H - SLIVER_H - 1

ScoreFrame:
        SUBROUTINE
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
        sta CTRLPF              ; the static's playfield, not mirrored
        lda #VB_TIM
        sta TIM64T
        jsr PlaceTramp          ; the number's players: bank 0's ScorePlace
        inc FrameCtr
        lda SWCHB               ; console RESET: the title
        lsr
        bcc .leave
        lda PanT                ; fire, after a beat
        beq .armed
        dec PanT
        bne .inputDone
.armed:
        lda INPT4
        bmi .release
        bit FirePrev
        bpl .inputDone
.leave:
        lda #1                  ; this is the score's last frame
        sta Hop2
        bne .inputDone
.release:
        lda #$80
        sta FirePrev
.inputDone:
        lda FrameCtr            ; the static falls a line every 4 frames
        and #3
        bne .still
        inc Fall                ; (up: a line shows the pattern's line
.still:                         ; above the one it showed)
        lda #CORRUPT_COL        ; the story's: black, the static gold
        ldx #0
        bit ModeR
        bpl .bg
        lda #EMBER              ; the endless game's: ember, the static
        tax                     ; drawn in it, so not at all
.bg:
        sta COLUPF
        stx COLUBK
.wv:
        bit TIMINT
        bpl .wv
        lda #0
        sta WSYNC
        sta VBLANK
        lda #1                  ; the static above the number
        ldx #SCORE_TOP
        jsr StaticLines
        jsr DigitTramp          ; the number: bank 0's DigitBlock
        lda Hop2
        beq .stay
        lda #2                  ; leaving: the rest of this frame goes
        sta VBLANK              ; dark, and bank 0 sets the title up in
        lda #LEAVE_TIM          ; it (ScoreLeave)
        sta TIM64T
        jmp ScoreHome
.stay:
        lda #1 + SCORE_TOP + DIGITS_H
        ldx #GAP_H
        jsr StaticLines
        bit ModeR               ; the sliver: the story's alone
        bmi .endless
        lda #1                  ; mirrored, so centred
        sta CTRLPF
        ldx #SLIVER_H - 1
.sliver:
        sta WSYNC
        lda SliverCol,x
        sta COLUPF
        lda #SLIVER_PF
        sta PF2
        dex
        bpl .sliver
        sta WSYNC
        lda #0
        sta PF2
        sta CTRLPF
        lda #CORRUPT_COL
        sta COLUPF
        ldx #REST_H
        bne .rest
.endless:
        ldx #SLIVER_H + 1 + REST_H
.rest:
        lda #193 - REST_H
        jsr StaticLines
        lda #2
        sta VBLANK
        lda #OS_TIM
        sta TIM64T
        jmp StoryHome           ; to bank 0's FrameEnd, and back

; StaticLines: X lines (2 or more) of the static falling, from screen
; line A. A row of specks every 4 lines, each 2 lines tall, and Fall
; moves them down: a screen line shows the pattern's line A - Fall, and
; rows start on its lines 3, 7, 11 and so on. A row's 6 playfield
; bytes come from Noise, a column each, drawn on both its lines (the
; playfield holds the right half's at a line's end). Noise has 64 rows,
; so the pattern repeats every 256 lines, more than a screen, and
; repeats them after, so that a row number need not wrap. The last
; line is always clear: a row there would end too late in its line
; for the caller's next WSYNC, and cost the frame a line. Cnt, after
; its dec: 2 and 1 clear, 0 a row's first line, $FF its second.
;   the stores: PF0 @15, PF1 @22, PF2 @29; PF0 @38, PF1 @45, PF2 @52
;   (a cycle later on a second line)
StaticLines:
        SUBROUTINE
        sec
        sbc Fall
        tay
        eor #$FF                ; lines to its next row, 1 to 4
        and #3
        sta Cnt
        inc Cnt
        tya
        lsr
        lsr
        tay                     ; that row
        dex                     ; (the last line is the clear one)
        bne .line
.blank:
        lda #0
        sta PF0                 ; @15
        sta PF1
        sta PF2
        dex
        beq .done
.line:
        sta WSYNC
        dec Cnt
        beq .draw               ; @8
        bpl .blank              ; @10
.draw:
        lda Noise,y
        sta PF0
        lda Noise+5,y
        sta PF1
        lda Noise+11,y
        sta PF2
        nop
        lda Noise+18,y
        sta PF0
        lda Noise+24,y
        sta PF1
        lda Noise+29,y
        sta PF2                 ; @53 at most
        lda Cnt
        bpl .same
        lda #3                  ; its second line: the next row
        sta Cnt
        iny
.same:
        dex
        bne .line               ; @69 at most
.done:
        sta WSYNC               ; the last line: clear, and back early
        lda #0                  ; enough that the caller's next line is
        sta PF0                 ; its own
        sta PF1
        sta PF2
        rts

; The sliver's colours, bottom line first: turquoise, hue A, no one's
SliverCol:  .byte $AA, $A8, $A8, $A6, $A6, $A4, $A4, $A2

; The static's specks, in one page: a page-crossing Noise,y costs a
; cycle and would push the stores off their pixels. (No ERR: the first
; pass's addresses are too big to judge; tools/check_journey.py fails
; the build instead.) If the page would end inside it, it starts on
; the next.
        IF >* != >(* + 29 + 63 + 22)
        ALIGN 256
        ENDIF
Noise:
        ; 64 rows, then the first 51 again
        .byte $20,$01,$08,$04,$00,$00,$00,$00,$00,$00,$00,$00,$40,$00,$04,$00
        .byte $00,$00,$03,$04,$10,$00,$00,$08,$00,$08,$40,$00,$00,$00,$00,$00
        .byte $00,$00,$00,$20,$00,$00,$00,$04,$00,$01,$00,$20,$01,$00,$00,$00
        .byte $80,$00,$00,$08,$00,$00,$80,$00,$00,$00,$02,$00,$20,$01,$00,$0c
        .byte $20,$01,$08,$04,$00,$00,$00,$00,$00,$00,$00,$00,$40,$00,$04,$00
        .byte $00,$00,$03,$04,$10,$00,$00,$08,$00,$08,$40,$00,$00,$00,$00,$00
        .byte $00,$00,$00,$20,$00,$00,$00,$04,$00,$01,$00,$20,$01,$00,$00,$00
        .byte $80,$00,$00
NoiseLast = Noise+29+63+22   ; (22: the most rows a call draws)
        IF >NoiseLast != >Noise
          ECHO "the static's specks cross a page"
        ENDIF
