p521_modinv32_update_de_30:
	push	l0, l1, l2, l3, lr
	subi	sp, sp, 108
	ld.w	l0, (a2, 8)
	ld.w	l1, (a2, 0)
	ld.w	l3, (a2, 4)
	ld.w	a2, (a2, 12)
	st.w	l0, (sp, 56)
	st.w	a2, (sp, 48)
	st.w	a3, (sp, 0)
	ld.w	a2, (a0, 68)
	ld.w	a3, (a1, 68)
	st.w	l3, (sp, 52)
	asri a2, a2, 31
	asri a3, a3, 31
	mov	l0, a0
	mov	l2, l1
	st.w	a1, (sp, 100)
	and	a0, l1, a2
	and	a1, l3, a3
	st.w	l1, (sp, 68)
	addu	l1, a0, a1
	ld.w	a0, (sp, 56)
	ld.w	a1, (sp, 48)
	and	a2, a2, a0
	and	a3, a3, a1
	addu	l3, a2, a3
	ld.w	a2, (sp, 52)
	asri a2, a2, 31
	st.w	a2, (sp, 60)
	ld.w	a2, (sp, 100)
	mov	a0, l2
	asri l2, l2, 31
	mov	a1, l2
	st.w	l2, (sp, 76)
	st.w	l0, (sp, 104)
	ld.w	l2, (l0, 0)
	ld.w	l0, (a2, 0)
	asri a2, l0, 31
	asri a3, l2, 31
	st.w	a2, (sp, 28)
	mov	a2, l2
	st.w	a3, (sp, 24)
	jbsr	__muldi3
	mov	a2, l0
	asri a3, l0, 31
	st.w	a0, (sp, 8)
	st.w	a1, (sp, 12)
	ld.w	a0, (sp, 52)
	ld.w	a1, (sp, 60)
	jbsr	__muldi3
	ld.w	a2, (sp, 8)
	ld.w	a3, (sp, 12)
	cmplt	a2, a2
	addc	a2, a2, a0
	addc	a3, a3, a1
	ld.w	a0, (sp, 56)
	st.w	a2, (sp, 16)
	st.w	a3, (sp, 20)
	ld.w	a2, (sp, 48)
	asri a1, a0, 31
	asri a3, a2, 31
	st.w	a1, (sp, 80)
	mov	a2, a0
	st.w	a3, (sp, 64)
	mov	a0, l2
	mov	a3, a1
	ld.w	a1, (sp, 24)
	jbsr	__muldi3
	ld.w	a2, (sp, 48)
	ld.w	a3, (sp, 64)
	st.w	a0, (sp, 8)
	st.w	a1, (sp, 12)
	mov	a0, l0
	ld.w	a1, (sp, 28)
