* ================= GAME LOGIC =================
SNDP   EQU  >8400
MUSVOL EQU  >316C
MUTE   EQU  >316E
INGM   EQU  >3170
MUSPTR EQU  >3160
MUSSTA EQU  >3162
MUSCNT EQU  >3164
SFXPTR EQU  >3166
SFXCNT EQU  >3168
SNDT3  EQU  >316A
WRD    EQU  >3100
SHN    EQU  >3108
WLEN   EQU  >3110
NREV   EQU  >3112
LVL    EQU  >3114
WCOL   EQU  >3116
BIGBUF EQU  >3200
USD    EQU  >3120
* NOTEOUT: R5 = tone command word (>8000/>A000/>C000), R3 = note index (0 = rest), R6 = attenuation
NOTEOUT MOV R3,R3
       JEQ  NO1
       SLA  R3,1
       MOV  @D_NOTES(R3),R7
       MOV  R7,R8
       ANDI R8,>000F
       SLA  R8,8
       A    R5,R8
       MOVB R8,@SNDP
       MOV  R7,R8
       SRL  R8,4
       ANDI R8,>003F
       SLA  R8,8
       MOVB R8,@SNDP
       MOV  R5,R8
       AI   R8,>1000
       MOV  R6,R9
       SLA  R9,8
       A    R9,R8
       MOVB R8,@SNDP
       RT
NO1    MOV  R5,R8
       AI   R8,>1F00
       MOVB R8,@SNDP
       RT
SNDTICK DECT R10
       MOV  R11,*R10
       MOV  @MUSPTR,R1
       JEQ  SFXT
       MOV  @MUSCNT,R2
       JEQ  MT0
       DEC  R2
       MOV  R2,@MUSCNT
       JEQ  MT0
       CI   R2,1
       JNE  SFXT
       LI   R8,>9F00
       MOVB R8,@SNDP
       LI   R8,>BF00
       MOVB R8,@SNDP
       JMP  SFXT
MT0    MOVB *R1+,R3
       JEQ  MEND
       CI   R3,>FF00
       JNE  MT2
       MOV  @MUSSTA,R1
       JMP  MT0
MT2    SRL  R3,8
       MOV  R3,@MUSCNT
       MOVB *R1+,R3
       MOVB *R1+,R4
       MOV  R1,@MUSPTR
       SRL  R3,8
       SRL  R4,8
       MOV  R4,@SNDT3
       LI   R5,>8000
       LI   R6,2
       A    @MUSVOL,R6
       BL   @NOTEOUT
       MOV  @SNDT3,R3
       LI   R5,>A000
       LI   R6,4
       A    @MUSVOL,R6
       BL   @NOTEOUT
       JMP  SFXT
MEND   CLR  @MUSPTR
       LI   R8,>9F00
       MOVB R8,@SNDP
       LI   R8,>BF00
       MOVB R8,@SNDP
SFXT   MOV  @SFXPTR,R1
       JEQ  STX
       MOV  @SFXCNT,R2
       JEQ  SF0
       DEC  R2
       MOV  R2,@SFXCNT
       JNE  STX
SF0    MOVB *R1+,R3
       JEQ  SFEND
       SRL  R3,8
       MOV  R3,@SFXCNT
       MOVB *R1+,R3
       SRL  R3,8
       MOV  R1,@SFXPTR
       LI   R5,>C000
       LI   R6,3
       BL   @NOTEOUT
       JMP  STX
SFEND  CLR  @SFXPTR
       LI   R8,>DF00
       MOVB R8,@SNDP
STX    MOV  *R10+,R11
       RT
PLAYMUSQ LI R0,3
       MOV  R0,@MUSVOL
       JMP  PLM1
PLAYMUS CLR  @MUSVOL
PLM1   MOV  R1,@MUSPTR
       MOV  R1,@MUSSTA
       CLR  @MUSCNT
       RT
STOPMUS CLR @MUSPTR
       LI   R8,>9F00
       MOVB R8,@SNDP
       LI   R8,>BF00
       MOVB R8,@SNDP
       RT
