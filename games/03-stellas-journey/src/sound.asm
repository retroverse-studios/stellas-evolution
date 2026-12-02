
; ---------------------------------------------------------------
; THE SOUND (decision #89), in bank 7 after its pages. Bank 0 calls it
; once a frame in vertical blank (SoundTramp). It reads RAM and writes
; the six audio registers, nothing else.
;
; It runs last in vertical blank, and only when the timer has time for
; its worst (SOUND_TICKS): a frame without it changes nothing that
; sounds, and the next frame catches up. The music counts its steps by
; the frame counter, not by its calls.
;
; The music, channel 1: "the journey", Game 1's lament note for note
; for its first half, then, where the lament falls away unresolved, a
; new half that climbs and comes home on Eb. A step every 16 frames
; (8 while the endless game's clock is low), each note struck loud for
; two frames and held soft, on a pure tone, as Games 1 and 2.
; Channel 0 holds a low root under each four steps (Game 2's bass),
; and lends itself to an effect when one speaks:
;   - a jump: a rising tone pitched by who jumped (Game 2's), and
;     Flicker's flickers on and off;
;   - a landing: Game 2's low thump;
;   - a home reached: its owner's note (Marcus Eb, Stella G, Alex Bb,
;     Flicker high C);
;   - the static sending someone back: a burst of noise, falling away;
;   - a switch stood on, the gate opening: two notes up.
; The room finished: the homecoming on both channels. Each character
; in the cast has a slot, Marcus, Stella, Alex, Flicker: its note if
; it has a home in the room, a rest if not (Flicker holding the door
; in the last stage), then low Eb under high Eb, fading.
; The title, the narration and the score are silent. The choices
; (decision #90): NO MUSIC keeps the effects and the homecoming, OFF
; is silence.
; ---------------------------------------------------------------
SND_LAND    = 2
SND_BACK    = 5
SND_GATE    = 6
SND_JUMP    = 8         ; + the character
SND_HOME    = $10       ; + the character

UpdateSound:
        SUBROUTINE
        lda TitleR              ; the title: quiet, and the music will
        beq .on                 ; start on its first note
        lda #0
        sta AUDV0
        sta AUDV1
        sta SoundTW
        lda #$FF
        sta TuneStepW
        sta GroundPrevW         ; (nobody held: the first frame of play
        rts                     ; hears nobody land)
.on:
        ; SELECT, in the story game with the stick live: the stage again,
        ; from its first room, as the clock running out does (bank 0's
        ; JOB_OUT, #95). Here, in vertical blank, because overscan's
        ; heaviest frames have no cycles for it, and a job set here has
        ; the rules sit the frame out. Once a press, in SelR's bit 7 as
        ; on the title (decision #97). The endless game ignores it.
        lda SWCHB
        and #2
        beq .sel
        lda #$80
        sta SelW
        bne .selDone
.sel:
        bit SelR
        bpl .selDone            ; still held from the last press
        lda PanT
        ora OpenR               ; (the opening, a hold on the homes,
        ora DoneR               ; the glow)
        bne .selDone
        bit ModeR
        bmi .selDone            ; the endless game: no free tries
        sta SelW                ; (A = 0) held now
        lda #JOB_OUT
        sta JobW
.selDone:
        lda ChoicesR            ; the sound off: quiet
        and #CH_QUIET
        beq .sounding
        lda #0
        sta AUDV0
        sta AUDV1
        rts
.sounding:
        lda DoneR
        beq .play
        jmp Homecoming
.play:
        ; --- what happened. A jump or a landing first, so a home, the
        ; static or a gate in the same frame speaks over it
        lda Active              ; the held character: a jump or a landing
        asl                     ; (held and on the ground, as one byte,
        ldx Active              ; so a change of who is held is no sound)
        ldy OnGround,x
        beq .air
        ora #1
.air:
        cmp GroundPrevR
        beq .events
        tay
        eor GroundPrevR
        sty GroundPrevW
        and #$FE
        bne .events             ; another character: no sound
        tya
        and #1
        beq .left
        lda #SND_LAND           ; landed
        ldy #4
        jsr Effect
        jmp .events
.left:
        lda CharVYHi,x          ; off the ground going up: a jump
        bpl .events             ; (going down: walked off an edge)
        txa
        ora #SND_JUMP
        ldy #10
        jsr Effect
.events:
        lda HomePrevR           ; a home reached: a bit new in HomeMask
        eor #$FF
        and HomeMask
        beq .noArr
        ldx #$FF
.find:
        inx
        lsr
        bcc .find
        txa
        ora #SND_HOME
        ldy #20
        jsr Effect
.noArr:
        lda HomeMask
        sta HomePrevW
        lda BackN               ; the static sent someone back
        cmp BackPrevR
        beq .noBack
        sta BackPrevW
        lda #SND_BACK
        ldy #18
        jsr Effect
.noBack:
        lda OnSwR               ; a switch stood on: the gate opens
        beq .swSet
        ldx SwPrevR
        bne .swSet
        lda #SND_GATE
        ldy #24
        jsr Effect
        lda OnSwR
.swSet:
        sta SwPrevW
.music:
        lda ChoicesR            ; no music: the effects alone
        and #CH_NOMUSIC
        beq .tune
        lda #0
        sta AUDV1
        lda SoundTR
        bne .effect
        sta AUDV0
        rts
.tune:
        ; --- channel 1: the journey
        lda #4                  ; pure tone, divide by 2
        sta AUDC1
        lda FrameCtr            ; the frame in sixteenths of a step (twice
        ldy ClockR              ; as fast while the clock is low; the
        cpy #CLOCK_LOW          ; story's is $FF, never low)
        bcs .calm
        asl
.calm:
        tay
        eor MusicFCR            ; a step's start since the last call (a
        and #$F0                ; frame without time for the sound is
        beq .same               ; caught up on the next)
        lda TuneStepR
        clc
        adc #1
        sta TuneStepW
.same:
        sty MusicFCW
        tya
        and #15                 ; 0 on a step's first frame
        tax
        lda TuneStepR
        and #63
        tay
        lda Journey,y
        bmi .rest               ; top bit: a rest
        sta AUDF1
        cpx #2
        lda #5
        bcc .v1
        lda #2
.v1:
        sta AUDV1
        jmp .ch0
.rest:
        lda #0
        sta AUDV1
.ch0:
        ; --- channel 0: an effect, or the bass
        lda SoundTR
        bne .effect
        lda #12                 ; the root, pure tone divide by 6
        sta AUDC0
        lda TuneStepR
        and #63
        lsr
        lsr
        tay
        lda JourneyBass,y
        sta AUDF0
        lda #3
        sta AUDV0
        rts
.effect:
        sec
        sbc #1
        sta SoundTW
        tax                     ; X = frames left
        lda SoundIdR
        cmp #SND_HOME
        bcs .home
        cmp #SND_JUMP
        bcs .jump
        cmp #SND_LAND
        beq .land
        cmp #SND_BACK
        beq .back
        ; the gate: G then high Eb, struck, then soft
        lda #4
        sta AUDC0
        lda #18
        cpx #16
        bcs .g1
        lda #11
.g1:
        sta AUDF0
        lda #6
        cpx #8
        bcs .g2
        lda #3
.g2:
        sta AUDV0
        rts
.back:
        lda #8                  ; noise, falling away
        sta AUDC0
        txa
        eor #$FF
        clc
        adc #18                 ; k = frames since it began, 0-17
        tay
        lsr
        sta Temp
        lda #8
        sec
        sbc Temp
        sta AUDV0
        tya
        lsr
        lsr
        clc
        adc #2
        sta AUDF0
        rts
.land:
        lda #6                  ; a low thump
        sta AUDC0
        lda #25
        sta AUDF0
        lda #8
        sta AUDV0
        rts
.jump:
        and #3                  ; a rising tone, pitched by who
        tay
        lda #4
        sta AUDC0
        txa
        clc
        adc JumpBase,y
        sta AUDF0
        cpy #FLICKER            ; Flicker's: there, and not there,
        bne .loud               ; a frame each
        txa
        and #1
        beq .loud
        lda #0
        beq .jv
.loud:
        lda #6
.jv:
        sta AUDV0
        rts
.home:
        and #3                  ; its owner's note, struck then soft
        tay
        lda #4
        sta AUDC0
        lda HomeNote,y
        sta AUDF0
        lda #6
        cpx #14
        bcs .hv
        lda #3
.hv:
        sta AUDV0
        rts

; Effect: A = which, Y = how many frames. It takes channel 0.
Effect:
        sta SoundIdW
        sty SoundTW
        rts

; Homecoming: the room is finished (DoneR counts the glow down from
; DONE_T). t = frames since: the slots twelve frames each, then the
; chord.
Homecoming:
        SUBROUTINE
        lda #$FF                ; the next room's music starts on its
        sta TuneStepW           ; first note, and hears nobody land
        sta GroundPrevW
        lda #0
        sta SoundTW
        sta AUDV1
        lda #DONE_T
        sec
        sbc DoneR
        sta Temp                ; t
        ldx #0
.slot:
        ldy ComingOrder,x
        lda CastR
        and SndBit,y
        beq .next               ; not in the cast: no slot
        lda Temp
        cmp #12
        bcc .this
        sbc #12                 ; (carry set)
        sta Temp
.next:
        inx
        cpx #4
        bne .slot
        lda Temp                ; the chord, fading over 24 frames
        cmp #24
        bcs .quiet
        eor #$FF
        sec
        adc #24
        lsr
        lsr
        tay                     ; 6 down to 1
        lda #4
        sta AUDC0
        lda #11                 ; Eb6
        sta AUDF0
        lda #12
        sta AUDC1
        lda #31                 ; Eb3, divide by 6
        sta AUDF1
        sty AUDV0
        sty AUDV1
        rts
.this:
        lda HomeBandR,y         ; a home here: its note; none: a rest
        bmi .quiet0
        lda #4
        sta AUDC0
        lda HomeNote,y
        sta AUDF0
        lda #6
        sta AUDV0
        rts
.quiet:
        lda #0
        sta AUDV1
.quiet0:
        lda #0
        sta AUDV0
        rts

; The music (decision #89). Pitches are AUDF values: higher is lower.
; Every note is from the family the chip plays equally sharp (Eb, G,
; Ab, Bb, C, F), as Game 2's, so the voices stay in tune together.
; Journey: Game 1's lament's first sixteen steps, verbatim, then the
; climb home. $80 a rest.
Journey:    .byte 28, 28,$80, 23, 23,$80, 18, 18   ; C  Eb  G    (the lament)
            .byte 15, 15,$80, 17, 17,$80, 18, 18   ; Bb Ab  G
            .byte 17, 17,$80, 15, 15,$80, 13, 13   ; Ab Bb  C    (and on, up)
            .byte 11, 11,$80, 13, 15, 15,$80,$80   ; Eb C   Bb
            .byte 23,$80, 18,$80, 15, 15, 13, 13   ; Eb G   Bb C
            .byte 15,$80, 17,$80, 18, 18,$80,$80   ; Bb Ab  G
            .byte 20, 20,$80, 18, 18,$80, 15, 15   ; F  G   Bb
            .byte 18, 18, 23, 23, 23,$80,$80,$80   ; G  Eb, home
; JourneyBass: the root under each four steps, divide by 6
JourneyBass: .byte 18, 18, 31, 31, 23, 23, 21, 21   ; C C Eb Eb Ab Ab Bb Bb
            .byte 31, 31, 18, 18, 23, 23, 21, 31    ; Eb Eb C C Ab Ab Bb Eb
HomeNote:   .byte 18, 15, 23, 13    ; Stella G, Alex Bb, Marcus Eb, Flicker C
JumpBase:   .byte 8, 3, 14, 4       ; Stella, Alex up, Marcus down, Flicker
ComingOrder: .byte 2, 0, 1, 3       ; Marcus, Stella, Alex, Flicker: low to high
SndBit:     .byte 1, 2, 4, 8
