/* Debian clang 14.0.6 --target=sparc-linux-gnu -mcpu=v8 -Oz */
secp521r1_adaptor_adapt:
.Lfunc_begin107:
	save %sp, -312, %sp
	call .Ltmp3329
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp3330-.Ltmp3328)), %i4
	or %i4, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp3329-.Ltmp3328)), %i4
	add %i4, %o7, %i4
	cmp %i1, 0
	be	.LBB107_1
	st %g0, [%fp+-220]
	cmp %i2, 0
	be	.LBB107_4
	nop
	cmp %i3, 0
	be	.LBB107_6
	nop
	add %i2, 66, %o1
	add %fp, -72, %l0
	add %fp, -220, %o2
	call p521_scalar_set_b66
	mov	%l0, %o0
	ld [%fp+-220], %i0
	cmp %i0, 0
	be	.LBB107_8
	mov	%g0, %i4
	ba .LBB107_10
	mov	%i4, %i0
.LBB107_8:
	mov	1, %i0
.LBB107_10:
	add %fp, -144, %i5
	mov	%i5, %o0
	call p521_scalar_set_b66_seckey
	mov	%i3, %o1
	and %o0, %i0, %i0
	add %fp, -216, %i3
	mov	%i3, %o0
	mov	%l0, %o1
	call p521_scalar_add
	mov	%i5, %o2
	mov	66, %o2
	mov	%i1, %o0
	call memmove
	mov	%i2, %o1
	add %i1, 66, %o0
	call p521_scalar_get_b66
	mov	%i3, %o1
	xor %i0, 1, %o2
	mov	132, %o1
	call secp256k1_memczero
	mov	%i1, %o0
	mov	72, %i1
	mov	%l0, %o0
	mov	%i4, %o1
	call memset
	mov	%i1, %o2
	!APP
	!NO_APP
	mov	%i5, %o0
	mov	%i4, %o1
	call memset
	mov	%i1, %o2
	!APP
	!NO_APP
	mov	%i3, %o0
	mov	%i4, %o1
	call memset
	mov	%i1, %o2
	!APP
	!NO_APP
.LBB107_11:
	ret
	restore
.LBB107_1:
	ld [%i0+336], %i1
	ld [%i0+340], %o1
	sethi %hi(.L.str.45), %i0
	ba .LBB107_2
	add %i0, %lo(.L.str.45), %i0
.LBB107_4:
	ld [%i0+336], %i1
	ld [%i0+340], %o1
	sethi %hi(.L.str.47), %i0
	ba .LBB107_2
	add %i0, %lo(.L.str.47), %i0
.LBB107_6:
	ld [%i0+336], %i1
	ld [%i0+340], %o1
	sethi %hi(.L.str.50), %i0
	add %i0, %lo(.L.str.50), %i0
.LBB107_2:
	call %i1
	ld [%i4+%i0], %o0
	ba .LBB107_11
	mov	%g0, %i0
.Lfunc_end107:

secp521r1_adaptor_extract:
.Lfunc_begin108:
	save %sp, -1000, %sp
	mov	%i0, %l0
	call .Ltmp3369
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp3370-.Ltmp3368)), %l5
	or %l5, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp3369-.Ltmp3368)), %l5
	add %l5, %o7, %l5
	st %g0, [%fp+-396]
	cmp %i1, 0
	be	.LBB108_1
	st %g0, [%fp+-400]
	mov	%g0, %i0
	mov	66, %o2
	mov	%i1, %o0
	call memset
	mov	%i0, %o1
	cmp %i2, 0
	be	.LBB108_3
	nop
	cmp %i3, 0
	be	.LBB108_6
	nop
	cmp %i4, 0
	be	.LBB108_11
	nop
	ld [%l0+328], %i5
	cmp %i5, 0
	be	.LBB108_9
	nop
	add %fp, -392, %o1
	mov	%l0, %o0
	call secp521r1_pubkey_load
	mov	%i4, %o2
	cmp %o0, 0
	be	.LBB108_28
	nop
.LBB108_11:
	mov	%g0, %i0
	add %fp, -392, %i5
	mov	%i0, %g2
.LBB108_12:
	cmp %g2, 66
	be	.LBB108_14
	nop
	ldub [%i2+%g2], %g3
	ldub [%i3+%g2], %g4
	xor %g4, %g3, %g3
	or %i0, %g3, %i0
	ba .LBB108_12
	add %g2, 1, %g2
.LBB108_14:
	cmp %i0, 0
	be	.LBB108_16
	nop
.LBB108_15:
	ba .LBB108_28
	mov	%g0, %i0
