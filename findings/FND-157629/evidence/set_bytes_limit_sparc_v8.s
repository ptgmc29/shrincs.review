p521_fe_impl_set_bytes_limit:
	save %sp, -96, %sp
	mov	%g0, %i3
	mov	65, %g2
	sethi 4161536, %l0
	mov	%i3, %l1
	mov	%i3, %i2
	mov	%i3, %i5
	ba .LBB114_1
	mov	%i3, %i4
.LBB114_3:
	andn %i4, %l0, %g3
	sll %l1, 2, %g4
	st %g3, [%i0+%g4]
	sll %i5, 7, %g3
	srl %i4, 25, %i4
	or %i4, %g3, %i4
	srl %i5, 25, %i5
	add %l1, 1, %l1
	cmp %l1, 20
	be	.LBB114_4
	add %i2, -25, %i2
.LBB114_1:
	cmp %i2, 24
	bg	.LBB114_3
	nop
.LBB114_2:
	ldub [%i1+%g2], %o1
	add %g2, -1, %l2
	mov	%i3, %o0
	call __ashldi3
	mov	%i2, %o2
	or %o1, %i4, %i4
	cmp %i2, 17
	add %i2, 8, %i2
	or %o0, %i5, %i5
	bl	.LBB114_2
	mov	%l2, %g2
	ba .LBB114_3
	nop
.LBB114_4:
	cmp %g2, 0
	bl	.LBB114_7
	nop
	mov	%g0, %i3
.LBB114_6:
	ldub [%i1+%g2], %o1
	add %g2, -1, %l0
	mov	%i3, %o0
	call __ashldi3
	mov	%i2, %o2
	or %o1, %i4, %i4
	or %o0, %i5, %i5
	cmp %l0, -1
	add %i2, 8, %i2
	bne	.LBB114_6
	mov	%l0, %g2
.LBB114_7:
	sethi 2047, %i2
	or %i2, 1023, %i2
	and %i4, %i2, %i3
	st %i3, [%i0+80]
	ld [%i0], %i4
	ld [%i0+4], %i5
	ld [%i0+8], %g2
	ld [%i0+12], %g3
	and %i4, %i5, %i4
	and %i4, %g2, %i4
	and %i4, %g3, %i4
	ld [%i0+16], %i5
	ld [%i0+20], %g2
	ld [%i0+24], %g3
	ld [%i0+28], %g4
	and %i4, %i5, %i4
	and %i4, %g2, %i4
	and %i4, %g3, %i4
	and %i4, %g4, %i4
	ld [%i0+32], %i5
	ld [%i0+36], %g2
	ld [%i0+40], %g3
	ld [%i0+44], %g4
	and %i4, %i5, %i4
	and %i4, %g2, %i4
	and %i4, %g3, %i4
	and %i4, %g4, %i4
	ld [%i0+48], %i5
	ld [%i0+52], %g2
	ld [%i0+56], %g3
	ld [%i0+60], %g4
	and %i4, %i5, %i4
	and %i4, %g2, %i4
	and %i4, %g3, %i4
	and %i4, %g4, %i4
	ld [%i0+64], %i5
	ld [%i0+68], %g2
	ld [%i0+72], %g3
	ld [%i0+76], %i0
	and %i4, %i5, %i4
	and %i4, %g2, %i4
	and %i4, %g3, %i4
	and %i4, %i0, %i0
	sethi 32767, %i4
	ldub [%i1], %i1
	or %i4, 1023, %i5
	and %i0, %i5, %g2
	mov	1, %i0
	cmp %i1, 2
	mov	%g0, %i4
	bcs	.LBB114_9
	mov	%i0, %i1
	mov	%i4, %i1
.LBB114_9:
	cmp %g2, %i5
	bne	.LBB114_11
	mov	%i0, %i5
	mov	%i4, %i5
.LBB114_11:
	cmp %i3, %i2
	bne	.LBB114_13
	nop
	mov	%i4, %i0
.LBB114_13:
	or %i5, %i0, %i0
	and %i1, %i0, %i0
	ret
	restore
.Lfunc_end114:
