; CDFJ, the 6507's side: the stream numbers and the cartridge's registers.
; These are the format's addresses and values, written out for this game.
;
; With fast fetch on, LDA # with an operand below $24 reads a stream
; instead of loading the number, so ordinary constants use LDX # or LDY #.

DS0DATA  = $00
DS1DATA  = $01
DS2DATA  = $02
DS3DATA  = $03
DS4DATA  = $04
DS5DATA  = $05
DS6DATA  = $06
DS7DATA  = $07
DS8DATA  = $08
DS9DATA  = $09
DS10DATA = $0A
DS11DATA = $0B
DS12DATA = $0C
DS13DATA = $0D
DS14DATA = $0E
DS15DATA = $0F
DSCOMM   = $20      ; the stream DSPTR and DSWRITE use
DSJMP1   = $21      ; the streams JMP FASTJMP1 and JMP FASTJMP2 read
DSJMP2   = $22
AMPLITUDE = $23     ; the sample or music's next volume

FASTON   = $00      ; SETMODE values
FASTOFF  = $0F
FASTJMP1 = $0000    ; JMP to here takes the address from DSJMP1
FASTJMP2 = $0001

        SEG.U CDFJ_REGISTERS
        ORG $1FF0
DSWRITE     ds 1    ; write a byte to DSCOMM's address, then step it
DSPTR       ds 1    ; set DSCOMM's address, two writes
SETMODE     ds 1
CALLFN      ds 1    ; run the ARM code: $FF without the audio interrupt
            ds 1
SELECTBANK0 ds 1
SELECTBANK1 ds 1
SELECTBANK2 ds 1
SELECTBANK3 ds 1
SELECTBANK4 ds 1
SELECTBANK5 ds 1
SELECTBANK6 ds 1    ; the bank the cartridge starts in
        SEG