SFX    MOV  R1,@SFXPTR
       CLR  @SFXCNT
       RT
SNDINIT CLR  @MUTE
       CLR  @INGM
       CLR  @MUSVOL
       LI  R8,>9F00
       MOVB R8,@SNDP
       LI   R8,>BF00
       MOVB R8,@SNDP
       LI   R8,>DF00
       MOVB R8,@SNDP
       LI   R8,>FF00
       MOVB R8,@SNDP
       CLR  @MUSPTR
       CLR  @SFXPTR
       CLR  @MUSCNT
       CLR  @SFXCNT
       RT
* MUTETG: FCTN+M toggles the in-game music
MUTETG DECT R10
       MOV  R11,*R10
       MOV  @MUTE,R0
       LI   R1,1
       XOR  R1,R0
       MOV  R0,@MUTE
       MOV  @INGM,R0
       JEQ  MT9
       MOV  @MUTE,R0
       JNE  MT1
       LI   R1,D_GAME
       BL   @PLAYMUSQ
       JMP  MT9
MT1    BL   @STOPMUS
MT9    BL   @MUTEIND
       MOV  *R10+,R11
       RT
* MUTEIND: row 22 of the panel shows NO MUSIC while muted
MUTEIND DECT R10
       MOV  R11,*R10
       LI   R0,22*32+23
       MOV  @MUTE,R1
       JEQ  MI1
       LI   R1,T_MUTED
       BL   @PRT
       JMP  MI9
MI1    LI   R2,8
       BL   @CLRP
MI9    MOV  *R10+,R11
       RT
* KEYQ: like GETKEY, but FCTN+= (code 2) quits
KEYQ   DECT R10
       MOV  R11,*R10
       BL   @GETKEY
       CI   R1,2
       JNE  KQ0
       B    @QUIT
KQ0    CI   R1,3
       JNE  KQ2
       BL   @MUTETG
       CLR  R1
       JMP  KQ1
KQ2    CI   R1,1
       JNE  KQ1
       BL   @HELP
       CLR  R1
KQ1    MOV  *R10+,R11
       RT
* PRT: R0 = name table address, R1 = zero-terminated string
PRT    DECT R10
       MOV  R11,*R10
       BL   @VSETW
PR1    MOVB *R1+,R2
       JEQ  PR9
       SRL  R2,8
       BL   @CHMAP
       SWPB R2
       MOVB R2,@VDPWD
       JMP  PR1
PR9    MOV  *R10+,R11
       RT
CHMAP  CI   R2,'A'
       JL   CM1
       CI   R2,'Z'
       JH   CM1
       AI   R2,LET0-'A'
       RT
CM1    CI   R2,'?'
       JNE  CM2
       LI   R2,PQ
       RT
CM2    CI   R2,'!'
       JNE  CM3
       LI   R2,PEX
       RT
CM3    CI   R2,'.'
       JNE  CM4
       LI   R2,PDOT
       RT
CM4    CI   R2,'-'
       JNE  CM5
       LI   R2,PDASH
       RT
CM5    CI   R2,'/'
       JNE  CM6
       LI   R2,PSL
       RT
CM6    CI   R2,39
       JNE  CM6B
       LI   R2,PAPOS
       RT
CM6B   CI   R2,'+'
       JNE  CM7A
       LI   R2,PPL
       RT
CM7A   CI   R2,'='
       JNE  CM8A
       LI   R2,PEQ
       RT
CM8A   CI   R2,'7'
       JNE  CM9A
       LI   R2,P7
       RT
CM9A   LI   R2,255
       RT
* CLRP: R0 = address, R2 = count -> panel brown
CLRP   DECT R10
       MOV  R11,*R10
       BL   @VSETW
       LI   R1,>FF00
CP1    MOVB R1,@VDPWD
       DEC  R2
       JNE  CP1
       MOV  *R10+,R11
       RT
