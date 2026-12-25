	.file	"muldi3_generic.c"
	.section	.text
	.align	2
	.global	__muldi3_copy
	.type	__muldi3_copy, @function
__muldi3_copy:
	srli	r8, r4, 16
	srli	r11, r6, 16
	andi	r3, r4, 65535
	andi	r9, r6, 65535
	mul	r10, r3, r9
	mul	r9, r8, r9
	mul	r3, r11, r3
	srli	r2, r10, 16
	mul	r8, r8, r11
	add	r3, r3, r9
	add	r2, r2, r3
	bgeu	r2, r9, .L2
	movhi	r3, 1
	add	r8, r8, r3
.L2:
	srli	r3, r2, 16
	mul	r4, r4, r7
	mul	r6, r6, r5
	slli	r2, r2, 16
	add	r3, r3, r8
	andi	r10, r10, 65535
	add	r4, r4, r6
	add	r2, r2, r10
	add	r3, r4, r3
	ret
	.size	__muldi3_copy, .-__muldi3_copy
	.ident	"GCC: (GNU) 14.2.0"
