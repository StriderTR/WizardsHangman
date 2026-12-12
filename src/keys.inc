KEYSCAN CLR R5
       CLR  R6
       CLR  R2
KS1    MOV  R2,R3
       SWPB R3
       LI   R12,>0024
       LDCR R3,3
       LI   R4,12
KSD    DEC  R4
       JNE  KSD
       LI   R12,>0006
       STCR R3,8
       SRL  R3,8
       INV  R3
       ANDI R3,>00FF
       MOV  R2,R2
       JNE  KS2
       MOV  R3,R5
       ANDI R3,>0007
KS2    MOV  R3,R3
       JEQ  KS5
       MOV  R6,R6
       JNE  KS5
       CLR  R7
KS3    MOV  R3,R4
       ANDI R4,1
       JNE  KS4
       SRL  R3,1
       INC  R7
       JMP  KS3
KS4    MOV  R2,R4
       SLA  R4,3
       A    R7,R4
       MOVB @KEYTAB(R4),R6
       SRL  R6,8
KS5    INC  R2
       CI   R2,6
       JL   KS1
       ANDI R5,>0010
       JEQ  KS8
       LI   R3,FCTNTAB
KS6    MOVB *R3+,R4
       JEQ  KS7
       SRL  R4,8
       MOVB *R3+,R7
       SRL  R7,8
       C    R4,R6
       JNE  KS6
       MOV  R7,R6
       JMP  KS8
KS7    CLR  R6
KS8    MOV  R6,R1
       RT
* GETKEY: R1 = a newly pressed key, else 0
GETKEY DECT R10
       MOV  R11,*R10
       BL   @KEYSCAN
       SWPB R1
       CB   R1,@LASTK
       JEQ  GK0
       MOVB R1,@LASTK
       SRL  R1,8
       JMP  GK9
GK0    CLR  R1
GK9    MOV  *R10+,R11
       RT
KEYTAB BYTE >3D,>20,>0D,0,0,0,0,0
       BYTE >2E,>4C,>4F,>39,>32,>53,>57,>58
       BYTE >2C,>4B,>49,>38,>33,>44,>45,>43
       BYTE >4D,>4A,>55,>37,>34,>46,>52,>56
       BYTE >4E,>48,>59,>36,>35,>47,>54,>42
       BYTE >2F,>3B,>50,>30,>31,>41,>51,>5A
FCTNTAB BYTE >37,>01,>3D,>02,>4D,>03,0,0
       EVEN