* panel colour bands: attribute groups (high byte) and background palette entries
PA4    EQU  >0800
PA5    EQU  >0A00
PA6    EQU  >0C00
PA7    EQU  >0E00
* SETAT: R0 = first row, R1 = row count, R2 = attribute byte (high byte); panel cols 23..30
SETAT  DECT R10
       MOV  R11,*R10
       MOV  R0,R5
       MOV  R1,R6
SAT1   MOV  R5,R0
       SLA  R0,5
       AI   R0,>0800+23
       BL   @VSETW
       LI   R4,8
SAT2   MOVB R2,@VDPWD
       DEC  R4
       JNE  SAT2
       INC  R5
       DEC  R6
       JNE  SAT1
       MOV  *R10+,R11
       RT
* SETBG: R1 = >C0+entry in the high byte | >AF, R2 = the colour (>0RGB bytes)
SETBG  DECT R10
       MOV  R11,*R10
       BL   @VREG
       MOVB R2,@VDPWD
       SWPB R2
       MOVB R2,@VDPWD
       LI   R1,>00AF
       BL   @VREG
       MOV  *R10+,R11
       RT
BGIND  LI   R1,>E8AF
       LI   R2,>0236
       B    @SETBG
* PIPS: guesses left = 9 - stair, shown as O (left) and X (used) on row 13
PIPS   DECT R10
       MOV  R11,*R10
       MOV  @M,R0
       CI   R0,1
       JHE  PP1
       LI   R0,1
PP1    NEG  R0
       AI   R0,9
       JGT  PP2
       CLR  R0
PP2    MOV  R0,R7
       LI   R0,14*32+23
       BL   @VSETW
       CLR  R3
PP3    LI   R1,LET0+14
       C    R3,R7
       JL   PP4
       LI   R1,LET0+23
PP4    SWPB R1
       MOVB R1,@VDPWD
       INC  R3
       CI   R3,8
       JL   PP3
       MOV  *R10+,R11
       RT
* CLRMSG: clear panel rows 15..22, cols 23..30
CLRMSG DECT R10
       MOV  R11,*R10
       LI   R3,15
CM7    MOV  R3,R0
       SLA  R0,5
       AI   R0,23
       LI   R2,8
       BL   @CLRP
       INC  R3
       CI   R3,23
       JL   CM7
       LI   R0,15
       LI   R1,8
       LI   R2,PA4
       BL   @SETAT
       BL   @MUTEIND
       MOV  *R10+,R11
       RT
* CLRALL: clear the whole text part of the panel rows 3..22
CLRALL DECT R10
       MOV  R11,*R10
       LI   R3,3
CA1    MOV  R3,R0
       SLA  R0,5
       AI   R0,23
       LI   R2,8
       BL   @CLRP
       INC  R3
       CI   R3,23
       JL   CA1
       LI   R0,3
       LI   R1,20
       LI   R2,PA4
       BL   @SETAT
       BL   @MUTEIND
       MOV  *R10+,R11
       RT
* PANEL: title (always) + level name
TITLEP DECT R10
       MOV  R11,*R10
       LI   R0,1*32+23
       LI   R1,T_TTL1
       BL   @PRT
       LI   R0,2*32+23
       LI   R1,T_TTL2
       BL   @PRT
       LI   R0,1
       LI   R1,2
       LI   R2,PA7
       BL   @SETAT
       MOV  *R10+,R11
       RT
* GAMEPAN: level + alphabet grid
GAMEPAN DECT R10
       MOV  R11,*R10
       BL   @CLRALL
       LI   R0,4*32+23
       LI   R1,T_LEVEL
       BL   @PRT
       MOV  @LVL,R1
       SLA  R1,1
       AI   R1,LNT
       MOV  *R1,R1
       LI   R0,5*32+23
       BL   @PRT
       LI   R0,7*32+23
       LI   R1,T_LTRS
       BL   @PRT
* alphabet grid rows 8..11
       CLR  R3
GP1    MOV  R3,R0
       SLA  R0,5
       AI   R0,8*32+23
       BL   @VSETW
       LI   R4,8
       MOV  R3,R5
       SLA  R5,3
