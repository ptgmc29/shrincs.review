p521_scalar_add:
	save %sp, -168, %sp
	mov	%i0, %o0
	mov	%g0, %i3
	add %fp, -72, %i0
	mov	%i3, %i4
	mov	%i3, %i5
.LBB72_1:
	ldd [%i1+%i4], %g2
	ldd [%i2+%i4], %l0
	addcc %g3, %i5, %i5
	addxcc %i3, 0, %g4
	addcc %i5, %l1, %l3
	addxcc %g4, 0, %i5
	addcc %l0, %g2, %g2
	addxcc %i3, 0, %g3
	addcc %g2, %i5, %l2
	addxcc %g3, 0, %i5
	std %l2, [%i0+%i4]
	add %i4, 8, %i4
	cmp %i4, 72
	bne	.LBB72_1
	nop
	ldd [%fp+-72], %i4
	sethi 2379289, %i1
	or %i1, 9, %i1
	mov	1, %i2
	cmp %i5, %i1
	mov	%g0, %i1
	bcs	.LBB72_4
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_4:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %i4
	sethi 1123346, %i5
	or %i5, 226, %i5
	addcc %i3, %i5, %i3
	addxcc %i4, -1, %i3
	srl %i3, 31, %i3
	ldd [%fp+-64], %i4
	sethi 2254609, %g2
	or %g2, 942, %g2
	or %i3, %g2, %i3
	cmp %i5, %i3
	bcs	.LBB72_6
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_6:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %i4
	sethi 3216013, %i5
	or %i5, 584, %i5
	addcc %i3, %i5, %i3
	addxcc %i4, -1, %i3
	srl %i3, 31, %i3
	ldd [%fp+-56], %i4
	sethi 4047465, %g2
	or %g2, 464, %g2
	or %i3, %g2, %i3
	cmp %i5, %i3
	bcs	.LBB72_8
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_8:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %i4
	sethi 2100479, %i5
	or %i5, 696, %i5
	addcc %i3, %i5, %i3
	addxcc %i4, -1, %i3
	srl %i3, 31, %i3
	ldd [%fp+-48], %i4
	sethi 3132389, %g2
	or %g2, 619, %g2
	add %i3, %g2, %i3
	cmp %i5, %i3
	bcs	.LBB72_10
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_10:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %g2
	sethi 2858590, %i4
	or %i4, 125, %i4
	addcc %i3, %i4, %i3
	ldd [%fp+-40], %i4
	addxcc %g2, -1, %i3
	srl %i3, 31, %i3
	or %i3, -6, %i3
	cmp %i5, %i3
	bcs	.LBB72_12
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_12:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %i4
	addcc %i3, 1, %i3
	addxcc %i4, -1, %i3
	ldd [%fp+-32], %i4
	srl %i3, 31, %i3
	addcc %i3, -1, %i3
	addxcc %i1, 0, %g2
	cmp %i5, %i3
	bcs	.LBB72_14
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_14:
	cmp %g2, 0
	bne	.LBB72_16
	mov	%i2, %g3
	mov	%i1, %g3
.LBB72_16:
	cmp %g2, 0
	be	.LBB72_18
	nop
	mov	%g3, %i3
.LBB72_18:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %i4
	addcc %i3, 1, %i3
	addxcc %i4, -1, %i3
	ldd [%fp+-24], %i4
	srl %i3, 31, %i3
	addcc %i3, -1, %i3
	addxcc %i1, 0, %g2
	cmp %i5, %i3
	bcs	.LBB72_20
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_20:
	cmp %g2, 0
	bne	.LBB72_22
	mov	%i2, %g3
	mov	%i1, %g3
.LBB72_22:
	cmp %g2, 0
	be	.LBB72_24
	nop
	mov	%g3, %i3
.LBB72_24:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %i4
	addcc %i3, 1, %i3
	addxcc %i4, -1, %i3
	ldd [%fp+-16], %i4
	srl %i3, 31, %i3
	addcc %i3, -1, %i3
	addxcc %i1, 0, %g2
	cmp %i5, %i3
	bcs	.LBB72_26
	mov	%i2, %i3
	mov	%i1, %i3
.LBB72_26:
	cmp %g2, 0
	bne	.LBB72_28
	mov	%i2, %g3
	mov	%i1, %g3
.LBB72_28:
	cmp %g2, 0
	be	.LBB72_30
	nop
	mov	%g3, %i3
.LBB72_30:
	subcc %i4, %i3, %i3
	subxcc %i1, 0, %g2
	addcc %i3, 1, %i3
	ldd [%fp+-8], %i4
	addxcc %g2, -1, %i3
	srl %i3, 31, %i3
	add %i3, 511, %i3
	cmp %i5, %i3
	bcs	.LBB72_32
	nop
	mov	%i1, %i2
.LBB72_32:
	subcc %i4, %i2, %i2
	subxcc %i1, 0, %i2
	xor %i2, -1, %i2
	srl %i2, 31, %o2
	call p521_sc_csub_n
	mov	%i0, %o1
	mov	72, %o2
	mov	%i0, %o0
	call memset
	mov	%i1, %o1
	!APP
	!NO_APP
	ret
	restore
.Lfunc_end72:
