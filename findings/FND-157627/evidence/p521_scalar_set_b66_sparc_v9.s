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
	be	.LBB27_4
	std %i4, [%fp+-8]
	ldd [%fp+-72], %o4
	ldd [%fp+-64], %o2
	ldd [%fp+-56], %o0
	ldd [%fp+-48], %l6
	ldd [%fp+-40], %l4
	ldd [%fp+-32], %l2
	ldd [%fp+-24], %l0
	ldd [%fp+-16], %g2
	sethi 2379289, %g4
	or %g4, 9, %g4
	cmp %o5, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	subcc %o4, %g4, %g4
	subxcc %i4, 0, %o4
	sethi 1123346, %o5
	or %o5, 226, %o5
	addcc %g4, %o5, %g4
	addxcc %o4, -1, %g4
	srl %g4, 31, %g4
	sethi 2254609, %o4
	or %o4, 942, %o4
	or %g4, %o4, %g4
	cmp %o3, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	subcc %o2, %g4, %g4
	subxcc %i4, 0, %o2
	sethi 3216013, %o3
	or %o3, 584, %o3
	addcc %g4, %o3, %g4
	addxcc %o2, -1, %g4
	srl %g4, 31, %g4
	sethi 4047465, %o2
	or %o2, 464, %o2
	or %g4, %o2, %g4
	cmp %o1, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	subcc %o0, %g4, %g4
	subxcc %i4, 0, %o0
	sethi 2100479, %o1
	or %o1, 696, %o1
	addcc %g4, %o1, %g4
	addxcc %o0, -1, %g4
	srl %g4, 31, %g4
	sethi 3132389, %o0
	or %o0, 619, %o0
	add %g4, %o0, %g4
	cmp %l7, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	subcc %l6, %g4, %g4
	subxcc %i4, 0, %l6
	sethi 2858590, %l7
	or %l7, 125, %l7
	addcc %g4, %l7, %g4
	addxcc %l6, -1, %g4
	srl %g4, 31, %g4
	or %g4, -6, %g4
	cmp %l5, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	subcc %l4, %g4, %g4
	subxcc %i4, 0, %l4
	addcc %g4, 1, %g4
	addxcc %l4, -1, %g4
	srl %g4, 31, %g4
	addcc %g4, -1, %g4
	addxcc %i4, 0, %l4
	cmp %l3, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	cmp %l4, 0
	mov	%i4, %l4
	movne	%icc, 1, %l4
	move	%icc, %g4, %l4
	subcc %l2, %l4, %g4
	subxcc %i4, 0, %l2
	addcc %g4, 1, %g4
	addxcc %l2, -1, %g4
	srl %g4, 31, %g4
	addcc %g4, -1, %g4
	addxcc %i4, 0, %l2
	cmp %l1, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	cmp %l2, 0
	mov	%i4, %l2
	movne	%icc, 1, %l2
	move	%icc, %g4, %l2
	subcc %l0, %l2, %g4
	subxcc %i4, 0, %l0
	addcc %g4, 1, %g4
	addxcc %l0, -1, %g4
	srl %g4, 31, %g4
	addcc %g4, -1, %g4
	addxcc %i4, 0, %l0
	cmp %g3, %g4
	mov	%i4, %g4
	movcs	%icc, 1, %g4
	cmp %l0, 0
	mov	%i4, %l0
	movne	%icc, 1, %l0
	move	%icc, %g4, %l0
	subcc %g2, %l0, %g2
	subxcc %i4, 0, %g3
	addcc %g2, 1, %g2
	addxcc %g3, -1, %g2
	srl %g2, 31, %g2
	add %g2, 511, %g2
	cmp %i5, %g2
	mov	%i4, %g2
	movcc	%icc, 1, %g2
	cmp %i3, 1
	movgu	%icc, 1, %i4
	or %g2, %i4, %i3
	st %i3, [%i2]
.LBB27_4:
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
