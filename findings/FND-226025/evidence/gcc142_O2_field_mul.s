call_fe_mul:
; start of function
; framesize_regs:     14
; framesize_locals:   118
; framesize_outgoing: 0
; framesize:          132
; elim ap -> fp       16
; elim fp -> sp       118
; saved regs: R4 R5 R6 R7 R8 R9 R10
        ; start of prologue
        PUSHM.W #7, R10    ;,
        SUB.W   #118, R1       ;,
        ; end of prologue
        MOV.W   R12, 32(R1)    ; tmp279, %sfp
        MOV.W   R13, 28(R1)    ; tmp280, %sfp
        MOV.W   R14, 16(R1)    ; tmp281, %sfp
        MOV.W   R1, R12        ;,
        ADD.W   #34, R12       ;,
        MOV.W   R12, 30(R1)    ;, %sfp
        ADD.W   #4, R13        ;, tmp280
        MOV.W   R13, 20(R1)    ; tmp280, %sfp
 ; /app/example.c:21946:         uint64_t hi = 0;
        MOV.W   R14, 18(R1)    ; tmp281, %sfp
        MOV.W   R12, 10(R1)    ;, %sfp
 ; /app/example.c:21942:     uint64_t c = 0;
        MOV.B   #0, R6         ;, lo
        MOV.B   #0, R4         ;, lo
        MOV.B   #0, R5         ;, lo
        MOV.W   #0, @R1        ;, %sfp
 ; /app/example.c:21944:     for (k = 0; k < 21; k++) {
        MOV.W   #0, 12(R1)     ;, %sfp
        MOV.W   28(R1), R13    ; %sfp,
        ADD.W   #84, R13       ;,
        MOV.W   R13, 26(R1)    ;, %sfp
.L113:
        MOV.W   18(R1), R7     ; %sfp, ivtmp.94
        MOV.W   28(R1), 2(R1)  ; %sfp, %sfp
        BR      #.L119       ;
.L144:
        MOV.W   R14, R7        ; ivtmp.94, ivtmp.94
.L119:
 ; /app/example.c:21948:             lo += (uint64_t)a[i] * b[k - i];
        MOV.W   2(R1), R14     ; %sfp,
        ADD.W   #4, 2(R1)      ;, %sfp
        MOV.W   @R14+, R12     ; MEM[(const uint32_t *)_121], _13
        MOV.W   @R14+, R13     ; MEM[(const uint32_t *)_121], _13
 ; /app/example.c:21948:             lo += (uint64_t)a[i] * b[k - i];
        MOV.W   2(R7), R9      ; MEM[(const uint32_t *)_120], _21
 ; /app/example.c:21948:             lo += (uint64_t)a[i] * b[k - i];
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.W   @R7, R8        ; MEM[(const uint32_t *)_120],
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
 ; /app/example.c:21948:             lo += (uint64_t)a[i] * b[k - i];
        MOV.W   R6, R9         ; lo, tmp191
        ADD.W   R12, R9        ; tmp282, tmp191
        MOV.B   #1, R10        ;, tmp88
        CMP.W   R6, R9 { JLO  .L114        ; lo, tmp191,,
        MOV.B   #0, R10        ;, tmp88
.L114:
        ADD.W   R4, R13        ; lo, tmp192
        MOV.B   #1, R12        ;, tmp90
        CMP.W   R4, R13 { JLO .L115      ; lo, tmp192,,
        MOV.B   #0, R12        ;, tmp90
.L115:
        ADD.W   R13, R10       ; tmp192, tmp92
        MOV.B   #1, R8         ;, tmp93
        CMP.W   R13, R10 { JLO        .L116    ; tmp192, tmp92,,
        MOV.B   #0, R8         ;, tmp93
.L116:
        BIS.W   R8, R12        ; tmp90, tmp93
        ADD.W   R5, R14        ; lo, tmp193
        MOV.B   #1, R13        ;, tmp94
        CMP.W   R5, R14 { JLO .L117      ; lo, tmp193,,
        MOV.B   #0, R13        ;, tmp94
.L117:
        ADD.W   R14, R12       ; tmp193, tmp96
        MOV.B   #1, R8         ;, tmp97
        CMP.W   R14, R12 { JLO        .L118    ; tmp193, tmp96,,
        MOV.B   #0, R8         ;, tmp97
.L118:
        BIS.W   R8, R13        ; tmp94, tmp97
        ADD.W   @R1, R15       ; %sfp, tmp194
        ADD.W   R15, R13       ; tmp194, tmp98
        MOV.W   R9, R6         ; tmp191, lo
        MOV.W   R10, R4        ; tmp92, lo
        MOV.W   R12, R5        ; tmp96, lo
        MOV.W   R13, @R1       ; tmp98, %sfp
 ; /app/example.c:21947:         for (i = 0; i <= k; i++) {
        MOV.W   R7, R14        ; ivtmp.94, ivtmp.94
        ADD.W   #-4, R14       ;, ivtmp.94
        CMP.W   R7, 16(R1) { JNE      .L144        ; ivtmp.94, %sfp,,
 ; /app/example.c:21950:         for (i = k + 1; i < 21; i++) {
        MOV.W   R10, 22(R1)    ; tmp92, %sfp
        MOV.W   R12, 14(R1)    ; tmp96, %sfp
        MOV.W   R13, 8(R1)     ; tmp98, %sfp
        MOV.W   R9, 24(R1)     ; tmp191, %sfp
        ADD.W   #1, 12(R1)     ;, %sfp
 ; /app/example.c:21950:         for (i = k + 1; i < 21; i++) {
        CMP.W   #21, 12(R1) { JEQ     .L120      ;, %sfp,,
        MOV.W   16(R1), R7     ; %sfp, ivtmp.86
        ADD.W   #80, R7        ;, ivtmp.86
        MOV.W   20(R1), @R1    ; %sfp, %sfp
 ; /app/example.c:21946:         uint64_t hi = 0;
        MOV.B   #0, R4         ;, hi
        MOV.B   #0, R5         ;, hi
        MOV.B   #0, R6         ;, hi
        MOV.W   #0, 2(R1)      ;, %sfp
.L126:
 ; /app/example.c:21951:             hi += (uint64_t)a[i] * b[k + 21 - i];
        MOV.W   @R1, R14       ; %sfp,
        ADD.W   #4, @R1        ;, %sfp
        MOV.W   @R14+, R12     ; MEM[(const uint32_t *)_134], _31
        MOV.W   @R14+, R13     ; MEM[(const uint32_t *)_134], _31
 ; /app/example.c:21951:             hi += (uint64_t)a[i] * b[k + 21 - i];
        MOV.W   2(R7), R9      ; MEM[(const uint32_t *)_133], _39
 ; /app/example.c:21951:             hi += (uint64_t)a[i] * b[k + 21 - i];
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.W   @R7, R8        ; MEM[(const uint32_t *)_133],
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
 ; /app/example.c:21951:             hi += (uint64_t)a[i] * b[k + 21 - i];
        MOV.W   R4, R9         ; hi, tmp207
        ADD.W   R12, R9        ; tmp286, tmp207
        MOV.B   #1, R10        ;, tmp104
        CMP.W   R4, R9 { JLO  .L121        ; hi, tmp207,,
        MOV.B   #0, R10        ;, tmp104
.L121:
        ADD.W   R5, R13        ; hi, tmp208
        MOV.B   #1, R12        ;, tmp106
        CMP.W   R5, R13 { JLO .L122      ; hi, tmp208,,
        MOV.B   #0, R12        ;, tmp106
.L122:
        ADD.W   R13, R10       ; tmp208, tmp108
        MOV.B   #1, R8         ;, tmp109
        CMP.W   R13, R10 { JLO        .L123    ; tmp208, tmp108,,
        MOV.B   #0, R8         ;, tmp109
.L123:
        BIS.W   R8, R12        ; tmp106, tmp109
        ADD.W   R6, R14        ; hi, tmp209
        MOV.B   #1, R13        ;, tmp110
        CMP.W   R6, R14 { JLO .L124      ; hi, tmp209,,
        MOV.B   #0, R13        ;, tmp110
.L124:
        ADD.W   R14, R12       ; tmp209, tmp112
        MOV.B   #1, R8         ;, tmp113
        CMP.W   R14, R12 { JLO        .L125    ; tmp209, tmp112,,
        MOV.B   #0, R8         ;, tmp113
.L125:
        BIS.W   R8, R13        ; tmp110, tmp113
        ADD.W   2(R1), R15     ; %sfp, tmp210
        ADD.W   R15, R13       ; tmp210, tmp114
        MOV.W   R9, R4         ; tmp207, hi
        MOV.W   R10, R5        ; tmp108, hi
        MOV.W   R12, R6        ; tmp112, hi
        MOV.W   R13, 2(R1)     ; tmp114, %sfp
 ; /app/example.c:21950:         for (i = k + 1; i < 21; i++) {
        ADD.W   #-4, R7        ;, ivtmp.86
        CMP.W   @R1, 26(R1) { JNE     .L126      ; %sfp, %sfp,,
        MOV.W   R10, @R1       ; tmp108, %sfp
        MOV.W   R12, 4(R1)     ; tmp112, %sfp
        MOV.W   R13, 6(R1)     ; tmp114, %sfp
        MOV.W   R9, R5         ; tmp207, tmp207
 ; /app/example.c:21953:         lo += (hi & M) << 4;
        MOV.W   R9, R8         ; tmp207,
        MOV.W   R10, R9        ; tmp108,
        MOV.W   R12, R10       ; tmp112,
        MOV.W   2(R1), R11     ; %sfp,
        MOV.B   #4, R12        ;,
        CALL    #__mspabi_sllll  ;,
        AND.W   #-16, R12      ; _45,
        AND.W   #8191, R13     ; _45,
 ; /app/example.c:21953:         lo += (hi & M) << 4;
        MOV.W   24(R1), R6     ; %sfp, tmp227
        ADD.W   R12, R6        ; _45, tmp227
        MOV.B   #1, R15        ;, tmp133
        CMP.W   R12, R6 { JLO .L134      ; _45, tmp227,,
        MOV.B   #0, R15        ;, tmp133
.L134:
        MOV.W   22(R1), R14    ; %sfp, tmp228
        ADD.W   R13, R14       ; _45, tmp228
        MOV.B   #1, R12        ;, tmp135
        CMP.W   R13, R14 { JLO        .L135    ; _45, tmp228,,
        MOV.B   #0, R12        ;, tmp135
.L135:
        MOV.W   R15, R7        ; tmp133, tmp137
        ADD.W   R14, R7        ; tmp228, tmp137
        MOV.B   #1, R13        ;, tmp138
        CMP.W   R14, R7 { JLO .L136      ; tmp228, tmp137,,
        MOV.B   #0, R13        ;, tmp138
.L136:
        BIS.W   R13, R12       ; tmp135, tmp138
        MOV.B   #0, R13        ;, tmp139
        ADD.W   14(R1), R12    ; %sfp, tmp135
        MOV.W   R12, 2(R1)     ; tmp135, %sfp
        MOV.B   #1, R12        ;, tmp142
        CMP.W   14(R1), 2(R1) { JLO   .L138  ; %sfp, %sfp,,
        MOV.B   #0, R12        ;, tmp142
.L138:
        BIS.W   R12, R13       ; tmp139, tmp142
        ADD.W   8(R1), R13     ; %sfp, tmp139
        MOV.W   R13, 8(R1)     ; tmp139, %sfp
 ; /app/example.c:21955:             t[k] = (uint32_t)(lo & M);
        MOV.W   10(R1), R13    ; %sfp,
        MOV.W   R6, @R13       ; tmp227, MEM[(long unsigned int *)_107]
        MOV.W   R7, R14        ; tmp137,
        AND.W   #511, R14      ;,
        MOV.W   R14, 2(R13)    ;, MEM[(long unsigned int *)_107]
        ADD.W   #4, R13        ;,
        MOV.W   R13, 10(R1)    ;, %sfp
 ; /app/example.c:21956:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   R5, R8         ; tmp207,
        MOV.W   @R1, R9        ; %sfp,
        MOV.W   4(R1), R10     ; %sfp,
        MOV.W   6(R1), R11     ; %sfp,
        MOV.B   #25, R12       ;,
        CALL    #__mspabi_srlll  ;,
 ; /app/example.c:21956:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   R12, R8        ; tmp297,
        MOV.W   R13, R9        ; tmp298,
        MOV.W   R14, R10       ; tmp299,
        MOV.W   R15, R11       ; tmp300,
        MOV.B   #4, R12        ;,
        CALL    #__mspabi_sllll  ;,
        MOV.W   R12, R4        ; tmp301, _51
        MOV.W   R13, R5        ; tmp302, _51
        MOV.W   R14, @R1       ; tmp303, %sfp
        MOV.W   R15, 4(R1)     ; tmp304, %sfp
 ; /app/example.c:21956:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   R6, R8         ; tmp227,
        MOV.W   R7, R9         ; tmp137,
        MOV.W   2(R1), R10     ; %sfp,
        MOV.W   8(R1), R11     ; %sfp,
        MOV.B   #25, R12       ;,
        CALL    #__mspabi_srlll  ;,
 ; /app/example.c:21956:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   R4, R6         ; _51, tmp243
        ADD.W   R12, R6        ; tmp305, tmp243
        MOV.B   #1, R10        ;, tmp148
        CMP.W   R4, R6 { JLO  .L139        ; _51, tmp243,,
        MOV.B   #0, R10        ;, tmp148
.L139:
        ADD.W   R5, R13        ; _51, tmp244
        MOV.B   #1, R12        ;, tmp150
        CMP.W   R5, R13 { JLO .L140      ; _51, tmp244,,
        MOV.B   #0, R12        ;, tmp150
.L140:
        MOV.W   R10, R4        ; tmp148, tmp152
        ADD.W   R13, R4        ; tmp244, tmp152
        MOV.B   #1, R10        ;, tmp153
        CMP.W   R13, R4 { JLO .L141      ; tmp244, tmp152,,
        MOV.B   #0, R10        ;, tmp153
.L141:
        BIS.W   R10, R12       ; tmp150, tmp153
        ADD.W   @R1, R14       ; %sfp, tmp245
        MOV.B   #1, R13        ;, tmp154
        CMP.W   @R1, R14 { JLO        .L142    ; %sfp, tmp245,,
        MOV.B   #0, R13        ;, tmp154
.L142:
        MOV.W   R12, R5        ; tmp150, tmp156
        ADD.W   R14, R5        ; tmp245, tmp156
        MOV.B   #1, R12        ;, tmp157
        CMP.W   R14, R5 { JLO .L143      ; tmp245, tmp156,,
        MOV.B   #0, R12        ;, tmp157
.L143:
        BIS.W   R12, R13       ; tmp154, tmp157
        MOV.W   4(R1), R12     ; %sfp, tmp246
        ADD.W   R15, R12       ; _49, tmp246
        ADD.W   R12, R13       ; tmp246, tmp154
        MOV.W   R13, @R1       ; tmp154, %sfp
        ADD.W   #4, 20(R1)     ;, %sfp
        ADD.W   #4, 18(R1)     ;, %sfp
        BR      #.L113       ;
.L120:
 ; /app/example.c:21958:             t[20] = (uint32_t)(lo & MTOP);
        MOV.W   24(R1), 114(R1)        ; %sfp, t[20]
        MOV.W   22(R1), R12    ; %sfp,
        AND.B   #31, R12       ;,
        MOV.W   R12, 116(R1)   ;, t[20]
 ; /app/example.c:21959:             c = lo >> 21;
        MOV.W   24(R1), R8     ; %sfp,
        MOV.W   22(R1), R9     ; %sfp,
        MOV.W   14(R1), R10    ; %sfp,
        MOV.W   @R1, R11       ; %sfp,
        MOV.B   #21, R12       ;,
        CALL    #__mspabi_srlll  ;,
 ; /app/example.c:21962:     c += t[0];
        MOV.W   34(R1), R10    ; t[0], _57
        MOV.W   36(R1), R7     ; t[0], _57
 ; /app/example.c:21962:     c += t[0];
        MOV.W   R10, R8        ; _57, tmp215
        ADD.W   R12, R8        ; tmp290, tmp215
        MOV.B   #1, R9         ;, tmp118
        CMP.W   R10, R8 { JLO .L128      ; _57, tmp215,,
        MOV.B   #0, R9         ;, tmp118
.L128:
        ADD.W   R7, R13        ; _57, tmp216
        MOV.B   #1, R10        ;, tmp120
        CMP.W   R7, R13 { JLO .L129      ; _57, tmp216,,
        MOV.B   #0, R10        ;, tmp120
.L129:
        ADD.W   R13, R9        ; tmp216, tmp122
        MOV.B   #1, R12        ;, tmp123
        CMP.W   R13, R9 { JLO .L130      ; tmp216, tmp122,,
        MOV.B   #0, R12        ;, tmp123
.L130:
        BIS.W   R12, R10       ; tmp120, tmp123
        MOV.B   #0, R11        ;, tmp124
        ADD.W   R14, R10       ; c, tmp126
        MOV.B   #1, R12        ;, tmp127
        CMP.W   R14, R10 { JLO        .L132    ; c, tmp126,,
        MOV.B   #0, R12        ;, tmp127
.L132:
        BIS.W   R12, R11       ; tmp124, tmp127
 ; /app/example.c:21963:     t[0] = (uint32_t)(c & M);
        MOV.W   R8, 34(R1)     ; tmp215, t[0]
        MOV.W   R9, R13        ; tmp122,
        AND.W   #511, R13      ;,
        MOV.W   R13, 36(R1)    ;, t[0]
 ; /app/example.c:21964:     t[1] += (uint32_t)(c >> 25);
        ADD.W   R15, R11       ; c,
        MOV.B   #25, R12       ;,
        CALL    #__mspabi_srlll  ;,
        MOV.W   R13, R5        ;,
        MOV.W   R14, R6        ;,
        MOV.W   R15, R7        ;,
 ; /app/example.c:21964:     t[1] += (uint32_t)(c >> 25);
        ADD     R12, 38(R1) { ADDC        R13, 40(R1)      ;, t[1]
        MOV.W   32(R1), R12    ; %sfp, ivtmp.78
        MOV.W   R1, R4         ;, _146
        ADD.W   #118, R4       ;, _146
        MOV.W   30(R1), R13    ; %sfp, ivtmp.76
.L133:
 ; /app/example.c:21966:         r[k] = t[k];
        MOV.W   @R13+, @R12    ; MEM[(long unsigned int *)_149], MEM[(uint32_t *)_148]
        MOV.W   @R13+, 2(R12)  ; MEM[(long unsigned int *)_149], MEM[(uint32_t *)_148]
        ADD.W   #4, R12        ;, ivtmp.78
 ; /app/example.c:21965:     for (k = 0; k < 21; k++) {
        CMP.W   R13, R4 { JNE .L133      ; ivtmp.76, _146,,
 ; /app/example.c:23025: void call_fe_mul(p521_fe *r, const p521_fe *a, const p521_fe *b) { p521_fe_impl_mul(r, a, b); }
        ; start of epilogue
        ADD.W   #118, R1       ;,
        POPM.W  #7, r10      ;,,
        RET     
        .size   call_fe_mul,
call_fe_sqr:
; start of function
; framesize_regs:     14
; framesize_locals:   120
; framesize_outgoing: 0
; framesize:          134
; elim ap -> fp       16
; elim fp -> sp       120
; saved regs: R4 R5 R6 R7 R8 R9 R10
        ; start of prologue
        PUSHM.W #7, R10    ;,
        SUB.W   #120, R1       ;,
        ; end of prologue
        MOV.W   R12, 34(R1)    ; tmp632, %sfp
        MOV.W   R13, 14(R1)    ; tmp633, %sfp
        MOV.W   R1, R12        ;,
        ADD.W   #36, R12       ;,
        MOV.W   R12, 32(R1)    ;, %sfp
 ; /app/example.c:22516:     p521_fe_sqr_inner(r->n, a->n);
        MOV.W   R13, 16(R1)    ; tmp633, %sfp
        MOV.W   R12, 20(R1)    ;, %sfp
 ; /app/example.c:21974:     uint64_t c = 0;
        MOV.B   #0, R7         ;, lo
        MOV.W   #0, @R1        ;, %sfp
        MOV.B   #0, R5         ;, lo
        MOV.W   #0, 4(R1)      ;, %sfp
 ; /app/example.c:21976:     for (k = 0; k < 21; k++) {
        MOV.W   #0, 6(R1)      ;, %sfp
 ; /app/example.c:21983:             lo += ((uint64_t)a[i] * a[k - i]) << 1;
        MOV.B   #1, R4         ;, tmp630
.L89:
 ; /app/example.c:21979:         int half_lo = k >> 1;
        MOV.W   6(R1), R12     ; %sfp, half_lo
        RRAM.W  #1, R12      ; half_lo,
 ; /app/example.c:21980:         int hi_start = k + 1;
        MOV.W   6(R1), R13     ; %sfp,
        ADD.W   #1, R13        ;,
        MOV.W   R13, 22(R1)    ;, %sfp
        MOV.W   6(R1), R14     ; %sfp,
        ADD.W   #21, R14       ;,
        MOV.W   R14, 24(R1)    ;, %sfp
 ; /app/example.c:21981:         int hi_mid = (k + 21) >> 1;
        RRAM.W  #1, R14      ;,
        MOV.W   R14, 18(R1)    ;, %sfp
 ; /app/example.c:21982:         for (i = 0; i < half_lo; i++) {
        CMP.W   #0, R12 { JEQ .L110      ;, half_lo,,
        RLAM.W  #2, R12      ; half_lo,
        MOV.W   R12, 10(R1)    ; half_lo, %sfp
        MOV.W   14(R1), R13    ; %sfp,
        ADD.W   R12, R13       ; half_lo,
        MOV.W   R13, 12(R1)    ;, %sfp
        MOV.W   16(R1), R6     ; %sfp, ivtmp.51
        MOV.W   14(R1), 2(R1)  ; %sfp, %sfp
.L13:
 ; /app/example.c:21983:             lo += ((uint64_t)a[i] * a[k - i]) << 1;
        MOV.W   2(R1), R14     ; %sfp,
        ADD.W   #4, 2(R1)      ;, %sfp
        MOV.W   @R14+, R12     ; MEM[(const uint32_t *)_201], _16
        MOV.W   @R14+, R13     ; MEM[(const uint32_t *)_201], _16
 ; /app/example.c:21983:             lo += ((uint64_t)a[i] * a[k - i]) << 1;
        MOV.W   2(R6), R9      ; MEM[(const uint32_t *)_200], _23
 ; /app/example.c:21983:             lo += ((uint64_t)a[i] * a[k - i]) << 1;
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.W   @R6, R8        ; MEM[(const uint32_t *)_200],
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
        MOV.W   R14, R8        ; tmp636, _24
 ; /app/example.c:21983:             lo += ((uint64_t)a[i] * a[k - i]) << 1;
        MOV.W   R12, R9        ; _24, _25
        RLAM.W  #1, R9       ; _25,
        MOV.W   R4, R14        ; tmp630, tmp136
        CMP.W   R12, R9 { JLO .L3        ; _24, _25,,
        MOV.B   #0, R14        ;, tmp136
.L3:
        MOV.W   R13, R11       ; _24, _25
        RLAM.W  #1, R11      ; _25,
        MOV.B   #1, R10        ;, tmp138
        CMP.W   R13, R11 { JLO        .L4      ; _24, _25,,
        MOV.B   #0, R10        ;, tmp138
.L4:
        ADD.W   R11, R14       ; _25, tmp140
        MOV.W   R4, R12        ; tmp630, tmp141
        CMP.W   R11, R14 { JLO        .L5      ; _25, tmp140,,
        MOV.B   #0, R12        ;, tmp141
.L5:
        BIS.W   R12, R10       ; tmp138, tmp141
        MOV.W   R8, R11        ; _24, _25
        RLAM.W  #1, R11      ; _25,
        MOV.B   #1, R12        ;, tmp142
        CMP.W   R8, R11 { JLO .L6        ; _24, _25,,
        MOV.B   #0, R12        ;, tmp142
.L6:
        MOV.W   R10, R13       ; tmp138, tmp144
        ADD.W   R11, R13       ; _25, tmp144
        MOV.W   R4, R10        ; tmp630, tmp145
        CMP.W   R11, R13 { JLO        .L7      ; _25, tmp144,,
        MOV.B   #0, R10        ;, tmp145
.L7:
        BIS.W   R10, R12       ; tmp142, tmp145
        RLAM.W  #1, R15      ; _25,
        ADD.W   R12, R15       ; tmp142, _25
 ; /app/example.c:21983:             lo += ((uint64_t)a[i] * a[k - i]) << 1;
        ADD.W   R7, R9         ; lo, tmp403
        MOV.W   R4, R8         ; tmp630, tmp148
        CMP.W   R7, R9 { JLO  .L8  ; lo, tmp403,,
        MOV.B   #0, R8         ;, tmp148
.L8:
        ADD.W   @R1, R14       ; %sfp, tmp404
        MOV.B   #1, R12        ;, tmp150
        CMP.W   @R1, R14 { JLO        .L9      ; %sfp, tmp404,,
        MOV.B   #0, R12        ;, tmp150
.L9:
        ADD.W   R14, R8        ; tmp404, tmp152
        MOV.W   R4, R10        ; tmp630, tmp153
        CMP.W   R14, R8 { JLO .L10       ; tmp404, tmp152,,
        MOV.B   #0, R10        ;, tmp153
.L10:
        BIS.W   R10, R12       ; tmp150, tmp153
        ADD.W   R5, R13        ; lo, tmp405
        MOV.B   #1, R14        ;, tmp154
        CMP.W   R5, R13 { JLO .L11       ; lo, tmp405,,
        MOV.B   #0, R14        ;, tmp154
.L11:
        ADD.W   R13, R12       ; tmp405, tmp156
        MOV.W   R4, R10        ; tmp630, tmp157
        CMP.W   R13, R12 { JLO        .L12     ; tmp405, tmp156,,
        MOV.B   #0, R10        ;, tmp157
.L12:
        BIS.W   R10, R14       ; tmp154, tmp157
        ADD.W   4(R1), R15     ; %sfp, tmp406
        MOV.W   R9, R7         ; tmp403, lo
        MOV.W   R8, @R1        ; tmp152, %sfp
        MOV.W   R12, R5        ; tmp156, lo
        ADD.W   R15, R14       ; tmp406, tmp154
        MOV.W   R14, 4(R1)     ; tmp154, %sfp
 ; /app/example.c:21982:         for (i = 0; i < half_lo; i++) {
        ADD.W   #-4, R6        ;, ivtmp.51
        CMP.W   2(R1), 12(R1) { JNE   .L13   ; %sfp, %sfp,,
.L2:
 ; /app/example.c:21986:             lo += (uint64_t)a[half_lo] * a[half_lo];
        MOV.W   14(R1), R13    ; %sfp, _252
        ADD.W   10(R1), R13    ; %sfp, _252
 ; /app/example.c:21985:         if ((k & 1) == 0) {
        BIT.W   #1, 6(R1) { JNE       .L14   ; %sfp,,
 ; /app/example.c:21986:             lo += (uint64_t)a[half_lo] * a[half_lo];
        MOV.W   @R13, R8       ; *_252, *_252
        MOV.W   2(R13), R13    ; *_252, *_252
 ; /app/example.c:21986:             lo += (uint64_t)a[half_lo] * a[half_lo];
        MOV.W   R8, R12        ; *_252,
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.W   R13, R9        ;,
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
 ; /app/example.c:21986:             lo += (uint64_t)a[half_lo] * a[half_lo];
        ADD.W   R12, R7        ; powmult_36, tmp411
        MOV.W   R4, R9         ; tmp630, tmp163
        CMP.W   R12, R7 { JLO .L15       ; powmult_36, tmp411,,
        MOV.B   #0, R9         ;, tmp163
.L15:
        MOV.W   @R1, R12       ; %sfp, tmp412
        ADD.W   R13, R12       ; powmult_36, tmp412
        MOV.B   #1, R10        ;, tmp165
        CMP.W   R13, R12 { JLO        .L16     ; powmult_36, tmp412,,
        MOV.B   #0, R10        ;, tmp165
.L16:
        ADD.W   R12, R9        ; tmp412, tmp167
        MOV.W   R4, R13        ; tmp630, tmp168
        CMP.W   R12, R9 { JLO .L17       ; tmp412, tmp167,,
        MOV.B   #0, R13        ;, tmp168
.L17:
        BIS.W   R13, R10       ; tmp165, tmp168
        MOV.W   R14, R13       ; powmult_36, tmp413
        ADD.W   R5, R13        ; lo, tmp413
        MOV.B   #1, R12        ;, tmp169
        CMP.W   R14, R13 { JLO        .L18     ; powmult_36, tmp413,,
        MOV.B   #0, R12        ;, tmp169
.L18:
        ADD.W   R13, R10       ; tmp413, tmp171
        MOV.W   R4, R14        ; tmp630, tmp172
        CMP.W   R13, R10 { JLO        .L19     ; tmp413, tmp171,,
        MOV.B   #0, R14        ;, tmp172
.L19:
        BIS.W   R14, R12       ; tmp169, tmp172
        ADD.W   4(R1), R15     ; %sfp, tmp414
        ADD.W   R15, R12       ; tmp414, tmp173
        MOV.W   R7, 28(R1)     ; tmp411, %sfp
        MOV.W   R9, 30(R1)     ; tmp167, %sfp
        MOV.W   R10, 12(R1)    ; tmp171, %sfp
        MOV.W   R12, 8(R1)     ; tmp173, %sfp
 ; /app/example.c:21990:         for (i = hi_start; i < hi_mid; i++) {
        CMP.W   18(R1), 22(R1) { JGE  .L111        ; %sfp, %sfp,,
.L20:
        MOV.W   16(R1), R12    ; %sfp,
        ADD.W   #4, R12        ;,
        MOV.W   R12, 16(R1)    ;, %sfp
        MOV.W   R12, 4(R1)     ;, %sfp
        MOV.W   14(R1), R7     ; %sfp, ivtmp.43
        ADD.W   #80, R7        ;, ivtmp.43
        MOV.W   18(R1), R13    ; %sfp,
        RLAM.W  #2, R13      ;,
        MOV.W   R13, 26(R1)    ;, %sfp
        MOV.W   14(R1), R14    ; %sfp,
        ADD.W   R13, R14       ;,
        MOV.W   R14, 10(R1)    ;, %sfp
 ; /app/example.c:21978:         uint64_t hi = 0;
        MOV.B   #0, R5         ;, hi
        MOV.W   #0, @R1        ;, %sfp
        MOV.B   #0, R6         ;, hi
        MOV.W   #0, 2(R1)      ;, %sfp
.L43:
 ; /app/example.c:21991:             hi += ((uint64_t)a[i] * a[k + 21 - i]) << 1;
        MOV.W   4(R1), R14     ; %sfp,
        ADD.W   #4, 4(R1)      ;, %sfp
        MOV.W   @R14+, R12     ; MEM[(const uint32_t *)_216], _56
        MOV.W   @R14+, R13     ; MEM[(const uint32_t *)_216], _56
 ; /app/example.c:21991:             hi += ((uint64_t)a[i] * a[k + 21 - i]) << 1;
        MOV.W   2(R7), R9      ; MEM[(const uint32_t *)_215], _63
 ; /app/example.c:21991:             hi += ((uint64_t)a[i] * a[k + 21 - i]) << 1;
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.W   @R7, R8        ; MEM[(const uint32_t *)_215],
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
        MOV.W   R14, R8        ; tmp648, _64
 ; /app/example.c:21991:             hi += ((uint64_t)a[i] * a[k + 21 - i]) << 1;
        MOV.W   R12, R9        ; _64, _65
        RLAM.W  #1, R9       ; _65,
        MOV.W   R4, R14        ; tmp630, tmp211
        CMP.W   R12, R9 { JLO .L33       ; _64, _65,,
        MOV.B   #0, R14        ;, tmp211
.L33:
        MOV.W   R13, R11       ; _64, _65
        RLAM.W  #1, R11      ; _65,
        MOV.B   #1, R10        ;, tmp213
        CMP.W   R13, R11 { JLO        .L34     ; _64, _65,,
        MOV.B   #0, R10        ;, tmp213
.L34:
        ADD.W   R11, R14       ; _65, tmp215
        MOV.W   R4, R12        ; tmp630, tmp216
        CMP.W   R11, R14 { JLO        .L35     ; _65, tmp215,,
        MOV.B   #0, R12        ;, tmp216
.L35:
        BIS.W   R12, R10       ; tmp213, tmp216
        MOV.W   R8, R11        ; _64, _65
        RLAM.W  #1, R11      ; _65,
        MOV.B   #1, R12        ;, tmp217
        CMP.W   R8, R11 { JLO .L36       ; _64, _65,,
        MOV.B   #0, R12        ;, tmp217
.L36:
        MOV.W   R10, R13       ; tmp213, tmp219
        ADD.W   R11, R13       ; _65, tmp219
        MOV.W   R4, R10        ; tmp630, tmp220
        CMP.W   R11, R13 { JLO        .L37     ; _65, tmp219,,
        MOV.B   #0, R10        ;, tmp220
.L37:
        BIS.W   R10, R12       ; tmp217, tmp220
        RLAM.W  #1, R15      ; _65,
        ADD.W   R12, R15       ; tmp217, _65
 ; /app/example.c:21991:             hi += ((uint64_t)a[i] * a[k + 21 - i]) << 1;
        ADD.W   R5, R9         ; hi, tmp451
        MOV.W   R4, R8         ; tmp630, tmp223
        CMP.W   R5, R9 { JLO  .L38         ; hi, tmp451,,
        MOV.B   #0, R8         ;, tmp223
.L38:
        ADD.W   @R1, R14       ; %sfp, tmp452
        MOV.B   #1, R12        ;, tmp225
        CMP.W   @R1, R14 { JLO        .L39     ; %sfp, tmp452,,
        MOV.B   #0, R12        ;, tmp225
.L39:
        ADD.W   R14, R8        ; tmp452, tmp227
        MOV.W   R4, R10        ; tmp630, tmp228
        CMP.W   R14, R8 { JLO .L40       ; tmp452, tmp227,,
        MOV.B   #0, R10        ;, tmp228
.L40:
        BIS.W   R10, R12       ; tmp225, tmp228
        ADD.W   R6, R13        ; hi, tmp453
        MOV.B   #1, R14        ;, tmp229
        CMP.W   R6, R13 { JLO .L41       ; hi, tmp453,,
        MOV.B   #0, R14        ;, tmp229
.L41:
        ADD.W   R13, R12       ; tmp453, tmp231
        MOV.W   R4, R10        ; tmp630, tmp232
        CMP.W   R13, R12 { JLO        .L42     ; tmp453, tmp231,,
        MOV.B   #0, R10        ;, tmp232
.L42:
        BIS.W   R10, R14       ; tmp229, tmp232
        ADD.W   2(R1), R15     ; %sfp, tmp454
        MOV.W   R9, R5         ; tmp451, hi
        MOV.W   R8, @R1        ; tmp227, %sfp
        MOV.W   R12, R6        ; tmp231, hi
        ADD.W   R15, R14       ; tmp454, tmp229
        MOV.W   R14, 2(R1)     ; tmp229, %sfp
 ; /app/example.c:21990:         for (i = hi_start; i < hi_mid; i++) {
        ADD.W   #-4, R7        ;, ivtmp.43
        CMP.W   4(R1), 10(R1) { JNE   .L43   ; %sfp, %sfp,,
 ; /app/example.c:21994:             if (((k + 21) & 1) == 0) {
        BIT.W   #1, 24(R1) { JNE      .L45         ; %sfp,,
.L32:
 ; /app/example.c:21995:                 hi += (uint64_t)a[hi_mid] * a[hi_mid];
        MOV.W   14(R1), R12    ; %sfp, tmp250
        ADD.W   26(R1), R12    ; %sfp, tmp250
 ; /app/example.c:21995:                 hi += (uint64_t)a[hi_mid] * a[hi_mid];
        MOV.W   @R12, R8       ; *_72, *_72
        MOV.W   2(R12), R13    ; *_72, *_72
 ; /app/example.c:21995:                 hi += (uint64_t)a[hi_mid] * a[hi_mid];
        MOV.W   R8, R12        ; *_72,
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.W   R13, R9        ;,
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
 ; /app/example.c:21995:                 hi += (uint64_t)a[hi_mid] * a[hi_mid];
        MOV.W   R5, R10        ; hi, tmp467
        ADD.W   R12, R10       ; tmp655, tmp467
        MOV.W   R4, R9         ; tmp630, tmp254
        CMP.W   R5, R10 { JLO .L52       ; hi, tmp467,,
        MOV.B   #0, R9         ;, tmp254
.L52:
        ADD.W   @R1, R13       ; %sfp, tmp468
        MOV.B   #1, R12        ;, tmp256
        CMP.W   @R1, R13 { JLO        .L53     ; %sfp, tmp468,,
        MOV.B   #0, R12        ;, tmp256
.L53:
        ADD.W   R13, R9        ; tmp468, tmp258
        MOV.W   R4, R8         ; tmp630, tmp259
        CMP.W   R13, R9 { JLO .L54       ; tmp468, tmp258,,
        MOV.B   #0, R8         ;, tmp259
.L54:
        BIS.W   R8, R12        ; tmp256, tmp259
        ADD.W   R6, R14        ; hi, tmp469
        MOV.B   #1, R13        ;, tmp260
        CMP.W   R6, R14 { JLO .L55       ; hi, tmp469,,
        MOV.B   #0, R13        ;, tmp260
.L55:
        ADD.W   R14, R12       ; tmp469, tmp262
        MOV.W   R4, R8         ; tmp630, tmp263
        CMP.W   R14, R12 { JLO        .L56     ; tmp469, tmp262,,
        MOV.B   #0, R8         ;, tmp263
.L56:
        BIS.W   R8, R13        ; tmp260, tmp263
        ADD.W   2(R1), R15     ; %sfp, tmp470
        MOV.W   R10, R5        ; tmp467, hi
        MOV.W   R9, @R1        ; tmp258, %sfp
        MOV.W   R12, R6        ; tmp262, hi
        ADD.W   R15, R13       ; tmp470, tmp260
        MOV.W   R13, 2(R1)     ; tmp260, %sfp
 ; /app/example.c:22000:         lo += (hi & M) << 4;
        MOV.W   R10, R8        ; hi,
        MOV.W   R12, R10       ; hi,
        MOV.W   R13, R11       ; tmp260,
.L108:
        MOV.B   #4, R12        ;,
        CALL    #__mspabi_sllll  ;,
        AND.W   #-16, R12      ; _140,
        AND.W   #8191, R13     ; _140,
 ; /app/example.c:22000:         lo += (hi & M) << 4;
        MOV.W   28(R1), R14    ; %sfp, tmp523
        ADD.W   R12, R14       ; _140, tmp523
        MOV.W   R4, R7         ; tmp630, tmp328
        CMP.W   R12, R14 { JLO        .L79     ; _140, tmp523,,
        MOV.B   #0, R7         ;, tmp328
.L79:
        MOV.W   30(R1), R15    ; %sfp, tmp524
        ADD.W   R13, R15       ; _140, tmp524
        MOV.B   #1, R12        ;, tmp330
        CMP.W   R13, R15 { JLO        .L80     ; _140, tmp524,,
        MOV.B   #0, R12        ;, tmp330
.L80:
        ADD.W   R15, R7        ; tmp524, tmp332
        MOV.W   R4, R13        ; tmp630, tmp333
        CMP.W   R15, R7 { JLO .L81       ; tmp524, tmp332,,
        MOV.B   #0, R13        ;, tmp333
.L81:
        BIS.W   R13, R12       ; tmp330, tmp333
        MOV.B   #0, R13        ;, tmp334
        ADD.W   12(R1), R12    ; %sfp, tmp336
        MOV.W   R4, R15        ; tmp630, tmp337
        CMP.W   12(R1), R12 { JLO     .L83       ; %sfp, tmp336,,
        MOV.B   #0, R15        ;, tmp337
.L83:
        BIS.W   R15, R13       ; tmp334, tmp337
        MOV.W   R14, 4(R1)     ; tmp523, %sfp
        MOV.W   R12, 6(R1)     ; tmp336, %sfp
        ADD.W   8(R1), R13     ; %sfp, tmp334
        MOV.W   R13, 8(R1)     ; tmp334, %sfp
 ; /app/example.c:22002:             t[k] = (uint32_t)(lo & M);
        MOV.W   20(R1), R14    ; %sfp,
        MOV.W   4(R1), @R14    ; %sfp, MEM[(long unsigned int *)_187]
        MOV.W   R7, R12        ; lo,
        AND.W   #511, R12      ;,
        MOV.W   R12, 2(R14)    ;, MEM[(long unsigned int *)_187]
        ADD.W   #4, R14        ;,
        MOV.W   R14, 20(R1)    ;, %sfp
 ; /app/example.c:22003:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   R5, R8         ; hi,
        MOV.W   @R1, R9        ; %sfp,
        MOV.W   R6, R10        ; hi,
        MOV.W   2(R1), R11     ; %sfp,
        MOV.B   #25, R12       ;,
        CALL    #__mspabi_srlll  ;,
 ; /app/example.c:22003:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   R12, R8        ; tmp669,
        MOV.W   R13, R9        ; tmp670,
        MOV.W   R14, R10       ; tmp671,
        MOV.W   R15, R11       ; tmp672,
        MOV.B   #4, R12        ;,
        CALL    #__mspabi_sllll  ;,
        MOV.W   R12, R5        ; tmp673, _99
        MOV.W   R13, R6        ; tmp674, _99
        MOV.W   R14, @R1       ; tmp675, %sfp
        MOV.W   R15, 2(R1)     ; tmp676, %sfp
 ; /app/example.c:22003:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   4(R1), R8      ; %sfp,
        MOV.W   R7, R9         ; lo,
        MOV.W   6(R1), R10     ; %sfp,
        MOV.W   8(R1), R11     ; %sfp,
        MOV.B   #25, R12       ;,
        CALL    #__mspabi_srlll  ;,
 ; /app/example.c:22003:             c = (lo >> 25) + ((hi >> 25) << 4);
        MOV.W   R5, R7         ; _99, tmp539
        ADD.W   R12, R7        ; tmp677, tmp539
        MOV.W   R4, R10        ; tmp630, tmp343
        CMP.W   R5, R7 { JLO  .L84         ; _99, tmp539,,
        MOV.B   #0, R10        ;, tmp343
.L84:
        ADD.W   R6, R13        ; _99, tmp540
        MOV.B   #1, R12        ;, tmp345
        CMP.W   R6, R13 { JLO .L85       ; _99, tmp540,,
        MOV.B   #0, R12        ;, tmp345
.L85:
        ADD.W   R13, R10       ; tmp540, tmp347
        MOV.W   R4, R9         ; tmp630, tmp348
        CMP.W   R13, R10 { JLO        .L86     ; tmp540, tmp347,,
        MOV.B   #0, R9         ;, tmp348
.L86:
        BIS.W   R9, R12        ; tmp345, tmp348
        ADD.W   @R1, R14       ; %sfp, tmp541
        MOV.B   #1, R9         ;, tmp349
        CMP.W   @R1, R14 { JLO        .L87     ; %sfp, tmp541,,
        MOV.B   #0, R9         ;, tmp349
.L87:
        ADD.W   R14, R12       ; tmp541, tmp351
        MOV.W   R4, R13        ; tmp630, tmp352
        CMP.W   R14, R12 { JLO        .L88     ; tmp541, tmp351,,
        MOV.B   #0, R13        ;, tmp352
.L88:
        BIS.W   R13, R9        ; tmp349, tmp352
        MOV.W   2(R1), R13     ; %sfp, tmp542
        ADD.W   R15, R13       ; _97, tmp542
        MOV.W   R10, @R1       ; tmp347, %sfp
        MOV.W   R12, R5        ; tmp351, lo
        ADD.W   R13, R9        ; tmp542, tmp349
        MOV.W   R9, 4(R1)      ; tmp349, %sfp
        MOV.W   22(R1), 6(R1)  ; %sfp, %sfp
        BR      #.L89        ;
.L14:
 ; /app/example.c:21988:             lo += ((uint64_t)a[half_lo] * a[half_lo + 1]) << 1;
        MOV.W   4(R13), R8     ; *_46, *_46
        MOV.W   6(R13), R9     ; *_46, _48
 ; /app/example.c:21988:             lo += ((uint64_t)a[half_lo] * a[half_lo + 1]) << 1;
        MOV.W   @R13, R12      ; *_252, *_252
        MOV.W   2(R13), R13    ; *_252, *_252
 ; /app/example.c:21988:             lo += ((uint64_t)a[half_lo] * a[half_lo + 1]) << 1;
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
 ; /app/example.c:21988:             lo += ((uint64_t)a[half_lo] * a[half_lo + 1]) << 1;
        MOV.W   R12, R9        ; _49, _50
        RLAM.W  #1, R9       ; _50,
        MOV.W   R4, R10        ; tmp630, tmp182
        CMP.W   R12, R9 { JLO .L22       ; _49, _50,,
        MOV.B   #0, R10        ;, tmp182
.L22:
        MOV.W   R13, R8        ; _49, _50
        RLAM.W  #1, R8       ; _50,
        MOV.B   #1, R12        ;, tmp184
        CMP.W   R13, R8 { JLO .L23       ; _49, _50,,
        MOV.B   #0, R12        ;, tmp184
.L23:
        ADD.W   R8, R10        ; _50, tmp186
        MOV.W   R4, R13        ; tmp630, tmp187
        CMP.W   R8, R10 { JLO .L24       ; _50, tmp186,,
        MOV.B   #0, R13        ;, tmp187
.L24:
        BIS.W   R13, R12       ; tmp184, tmp187
        MOV.W   R14, R8        ; _49, _50
        RLAM.W  #1, R8       ; _50,
        MOV.B   #1, R13        ;, tmp188
        CMP.W   R14, R8 { JLO .L25       ; _49, _50,,
        MOV.B   #0, R13        ;, tmp188
.L25:
        ADD.W   R8, R12        ; _50, tmp190
        MOV.W   R4, R14        ; tmp630, tmp191
        CMP.W   R8, R12 { JLO .L26       ; _50, tmp190,,
        MOV.B   #0, R14        ;, tmp191
.L26:
        BIS.W   R14, R13       ; tmp188, tmp191
        RLAM.W  #1, R15      ; _50,
        ADD.W   R13, R15       ; tmp188, _50
 ; /app/example.c:21988:             lo += ((uint64_t)a[half_lo] * a[half_lo + 1]) << 1;
        ADD.W   R9, R7         ; _50, tmp431
        MOV.W   R4, R14        ; tmp630, tmp194
        CMP.W   R9, R7 { JLO  .L27         ; _50, tmp431,,
        MOV.B   #0, R14        ;, tmp194
.L27:
        MOV.W   @R1, R9        ; %sfp, tmp432
        ADD.W   R10, R9        ; tmp186, tmp432
        MOV.B   #1, R13        ;, tmp196
        CMP.W   R10, R9 { JLO .L28       ; tmp186, tmp432,,
        MOV.B   #0, R13        ;, tmp196
.L28:
        ADD.W   R9, R14        ; tmp432, tmp198
        MOV.W   R4, R10        ; tmp630, tmp199
        CMP.W   R9, R14 { JLO .L29       ; tmp432, tmp198,,
        MOV.B   #0, R10        ;, tmp199
.L29:
        BIS.W   R10, R13       ; tmp196, tmp199
        MOV.W   R12, R9        ; tmp190, tmp433
        ADD.W   R5, R9         ; lo, tmp433
        MOV.B   #1, R10        ;, tmp200
        CMP.W   R12, R9 { JLO .L30       ; tmp190, tmp433,,
        MOV.B   #0, R10        ;, tmp200
.L30:
        ADD.W   R9, R13        ; tmp433, tmp202
        MOV.W   R4, R12        ; tmp630, tmp203
        CMP.W   R9, R13 { JLO .L31       ; tmp433, tmp202,,
        MOV.B   #0, R12        ;, tmp203
.L31:
        BIS.W   R12, R10       ; tmp200, tmp203
        ADD.W   4(R1), R15     ; %sfp, tmp434
        MOV.W   R7, 28(R1)     ; tmp431, %sfp
        MOV.W   R14, 30(R1)    ; tmp198, %sfp
        MOV.W   R13, 12(R1)    ; tmp202, %sfp
        ADD.W   R15, R10       ; tmp434, tmp200
        MOV.W   R10, 8(R1)     ; tmp200, %sfp
 ; /app/example.c:21990:         for (i = hi_start; i < hi_mid; i++) {
        CMP.W   18(R1), 22(R1) { JL   .L20   ; %sfp, %sfp,,
 ; /app/example.c:21978:         uint64_t hi = 0;
        MOV.B   #0, R5         ;, hi
        MOV.W   #0, @R1        ;, %sfp
        MOV.B   #0, R6         ;, hi
        MOV.W   #0, 2(R1)      ;, %sfp
        MOV.W   16(R1), R14    ; %sfp,
        ADD.W   #4, R14        ;,
        MOV.W   R14, 16(R1)    ;, %sfp
        MOV.W   18(R1), R12    ; %sfp,
        RLAM.W  #2, R12      ;,
        MOV.W   R12, 26(R1)    ;, %sfp
        BR      #.L32        ;
.L91:
        MOV.B   #0, R5         ;, hi
        MOV.W   #0, @R1        ;, %sfp
        MOV.B   #0, R6         ;, hi
        MOV.W   #0, 2(R1)      ;, %sfp
        MOV.W   16(R1), R13    ; %sfp,
        ADD.W   #4, R13        ;,
        MOV.W   R13, 16(R1)    ;, %sfp
.L45:
 ; /app/example.c:21996:             } else if (hi_mid < 20) {
        CMP.W   #20, 18(R1) { JEQ     .L63       ;, %sfp,,
 ; /app/example.c:21997:                 hi += ((uint64_t)a[hi_mid] * a[hi_mid + 1]) << 1;
        MOV.W   18(R1), R13    ; %sfp, _78
        RLAM.W  #2, R13      ; _78,
 ; /app/example.c:21997:                 hi += ((uint64_t)a[hi_mid] * a[hi_mid + 1]) << 1;
        ADD.W   14(R1), R13    ; %sfp, tmp279
        MOV.W   4(R13), R8     ; *_84, *_84
        MOV.W   6(R13), R9     ; *_84, _86
 ; /app/example.c:21997:                 hi += ((uint64_t)a[hi_mid] * a[hi_mid + 1]) << 1;
        MOV.W   @R13, R12      ; *_79, *_79
        MOV.W   2(R13), R13    ; *_79, *_79
 ; /app/example.c:21997:                 hi += ((uint64_t)a[hi_mid] * a[hi_mid + 1]) << 1;
        MOV.B   #0, R14        ;,
        MOV.B   #0, R15        ;,
        MOV.B   #0, R10        ;,
        MOV.B   #0, R11        ;,
        CALL    #__mspabi_mpyll  ;,
        MOV.W   R13, R8        ; tmp662, _87
        MOV.W   R14, R9        ; tmp663, _87
 ; /app/example.c:21997:                 hi += ((uint64_t)a[hi_mid] * a[hi_mid + 1]) << 1;
        MOV.W   R12, R10       ; _87, _88
        RLAM.W  #1, R10      ; _88,
        MOV.W   R4, R14        ; tmp630, tmp288
        CMP.W   R12, R10 { JLO        .L64     ; _87, _88,,
        MOV.B   #0, R14        ;, tmp288
.L64:
        MOV.W   R8, R12        ; _87, _88
        RLAM.W  #1, R12      ; _88,
        MOV.B   #1, R13        ;, tmp290
        CMP.W   R8, R12 { JLO .L65       ; _87, _88,,
        MOV.B   #0, R13        ;, tmp290
.L65:
        ADD.W   R12, R14       ; _88, tmp292
        MOV.W   R4, R8         ; tmp630, tmp293
        CMP.W   R12, R14 { JLO        .L66     ; _88, tmp292,,
        MOV.B   #0, R8         ;, tmp293
.L66:
        BIS.W   R8, R13        ; tmp290, tmp293
        MOV.W   R9, R8         ; _87, _88
        RLAM.W  #1, R8       ; _88,
        MOV.B   #1, R12        ;, tmp294
        CMP.W   R9, R8 { JLO  .L67         ; _87, _88,,
        MOV.B   #0, R12        ;, tmp294
.L67:
        ADD.W   R8, R13        ; _88, tmp296
        MOV.W   R4, R9         ; tmp630, tmp297
        CMP.W   R8, R13 { JLO .L68       ; _88, tmp296,,
        MOV.B   #0, R9         ;, tmp297
.L68:
        BIS.W   R9, R12        ; tmp294, tmp297
        RLAM.W  #1, R15      ; _88,
        ADD.W   R12, R15       ; tmp294, _88
 ; /app/example.c:21997:                 hi += ((uint64_t)a[hi_mid] * a[hi_mid + 1]) << 1;
        ADD.W   R5, R10        ; hi, tmp499
        MOV.W   R4, R9         ; tmp630, tmp300
        CMP.W   R5, R10 { JLO .L69       ; hi, tmp499,,
        MOV.B   #0, R9         ;, tmp300
.L69:
        ADD.W   @R1, R14       ; %sfp, tmp500
        MOV.B   #1, R12        ;, tmp302
        CMP.W   @R1, R14 { JLO        .L70     ; %sfp, tmp500,,
        MOV.B   #0, R12        ;, tmp302
.L70:
        ADD.W   R14, R9        ; tmp500, tmp304
        MOV.W   R4, R8         ; tmp630, tmp305
        CMP.W   R14, R9 { JLO .L71       ; tmp500, tmp304,,
        MOV.B   #0, R8         ;, tmp305
.L71:
        BIS.W   R8, R12        ; tmp302, tmp305
        ADD.W   R6, R13        ; hi, tmp501
        MOV.B   #1, R14        ;, tmp306
        CMP.W   R6, R13 { JLO .L72       ; hi, tmp501,,
        MOV.B   #0, R14        ;, tmp306
.L72:
        ADD.W   R13, R12       ; tmp501, tmp308
        MOV.W   R4, R8         ; tmp630, tmp309
        CMP.W   R13, R12 { JLO        .L73     ; tmp501, tmp308,,
        MOV.B   #0, R8         ;, tmp309
.L73:
        BIS.W   R8, R14        ; tmp306, tmp309
        ADD.W   2(R1), R15     ; %sfp, tmp502
        MOV.W   R10, R5        ; tmp499, hi
        MOV.W   R9, @R1        ; tmp304, %sfp
        MOV.W   R12, R6        ; tmp308, hi
        ADD.W   R15, R14       ; tmp502, tmp306
        MOV.W   R14, 2(R1)     ; tmp306, %sfp
 ; /app/example.c:22000:         lo += (hi & M) << 4;
        MOV.W   R10, R8        ; hi,
        MOV.W   R12, R10       ; hi,
        MOV.W   R14, R11       ; tmp306,
        BR      #.L108       ;
.L111:
 ; /app/example.c:21993:         if (hi_start < 21) {
        CMP.W   #21, 22(R1) { JNE     .L91       ;, %sfp,,
 ; /app/example.c:22005:             t[20] = (uint32_t)(lo & MTOP);
        MOV.W   R12, R11       ; tmp173, tmp173
        MOV.W   R7, R8         ; tmp411, tmp411
        MOV.W   R7, 116(R1)    ; tmp411, t[20]
        MOV.W   R9, R12        ; tmp167,
        AND.B   #31, R12       ;,
        MOV.W   R12, 118(R1)   ;, t[20]
 ; /app/example.c:22006:             c = lo >> 21;
        MOV.B   #21, R12       ;,
        CALL    #__mspabi_srlll  ;,
 ; /app/example.c:22009:     c += t[0];
        MOV.W   36(R1), R10    ; t[0], _105
        MOV.W   38(R1), R7     ; t[0], _105
 ; /app/example.c:22009:     c += t[0];
        MOV.W   R10, R8        ; _105, tmp459
        ADD.W   R12, R8        ; tmp650, tmp459
        MOV.B   #1, R9         ;, tmp237
        CMP.W   R10, R8 { JLO .L46       ; _105, tmp459,,
        MOV.B   #0, R9         ;, tmp237
.L46:
        ADD.W   R7, R13        ; _105, tmp460
        MOV.B   #1, R10        ;, tmp239
        CMP.W   R7, R13 { JLO .L47       ; _105, tmp460,,
        MOV.B   #0, R10        ;, tmp239
.L47:
        ADD.W   R13, R9        ; tmp460, tmp241
        MOV.B   #1, R12        ;, tmp242
        CMP.W   R13, R9 { JLO .L48       ; tmp460, tmp241,,
        MOV.B   #0, R12        ;, tmp242
.L48:
        BIS.W   R12, R10       ; tmp239, tmp242
        MOV.B   #0, R11        ;, tmp243
        ADD.W   R14, R10       ; c, tmp245
        MOV.B   #1, R12        ;, tmp246
        CMP.W   R14, R10 { JLO        .L50     ; c, tmp245,,
        MOV.B   #0, R12        ;, tmp246
.L50:
        BIS.W   R12, R11       ; tmp243, tmp246
 ; /app/example.c:22010:     t[0] = (uint32_t)(c & M);
        MOV.W   R8, 36(R1)     ; tmp459, t[0]
        MOV.W   R9, R13        ; tmp241,
        AND.W   #511, R13      ;,
        MOV.W   R13, 38(R1)    ;, t[0]
 ; /app/example.c:22011:     t[1] += (uint32_t)(c >> 25);
        ADD.W   R15, R11       ; c,
        MOV.B   #25, R12       ;,
        CALL    #__mspabi_srlll  ;,
        MOV.W   R12, R8        ;, _111
        MOV.W   R13, R9        ;, _111
        MOV.W   R14, R10       ;, _111
 ; /app/example.c:22011:     t[1] += (uint32_t)(c >> 25);
        ADD     R8, 40(R1) { ADDC R9, 42(R1)         ; _111, t[1]
        MOV.W   34(R1), R12    ; %sfp, ivtmp.34
        MOV.W   R1, R4         ;, _237
        ADD.W   #120, R4       ;, _237
        MOV.W   32(R1), R13    ; %sfp, ivtmp.32
.L51:
 ; /app/example.c:22013:         r[k] = t[k];
        MOV.W   @R13+, @R12    ; MEM[(long unsigned int *)_234], MEM[(uint32_t *)_235]
        MOV.W   @R13+, 2(R12)  ; MEM[(long unsigned int *)_234], MEM[(uint32_t *)_235]
        ADD.W   #4, R12        ;, ivtmp.34
 ; /app/example.c:22012:     for (k = 0; k < 21; k++) {
        CMP.W   R4, R13 { JNE .L51       ; _237, ivtmp.32,,
 ; /app/example.c:23024: void call_fe_sqr(p521_fe *r, const p521_fe *a) { p521_fe_impl_sqr(r, a); }
        ; start of epilogue
        ADD.W   #120, R1       ;,
        POPM.W  #7, r10      ;,,
        RET     
.L63:
 ; /app/example.c:22000:         lo += (hi & M) << 4;
        MOV.W   R5, R8         ; hi,
        MOV.W   @R1, R9        ; %sfp,
        MOV.W   R6, R10        ; hi,
        MOV.W   2(R1), R11     ; %sfp,
        BR      #.L108       ;
.L110:
        MOV.W   #0, 10(R1)     ;, %sfp
        BR      #.L2         ;
        .size   call_fe_sqr,
