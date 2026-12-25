__muldi3:
	addi     sp, sp, -52
	sw       (sp+52), r11
	sw       (sp+48), r12
	sw       (sp+44), r13
	sw       (sp+40), r14
	sw       (sp+36), r15
	sw       (sp+32), r16
	sw       (sp+28), r17
	sw       (sp+24), r18
	sw       (sp+20), r19
	sw       (sp+16), r20
	sw       (sp+12), r21
	sw       (sp+8), r22
	sw       (sp+4), ra
	or       r13, r2, r0
	or       r12, r1, r0
	or       r1, r2, r0
	addi     r2, r0, 16
	or       r15, r4, r0
	or       r14, r3, r0
	calli    __lshrsi3
	or       r18, r1, r0
	addi     r2, r0, 16
	or       r1, r15, r0
	calli    __lshrsi3
	andi     r16, r15, 65535
	andi     r21, r13, 65535
	or       r17, r1, r0
	or       r2, r16, r0
	or       r1, r21, r0
	calli    __mulsi3
	or       r2, r16, r0
	or       r11, r1, r0
	or       r1, r18, r0
	calli    __mulsi3
	or       r2, r17, r0
	or       r16, r1, r0
	or       r1, r18, r0
	calli    __mulsi3
	or       r2, r17, r0
	or       r20, r1, r0
	or       r1, r21, r0
	calli    __mulsi3
	or       r17, r1, r0
	addi     r2, r0, 16
	or       r1, r11, r0
	add      r17, r17, r16
	calli    __lshrsi3
	add      r18, r1, r17
	or       r22, r13, r0
	or       r19, r15, r0
	bgeu   r18,r16,.L2
	orhi     r1, r0, hi(65536)
	add      r20, r20, r1
.L2:
	addi     r2, r0, 16
	or       r1, r18, r0
	calli    __lshrsi3
	or       r3, r1, r0
	addi     r2, r0, 16
	andi     r1, r18, 0xffff
	add      r16, r3, r20
	andi     r11, r11, 65535
	calli    __ashlsi3
	add      r11, r1, r11
	or       r2, r14, r0
	or       r1, r22, r0
	calli    __mulsi3
	or       r15, r11, r0
	or       r2, r12, r0
	or       r11, r1, r0
	or       r1, r19, r0
	calli    __mulsi3
	add      r2, r11, r1
	add      r2, r2, r16
	or       r1, r2, r0
	or       r2, r15, r0
	lw       ra, (sp+4)
	lw       r11, (sp+52)
	lw       r12, (sp+48)
	lw       r13, (sp+44)
	lw       r14, (sp+40)
	lw       r15, (sp+36)
	lw       r16, (sp+32)
	lw       r17, (sp+28)
	lw       r18, (sp+24)
	lw       r19, (sp+20)
	lw       r20, (sp+16)
	lw       r21, (sp+12)
	lw       r22, (sp+8)
	addi     sp, sp, 52
	b        ra
	.size	__muldi3, .-__muldi3
