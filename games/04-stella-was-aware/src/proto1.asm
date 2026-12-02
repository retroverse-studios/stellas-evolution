; Stella Was Aware: prototype 1, four steady bodies (decision #105).

        processor 6502
        include "vcs.h"
        include "cdfj.h"

        SEG CODE
        ORG 0
        incbin "cdfdriver20190317.bin"
        ORG $0800
        incbin "proto1-arm.bin"
        include "shell.asm"