GP2    LI   R1,>FF00
       CI   R5,26
       JHE  GP3
       MOV  R5,R1
       AI   R1,LET0
       SWPB R1
GP3    MOVB R1,@VDPWD
       INC  R5
       DEC  R4
       JNE  GP2
       INC  R3
       CI   R3,4
       JL   GP1
       LI   R0,16*32+23
       LI   R1,T_GUESS1
       BL   @PRT
       LI   R0,17*32+23
       LI   R1,T_GUESS2
       BL   @PRT
       LI   R0,13*32+23
       LI   R1,T_GSS
       BL   @PRT
       LI   R0,4
       LI   R1,2
       LI   R2,PA6
       BL   @SETAT
       LI   R0,7
       LI   R1,1
       LI   R2,PA7
       BL   @SETAT
       LI   R0,13
       LI   R1,1
       LI   R2,PA6
       BL   @SETAT
       LI   R0,14
       LI   R1,1
       LI   R2,PA7
       BL   @SETAT
       LI   R0,16
       LI   R1,2
       LI   R2,PA5
       BL   @SETAT
       BL   @BGIND
       BL   @PIPS
       MOV  *R10+,R11
       RT
* DRSTP: clear the word strip, underline the word
DRSTP  DECT R10
       MOV  R11,*R10
       LI   R0,21*32+3
       LI   R3,3
DS1    BL   @VSETW
       LI   R2,16
       LI   R1,>FE00
DS2    MOVB R1,@VDPWD
       DEC  R2
       JNE  DS2
       AI   R0,32
       DEC  R3
       JNE  DS1
       LI   R5,11
       S    @WLEN,R5
       MOV  R5,@WCOL
       LI   R0,23*32
       A    R5,R0
       BL   @VSETW
       MOV  @WLEN,R2
       JEQ  DS4
       LI   R1,>FD00
       LI   R3,>FC00
DS3    MOVB R1,@VDPWD
       MOVB R3,@VDPWD
       DEC  R2
       JNE  DS3
DS4    MOV  *R10+,R11
       RT
* PUTN: write the low byte of R1 to the VDP
PUTN   SWPB  R1
       MOVB R1,@VDPWD
       SWPB R1
       RT
* GENBG: R1 = letter index -> 2x2-tile glyph (3 planes x 32 bytes) in BIGBUF
GENBG  DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R7,*R10
       DECT R10
       MOV  R8,*R10
       SLA  R1,3
       AI   R1,D_FNT
       CLR  R2
GB1    MOVB *R1+,R4
       CLR  R5
       LI   R6,8
GB2    SLA  R5,2
       SLA  R4,1
       JNC  GB3
       ORI  R5,3
GB3    DEC  R6
       JNE  GB2
       LI   R7,PMASK
       LI   R8,3
       MOV  R2,R9
       ANDI R9,3
       SLA  R9,1
       CI   R2,4
       JL   GB4
       AI   R9,16
GB4    AI   R9,BIGBUF
GB5    CLR  R4
       MOV  *R7+,R0
       JEQ  GB6
       MOV  R5,R4
GB6    MOV  *R7+,R0
       JEQ  GB7
       MOV  R5,R0
       INV  R0
       SOC  R0,R4
GB7    MOVB R4,*R9
       MOVB R4,@1(R9)
       SWPB R4
       MOVB R4,@8(R9)
       MOVB R4,@9(R9)
       AI   R9,32
       DEC  R8
       JNE  GB5
       INC  R2
       CI   R2,8
       JL   GB1
       MOV  *R10+,R8
       MOV  *R10+,R7
       MOV  *R10+,R11
       RT
* REVL: reveal letter at position R3 (keeps R3, R7, R8)
REVL   DECT R10
       MOV  R11,*R10
       LI   R0,WRD
       A    R3,R0
       MOVB *R0,R1
       SRL  R1,8
       AI   R1,-'A'
       BL   @GENBG
       LI   R6,BIGBUF
       MOV  R3,R5
       SLA  R5,5
       AI   R5,>2800+POOL*8
       LI   R4,3
