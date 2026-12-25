p521_fe_impl_normalizes_to_zero:
	save %sp, -176, %sp
	ld [%i0+4], %i1
	ld [%i0], %i2
	st %i1, [%fp+-80]
	ld [%i0+8], %i1
	st %i1, [%fp+-76]
	ld [%i0+12], %i1
	st %i1, [%fp+-72]
	ld [%i0+16], %i1
	st %i1, [%fp+-68]
	ld [%i0+20], %i1
	st %i1, [%fp+-64]
	ld [%i0+24], %i1
	st %i1, [%fp+-60]
	ld [%i0+28], %i1
	st %i1, [%fp+-56]
	ld [%i0+32], %i1
	st %i1, [%fp+-52]
	ld [%i0+36], %i1
	st %i1, [%fp+-48]
	ld [%i0+40], %i1
	st %i1, [%fp+-44]
	ld [%i0+44], %i1
	st %i1, [%fp+-40]
	ld [%i0+48], %i1
	st %i1, [%fp+-36]
	ld [%i0+52], %i1
	st %i1, [%fp+-32]
	ld [%i0+56], %i1
	st %i1, [%fp+-28]
	ld [%i0+60], %i1
	st %i1, [%fp+-24]
	ld [%i0+64], %i1
	st %i1, [%fp+-20]
	ld [%i0+68], %i1
	st %i1, [%fp+-16]
	ld [%i0+72], %i1
	st %i1, [%fp+-12]
	ld [%i0+76], %i1
	st %i1, [%fp+-8]
	ld [%i0+80], %i0
	srl %i0, 21, %i1
	sethi 4192256, %i3
	andn %i0, %i3, %i0
	st %i0, [%fp+-4]
	add %i2, %i1, %g2
	st %g2, [%fp+-84]
	mov	%g0, %i3
	sethi 32767, %i0
	or %i0, 1023, %i2
	add %fp, -84, %i1
	sethi 4161536, %i4
	mov	%i3, %i5
.LBB147_1:
	add %i1, %i3, %g3
	ld [%g3+4], %g4
	srl %g2, 25, %l0
	andn %g2, %i4, %g2
	add %g4, %l0, %g4
	st %g4, [%g3+4]
	st %g2, [%i1+%i3]
	or %g2, %i5, %i5
	add %i3, 4, %i3
	cmp %i3, 80
	and %g2, %i2, %i2
	bne	.LBB147_1
	mov	%g4, %g2
	ld [%fp+-4], %g2
	or %g2, %i5, %i4
	mov	1, %i3
	cmp %i4, 0
	mov	%g0, %o1
	be	.LBB147_4
	mov	%i3, %i4
	mov	%o1, %i4
.LBB147_4:
	or %i0, 1023, %i0
	cmp %i2, %i0
	be	.LBB147_6
	mov	%i3, %i0
	mov	%o1, %i0
.LBB147_6:
	sethi 2047, %i2
	or %i2, 1023, %i2
	cmp %g2, %i2
	be	.LBB147_8
	nop
	mov	%o1, %i3
.LBB147_8:
	and %i0, %i3, %i0
	or %i4, %i0, %i0
	mov	84, %o2
	call memset
	mov	%i1, %o0
	!APP
	!NO_APP
	ret
	restore
.Lfunc_end147:
