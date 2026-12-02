; ---------------------------------------------------------------
; THE CHOICES (decision #90), in bank 7 after the sound. Game 2's
; menu, grown: a longer thought, and more on each line. Push the stick
; on the title (TitleInput); up and down choose a row, left and right
; change it, up from the top row is the title again, fire begins, as
; on the title.
;   the game:  1 PLAYER, 2 PLAYERS, ENDLESS 1, ENDLESS 2 (SELECT's
;              four, Game 2's: decision #93), or JUST READ: every page
;              of the narration rising up the screen in turn (Reading,
;              in bank 0), then the title
;   the sound: on, no music (the effects and the homecoming alone),
;              or off
;   the words: the narration on or off
; A frame of its own, as a narration page's: bank 0's StoryTramp
; lands on Bank7Entry when StoryR is MENU_PAGE.
; ---------------------------------------------------------------

Bank7Entry:
        ldy StoryR
        cpy #MENU_PAGE
        beq MenuFrame
        bcc .story
        jmp ScoreFrame          ; SCORE_PAGE: the closing screen
.story:
        jmp StoryFrame

MenuFrame:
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
        lda #VB_TIM
        sta TIM64T
        lda #0                  ; quiet, as the narration
        sta AUDV0
        sta AUDV1
        lda SWCHA               ; the stick: a fresh push
        and #$F0
        tax
        eor #$F0
        and MenuPrevR
        stx MenuPrevW
        asl                     ; right
        bcs .right
        asl                     ; left
        bcs .left
        asl                     ; down
        bcs .down
        asl                     ; up
        bcc .stickDone
        ldx MenuCurR            ; (rows count down: 2 the game)
        cpx #2
        bcc .upRow
        lda #0                  ; up from the top: the title again
        sta StoryW
        beq .stickDone
.upRow:
        inx
        stx MenuCurW
        bne .stickDone
.down:
        ldx MenuCurR
        beq .stickDone
        dex
        stx MenuCurW
        jmp .stickDone
.right:
        ldx #1
        bne .change
.left:
        ldx #$FF                ; back one
.change:
        stx Temp
        lda MenuCurR
        beq .words
        lsr
        bcs .sound
        jsr GameNo              ; the game: one of five
        ldy #5
        jsr Step
        tay
        lda ChoicesR
        and #~CH_READ & $FF
        cpy #4
        bne .notRead
        ora #CH_READ
        ldy #0                  ; just reading is the story's words
.notRead:
        sta ChoicesW
        lda GameMode,y
        sta ModeW
        asl                     ; ember for the endless game, as SELECT:
        lda #0                  ; bit 7 into every bit
        sbc #0
        eor #$FF
        sta EmberW
        jmp .stickDone
.sound:
        lda ChoicesR            ; the sound: one of three
        and #CH_SOUND
        lsr
        ldy #3
        jsr Step
        asl
        sta Temp
        lda ChoicesR
        and #~CH_SOUND & $FF
        ora Temp
        sta ChoicesW
        jmp .stickDone
.words:
        lda ChoicesR            ; the words: on or off
        eor #CH_NOWORDS
        sta ChoicesW
.stickDone:
        lda INPT4               ; fire: begin
        bmi .release
        bit FirePrev
        bpl .rows
        jsr MenuBegin
        jmp .rows
.release:
        lda #$80
        sta FirePrev
.rows:
        ; --- this frame's rows, the last first: the kernel counts down
        ldx #MENU_ROWS - 1
        ldy #0
.thought:
        tya                     ; the thought's rows are rows 0 on
        sta MenuRowsW,x
        iny
        dex
        cpx #3
        bne .thought
        lda #MROW_BLANK
        sta MenuRowsW+3
        jsr GameNo
        clc
        adc #MROW_GAME
        sta MenuRowsW+2
        lda ChoicesR
        and #CH_SOUND
        lsr
        clc
        adc #MROW_SOUND
        sta MenuRowsW+1
        lda ChoicesR
        and #CH_NOWORDS
        beq .wordsOn
        lda #1
.wordsOn:
        clc
        adc #MROW_WORDS
        sta MenuRowsW+0
        lda #>MenuP0            ; each plane's pieces sit in one page
        sta TPtr+1
        lda #>MenuP1
        sta TPtr+3
        lda #>MenuP2
        sta TPtr+5
        lda #>MenuP3
        sta TPtr+7
        lda #>MenuP4
        sta TPtr+9
        lda #>MenuP5
        sta TPtr+11
.wv:
        bit TIMINT
        bpl .wv
        lda #0
        sta WSYNC
        sta VBLANK
        sta CTRLPF              ; the playfield repeated, not mirrored
        sta COLUBK
        lda #COL_TEXT
        sta COLUPF
        jsr MenuKernel          ; 192 lines
        sta WSYNC               ; and the 193rd, as the game's own frame
        lda #2
        sta VBLANK
        lda #OS_TIM
        sta TIM64T
        lda SWCHB               ; console RESET: bank 0's next frame sees
        lsr                     ; it and goes to the title
        bcs .home
        lda #0
        sta StoryW
.home:
        jmp StoryHome

; Step: A = 0 to Y-1, Temp = 1 or $FF: A + Temp, round within them.
Step:
        SUBROUTINE
        clc
        adc Temp
        bpl .up
        dey                     ; back from the first: the last
        tya
        rts
.up:
        sty Temp
        cmp Temp
        bcc .s
        lda #0                  ; on from the last: the first
.s:     rts

; GameNo: A = the game: Mode's top two bits (0 one player, 1 two, 2 the
; endless game, 3 the endless game with two), or 4 just reading
GameNo:
        SUBROUTINE
        lda ChoicesR
        lsr
        bcc .mode
        lda #4
        rts
.mode:
        lda ModeR
        asl
        rol
        rol
        and #3
        rts

GameMode:   .byte $00, $40, $80, $C0

; MenuBegin: fire on the choices, as fire on the title (TitleInput,
; in the rules banks).
MenuBegin:
        SUBROUTINE
        lda #0
        sta FirePrev
        sta RunLoW
        sta RunHiW
        lda ChoicesR            ; just reading
        lsr
        bcc .play
        lda #0
        sta PageW
        lda #1
        sta StoryW
        rts
.play:
        ldy #$FF                ; the second player holds Alex from the
        bit ModeR               ; start, as in Game 2; with one, nobody
        bvc .one                ; (decision #93)
        ldy #1
.one:
        sty Active2W
        lda #0
        sta TitleW
        sta EmberW
        sta StoryW
        bit ModeR
        bmi .pick
        sta StageW              ; A = 0: the story's first stage is room
        lda #$FF                ; 0, and its clock is set here, as bank
        bit SWCHB               ; 0's RoomJob sets each one after it: a
        bvc .noClock            ; minute with the left difficulty switch
        lda #STORY_CLOCK        ; on A (decision #95)
.noClock:
        sta ClockW
        lda #STORY_OPEN         ; the story: its first words (bank 0 drops
                                ; them with the words off)
        sta StoryW
        rts
.pick:
        lda #JOB_PICK           ; the endless game: its first stage
        sta JobW
.out:
        rts

; MenuKernel: 192 lines. MENU_ROWS rows of twelve lines, counted down
; in MenuRow: a blank one that points the six planes at the row's
; pieces (MenuRowsR,x = the row; MenuCurR = the marked one, whose first
; letter is the marker), a blank one, and five font lines drawn twice
; each with the story kernel's feed (X counts the ten lines, Y is half
; of it).
MenuKernel:
        SUBROUTINE
        lda #0
        sta GRP0
        sta GRP1
        sta ENAM0
        sta ENAM1
        sta ENABL
        sta PF0
        sta PF1
        sta PF2
        ldx #MENU_ROWS - 1
        stx MenuRow
        ldx #MENU_TOP
.top:
        sta WSYNC
        dex
        bne .top
.row:
        sta WSYNC               ; ---- blank: the row's pointers
        ldx MenuRow
        lda #0
        sta PF0
        sta PF1
        sta PF2                 ; @14, before the first pixel
        ldy MenuRowsR,x
        lda MenuO1,y
        sta TPtr+2
        lda MenuO2,y
        sta TPtr+4
        lda MenuO3,y
        sta TPtr+6
        lda MenuO4,y
        sta TPtr+8
        lda MenuO5,y
        sta TPtr+10
        lda MenuO0,y
        cpx MenuCurR
        bne .unmarked
        lda #MENU_MARK
.unmarked:
        sta TPtr                ; @68 at most
        sta WSYNC               ; ---- blank
        ldx #0
        ldy #0
.line:
        sta WSYNC               ; ---- a font line
        lda (TPtr),y
        sta PF0
        lda (TPtr+2),y
        sta PF1
        lda (TPtr+4),y
        sta PF2
        lda (TPtr+6),y
        sta PF0
        lda (TPtr+8),y
        sta PF1
        nop
        lda (TPtr+10),y
        sta PF2                 ; @50
        inx
        txa
        lsr
        tay
        cpy #5
        bne .line               ; @63
        dec MenuRow
        bpl .row                ; @70
        sta WSYNC               ; ---- the rest blank
        lda #0
        sta PF0
        sta PF1
        sta PF2
        ldx #192 - MENU_TOP - MENU_ROWS * 12 - 1
.bottom:
        sta WSYNC
        dex
        bne .bottom
        rts
