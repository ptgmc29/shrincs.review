	.file	"_mulsi3.c"
	.section	.text
	.align 4
	.global	__mulsi3
	.type	__mulsi3, @function
__mulsi3:
	or       r3, r1, r0
	addi     r1, r0, 0
	be     r3,r0,.L1
	be     r2,r0,.L1
.L4:
	andi     r4, r2, 1
	srui     r2, r2, 1
	be     r4,r0,.L3
	add      r1, r1, r3
.L3:
	add      r3, r3, r3
	bne    r2,r0,.L4
.L1:
	b        ra
	.size	__mulsi3, .-__mulsi3
	.ident	"GCC: (GNU) 13.3.0"
