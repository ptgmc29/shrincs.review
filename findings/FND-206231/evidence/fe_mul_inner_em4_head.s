p521_fe_mul_inner:
	push_s	blink
	st.a	fp,[sp,-4]	;26
	st.a	r24,[sp,-4]	;26
	st.a	r23,[sp,-4]	;26
	st.a	r22,[sp,-4]	;26
	st.a	r21,[sp,-4]	;26
	st.a	r20,[sp,-4]	;26
	st.a	r19,[sp,-4]	;26
	st.a	r18,[sp,-4]	;26
	st.a	r17,[sp,-4]	;26
	st.a	r16,[sp,-4]	;26
	push_s	r15
	push_s	r14
	push_s	r13
	sub_s sp,sp,96 ;4
	st_s	r2,[sp,4]		;16
	add_s r15,r2,4 ;1
	st_s	r0,[sp,8]		;16
	sub r2,r1,4
	st_s	r2,[sp]		;16
	add r18,sp,8
	mov_s	r13,r1	;4
	mov_s	r19,r18	;4
	mov_s	r16,0	;4
	mov_s	fp,0	;4
	mov_s	r24,0	;4
	mov_s	r20,0	;4
	add3 r14,r1,10
	.align 2
.L7:
	ld	r23,[sp]	;23
	mov_s	r17,r15	;4
	.align 2
.L8:
	ld.a	r0,[r23,4]	;23
	ld.a	r2,[r17,-4]	;23
	mov_s	r3,0	;3
	bl.d @__muldi3;1
	mov_s	r1,0	;3
	add.f	r22,r0,fp
	adc	r21,r24,r1
	mov_s	fp,r22	;4
	brne.d r13, r23, @.L8
	mov_s	r24,r21	;4
	add_s r16,r16,1 ;5
	cmp r16,21
	beq_s @.L9
	ld_s	r2,[sp,4]		;15
	mov_s	fp,0	;4
	add2 r17,r2,21
	mov_s	r24,0	;4
	.align 2
.L10:
	ld.a	r0,[r23,4]	;23
	ld.a	r2,[r17,-4]	;23
	mov_s	r3,0	;3
	bl.d @__muldi3;1
	mov_s	r1,0	;3
	add.f	r0,r0,fp
	adc	r24,r24,r1
	brne.d r14, r23, @.L10
	mov_s	fp,r0	;4
	mov_s	r2,r0	;4
	mov r3,0
	add3 r2,r3,r2
	add r2,r2,r2
	and r2,r2,536870896
	add.f	r2,r2,r22
	mov_s	r3,r24	;4
	adc	r5,r20,r21
	mov r12,0
	add3 r3,r12,r3
	add3 r3,r12,r3
	add r3,r3,r3
	mov.f lp_count, 25
	lpnz	2f
	lsr fp,fp
	nop
2:	# end single insn loop
	mov.f lp_count, 25
	lpnz	2f
	lsr r24,r24
	nop
2:	# end single insn loop
	or	fp,fp,r3
	mov r3,0
	add3 r24,r3,r24
	add r24,r24,r24
	bmsk r1,r2,24
	mov_s	r12,fp	;4
	mov_s	r3,r5	;4
	mov.f lp_count, 28
	lpnz	2f
	lsr r12,r12
	nop
2:	# end single insn loop
	mov r0,0
	add3 r3,r0,r3
	add3 r3,r0,r3
	add r3,r3,r3
	mov.f lp_count, 25
	lpnz	2f
	lsr r2,r2
	nop
2:	# end single insn loop
	mov.f lp_count, 25
	lpnz	2f
	lsr r5,r5
	nop
2:	# end single insn loop
	or	r24,r24,r12
	or_s	r2,r2,r3
	mov r12,0
	add3 fp,r12,fp
	add fp,fp,fp
	st.a	r1,[r19,4]	;26
	add.f	fp,fp,r2
	add_s r13,r13,4 ;1
	add_s r15,r15,4 ;1
