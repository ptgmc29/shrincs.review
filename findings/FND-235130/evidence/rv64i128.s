	.attribute	4, 16
	.attribute	5, "rv64i2p1_a2p1_c2p0_zaamo1p0_zalrsc1p0_zca1p0"
	.file	"wmul.b5992d11add5837d-cgu.0"
	.section	.text.widemul,"ax",@progbits
	.globl	widemul
	.p2align	1
	.type	widemul,@function
widemul:
	addi	sp, sp, -16
	sd	ra, 8(sp)
	mv	a2, a0
	mv	a0, a1
	li	a1, 0
	li	a3, 0
	call	__multi3
	ld	ra, 8(sp)
	addi	sp, sp, 16
	ret
.Lfunc_end0:
	.size	widemul, .Lfunc_end0-widemul

	.ident	"rustc version 1.95.0 (59807616e 2026-04-14)"
	.section	".note.GNU-stack","",@progbits
