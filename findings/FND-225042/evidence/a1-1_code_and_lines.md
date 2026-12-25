# a1-1: emitted code, helper source and cited lines (moved from the record body; quoted with line numbers)

## emitted_code
For this exact target the calls are on file: FND-195171 (microblaze-elf-gcc 14.2, -O2, default -mxl-soft-mul) states in its first follow-up that the same build "calls __muldi3 12 times in p521_modinv32_update_de_30, 8 in p521_modinv32 and 4 in p521_mul_acc (scalar multiplication)", and in its body that __muldi3 "makes 6 __mulsi3 calls on 16-bit halves".

Why GCC emits them (releases/gcc-14.2.0, gcc/config/microblaze/microblaze.md):
```
547: (define_insn "mulsi3"
548:   [(set (match_operand:SI 0 "register_operand" "=d,d,d")
549: 	(mult:SI (match_operand:SI 1 "register_operand" "d,d,d")
550: 		 (match_operand:SI 2 "arith_operand" "d,I,i")))]
551:   "!TARGET_SOFT_MUL"
...
571: (define_insn "umulsidi3"
572:   [(set (match_operand:DI 0 "register_operand" "=&d")
573:         (mult:DI
574:          (zero_extend:DI (match_operand:SI 1 "register_operand" "d"))
575:          (zero_extend:DI (match_operand:SI 2 "register_operand" "d"))))]
576:   "!TARGET_SOFT_MUL && TARGET_MULTIPLY_HIGH"
```
With TARGET_SOFT_MUL set there is no 32-bit, widening or 64-bit multiply pattern, so a 64-bit product becomes the library call __muldi3 and a 32-bit product the library call __mulsi3. libgcc/config/microblaze/t-microblaze L1 and L8 replace the generic _mulsi3 by mulsi3.S; __muldi3 stays the generic one.

Stand-in for the call shape, compiled here (Ubuntu clang 18.1.3, --target=riscv32-unknown-elf -march=rv32i -mabi=ilp32 -S -O2 -ffreestanding -fno-builtin -std=c89, unit p521/src/secp521r1.c): function p521_mul_acc contains exactly four calls, one per product of L118-121, the same count FND-195171 reports for MicroBlaze:
```
	mv	a0, s9
	li	a1, 0
	mv	a2, s8
	li	a3, 0
	call	__muldi3
	...
	mv	a0, s7
	li	a1, 0
	mv	a2, s8
	li	a3, 0
	call	__muldi3
	...
	mv	a0, s9
	li	a1, 0
	mv	a2, s6
	li	a3, 0
	call	__muldi3
	...
	mv	a0, s7
	li	a1, 0
	mv	a2, s6
	li	a3, 0
	call	__muldi3
```


## helper_source
libgcc/config/microblaze/mulsi3.S L44-74, tag releases/gcc-14.2.0
https://github.com/gcc-mirror/gcc/blob/releases/gcc-14.2.0/libgcc/config/microblaze/mulsi3.S#L44-L74
```
44: __mulsi3:
45: 	.frame	r1,0,r15
46: 	add	r3,r0,r0
47: 	BEQI	r5,$L_Result_Is_Zero      # Multiply by Zero
48: 	BEQI	r6,$L_Result_Is_Zero      # Multiply by Zero
49: 	BGEId	r5,$L_R5_Pos 
50: 	XOR	r4,r5,r6                  # Get the sign of the result
51: 	RSUBI	r5,r5,0	                  # Make r5 positive
52: $L_R5_Pos:
53: 	BGEI	r6,$L_R6_Pos
54: 	RSUBI	r6,r6,0	                  # Make r6 positive
55: $L_R6_Pos:	
56: 	bri	$L1
57: $L2:	
58: 	add	r5,r5,r5
59: $L1:	
60: 	srl	r6,r6
61: 	addc	r7,r0,r0
62: 	beqi	r7,$L2
63: 	bneid	r6,$L2
64: 	add	r3,r3,r5	
65: 	blti	r4,$L_NegateResult			
66: 	rtsd	r15,8
67: 	nop
68: $L_NegateResult:
69: 	rtsd	r15,8
70: 	rsub	r3,r3,r0
71: $L_Result_Is_Zero:
72: 	rtsd	r15,8
73: 	addi	r3,r0,0
```
Operand-dependent paths: L47 and L48 (early return on a zero operand, 4 or 5 instructions in all); L62 (skips the add when the current bit of r6 is 0); L63 (loops until r6 has no set bit left). For two non-negative, non-zero operands the routine executes 9 + 4n + 2p instructions, n = bit length of r6, p = number of set bits of r6.

Caller of the helper: libgcc/libgcc2.c L528-538 and include/longlong.h L1661-1683 (no MicroBlaze entry exists in longlong.h, so the plain-C umul_ppmm is used):
```
528: __muldi3 (DWtype u, DWtype v)
529: {
530:   const DWunion uu = {.ll = u};
531:   const DWunion vv = {.ll = v};
532:   DWunion w = {.ll = __umulsidi3 (uu.s.low, vv.s.low)};
533: 
534:   w.s.high += ((UWtype) uu.s.low * (UWtype) vv.s.high
535: 	       + (UWtype) uu.s.high * (UWtype) vv.s.low);
```
```
1671:     __x0 = (UWtype) __ul * __vl;					\
1672:     __x1 = (UWtype) __ul * __vh;					\
1673:     __x2 = (UWtype) __uh * __vl;					\
1674:     __x3 = (UWtype) __uh * __vh;					\
```


## cited_lines (printed with git show 5576d1da62415864b2046e0e208ad63f89d95258:<path>)
p521/src/scalar_impl.h
```
116:     uint32_t a0 = (uint32_t)a, a1 = (uint32_t)(a >> 32);
117:     uint32_t b0 = (uint32_t)b, b1 = (uint32_t)(b >> 32);
118:     uint64_t p00 = (uint64_t)a0 * b0;
119:     uint64_t p01 = (uint64_t)a0 * b1;
120:     uint64_t p10 = (uint64_t)a1 * b0;
121:     uint64_t p11 = (uint64_t)a1 * b1;
122:     uint64_t mid = (p00 >> 32) + (p01 & 0xffffffffULL) + (p10 & 0xffffffffULL);
123:     *lo = (p00 & 0xffffffffULL) | (mid << 32);
124:     *hi = p11 + (p01 >> 32) + (p10 >> 32) + (mid >> 32);
...
136:             p521_mul64(&hi, &lo, a[i], b[j]);
...
296:     p521_mul_acc(prod, 18, a->d, 9, b->d, 9);
...
308:     p521_mul_acc(m1, 14, h0, 9, p521_sc_nc, 5);
...
320:     p521_mul_acc(m2, 10, h1, 5, p521_sc_nc, 5);
```
p521/src/modules/schnorrsig/main_impl.h
```
65:         p521_schnorr_challenge(&e, r_enc, pk_enc, msg, msglen);
66:         p521_scalar_mul(&s, &e, &sk);
67:         p521_scalar_add(&s, &s, &k);
```
src/util.h
```
341: #else
342: /* Lastly, fall back to int64 based arithmetic. */
343: # define SECP256K1_WIDEMUL_INT64 1
344: #endif
```
Full ranges: a1-evidence/cited_lines.txt. Re-read against the claim: function names p521_mul64, p521_mul_acc, p521_scalar_mul and the call at L66 match; 9*9*4 + 9*5*4 + 5*5*4 = 604 products per call.