RV1    MOV  R5,R0
       MOV  R6,R1
       LI   R2,32
       BL   @VCOPY
       AI   R5,>0800
       AI   R6,32
       DEC  R4
       JNE  RV1
       MOV  @WCOL,R0
       A    R3,R0
       A    R3,R0
       AI   R0,21*32
       BL   @VSETW
       MOV  R3,R1
       SLA  R1,2
       AI   R1,POOL
       BL   @PUTN
       INC  R1
       BL   @PUTN
       MOV  @WCOL,R0
       A    R3,R0
       A    R3,R0
       AI   R0,22*32
       BL   @VSETW
       MOV  R3,R1
       SLA  R1,2
       AI   R1,POOL+2
       BL   @PUTN
       INC  R1
       BL   @PUTN
       LI   R0,SHN
       A    R3,R0
       LI   R1,>0100
       MOVB R1,*R0
       MOV  *R10+,R11
       RT
* REVALL: reveal every letter not yet shown
REVALL DECT R10
       MOV  R11,*R10
       CLR  R3
RA1    LI   R0,SHN
       A    R3,R0
       MOVB *R0,R1
       JNE  RA2
       BL   @REVL
RA2    INC  R3
       C    R3,@WLEN
       JL   RA1
       MOV  *R10+,R11
       RT
* GUESS: R1 = letter 'A'..'Z'.  Result R9: 0 = ignored, 1 = hit, 2 = miss
GUESS  DECT R10
       MOV  R11,*R10
       MOV  R1,R7
       SWPB R7
       MOV  R1,R2
       AI   R2,-'A'
       LI   R3,USD
       A    R2,R3
       MOVB *R3,R0
       JEQ  GU1
       CLR  R9
       JMP  GU9
GU1    LI   R0,>0100
       MOVB R0,*R3
       MOV  R2,R5
       SRL  R5,3
       SLA  R5,5
       AI   R5,8*32+23
       MOV  R2,R6
       ANDI R6,7
       A    R6,R5
       MOV  R5,R0
       BL   @VSETW
       LI   R1,>FF00
       MOVB R1,@VDPWD
       CLR  R8
       CLR  R3
GU2    LI   R0,WRD
       A    R3,R0
       CB   *R0,R7
       JNE  GU3
       INC  R8
       BL   @REVL
GU3    INC  R3
       C    R3,@WLEN
       JL   GU2
       A    R8,@NREV
       LI   R9,1
       MOV  R8,R8
       JNE  GU9
       LI   R9,2
GU9    MOV  *R10+,R11
       RT
* NEWGM: pick a word at the current level and start a game
NEWGM  DECT R10
       MOV  R11,*R10
       CLR  @INGM
       BL   @STOPMUS
       CLR  @WBSEL
       MOV  @LVL,R0
       SLA  R0,2
       AI   R0,LVT
       MOV  *R0+,R3
       MOV  *R0,R4
       BL   @RAND
       CLR  R1
       MOV  R0,R2
       DIV  R4,R1
       SLA  R2,3
       A    R3,R2
       LI   R5,WRD
       LI   R6,4
NG1    MOV  *R2+,*R5+
       DEC  R6
       JNE  NG1
       CLR  @DBSEL
       CLR  R6
       LI   R5,WRD
NG2    MOVB *R5+,R0
       JEQ  NG3
       INC  R6
       CI   R6,8
       JL   NG2
NG3    MOV  R6,@WLEN
       LI   R5,SHN
       LI   R6,4
NG4    CLR  *R5+
       DEC  R6
       JNE  NG4
       LI   R5,USD
       LI   R6,14
NG5    CLR  *R5+
       DEC  R6
       JNE  NG5
       CLR  @NREV
       CLR  @M
       CLR  @VIS
       CLR  @DSC
       LI   R1,124
       MOV  R1,@HX
       LI   R1,ENTY
       MOV  R1,@HY
       CLR  @FLP
       CLR  @HOPO
       CLR  @GPOSE
       CLR  @HOLV
       LI   R0,13
       MOV  R0,@ST
       CLR  @CNT
       BL   @DRSTP
       BL   @GAMEPAN
       MOV  *R10+,R11
       RT
