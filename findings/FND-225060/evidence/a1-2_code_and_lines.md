# a1-2: emitted code, helper source and cited lines (moved from the record body; quoted with line numbers)

## emitted_code
For this exact target the calls are on file: FND-195171 (microblaze-elf-gcc 14.2, -O2, default -mxl-soft-mul) states in its first follow-up that the same build "calls __muldi3 12 times in p521_modinv32_update_de_30, 8 in p521_modinv32 and 4 in p521_mul_acc (scalar multiplication)", and in its body that __muldi3 "makes 6 __mulsi3 calls on 16-bit halves". The 12 and 8 are the static sites of the source: update_de_30 has 4 (L308-309) + 2 (L314-315) + 6 (L322-323), update_fg_30 (inlined into p521_modinv32) has 4 (L377-378) + 4 (L385-386).

Why GCC emits them (releases/gcc-14.2.0, gcc/config/microblaze/microblaze.md):
```
547: (define_insn "mulsi3"
...
551:   "!TARGET_SOFT_MUL"
...
560: (define_insn "mulsidi3"
561:   [(set (match_operand:DI 0 "register_operand" "=&d")
562:         (mult:DI
563:          (sign_extend:DI (match_operand:SI 1 "register_operand" "d"))
564:          (sign_extend:DI (match_operand:SI 2 "register_operand" "d"))))]
565:   "!TARGET_SOFT_MUL && TARGET_MULTIPLY_HIGH"
```
With TARGET_SOFT_MUL set there is no 32-bit, widening or 64-bit multiply pattern, so a 64-bit product becomes the library call __muldi3 and a 32-bit product the library call __mulsi3.

Stand-in for the call shape, compiled here (Ubuntu clang 18.1.3, --target=riscv32-unknown-elf -march=rv32i -mabi=ilp32 -S -O2 -ffreestanding -fno-builtin -std=c89, unit p521/src/secp521r1.c): p521_modinv32_update_de_30 has 12 calls of __muldi3 and 2 of __mulsi3, p521_modinv32 has 8 calls of __muldi3, the counts FND-195171 reports for MicroBlaze. First two calls of p521_modinv32_update_de_30, both arguments sign-extended (register-spill lines left out):
```
	srai	s3, s10, 31
	mv	a0, s0
	mv	a1, s2
	mv	a2, a4
	call	__muldi3
	...
	mv	a0, s10
	mv	a1, s3
	mv	a2, s5
	mv	a3, s7
	call	__muldi3
```


## helper_source
libgcc/config/microblaze/mulsi3.S L44-74, tag releases/gcc-14.2.0
https://github.com/gcc-mirror/gcc/blob/releases/gcc-14.2.0/libgcc/config/microblaze/mulsi3.S#L44-L74
```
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
```
Operand-dependent paths: L47-48 (early return on a zero operand); L49-54 (one more instruction for each negative operand; the high word of a negative sign-extended value is -1); L62 (skips the add when the current bit of r6 is 0); L63 (loops until r6 has no set bit left). For two positive operands the routine executes 9 + 4n + 2p instructions, n = bit length of r6, p = number of set bits of r6.

Caller of the helper: libgcc/libgcc2.c L528-538 with the plain-C umul_ppmm of include/longlong.h L1661-1683 (no MicroBlaze entry in longlong.h):
```
532:   DWunion w = {.ll = __umulsidi3 (uu.s.low, vv.s.low)};
533: 
534:   w.s.high += ((UWtype) uu.s.low * (UWtype) vv.s.high
535: 	       + (UWtype) uu.s.high * (UWtype) vv.s.low);
```


## cited_lines (printed with git show 5576d1da62415864b2046e0e208ad63f89d95258:<path>)
p521/src/modinv32_impl.h
```
308:     cd = (int64_t)u * di + (int64_t)v * ei;
309:     ce = (int64_t)q * di + (int64_t)r * ei;
310: 
311:     md -= (int32_t)((modinfo->modulus_inv30 * (uint32_t)cd + (uint32_t)md) & (uint32_t)M30);
312:     me -= (int32_t)((modinfo->modulus_inv30 * (uint32_t)ce + (uint32_t)me) & (uint32_t)M30);
313: 
314:     cd += (int64_t)modinfo->modulus.v[0] * md;
315:     ce += (int64_t)modinfo->modulus.v[0] * me;
...
322:         cd += (int64_t)u * di + (int64_t)v * ei + (int64_t)modinfo->modulus.v[i] * md;
323:         ce += (int64_t)q * di + (int64_t)r * ei + (int64_t)modinfo->modulus.v[i] * me;
...
377:     cf = (int64_t)u * fi + (int64_t)v * gi;
378:     cg = (int64_t)q * fi + (int64_t)r * gi;
...
385:         cf += (int64_t)u * fi + (int64_t)v * gi;
386:         cg += (int64_t)q * fi + (int64_t)r * gi;
...
396: /* Compute the inverse of x modulo modinfo->modulus, and replace x with it (constant time in x). */
397: static void p521_modinv32(p521_modinv32_signed30 *x, const p521_modinv32_modinfo *modinfo) {
...
407:     for (i = 0; i < P521_MODINV32_CT_ITERS; ++i) {
408:         zeta = p521_modinv32_divsteps_30(zeta, (uint32_t)f.v[0], (uint32_t)g.v[0], &t);
409:         p521_modinv32_update_de_30(&d, &e, &t, modinfo);
...
415:         p521_modinv32_update_fg_30(&f, &g, &t);
```
p521/src/group_impl.h
```
113: SECP256K1_INLINE static void p521_ge_impl_set_gej(p521_ge *r, p521_gej *a) {
114:     p521_fe z2, z3;
115:     r->infinity = a->infinity;
116:     p521_fe_inv(&a->z, &a->z);
```
p521/src/field_21x25_impl.h
```
369: static void p521_fe_impl_inv(p521_fe *r, const p521_fe *x) {
...
374:     p521_modinv32(&s, &p521_const_modinfo_fe);
```
p521/src/p521_impl.h
```
605:     p521_ecmult_gen(ecmult_gen_ctx, &pj, seckey_scalar);
606:     p521_ge_set_gej(p, &pj);
```
p521/src/modules/schnorrsig/main_impl.h
```
61:         p521_ecmult_gen(&ctx->ecmult_gen_ctx, &Rj, &k);
62:         p521_ge_set_gej(&R, &Rj);
```
Full ranges: a1-evidence/cited_lines.txt. Re-read against the claim: function names, the eight signed secret products per pass of each update routine (18 limbs: 4 + 17*4 = 72 per routine and pass) and the caller chain match; 43 passes * 144 = 6,192 and 43 * 36 = 1,548 match the run.

