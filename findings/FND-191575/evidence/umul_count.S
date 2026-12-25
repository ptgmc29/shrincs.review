/* Measurement copy of libgcc lb1spc.S .umul (gcc 14.2, L_mulsi3) with two counters added:
   umul_calls++ on entry, umul_short++ on mul_shortway. Branch and mulscc sequence unchanged. */
	.data
	.global umul_calls, umul_short
	.align 4
umul_calls: .word 0
umul_short: .word 0
	.text
	.align 4
	.global .umul
.umul:
	sethi %hi(umul_calls), %g2
	ld [%g2+%lo(umul_calls)], %g3
	add %g3, 1, %g3
	st %g3, [%g2+%lo(umul_calls)]
	or	%o0, %o1, %o4
	mov	%o0, %y
	andncc	%o4, 0xfff, %o5
	be	mul_shortway
	andcc	%g0, %g0, %o4
	.rept 32
	mulscc	%o4, %o1, %o4
	.endr
	mulscc	%o4, %g0, %o4
	retl
	rd	%y, %o0
mul_shortway:
	sethi %hi(umul_short), %g2
	ld [%g2+%lo(umul_short)], %g3
	add %g3, 1, %g3
	st %g3, [%g2+%lo(umul_short)]
	andcc	%g0, %g0, %o4
	.rept 12
	mulscc	%o4, %o1, %o4
	.endr
	mulscc	%o4, %g0, %o4
	rd	%y, %o5
	sll	%o4, 12, %o4
	srl	%o5, 20, %o5
	retl
	or	%o5, %o4, %o0