* LVLSEL: show the level menu
LVLSEL DECT R10
       MOV  R11,*R10
       MOV  @MUSPTR,R0
       JNE  LVM1
       LI   R1,D_TITLE
       BL   @PLAYMUS
LVM1
       CLR  @WLEN
       BL   @DRSTP
       BL   @CLRALL
       BL   @TITLEP
       CLR  R0
       MOV  R0,@M
       BL   @SETPOS
       MOV  R1,@HX
       MOV  R2,@HY
       CLR  @VIS
       CLR  @FLP
       LI   R0,6*32+23
       LI   R1,T_CH1
       BL   @PRT
       LI   R0,7*32+23
       LI   R1,T_CH2
       BL   @PRT
       LI   R0,10*32+23
       LI   R1,T_E
       BL   @PRT
       LI   R0,12*32+23
       LI   R1,T_M
       BL   @PRT
       LI   R0,14*32+23
       LI   R1,T_H
       BL   @PRT
       LI   R0,16*32+23
       LI   R1,T_A
       BL   @PRT
       LI   R0,6
       LI   R1,2
       LI   R2,PA6
       BL   @SETAT
       LI   R0,10
       LI   R1,7
       LI   R2,PA5
       BL   @SETAT
       BL   @BGIND
       LI   R0,12
       MOV  R0,@ST
       MOV  *R10+,R11
       RT
* MSGP: R1 = message string on row 14 (clears the message area)
MSGP   DECT R10
       MOV  R11,*R10
       MOV  R1,R4
       MOV  R1,R8
       BL   @CLRMSG
       LI   R0,16*32+23
       MOV  R8,R1
       BL   @PRT
       LI   R0,16
       LI   R1,2
       LI   R2,PA5
       BL   @SETAT
       LI   R1,>E8AF
       LI   R2,>0236
       CI   R8,T_WIN
       JNE  MP1
       LI   R2,>0161
MP1    CI   R8,T_LOSE
       JNE  MP2
       LI   R2,>0711
MP2    BL   @SETBG
       MOV  *R10+,R11
       RT
* PROMPT: play-again prompt, state 11
PROMPT DECT R10
       MOV  R11,*R10
       LI   R0,18*32+23
       LI   R1,T_AG1
       BL   @PRT
       LI   R0,19*32+23
       LI   R1,T_AG2
       BL   @PRT
       LI   R0,18
       LI   R1,4
       LI   R2,PA7
       BL   @SETAT
       LI   R0,20*32+23
       LI   R1,T_YN
       BL   @PRT
       LI   R0,21*32+23
       LI   R1,T_YN2
       BL   @PRT
       LI   R0,11
       MOV  R0,@ST
       MOV  *R10+,R11
       RT
HNAM   EQU  >3400
HATT   EQU  >3A00
* VRD: R0 = VRAM address, R1 = RAM buffer, R2 = count
VRD    SWPB R0
       MOVB R0,@VDPWA
       SWPB R0
       MOVB R0,@VDPWA
VRD1   MOVB @VDPRD,*R1+
       DEC  R2
       JNE  VRD1
       RT
* LDHG: (the + = 7 glyphs are now permanent tiles PPL/PEQ/P7)
LDHG   RT
* HELP: full-screen help text; scene is saved and restored
HELP   DECT R10
       MOV  R11,*R10
       CLR  R0
       LI   R1,HNAM
       LI   R2,768
       BL   @VRD
       LI   R0,>0800
       LI   R1,HATT
       LI   R2,768
       BL   @VRD
       LI   R0,>0700
       BL   @VSETW
       LI   R1,>D000
       MOVB R1,@VDPWD
       BL   @LDHG
       CLR  R0
       LI   R1,>FF00
       LI   R2,768
       BL   @VFILL
       LI   R0,>0800
       LI   R1,TXA*256
       LI   R2,768
       BL   @VFILL
       LI   R3,HLP
