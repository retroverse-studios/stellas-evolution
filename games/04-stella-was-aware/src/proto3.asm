; Stella Was Aware: prototype 3, a room whose down points at a wall (#110).

        processor 6502
        include "vcs.h"
        include "cdfj.h"

        SEG CODE
        ORG 0
        incbin "cdfdriver20190317.bin"
        ORG $0800
        incbin "proto3-arm.bin"
        include "shell.asm"
