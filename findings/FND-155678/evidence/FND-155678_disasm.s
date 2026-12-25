; Debian Clang 14.0.6, --target=sparc-linux-gnu (no -g)
; rbitcoin-org/libsecp521r1 @ 5576d1da62415864b2046e0e208ad63f89d95258

; === sparc-linux-gnu -Os: secp521r1_ec_seckey_tweak_add (p521/src/p521_impl.h:677) ===
secp521r1_ec_seckey_tweak_add:
	save %sp, -176, %sp
	cmp %i1, 0
.Ltmp111:
	call .Ltmp112
.Ltmp113:
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp113-.Ltmp111)), %i4
.Ltmp112:
	or %i4, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp112-.Ltmp111)), %i4
	add %i4, %o7, %i4
	be	.LBB44_1
	nop
	cmp %i2, 0
	be	.LBB44_4
	nop
	add %fp, -80, %i3
	mov	%i3, %o0
	call p521_scalar_set_b66_seckey
	mov	%i1, %o1
	mov	%o0, %i0
	mov	%i3, %o0
	call secp521r1_ec_seckey_tweak_add_helper
	mov	%i2, %o1
	and %o0, %i0, %i0
	cmp %i0, 0
	be	.LBB44_6
	mov	%g0, %i2
	ba .LBB44_8
	mov	%i2, %i5
.LBB44_6:
	mov	1, %i5
.LBB44_8:
	st %i5, [%fp+-4]
	ld [%fp+-4], %g3
	sra %g3, 31, %g4
	addcc %g3, -1, %i5
	sethi %hi(p521_scalar_zero), %g2
	add %g2, %lo(p521_scalar_zero), %g2
	ld [%i4+%g2], %i4
	addxcc %g4, -1, %g2
	subcc %i2, %g3, %g3
	subxcc %i2, %g4, %g4
.LBB44_9:
	ldd [%i3+%i2], %l0
	ldd [%i4+%i2], %l2

; === sparc-linux-gnu -Oz: secp521r1_ec_seckey_tweak_add (p521/src/p521_impl.h:677) ===
secp521r1_ec_seckey_tweak_add:
	save %sp, -168, %sp
	cmp %i1, 0
.Ltmp111:
	call .Ltmp112
.Ltmp113:
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp113-.Ltmp111)), %i5
.Ltmp112:
	or %i5, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp112-.Ltmp111)), %i5
	add %i5, %o7, %i5
	be	.LBB50_1
	nop
	cmp %i2, 0
	be	.LBB50_4
	nop
	add %fp, -72, %i4
	mov	%i4, %o0
	call p521_scalar_set_b66_seckey
	mov	%i1, %o1
	mov	%o0, %i0
	mov	%i4, %o0
	call secp521r1_ec_seckey_tweak_add_helper
	mov	%i2, %o1
	and %o0, %i0, %i0
	cmp %i0, 0
	be	.LBB50_6
	mov	%g0, %i3
	ba .LBB50_8
	mov	%i3, %o2
.LBB50_6:
	mov	1, %o2
.LBB50_8:
	sethi %hi(p521_scalar_zero), %i2
	add %i2, %lo(p521_scalar_zero), %i2
	ld [%i5+%i2], %o1
	call p521_scalar_cmov
	mov	%i4, %o0
	mov	%i1, %o0
	call p521_scalar_get_b66
	mov	%i4, %o1
	mov	72, %o2
	mov	%i4, %o0
	call memset
	mov	%i3, %o1
	!APP

; === sparc-linux-gnu -O2: secp521r1_ec_seckey_tweak_add (inlined helper, lines 148..172) ===
.LBB44_11:
	mov	72, %o2
	mov	%i0, %o0
	call memset
	mov	%i1, %o1
	!APP
	!NO_APP
	ld [%fp+-180], %i0
	ld [%fp+-220], %i2
	or %i2, %i0, %i0
	cmp %i0, 0
	be	.LBB44_13
	ld [%fp+-156], %i0
	mov	%i1, %i0
.LBB44_13:
	and %i0, %i5, %i0
	xor %i0, 1, %i5
	st %i5, [%fp+-72]
	ld [%fp+-72], %i5
	sra %i5, 31, %g2
	addcc %i5, -1, %i5
	addxcc %g2, -1, %g4
	and %i5, %l1, %g3
	and %g4, %l0, %g2
