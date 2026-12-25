	.file	"muldi3_lm32.c"
	.section	.text
	.global	__lshrsi3
	.global	__ashlsi3
	.align 4
	.global	__muldi3
	.type	__muldi3, @function
__muldi3:
	addi     sp, sp, -48
	sw       (sp+48), r11
	sw       (sp+44), r12
	sw       (sp+40), r13
	sw       (sp+36), r14
	sw       (sp+32), r15
	sw       (sp+28), r16
	sw       (sp+24), r17
	sw       (sp+20), r18
	sw       (sp+16), r19
	sw       (sp+12), r20
	sw       (sp+8), r21
	sw       (sp+4), ra
	or       r15, r2, r0
	or       r14, r1, r0
	or       r1, r2, r0
	addi     r2, r0, 16
	or       r17, r4, r0
	or       r16, r3, r0
	calli    __lshrsi3
	or       r12, r1, r0
	andi     r13, r15, 65535
	addi     r2, r0, 16
	andi     r18, r17, 65535
	or       r1, r17, r0
	calli    __lshrsi3
	mul      r20, r13, r18
	mul      r18, r12, r18
	mul      r13, r13, r1
	or       r3, r1, r0
	addi     r2, r0, 16
	or       r1, r20, r0
	mul      r12, r12, r3
	add      r13, r13, r18
	calli    __lshrsi3
	add      r13, r1, r13
	or       r11, r15, r0
	or       r21, r17, r0
	bgeu   r13,r18,.L2
	orhi     r1, r0, hi(65536)
	add      r12, r12, r1
.L2:
	addi     r2, r0, 16
	or       r1, r13, r0
	calli    __lshrsi3
	mul      r11, r11, r16
	mul      r21, r21, r14
	or       r3, r1, r0
	addi     r2, r0, 16
	andi     r1, r13, 0xffff
	add      r18, r3, r12
	andi     r20, r20, 65535
	calli    __ashlsi3
	add      r1, r1, r20
	add      r11, r11, r21
	or       r5, r1, r0
	add      r3, r11, r18
	or       r1, r3, r0
	or       r2, r5, r0
	lw       ra, (sp+4)
	lw       r11, (sp+48)
	lw       r12, (sp+44)
	lw       r13, (sp+40)
	lw       r14, (sp+36)
	lw       r15, (sp+32)
	lw       r16, (sp+28)
	lw       r17, (sp+24)
	lw       r18, (sp+20)
	lw       r19, (sp+16)
	lw       r20, (sp+12)
	lw       r21, (sp+8)
	addi     sp, sp, 48
	b        ra
	.size	__muldi3, .-__muldi3
	.ident	"GCC: (GNU) 13.3.0"
