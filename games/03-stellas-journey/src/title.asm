; ---------------------------------------------------------------
; THE TITLE (decisions #28, #92 and #93), in bank 1 after the rules,
; beside its input (TitleInput), where bank 4 has the gates. The
; series' mark: the big STELLA, lit in the grey ramp, with the game's
; word set small beneath it, and Stella standing under them, in the
; same five zones as Games 1 and 2, so the mark sits in the same place
; on the screen in all three:
;
;       [ sky ]                 41 lines: black, then the dawn's first
;       S T E L L A            112 lines (7 rows of 16)
;       [ sky ]                  8
;       JOURNEY                 12 (small and white: genstory.py)
;       [ sky, Stella ]         20
;
; The sky is Game 2's last, the summit's, as the opening's is (#91):
; black above, a dark band behind the mark, and the horizon's grey
; under it. The endless game's title is ember all over, as Games 1
; and 2 have it.
;
; Bank 0 calls TitleFrame in place of the room's DrawFrame while the
; title is up (DrawTramp, with X = 1), and it keeps DrawFrame's word:
; it waits out vertical blank, draws 192 lines, and comes back with
; overscan begun. The room behind it is the opening's, held, and the
; story's first words and that held picture follow fire, as before.
; ---------------------------------------------------------------

TITLE_COL   = $38               ; Stella's colour (bank 0's ColTbl),
TITLE_COL2  = $CE               ; and Alex's

; The mark (Game 1's, by way of Game 2's), its grey ramp, and the
; word. The lines that read them are timed to the cycle, and a read
; across a page costs one more: they are in one page (no ERR: the first
; pass's addresses are too big to judge; tools/check_journey.py fails
; the build instead). They are 85 bytes, the mark's seven tables of
; seven and the word's six of six: where they would cross, they start
; on the next page.
TITLE_DATA_LEN = 7 * 7 + 6 * 6
        IF (* & $FF) > ($100 - TITLE_DATA_LEN)
          ALIGN 256
        ENDIF
TitleData:
LogoPF0L:   .byte $80,$40,$40,$80,$00,$40,$80
LogoPF1L:   .byte $CF,$22,$02,$C2,$22,$22,$C2
LogoPF2L:   .byte $7D,$04,$04,$3C,$04,$04,$7C
LogoPF0R:   .byte $10,$10,$10,$10,$10,$10,$F0
LogoPF1R:   .byte $20,$20,$20,$20,$20,$20,$BE
LogoPF2R:   .byte $0E,$11,$11,$1F,$11,$11,$11
LogoColr:   .byte $08,$0A,$0C,$0E,$0C,$0A,$08
        include "titleword.inc"
TitleDataEnd:
        IF >TitleData != >(TitleDataEnd - 1)
          ECHO "the title's tables cross a page"
        ENDIF

TitleFrame:
        SUBROUTINE
        lda #5                  ; Alex is double-width, as in play
        sta NUSIZ1
        lda #0                  ; (bank 0 cleared the players and the
        sta CTRLPF              ; playfield after the last frame.) The
        sta NUSIZ0              ; mark is drawn both halves, not mirrored
        tay                     ; Y: 0 the dawn's sky, 3 the ember
        bit EmberR
        bpl .dawn
        ldy #3
.dawn:
        sty KBand               ; (bank 0 sets it again every frame)
        lda TitleSky,y
        sta COLUBK
        lda #TITLE_COL
        sta COLUP0
.wv:
        bit TIMINT
        bpl .wv
        lda #0
        sta WSYNC               ; line 0
        sta VBLANK
        ldx #1
.pos:
        sta WSYNC               ; lines 1 and 2: Alex's place, then
        lda TitleXs,x           ; Stella's, as SetHorizPos
        sec
.div:
        sbc #15
        bcs .div
        IF >* != >.div
          ECHO "TitleFrame: the loop crosses a page"
        ENDIF
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0,x
        sta RESP0,x
        dex
        bpl .pos
        sta WSYNC               ; line 3
        sta HMOVE
        ldx #29                 ; (193 lines in all, as the rooms draw:
.top:                           ; the sky's first line is a 41st)
        sta WSYNC               ; lines 4 to 32
        sta HMCLR
        dex
        bne .top
        lda TitleSky+1,y        ; behind the mark
        sta WSYNC               ; line 33
        sta COLUBK
        ldx #7
