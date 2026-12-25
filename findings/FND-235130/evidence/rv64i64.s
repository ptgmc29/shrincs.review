	.attribute	4, 16
	.attribute	5, "rv64i2p1_a2p1_c2p0_zaamo1p0_zalrsc1p0_zca1p0"
	.file	"wmul2.a97b7cad9f375a17-cgu.0"
	.section	.text.mul32to64,"ax",@progbits
	.globl	mul32to64
	.p2align	1
	.type	mul32to64,@function
mul32to64:
	slli	a0, a0, 32
	slli	a2, a1, 32
	srli	a1, a0, 32
	srli	a0, a2, 32
	tail	__muldi3
.Lfunc_end0:
	.size	mul32to64, .Lfunc_end0-mul32to64

	.ident	"rustc version 1.95.0 (59807616e 2026-04-14)"
	.section	".note.GNU-stack","",@progbits
