	.balign 4
	.global	__muldi3
__muldi3:
	; PROLOGUE, vars= 0, regs= 2, args= 0, extra= 0
	srl3 r7,r1,#16
	and3 r6,r1,#0xffff
	and3 r5,r3,#0xffff
	push r8
	push lr
	srl3 lr,r3,#16
	mv r8,r7
	mul r8,r5
	mul r5,r6
	mul r6,lr
	add r6,r8
	mv r4,r1
	srl3 r1,r5,#16
	add r1,r6
	cmpu r1,r8
	mv r6,r0
	mul r7,lr
	bnc.s .L2
	ld24 r8,#65536	; 0x10000
	add r7,r8
	.balign 4
.L2:
	srl3 r0,r1,#16
	and3 r5,r5,#0xffff
	pop lr
	mul r4,r2
	mul r3,r6
	add r0,r7
	pop r8
	add r4,r3
	slli r1,#16
	add r0,r4
	add r1,r5
	jmp lr
