; Stella Was Aware, prototype 0: the pipeline (decision #102).
; The first test cartridge (#100) rebuilt on 32K CDFJ (#101) from our own
; source. The ARM draws a full-colour sky and two shaded characters a
; line at a time; the 6507 copies its streams to the TIA. The stick moves
; Stella, and Alex follows her on his own.
;
; The layout: the driver ($0000), the ARM code ($0800), and the 6507's
; one bank, bank 6 ($7000, run at $F000). tools/build.sh assembles it
; twice, around compiling the ARM code.

        processor 6502
        include "vcs.h"
        include "cdfj.h"

_FN_INIT  = 0                   ; what the ARM's main() is asked to do
_FN_FRAME = 1

        SEG CODE
        ORG 0
        incbin "cdfdriver20190317.bin"
        ORG $0800
        incbin "proto0-arm.bin"
        echo "----", ($7000 - *)d, "bytes left for ARM code and data"

        ORG $7000
        RORG $F000

Start:
        sei
        cld
        ldx #0
        txa
.clear: dex
        txs
        pha
        bne .clear              ; SP=$FF, RAM and the TIA zeroed
        ldx #FASTON
        stx SETMODE
        ldy #_FN_INIT
        jsr CallArm

Frame:
        ldy #2
        sty WSYNC
        sty VSYNC
        sty WSYNC
        sty WSYNC
        ldx #0
        sty WSYNC
        stx VSYNC
        ldx #43                 ; 37 lines of vertical blank
        stx TIM64T

        ldy #_FN_FRAME          ; the ARM moves everyone and draws the frame
        jsr CallArm

        lda #DS5DATA            ; Stella's x, from the ARM
        ldx #0
        jsr PosObject
        lda #DS5DATA            ; Alex's x
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE

.vblank: lda INTIM
        bne .vblank
        sta WSYNC
        sta VBLANK              ; A = 0: the picture starts

        ldx #192
.line:  sta WSYNC               ; every line: the sky's colour, and each
        lda #DS0DATA            ; character's shape and colour
        sta COLUBK
        lda #DS1DATA
        sta GRP0
        lda #DS2DATA
        sta COLUP0
        lda #DS3DATA
        sta GRP1
        lda #DS4DATA
        sta COLUP1
        dex
        bne .line
        stx GRP0                ; X = 0: nothing drawn into the overscan
        stx GRP1
        stx COLUBK

        ldx #2
        stx WSYNC
        stx VBLANK
        ldx #35                 ; 30 lines of overscan
        stx TIM64T
.over:  lda INTIM
        bne .over
        sta WSYNC               ; the 262nd line
        jmp Frame

; Y = what main() is asked to do; the inputs go with it
CallArm:
        ldx #<_DS_TO_ARM
        stx DSPTR
        ldx #>_DS_TO_ARM
        stx DSPTR
        sty DSWRITE             ; _RUN_FUNC
        ldx SWCHA
        stx DSWRITE             ; _SWCHA
        ldx SWCHB
        stx DSWRITE             ; _SWCHB
        ldx INPT4
        stx DSWRITE             ; _INPT4
        ldx #$FF                ; run main() without the audio interrupt;
        stx CALLFN              ; the 6507 waits on NOPs meanwhile
        rts

; A = x, X = object (0 = P0, 1 = P1)
PosObject:
        sec
        sta WSYNC
.div:   sbc #15
        bcs .div
        eor #7
        asl
        asl
        asl
        asl
        sta.w HMP0,x
        sta RESP0,x
        rts

        echo "----", ($FFED - *)d, "bytes left in bank 6"

        ORG $7FED
        RORG $FFED
        jmp Start
        ds 12, 0                ; the CDFJ registers' addresses
        .word Start
        .word Start

; The 4K of display data both processors share. Labels starting with _
; reach the C code through build/proto0-labels.h.
        SEG.U DISPLAYDATA
        ORG $0000
_DS_TO_ARM:
_RUN_FUNC:  ds 1
_SWCHA:     ds 1
_SWCHB:     ds 1
_INPT4:     ds 1
        align 4
_BUF_SKY:   ds 192
_BUF_GRP0:  ds 192
_BUF_COLP0: ds 192
_BUF_GRP1:  ds 192
_BUF_COLP1: ds 192
_BUF_XPOS:  ds 2
        echo "----", ($1000 - *)d, "bytes of display data left"