HP2    MOVB *R3+,R0
       JEQ  HP4
       SRL  R0,8
       SLA  R0,5
       MOVB *R3+,R1
       SRL  R1,8
       A    R1,R0
       MOV  R3,R1
HP3    MOVB *R3+,R2
       JNE  HP3
       BL   @PRT
       JMP  HP2
HP4    BL   @WAITVS
       BL   @SNDTICK
       BL   @GETKEY
       CI   R1,2
       JNE  HP5
       B    @QUIT
HP5    MOV  R1,R1
       JEQ  HP4
       CI   R1,1
       JEQ  HP4
       CI   R1,3
       JNE  HP5A
       BL   @MUTETG
       JMP  HP4
HP5A
       CLR  R0
       LI   R1,HNAM
       LI   R2,768
       BL   @VCOPY
       LI   R0,>0800
       LI   R1,HATT
       LI   R2,768
       BL   @VCOPY
       CLR  R3
HP6    C    R3,@WLEN
       JHE  HP9
       LI   R0,SHN
       A    R3,R0
       MOVB *R0,R1
       JEQ  HP7
       BL   @REVL
HP7    INC  R3
       JMP  HP6
HP9    MOV  *R10+,R11
       RT
* TTLWD: R1 = 8-byte word, R2 = length: show it in big letters in the strip (no underline)
TTLWD  DECT R10
       MOV  R11,*R10
       LI   R5,WRD
       LI   R6,4
TW0    MOV  *R1+,*R5+
       DEC  R6
       JNE  TW0
       MOV  R2,@WLEN
       LI   R5,SHN
       LI   R6,4
TW3    CLR  *R5+
       DEC  R6
       JNE  TW3
       BL   @DRSTP
       LI   R0,23*32+3
       LI   R2,16
       BL   @CLRN
       BL   @REVALL
       MOV  *R10+,R11
       RT
* CLRN: R0 = address, R2 = count -> navy strip tile
CLRN   DECT R10
       MOV  R11,*R10
       BL   @VSETW
       LI   R1,>FE00
CN1    MOVB R1,@VDPWD
       DEC  R2
       JNE  CN1
       MOV  *R10+,R11
       RT
* TITSCR: title screen (scene stays, wizard away)
TITSCR DECT R10
       MOV  R11,*R10
       LI   R1,D_TITLE
       BL   @PLAYMUS
       CLR  @WLEN
       BL   @DRSTP
       BL   @CLRALL
       BL   @TITLEP
       CLR  @M
       CLR  @VIS
       CLR  @FLP
       LI   R0,6*32+23
       LI   R1,T_CR1
       BL   @PRT
       LI   R0,7*32+26
       LI   R1,T_CR0
       BL   @PRT
       LI   R0,8*32+24
       LI   R1,T_CR2
       BL   @PRT
       LI   R0,9*32+23
       LI   R1,T_CR3
       BL   @PRT
       LI   R0,10*32+23
       LI   R1,T_CR4
       BL   @PRT
       LI   R0,11*32+25
       LI   R1,T_CR5
       BL   @PRT
       LI   R0,17*32+24
       LI   R1,T_PR1
       BL   @PRT
       LI   R0,18*32+23
       LI   R1,T_PR2
       BL   @PRT
       BL   @LDHG
       LI   R0,20*32+24
       LI   R1,T_HK1
       BL   @PRT
       LI   R0,21*32+23
       LI   R1,T_HK2
       BL   @PRT
       LI   R0,6
       LI   R1,6
       LI   R2,PA5
       BL   @SETAT
       LI   R0,17
       LI   R1,2
       LI   R2,PA6
       BL   @SETAT
       LI   R0,20
       LI   R1,2
       LI   R2,PA7
       BL   @SETAT
       BL   @BGIND
       LI   R0,16
       MOV  R0,@ST
       CLR  @CNT
       MOV  *R10+,R11
       RT
