	.file	"libgcc2.c"
	.text
	.align	2
	.global	__muldi3
	.type	__muldi3, @function
__muldi3:
	push	l0, l1, l2, l3, lr
	subi	sp, sp, 4
	lsli l0, a0, 16
	lsli l2, a2, 16
	lsri l0, l0, 16
	lsri l2, l2, 16
	st.w	a1, (sp, 0)
	lsri a1, a0, 16
	mult	l3, l0, l2
	mult	l2, a1, l2
	mov	l1, a0
	lsri a0, a2, 16
	mult	l0, l0, a0
	mult	a1, a1, a0
	addu	l0, l0, l2
	lsri a0, l3, 16
	addu	l0, a0, l0
	cmphs	l0, l2
	jbt	.L2
	movi	a0, 128
	lsli a0, a0, 9
	addu	a1, a1, a0
.L2:
	lsri l2, l0, 16
	lsli l3, l3, 16
	addu	l2, l2, a1
	mult	a1, l1, a3
	ld.w	a3, (sp, 0)
	lsri l3, l3, 16
	mult	a2, a2, a3
	lsli a0, l0, 16
	addu	a1, a1, a2
	addu	a0, a0, l3
	addu	a1, a1, l2
	addi	sp, sp, 4
	pop	l0, l1, l2, l3, lr
	.size	__muldi3, .-__muldi3
	.ident	"GCC: (GNU) 13.2.0"
