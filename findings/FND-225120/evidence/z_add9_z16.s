	.file	"add9.c"
	.file	1 "/home/claude/out/e1-1" "add9.c"
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function add9
.LCPI0_0:
	.quad	0
	.quad	1
	.text
	.globl	add9
	.p2align	4
	.type	add9,@function
add9:                                   # @add9
.Lfunc_begin0:
	.cfi_startproc
# %bb.0:
	stmg	%r11, %r15, 88(%r15)
	.cfi_offset %r11, -72
	.cfi_offset %r15, -40
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
	lg	%r0, 0(%r3)
	alg	%r0, 0(%r4)
	vgbm	%v0, 0
	jle	.LBB0_2
# %bb.1:
	larl	%r1, .LCPI0_0
	vl	%v1, 0(%r1), 3
	j	.LBB0_3
.LBB0_2:
	vgbm	%v1, 0
.LBB0_3:
	stg	%r0, 0(%r2)
	vgbm	%v2, 0
	vleg	%v2, 8(%r3), 1
	vgbm	%v3, 0
	vleg	%v3, 8(%r4), 1
	vgbm	%v4, 0
	vacq	%v1, %v3, %v2, %v1
	vsteg	%v1, 8(%r2), 1
	vgbm	%v3, 0
	vleg	%v3, 16(%r3), 1
	vrepib	%v2, 64
	vleg	%v4, 16(%r4), 1
	vsrlb	%v1, %v1, %v2
	vaq	%v1, %v1, %v3
	vaq	%v1, %v1, %v4
	vsteg	%v1, 16(%r2), 1
	vgbm	%v3, 0
	vleg	%v3, 24(%r3), 1
	vgbm	%v4, 0
	vleg	%v4, 24(%r4), 1
	vsrlb	%v1, %v1, %v2
	vaq	%v1, %v1, %v3
	vaq	%v1, %v1, %v4
	vsteg	%v1, 24(%r2), 1
	vgbm	%v3, 0
	vleg	%v3, 32(%r3), 1
	vgbm	%v4, 0
	vleg	%v4, 32(%r4), 1
	vsrlb	%v1, %v1, %v2
	vaq	%v1, %v1, %v3
	vaq	%v1, %v1, %v4
	vsteg	%v1, 32(%r2), 1
	vgbm	%v3, 0
	vleg	%v3, 40(%r3), 1
	vgbm	%v4, 0
	vleg	%v4, 40(%r4), 1
	vsrlb	%v1, %v1, %v2
	vaq	%v1, %v1, %v3
	vaq	%v1, %v1, %v4
	vsteg	%v1, 40(%r2), 1
	vgbm	%v3, 0
	vleg	%v3, 48(%r3), 1
	vgbm	%v4, 0
	vleg	%v4, 48(%r4), 1
	vsrlb	%v1, %v1, %v2
	vaq	%v1, %v1, %v3
	vaq	%v1, %v1, %v4
	vsteg	%v1, 48(%r2), 1
	vgbm	%v3, 0
	vleg	%v3, 56(%r3), 1
	vgbm	%v4, 0
	vleg	%v4, 56(%r4), 1
	vsrlb	%v1, %v1, %v2
	vaq	%v1, %v1, %v3
	vaq	%v1, %v1, %v4
	vsteg	%v1, 56(%r2), 1
	vsrlb	%v1, %v1, %v2
	vgbm	%v2, 0
	vleg	%v2, 64(%r3), 1
	vleg	%v0, 64(%r4), 1
	vaq	%v1, %v1, %v2
	vaq	%v0, %v1, %v0
	vsteg	%v0, 64(%r2), 1
	vlgvg	%r2, %v0, 0
	lmg	%r11, %r15, 88(%r11)
	br	%r14
.Lfunc_end0:
	.size	add9, .Lfunc_end0-add9
	.cfi_endproc
                                        # -- End function
