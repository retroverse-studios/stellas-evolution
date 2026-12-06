; Stella Was Aware: the 6507's frame around the event kernel (#105).
; Included after the driver and the ARM code by each ROM built on it.

_FN_INIT  = 0                   ; what the ARM's main() is asked to do
_FN_FRAME = 1                   ; in vertical blank
_FN_OVERSCAN = 2                ; in overscan, once the picture is drawn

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
        ldx #FASTON             ; fast fetch: LDA # under $24 reads a
        stx SETMODE             ; stream, so constants use LDX or LDY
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
        ldx #42                 ; vertical blank
        stx TIM64T

        ldy #_FN_FRAME          ; the ARM plays a frame and writes every
        jsr CallArm             ; line's list of writes

        lda #DS1DATA            ; where each object starts the frame, and
        sta NUSIZ0              ; the sprites' sizes
        lda #DS1DATA
        sta NUSIZ1
        lda #DS1DATA
        sta CTRLPF
        lda #DS1DATA
        sta COLUPF
        ldx #0
.place: lda #DS1DATA            ; P0, P1, M0, M1
        jsr PosObject
        inx
        cpx #4
        bne .place
        lda #DS1DATA            ; what each shows on the first line
        sta GRP0
        lda #DS1DATA
        sta GRP1
        lda #DS1DATA
        sta ENAM0
        lda #DS1DATA
        sta ENAM1
        lda #DS1DATA            ; and the playfield on the first line
        sta PF0
        lda #DS1DATA
        sta PF1
        lda #DS1DATA
        sta PF2
        sta WSYNC
        sta HMOVE
        ldx #12                 ; HMOVE needs 24 cycles before HMCLR
.hold:  dex
        bne .hold
        sta HMCLR

.vblank: lda INTIM
        bne .vblank
        sta WSYNC
        ldx #0
        stx VBLANK
        jmp FASTJMP1            ; the first LineStart: the ARM's lines run

_KERNEL_DONE:
        sta WSYNC
        ldx #2
        stx VBLANK
        ldx #0
        stx GRP0
        stx GRP1
        stx ENAM0
        stx ENAM1
        stx COLUBK
        stx PF0
        stx PF1
        stx PF2
        ldx #35                 ; overscan
        stx TIM64T
        ldy #_FN_OVERSCAN       ; the ARM's first half of the next frame
        jsr CallArm
.over:  lda INTIM
        bne .over
        sta WSYNC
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

; A = x, X = object (0 P0, 1 P1, 2 M0, 3 M1)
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

        include "kernel.asm"

        echo "----", ($FFED - *)d, "bytes left in bank 6"

        ORG $7FED
        RORG $FFED
        jmp Start
        ds 12, 0                ; the CDFJ registers' addresses
        .word Start
        .word Start

; The 4K of display data both processors share. Labels starting with _
; reach the C code through build/NAME-labels.h.
        SEG.U DISPLAYDATA
        ORG $0000
_DS_TO_ARM:
_RUN_FUNC:  ds 1
_SWCHA:     ds 1
_SWCHB:     ds 1
_INPT4:     ds 1
_POS:       ds 16               ; NUSIZ0, NUSIZ1, CTRLPF, COLUPF, where
                                ; P0, P1, M0 and M1 start, and GRP0,
                                ; GRP1, ENAM0, ENAM1, PF0, PF1 and PF2 on
                                ; the first line
_INFO:      ds 32               ; what the ARM drew, for the checks
        align 4
_VALS:      ds 1500             ; the value stream (DS0)
_VALS_END:
_JUMPS:     ds 2400             ; the jump stream (DSJMP1)
_JUMPS_END:
        echo "----", ($1000 - *)d, "bytes of display data left"
