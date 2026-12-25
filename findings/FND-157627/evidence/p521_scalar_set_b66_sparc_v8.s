p521_scalar_set_b66:
	save %sp, -168, %sp
	mov	58, %i3
	add %fp, -72, %i4
.LBB27_1:
	add %i1, %i3, %i5
	ldub [%i1+%i3], %g2
	ldub [%i5+1], %g3
	ldub [%i5+2], %g4
	sll %g2, 24, %g2
	sll %g3, 16, %g3
	or %g3, %g2, %g2
	sll %g4, 8, %g3
	ldub [%i5+4], %g4
	ldub [%i5+5], %l0
	or %g2, %g3, %g2
	ldub [%i5+3], %g3
	sll %g4, 24, %g4
	sll %l0, 16, %l0
	ldub [%i5+6], %l1
	or %g4, %l0, %g4
	ldub [%i5+7], %i5
	or %g2, %g3, %g2
	sll %l1, 8, %l0
	or %g4, %l0, %g4
	or %g4, %i5, %g3
	std %g2, [%i4]
	add %i3, -8, %i3
	cmp %i3, -6
	bne	.LBB27_1
	add %i4, 8, %i4
	ldub [%i1], %i3
	ldub [%i1+1], %i4
	sll %i3, 8, %i5
	or %i5, %i4, %i5
	mov	%g0, %i4
	cmp %i2, 0
	be	.LBB27_36
	std %i4, [%fp+-8]
	ldd [%fp+-72], %l4
	ldd [%fp+-64], %l0
	ldd [%fp+-56], %l6
	sethi 2379289, %g2
	or %g2, 9, %g3
	mov	1, %g2
	cmp %l5, %g3
	bcs	.LBB27_5
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_5:
	ldd [%fp+-48], %l2
	subcc %l4, %g3, %g3
	subxcc %i4, 0, %g4
	sethi 1123346, %l4
	or %l4, 226, %l4
	addcc %g3, %l4, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	sethi 2254609, %g4
	or %g4, 942, %g4
	or %g3, %g4, %g3
	cmp %l1, %g3
	bcs	.LBB27_7
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_7:
	ldd [%fp+-40], %l4
	subcc %l0, %g3, %g3
	subxcc %i4, 0, %g4
	sethi 3216013, %l0
	or %l0, 584, %l0
	addcc %g3, %l0, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	sethi 4047465, %g4
	or %g4, 464, %g4
	or %g3, %g4, %g3
	cmp %l7, %g3
	bcs	.LBB27_9
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_9:
	ldd [%fp+-32], %l0
	subcc %l6, %g3, %g3
	subxcc %i4, 0, %g4
	sethi 2100479, %l6
	or %l6, 696, %l6
	addcc %g3, %l6, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	sethi 3132389, %g4
	or %g4, 619, %g4
	add %g3, %g4, %g3
	cmp %l3, %g3
	bcs	.LBB27_11
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_11:
	subcc %l2, %g3, %g3
	subxcc %i4, 0, %g4
	sethi 2858590, %l2
	or %l2, 125, %l2
	addcc %g3, %l2, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	or %g3, -6, %g3
	cmp %l5, %g3
	bcs	.LBB27_13
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_13:
	subcc %l4, %g3, %g3
	subxcc %i4, 0, %g4
	addcc %g3, 1, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	addcc %g3, -1, %g3
	addxcc %i4, 0, %g4
	cmp %l1, %g3
	bcs	.LBB27_15
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_15:
	ldd [%fp+-24], %l2
	cmp %g4, 0
	bne	.LBB27_17
	mov	%g2, %l4
	mov	%i4, %l4
.LBB27_17:
	cmp %g4, 0
	be	.LBB27_19
	nop
	mov	%l4, %g3
.LBB27_19:
	subcc %l0, %g3, %g3
	subxcc %i4, 0, %g4
	addcc %g3, 1, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	addcc %g3, -1, %g3
	addxcc %i4, 0, %g4
	cmp %l3, %g3
	bcs	.LBB27_21
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_21:
	ldd [%fp+-16], %l0
	cmp %g4, 0
	bne	.LBB27_23
	mov	%g2, %l4
	mov	%i4, %l4
.LBB27_23:
	cmp %g4, 0
	be	.LBB27_25
	nop
	mov	%l4, %g3
.LBB27_25:
	subcc %l2, %g3, %g3
	subxcc %i4, 0, %g4
	addcc %g3, 1, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	addcc %g3, -1, %g3
	addxcc %i4, 0, %g4
	cmp %l1, %g3
	bcs	.LBB27_27
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_27:
	cmp %g4, 0
	bne	.LBB27_29
	mov	%g2, %l2
	mov	%i4, %l2
.LBB27_29:
	cmp %g4, 0
	be	.LBB27_31
	nop
	mov	%l2, %g3
.LBB27_31:
	subcc %l0, %g3, %g3
	subxcc %i4, 0, %g4
	addcc %g3, 1, %g3
	addxcc %g4, -1, %g3
	srl %g3, 31, %g3
	add %g3, 511, %g3
	cmp %i5, %g3
	bcc	.LBB27_33
	mov	%g2, %g3
	mov	%i4, %g3
.LBB27_33:
	cmp %i3, 1
	bgu	.LBB27_35
	nop
	mov	%i4, %g2
.LBB27_35:
	or %g3, %g2, %i3
	st %i3, [%i2]
.LBB27_36:
	mov	%i0, %o0
	call p521_scalar_set_b66_wide
	mov	%i1, %o1
	add %fp, -72, %i0
	mov	%g0, %o1
	mov	72, %o2
	call memset
	mov	%i0, %o0
	!APP
	!NO_APP
	ret
	restore
.Lfunc_end27:
