; Stella Was Aware: the event kernel (decision #105). Included by each ROM
; that draws with it.
;
; Every line of the picture is a list of writes the ARM chose. A line
; starts with LineStart (HMOVE, the sky's colour, both sprite colours),
; then runs fragments, each "wait, then write one byte to one register",
; chained by CDFJ's fast jump: JMP FASTJMP1 takes its target from the
; jump stream (DSJMP1), and every LDA #DS0DATA takes the next byte of the
; value stream (DS0). So the ARM decides, to the cycle, what is written
; where on every line: colours changed between two characters, a sprite
; moved to another character, a missile switched on.
;
; Timing, which src/arm/kernel.h models: LineStart's HMOVE starts at
; cycle 0 of a line; its three writes finish at cycles 8, 13 and 18; the
; next fragment starts at 21. A write fragment entered at cycle t with
; pre-delay p (0, 2, 3 or 4) finishes its store at t+p+5, and the next
; fragment starts at t+p+8. A wait fragment Wk takes k cycles (3, 5-16).
; The next LineStart must begin by cycle 73.

; one register's four write fragments, 16 bytes apart: pre-delay 0, 2, 3, 4
        MAC WRITEFRAG
        ALIGN 16
_FR_{1}:
        lda #DS0DATA
        sta {1}
        jmp FASTJMP1
        ALIGN 16
        nop
        lda #DS0DATA
        sta {1}
        jmp FASTJMP1
        ALIGN 16
        bit $80
        lda #DS0DATA
        sta {1}
        jmp FASTJMP1
        ALIGN 16
        bit.w $0080
        lda #DS0DATA
        sta {1}
        jmp FASTJMP1
        ENDM

; a wait of {1} cycles, including its own jump
        MAC WAITFRAG
        ALIGN 16
.d      SET {1} - 3
        IF .d & 1
        bit $80
.d      SET .d - 3
        ENDIF
        REPEAT .d / 2
        nop
        REPEND
        jmp FASTJMP1
        ENDM

        ALIGN 16
_LINE_START:
        sta WSYNC
        sta HMOVE
        lda #DS0DATA
        sta COLUBK
        lda #DS0DATA
        sta COLUP0
        lda #DS0DATA
        sta COLUP1
        jmp FASTJMP1

; the waits: _WAIT_3, then _WAIT_5 to _WAIT_16, 16 bytes apart
        ALIGN 16
_WAIT_3:
        jmp FASTJMP1
        ALIGN 16
_WAIT_5:
        WAITFRAG 5
        WAITFRAG 6
        WAITFRAG 7
        WAITFRAG 8
        WAITFRAG 9
        WAITFRAG 10
        WAITFRAG 11
        WAITFRAG 12
        WAITFRAG 13
        WAITFRAG 14
        WAITFRAG 15
        WAITFRAG 16

; the registers a line can write
        WRITEFRAG COLUP0
        WRITEFRAG COLUP1
        WRITEFRAG GRP0
        WRITEFRAG GRP1
        WRITEFRAG ENAM0
        WRITEFRAG ENAM1
        WRITEFRAG NUSIZ0
        WRITEFRAG NUSIZ1
        WRITEFRAG HMP0
        WRITEFRAG HMP1
        WRITEFRAG RESP0
        WRITEFRAG RESP1
        WRITEFRAG RESM0
        WRITEFRAG RESM1
        WRITEFRAG COLUBK
        WRITEFRAG COLUPF
        WRITEFRAG PF0
        WRITEFRAG PF1
        WRITEFRAG PF2
        WRITEFRAG HMM0
        WRITEFRAG HMM1
