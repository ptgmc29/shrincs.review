p521_fe_mul_inner:
	addi     sp, sp, -196
	sw       (sp+68), r11
	sw       (sp+64), r12
	sw       (sp+60), r13
	sw       (sp+56), r14
	sw       (sp+52), r15
	sw       (sp+48), r16
	sw       (sp+44), r17
	sw       (sp+40), r18
	sw       (sp+36), r19
	sw       (sp+32), r20
	sw       (sp+28), r21
	sw       (sp+24), r22
	sw       (sp+20), r23
	sw       (sp+16), r24
	sw       (sp+12), r25
	sw       (sp+8), fp
	sw       (sp+4), ra
	sw       (sp+104), r2
	sw       (sp+112), r1
	addi     r2, sp, 116
	lw       r1, (sp+104)
	sw       (sp+108), r2
	sw       (sp+100), r2
	lw       r2, (sp+104)
	addi     r1, r1, 4
	or       r11, r3, r0
	addi     r20, r0, 0
	sw       (sp+96), r1
	sw       (sp+92), r0
	addi     r21, r0, 0
	addi     r24, r2, 84
	sw       (sp+88), r3
.L7:
	lw       r12, (sp+88)
	lw       r13, (sp+104)
.L8:
	lw       r15, (r13+0)
	lw       r17, (r12+0)
	addi     r3, r0, 0
	addi     r1, r0, 0
	or       r4, r17, r0
	or       r2, r15, r0
	calli    __muldi3
