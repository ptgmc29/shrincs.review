	.text
	.global _start
_start:	mov 0, %fp
	ld [%sp+64], %o0
	add %sp, 68, %o1
	sub %sp, 96, %sp
	call cmain
	nop
	mov 1, %g1
	ta 0x10
	nop