.top2:
        sta WSYNC               ; lines 34 to 40
        dex
        bne .top2
        ; --- the mark: 7 rows of 16 lines, Game 2's fixed-cycle feed
        ldy #0                  ; Y = the mark's row
        lda #8
        sta BandLine            ; (bank 0 sets it again every frame)
        ldx #56                 ; 56 pairs of lines
.mark:
        sta WSYNC               ; ---- line 1
        lda LogoColr,y
        sta COLUPF              ; @7
        lda LogoPF0L,y
        sta PF0                 ; @14
        lda LogoPF1L,y
        sta PF1                 ; @21
        lda LogoPF2L,y
        sta PF2                 ; @28
        nop
        nop
        nop
        lda LogoPF0R,y
        sta PF0                 ; @41
        lda LogoPF1R,y
        sta PF1                 ; @48
        nop
        lda LogoPF2R,y
        sta PF2                 ; @57
        sta WSYNC               ; ---- line 2
        lda LogoPF0L,y
        sta PF0                 ; @7
        lda LogoPF1L,y
        sta PF1                 ; @14
        lda LogoPF2L,y
        sta PF2                 ; @21
        nop
        nop
        nop
        lda LogoPF0R,y
        sta PF0                 ; @34
        lda LogoPF1R,y
        sta PF1                 ; @41
        nop
        lda LogoPF2R,y
        sta PF2                 ; @50
        dec BandLine
        bne .same
        lda #8
        sta BandLine
        iny
.same:
        dex
        bne .mark               ; @70 at most
        ; --- the gap: 8 lines. The mark's last line ends too late to
        ; clear it, so the gap's first line does, and the sky changes
        ; on its second
        sta WSYNC               ; line 153
        stx PF0                 ; (X = 0)
        stx PF1
        stx PF2
        ldy KBand
        lda TitleSky+2,y        ; the horizon
        sta WSYNC               ; line 154
        sta COLUBK
        bit ModeR               ; Alex: his colour with two players, and
        bvc .one                ; with one the horizon's, where he would
        lda #TITLE_COL2         ; stand unseen
.one:
        sta COLUP1
        lda #COL_TEXT
        sta COLUPF
        ldx #6
.gap:
        sta WSYNC               ; lines 155 to 160
        dex
        bne .gap
        ; --- the word: 6 rows of 2 lines, its last row blank (X = 0)
.word:
        sta WSYNC               ; lines 161 to 172
        txa
        lsr
        tay                     ; the row
        lda TitleW0,y
        sta PF0                 ; @13
        lda TitleW1,y
        sta PF1                 ; @20
        lda TitleW2,y
        sta PF2                 ; @27
        lda TitleW3,y
        sta PF0                 ; @34
        lda TitleW4,y
        sta PF1                 ; @41
        nop
        lda TitleW5,y
        sta PF2                 ; @50
        inx
        cpx #12
        bne .word
        ; --- Stella, standing on the horizon: 20 lines. And Alex beside
        ; her with two players (decision #93), as Game 2's title has the
        ; count: who is playing, drawn
        ldx #0
.stand:
        sta WSYNC               ; lines 173 to 192
        lda TitleG0,x
        sta GRP0
        lda TitleG1,x
        sta GRP1
        inx
        cpx #20
        bne .stand
        sta WSYNC               ; the picture is done: overscan begins,
        lda #OS_TIM             ; as DrawFrame's does
        sta TIM64T
        lda #2
        sta VBLANK
        rts

; The sky: black, the band behind the mark, the horizon; then the
; endless game's, ember
TitleSky:   .byte $00, $02, $08, EMBER, EMBER, EMBER

; Stella, as Game 2's title has her: eyes open, looking right; and
; Alex, flat, looking left, feet on her line (his last four rows are
; her first four, all blank)
TitleG1:    .byte 0,0,0,0,0,0,0,0,0,0,0,0
            .byte $FF,EYES_L,$FF,$FF
TitleG0:    .byte 0,0,0,0,$FF,EYES_R,$FF,$FF,$FF,$FF,$FF,$FF
            .byte $FF,$FF,$FF,$FF,0,0,0,0

; Where they stand, as on Game 2's title: Stella's left edge at 66 and
; Alex twelve pixels on (79: a double-width player is drawn a pixel
; further right). Less 15: three pixels a cycle for the cycles this
; loop spends before its RESP0 beyond a plain one's, and for the
; player drawn right of its x (POS_FIX). Measured: tools/check_journey.py
TitleXs:    .byte 66 - 15, 78 - 15
