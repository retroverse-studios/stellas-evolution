; Stella Was Aware: the event kernel's calibration (decision #105). It times
; writes and strobes at known cycles; tools/calibrate.py measures where
; they land.

        processor 6502
        include "vcs.h"
        include "cdfj.h"

        SEG CODE
        ORG 0
        incbin "cdfdriver20190317.bin"
        ORG $0800
        incbin "cal-arm.bin"
        include "shell.asm"
