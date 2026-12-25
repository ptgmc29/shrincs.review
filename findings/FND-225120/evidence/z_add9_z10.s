	.file	"add9.c"
	.file	1 "/home/claude/out/e1-1" "add9.c"
	.text
	.globl	add9                            # -- Begin function add9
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
	stg	%r0, 0(%r2)
	lg	%r0, 8(%r3)
	lghi	%r1, 0
	alcgr	%r0, %r1
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	alg	%r0, 8(%r4)
	stg	%r0, 8(%r2)
	lg	%r0, 16(%r3)
	alcgr	%r0, %r5
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	alg	%r0, 16(%r4)
	stg	%r0, 16(%r2)
	lg	%r0, 24(%r3)
	alcgr	%r0, %r5
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	alg	%r0, 24(%r4)
	stg	%r0, 24(%r2)
	lg	%r0, 32(%r3)
	alcgr	%r0, %r5
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	alg	%r0, 32(%r4)
	stg	%r0, 32(%r2)
	lg	%r0, 40(%r3)
	alcgr	%r0, %r5
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	alg	%r0, 40(%r4)
	stg	%r0, 40(%r2)
	lg	%r0, 48(%r3)
	alcgr	%r0, %r5
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	alg	%r0, 48(%r4)
	stg	%r0, 48(%r2)
	lg	%r0, 56(%r3)
	alcgr	%r0, %r5
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	alg	%r0, 56(%r4)
	stg	%r0, 56(%r2)
	lg	%r3, 64(%r3)
	alcgr	%r3, %r5
	ipm	%r0
	risbg	%r0, %r0, 63, 191, 35
	alg	%r3, 64(%r4)
	alcgr	%r0, %r1
	stg	%r3, 64(%r2)
	lgr	%r2, %r0
	lmg	%r11, %r15, 88(%r11)
	br	%r14
.Lfunc_end0:
	.size	add9, .Lfunc_end0-add9
	.cfi_endproc
                                        # -- End function
