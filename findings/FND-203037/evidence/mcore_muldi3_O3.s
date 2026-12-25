	.file	"mcore_muldi3_libgcc.c"
	.text
	.align	1
	.export	__muldi3
	.type	__muldi3, @function
__muldi3:
	subi	sp,16
	stw	r15,(sp,8)
	stw	r14,(sp,12)
	bmaski	r6,16	// 65535 0xffff
	mov	r7,r3
	and	r7,r6
	mov	r15,r3
	lsri	r15,16
	and	r6,r5
	mov	r1,r5
	lsri	r1,16
	mov	r14,r7
	mult	r14,r6
	mult	r6,r15
	mult	r15,r1
	mult	r7,r1
	mov	r1,r7
	addu	r1,r6
	mov	r7,r14
	lsri	r7,16
	addu	r7,r1
	cmphs	r7,r6
	jbt	.L2
	bgeni	r6,16	// 65536 0x10000
	addu	r15,r6
.L2:
	mov	r6,r7
	lsri	r6,16
	addu	r6,r15
	lsli	r7,16
	zexth	r14
	addu	r7,r14
	stw	r7,(sp,4)
	mult	r3,r4
	mult	r5,r2
	addu	r3,r5
	addu	r3,r6
	stw	r3,(sp)
	ldw	r2,(sp)
	ldw	r3,(sp,4)
	ldw	r15,(sp,8)
	ldw	r14,(sp,12)
	addi	sp,16
	jmp	r15
	.size	__muldi3, .-__muldi3
	.ident	"GCC: (GNU) 13.3.0"