.LBB108_16:
	add %i2, 66, %o1
	add %fp, -72, %i2
	add %fp, -396, %o2
	call p521_scalar_set_b66
	mov	%i2, %o0
	add %i3, 66, %o1
	add %fp, -144, %i3
	add %fp, -400, %o2
	call p521_scalar_set_b66
	mov	%i3, %o0
	mov	%i3, %o0
	call p521_scalar_negate
	mov	%i3, %o1
	add %fp, -216, %l1
	mov	%l1, %o0
	mov	%i2, %o1
	call p521_scalar_add
	mov	%i3, %o2
	ld [%fp+-396], %i0
	ld [%fp+-400], %g2
	or %g2, %i0, %i0
	call p521_scalar_is_zero
	mov	%l1, %o0
	or %i0, %o0, %g2
	cmp %g2, 0
	be	.LBB108_17
	nop
	ba .LBB108_19
	mov	%g0, %i0
.LBB108_17:
	mov	1, %i0
.LBB108_19:
	cmp %i4, 0
	be	.LBB108_24
	nop
	cmp %g2, 0
	bne	.LBB108_21
	mov	%g0, %i4
	ba .LBB108_23
	mov	%i4, %l4
.LBB108_21:
	mov	1, %l4
.LBB108_23:
	add %fp, -904, %l2
	add %fp, -216, %o1
	mov	72, %l3
	mov	%l2, %o0
	call memcpy
	mov	%l3, %o2
	sethi %hi(p521_scalar_one), %g2
	add %g2, %lo(p521_scalar_one), %g2
	ld [%l5+%g2], %o1
	mov	%l2, %o0
	call p521_scalar_cmov
	mov	%l4, %o2
	add %fp, -832, %l4
	mov	%l0, %o0
	mov	%l4, %o1
	call p521_ecmult_gen
	mov	%l2, %o2
	add %fp, -576, %l0
	mov	%l0, %o0
	call p521_ge_set_gej
	mov	%l4, %o1
	call p521_fe_impl_normalize
	mov	%l0, %o0
	add %l0, 84, %l5
	call p521_fe_impl_normalize
	mov	%l5, %o0
	call p521_fe_impl_normalize
	mov	%i5, %o0
	add %i5, 84, %l6
	call p521_fe_impl_normalize
	mov	%l6, %o0
	mov	%l0, %o0
	call p521_fe_equal
	mov	%i5, %o1
	mov	%o0, %l7
	mov	%l5, %o0
	call p521_fe_equal
	mov	%l6, %o1
	and %l7, %i0, %i0
	and %i0, %o0, %i0
	mov	%l2, %o0
	mov	%i4, %o1
	call memset
	mov	%l3, %o2
	!APP
	!NO_APP
	mov	256, %o2
	mov	%l4, %o0
	call memset
	mov	%i4, %o1
	!APP
	!NO_APP
	mov	172, %l2
	mov	%l0, %o0
	mov	%i4, %o1
	call memset
	mov	%l2, %o2
	!APP
	!NO_APP
	mov	%i5, %o0
	mov	%i4, %o1
	call memset
	mov	%l2, %o2
	!APP
	!NO_APP
.LBB108_24:
	mov	%i1, %o0
	call p521_scalar_get_b66
	mov	%l1, %o1
	cmp %i0, 0
	be	.LBB108_25
	mov	%g0, %i4
	ba .LBB108_27
	mov	%i4, %o2
.LBB108_25:
	mov	1, %o2
.LBB108_27:
	mov	66, %o1
	call secp256k1_memczero
	mov	%i1, %o0
	mov	72, %i1
	mov	%i2, %o0
	mov	%i4, %o1
	call memset
	mov	%i1, %o2
	!APP
	!NO_APP
	mov	%i3, %o0
	mov	%i4, %o1
	call memset
	mov	%i1, %o2
	!APP
	!NO_APP
	mov	%l1, %o0
	mov	%i4, %o1
	call memset
	mov	%i1, %o2
	!APP
	!NO_APP
.LBB108_28:
	ret
	restore
.LBB108_1:
	ld [%l0+336], %i0
	ld [%l0+340], %o1
	sethi %hi(.L.str.50), %i1
	add %i1, %lo(.L.str.50), %i1
	call %i0
	ld [%l5+%i1], %o0
	ba .LBB108_15
	nop
.LBB108_3:
	ld [%l0+336], %i1
	ld [%l0+340], %o1
	sethi %hi(.L.str.45), %i2
	ba .LBB108_4
	add %i2, %lo(.L.str.45), %i2
.LBB108_6:
	ld [%l0+336], %i1
	ld [%l0+340], %o1
	sethi %hi(.L.str.47), %i2
	ba .LBB108_4
	add %i2, %lo(.L.str.47), %i2
.LBB108_9:
	ld [%l0+336], %i1
	ld [%l0+340], %o1
	sethi %hi(.L.str.21), %i2
	add %i2, %lo(.L.str.21), %i2
.LBB108_4:
	call %i1
	ld [%l5+%i2], %o0
	ba .LBB108_28
	nop
.Lfunc_end108:
