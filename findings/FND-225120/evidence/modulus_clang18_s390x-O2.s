	.text
	.file	"modulus.c"
	.hidden	fastp_set_bytes                 # -- Begin function fastp_set_bytes
	.globl	fastp_set_bytes
	.p2align	4
	.type	fastp_set_bytes,@function
fastp_set_bytes:                        # @fastp_set_bytes
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	aghi	%r15, -200
	ahik	%r5, %r4, -1
	llgfr	%r1, %r4
	lay	%r0, -1(%r4)
	st	%r5, 164(%r15)                  # 4-byte Folded Spill
	lghi	%r14, 0
	lghi	%r5, 24
	lghi	%r12, 0
	stg	%r2, 168(%r15)                  # 8-byte Folded Spill
	j	.LBB0_2
.LBB0_1:                                #   in Loop: Header=BB0_2 Depth=1
	la	%r14, 1(%r14)
	la	%r12, 8(%r12)
	aghi	%r1, -8
	la	%r5, 64(%r5)
	aghi	%r0, -8
	stg	%r9, 0(%r6,%r2)
	cgije	%r14, 9, .LBB0_10
.LBB0_2:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_5 Depth 2
                                        #     Child Loop BB0_9 Depth 2
	clgfi	%r0, 7
	lgr	%r10, %r0
	sllg	%r6, %r14, 3
	locghihe	%r10, 7
	lcgr	%r13, %r6
	aghi	%r13, -1
	agr	%r13, %r4
	clgfi	%r13, 7
	lgr	%r8, %r13
	locghihe	%r8, 7
	lghi	%r9, 0
	cgrjhe	%r6, %r4, .LBB0_1
# %bb.3:                                #   in Loop: Header=BB0_2 Depth=1
	lgr	%r7, %r12
	clgijl	%r13, 3, .LBB0_7
# %bb.4:                                #   in Loop: Header=BB0_2 Depth=1
	la	%r13, 1(%r10)
	stg	%r6, 184(%r15)                  # 8-byte Folded Spill
	stg	%r10, 176(%r15)                 # 8-byte Folded Spill
	risbgn	%r13, %r13, 60, 189, 0
	stg	%r5, 192(%r15)                  # 8-byte Folded Spill
	lcgr	%r6, %r13
	lghi	%r7, 0
.LBB0_5:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lay	%r2, -1(%r7,%r1)
	lgfr	%r2, %r2
	llgc	%r2, 0(%r2,%r3)
	ahik	%r13, %r5, -24
	la	%r10, 0(%r7,%r1)
	nill	%r13, 32
	sllg	%r2, %r2, 0(%r13)
	lgr	%r13, %r10
	algfi	%r13, 4294967294
	lgfr	%r13, %r13
	lgr	%r11, %r10
	llgc	%r13, 0(%r13,%r3)
	algfi	%r11, 4294967293
	lgfr	%r11, %r11
	ogr	%r2, %r9
	ahik	%r9, %r5, -16
	llgc	%r11, 0(%r11,%r3)
	nill	%r9, 40
	sllg	%r13, %r13, 0(%r9)
	ahik	%r9, %r5, -8
	nill	%r9, 48
	algfi	%r10, 4294967292
	ogr	%r2, %r13
	sllg	%r13, %r11, 0(%r9)
	lgfr	%r11, %r10
	llgc	%r11, 0(%r11,%r3)
	lr	%r10, %r5
	nill	%r10, 56
	ogr	%r2, %r13
	sllg	%r9, %r11, 0(%r10)
	ogr	%r9, %r2
	lay	%r7, -4(%r7)
	la	%r5, 32(%r5)
	cgrjlh	%r6, %r7, .LBB0_5
# %bb.6:                                #   in Loop: Header=BB0_2 Depth=1
	lg	%r2, 168(%r15)                  # 8-byte Folded Reload
	lg	%r5, 192(%r15)                  # 8-byte Folded Reload
	lg	%r6, 184(%r15)                  # 8-byte Folded Reload
	lg	%r10, 176(%r15)                 # 8-byte Folded Reload
	sgrk	%r7, %r12, %r7
.LBB0_7:                                #   in Loop: Header=BB0_2 Depth=1
	la	%r13, 1(%r8)
	tmll	%r13, 3
	je	.LBB0_1
# %bb.8:                                #   in Loop: Header=BB0_2 Depth=1
	ahi	%r10, 1
	risbgn	%r13, %r10, 62, 191, 0
	l	%r10, 164(%r15)                 # 4-byte Folded Reload
	sllg	%r11, %r7, 3
	sr	%r10, %r7
.LBB0_9:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgfr	%r8, %r10
	llgc	%r8, 0(%r8,%r3)
	lr	%r7, %r11
	nill	%r7, 56
	sllg	%r8, %r8, 0(%r7)
	ogr	%r9, %r8
	la	%r11, 8(%r11)
	ahi	%r10, -1
	brctg	%r13, .LBB0_9
	j	.LBB0_1
.LBB0_10:
	lmg	%r6, %r15, 248(%r15)
	br	%r14
.Lfunc_end0:
	.size	fastp_set_bytes, .Lfunc_end0-fastp_set_bytes
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_add
.LCPI1_0:
	.quad	0
	.quad	1
	.text
	.hidden	fastp_add
	.globl	fastp_add
	.p2align	4
	.type	fastp_add,@function
fastp_add:                              # @fastp_add
# %bb.0:
	lg	%r0, 0(%r3)
	alg	%r0, 0(%r4)
	vgbm	%v0, 0
	jle	.LBB1_2
# %bb.1:
	larl	%r1, .LCPI1_0
	vl	%v1, 0(%r1), 3
	j	.LBB1_3
.LBB1_2:
	vgbm	%v1, 0
.LBB1_3:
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
	vleg	%v0, 64(%r4), 1
	vsrlb	%v1, %v1, %v2
	vgbm	%v2, 0
	vleg	%v2, 64(%r3), 1
	vaq	%v1, %v1, %v2
	vaq	%v0, %v1, %v0
	vsteg	%v0, 64(%r2), 1
	vlgvg	%r2, %v0, 0
	br	%r14
.Lfunc_end1:
	.size	fastp_add, .Lfunc_end1-fastp_add
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_sub
.LCPI2_0:
	.quad	0
	.quad	1
	.text
	.hidden	fastp_sub
	.globl	fastp_sub
	.p2align	4
	.type	fastp_sub,@function
fastp_sub:                              # @fastp_sub
# %bb.0:
	vgbm	%v1, 0
	vleg	%v1, 0(%r3), 1
	vgbm	%v2, 0
	vleg	%v2, 0(%r4), 1
	vsq	%v2, %v1, %v2
	vsteg	%v2, 0(%r2), 1
	vrepib	%v1, 64
	larl	%r1, .LCPI2_0
	vl	%v3, 0(%r1), 3
	vgbm	%v5, 0
	vleg	%v5, 8(%r4), 1
	vsrlb	%v2, %v2, %v1
	vgbm	%v4, 0
	vleg	%v4, 8(%r3), 1
	vn	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	lghi	%r0, 1
	vsq	%v2, %v4, %v2
	vsteg	%v2, 8(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 16(%r4), 1
	vgbm	%v4, 0
	vleg	%v4, 16(%r3), 1
	vgbm	%v0, 0
	vsrlb	%v2, %v2, %v1
	vn	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	vsq	%v2, %v4, %v2
	vsteg	%v2, 16(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 24(%r4), 1
	vgbm	%v4, 0
	vleg	%v4, 24(%r3), 1
	vsrlb	%v2, %v2, %v1
	vn	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	vsq	%v2, %v4, %v2
	vsteg	%v2, 24(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 32(%r4), 1
	vgbm	%v4, 0
	vleg	%v4, 32(%r3), 1
	vsrlb	%v2, %v2, %v1
	vn	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	vsq	%v2, %v4, %v2
	vsteg	%v2, 32(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 40(%r4), 1
	vgbm	%v4, 0
	vleg	%v4, 40(%r3), 1
	vsrlb	%v2, %v2, %v1
	vn	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	vsq	%v2, %v4, %v2
	vsteg	%v2, 40(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 48(%r4), 1
	vgbm	%v4, 0
	vleg	%v4, 48(%r3), 1
	vsrlb	%v2, %v2, %v1
	vn	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	vsq	%v2, %v4, %v2
	vsteg	%v2, 48(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 56(%r4), 1
	vgbm	%v4, 0
	vleg	%v4, 56(%r3), 1
	vsrlb	%v2, %v2, %v1
	vn	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	vsq	%v2, %v4, %v2
	vsteg	%v2, 56(%r2), 1
	vleg	%v0, 64(%r4), 1
	vsrlb	%v1, %v2, %v1
	vgbm	%v2, 0
	vleg	%v2, 64(%r3), 1
	vn	%v1, %v1, %v3
	vaq	%v0, %v1, %v0
	vsq	%v0, %v2, %v0
	vsteg	%v0, 64(%r2), 1
	vlgvg	%r2, %v0, 0
	ngr	%r2, %r0
	br	%r14
.Lfunc_end2:
	.size	fastp_sub, .Lfunc_end2-fastp_sub
                                        # -- End function
	.hidden	fastp_in_range                  # -- Begin function fastp_in_range
	.globl	fastp_in_range
	.p2align	4
	.type	fastp_in_range,@function
fastp_in_range:                         # @fastp_in_range
# %bb.0:
	vgbm	%v1, 0
	vleg	%v1, 0(%r2), 1
	vgbm	%v2, 0
	vleg	%v2, 8(%r2), 1
	vgbm	%v4, 0
	vleg	%v4, 16(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 24(%r2), 1
	vo	%v3, %v2, %v1
	vgbm	%v6, 0
	vleg	%v6, 32(%r2), 1
	vo	%v3, %v4, %v3
	vgbm	%v7, 0
	lghi	%r1, 1
	vleg	%v7, 40(%r2), 1
	vo	%v3, %v5, %v3
	vgbm	%v16, 0
	vleg	%v16, 48(%r2), 1
	vo	%v3, %v6, %v3
	vgbm	%v17, 0
	vleg	%v17, 56(%r2), 1
	vo	%v3, %v7, %v3
	vgbm	%v18, 0
	vleg	%v18, 64(%r2), 1
	vo	%v3, %v16, %v3
	vo	%v3, %v17, %v3
	vo	%v3, %v18, %v3
	vlgvg	%r0, %v3, 1
	vgbm	%v3, 0
	vleg	%v3, 0(%r3), 1
	vgbm	%v19, 0
	vleg	%v19, 8(%r3), 1
	vsq	%v1, %v1, %v3
	vrepib	%v3, 64
	vsq	%v2, %v2, %v19
	vgbm	%v0, 0
	vleg	%v0, 64(%r3), 1
	vsq	%v0, %v18, %v0
	vsrab	%v1, %v1, %v3
	vaq	%v1, %v2, %v1
	vgbm	%v2, 0
	vleg	%v2, 16(%r3), 1
	vsq	%v2, %v4, %v2
	vsrab	%v1, %v1, %v3
	vaq	%v1, %v2, %v1
	vgbm	%v2, 0
	vleg	%v2, 24(%r3), 1
	vsq	%v2, %v5, %v2
	vsrab	%v1, %v1, %v3
	vaq	%v1, %v2, %v1
	vgbm	%v2, 0
	vleg	%v2, 32(%r3), 1
	vsq	%v2, %v6, %v2
	vsrab	%v1, %v1, %v3
	vaq	%v1, %v2, %v1
	vgbm	%v2, 0
	vleg	%v2, 40(%r3), 1
	vsq	%v2, %v7, %v2
	vsrab	%v1, %v1, %v3
	vaq	%v1, %v2, %v1
	vgbm	%v2, 0
	vleg	%v2, 48(%r3), 1
	vsq	%v2, %v16, %v2
	vsrab	%v1, %v1, %v3
	vaq	%v1, %v2, %v1
	vgbm	%v2, 0
	vleg	%v2, 56(%r3), 1
	vsq	%v2, %v17, %v2
	vsrab	%v1, %v1, %v3
	vaq	%v1, %v2, %v1
	vsrab	%v1, %v1, %v3
	vaq	%v0, %v0, %v1
	vlgvg	%r2, %v0, 0
	ngr	%r2, %r1
	cghi	%r0, 0
	locghie	%r2, 0
	br	%r14
.Lfunc_end3:
	.size	fastp_in_range, .Lfunc_end3-fastp_in_range
                                        # -- End function
	.hidden	fastp_reduce                    # -- Begin function fastp_reduce
	.globl	fastp_reduce
	.p2align	4
	.type	fastp_reduce,@function
fastp_reduce:                           # @fastp_reduce
# %bb.0:
	stmg	%r8, %r15, 64(%r15)
	vgbm	%v0, 0
	vleg	%v0, 0(%r3), 1
	vgbm	%v1, 0
	vleg	%v1, 0(%r4), 1
	vgbm	%v5, 0
	vleg	%v5, 8(%r3), 1
	vgbm	%v6, 0
	vleg	%v6, 8(%r4), 1
	vsq	%v1, %v0, %v1
	vrepib	%v3, 64
	vsrab	%v4, %v1, %v3
	vlgvg	%r0, %v1, 1
	vsq	%v5, %v5, %v6
	vaq	%v4, %v5, %v4
	vlgvg	%r1, %v4, 1
	vgbm	%v5, 0
	vleg	%v5, 16(%r3), 1
	vgbm	%v6, 0
	vleg	%v6, 16(%r4), 1
	vsq	%v5, %v5, %v6
	vgbm	%v6, 0
	vleg	%v6, 24(%r4), 1
	vgbm	%v2, 0
	vleg	%v2, 64(%r4), 1
	vx	%v0, %v0, %v1
	vlgvg	%r8, %v0, 1
	vsrab	%v4, %v4, %v3
	vaq	%v4, %v5, %v4
	vlgvg	%r5, %v4, 1
	vgbm	%v5, 0
	vleg	%v5, 24(%r3), 1
	vsq	%v5, %v5, %v6
	vgbm	%v6, 0
	vleg	%v6, 32(%r4), 1
	vsrab	%v4, %v4, %v3
	vaq	%v4, %v5, %v4
	vlgvg	%r14, %v4, 1
	vgbm	%v5, 0
	vleg	%v5, 32(%r3), 1
	vsq	%v5, %v5, %v6
	vgbm	%v6, 0
	vleg	%v6, 40(%r4), 1
	vsrab	%v4, %v4, %v3
	vaq	%v4, %v5, %v4
	vlgvg	%r13, %v4, 1
	vgbm	%v5, 0
	vleg	%v5, 40(%r3), 1
	vsq	%v5, %v5, %v6
	vgbm	%v6, 0
	vleg	%v6, 48(%r4), 1
	vsrab	%v4, %v4, %v3
	vaq	%v4, %v5, %v4
	vlgvg	%r12, %v4, 1
	vgbm	%v5, 0
	vleg	%v5, 48(%r3), 1
	vsq	%v5, %v5, %v6
	vgbm	%v6, 0
	vleg	%v6, 56(%r4), 1
	vsrab	%v4, %v4, %v3
	vaq	%v4, %v5, %v4
	vlgvg	%r11, %v4, 1
	vgbm	%v5, 0
	vleg	%v5, 56(%r3), 1
	vsq	%v5, %v5, %v6
	vsrab	%v4, %v4, %v3
	vaq	%v4, %v5, %v4
	vlgvg	%r10, %v4, 1
	vsrab	%v3, %v4, %v3
	vgbm	%v4, 0
	vleg	%v4, 64(%r3), 1
	vsq	%v2, %v4, %v2
	vaq	%v2, %v2, %v3
	vlgvg	%r9, %v2, 0
	#APP
	#NO_APP
	ngr	%r8, %r9
	xgr	%r0, %r8
	stg	%r0, 0(%r2)
	lgr	%r0, %r1
	xg	%r0, 8(%r3)
	ngr	%r0, %r9
	xgr	%r0, %r1
	stg	%r0, 8(%r2)
	lgr	%r0, %r5
	xg	%r0, 16(%r3)
	ngr	%r0, %r9
	xgr	%r0, %r5
	stg	%r0, 16(%r2)
	lgr	%r0, %r14
	xg	%r0, 24(%r3)
	ngr	%r0, %r9
	xgr	%r0, %r14
	stg	%r0, 24(%r2)
	lgr	%r0, %r13
	xg	%r0, 32(%r3)
	ngr	%r0, %r9
	xgr	%r0, %r13
	stg	%r0, 32(%r2)
	lgr	%r0, %r12
	xg	%r0, 40(%r3)
	ngr	%r0, %r9
	xgr	%r0, %r12
	stg	%r0, 40(%r2)
	lgr	%r0, %r11
	xg	%r0, 48(%r3)
	ngr	%r0, %r9
	xgr	%r0, %r11
	stg	%r0, 48(%r2)
	lgr	%r0, %r10
	xg	%r0, 56(%r3)
	vlgvg	%r4, %v2, 1
	ngr	%r0, %r9
	xgr	%r0, %r10
	stg	%r0, 56(%r2)
	lgr	%r0, %r4
	xg	%r0, 64(%r3)
	ngr	%r0, %r9
	xgr	%r0, %r4
	stg	%r0, 64(%r2)
	lmg	%r8, %r15, 64(%r15)
	br	%r14
.Lfunc_end4:
	.size	fastp_reduce, .Lfunc_end4-fastp_reduce
                                        # -- End function
	.hidden	fastp_mul                       # -- Begin function fastp_mul
	.globl	fastp_mul
	.p2align	4
	.type	fastp_mul,@function
fastp_mul:                              # @fastp_mul
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	aghi	%r15, -320
	stg	%r3, 304(%r15)                  # 8-byte Folded Spill
	vgbm	%v0, 0
	xc	160(80,%r15), 160(%r15)
	vleg	%v0, 0(%r4), 1
	vgbm	%v3, 0
	cijle	%r5, 0, .LBB5_17
# %bb.1:
	risbgn	%r1, %r5, 29, 188, 3
	la	%r1, 160(%r1,%r15)
	ahik	%r0, %r5, -1
	stg	%r1, 312(%r15)                  # 8-byte Folded Spill
	risbgn	%r1, %r0, 29, 188, 3
	llgfr	%r3, %r5
	mvc	264(8,%r15), 72(%r4)            # 8-byte Folded Spill
	la	%r1, 160(%r1,%r15)
	stg	%r1, 280(%r15)                  # 8-byte Folded Spill
	lay	%r1, -2(%r3)
	lay	%r0, -1(%r3)
	stg	%r1, 248(%r15)                  # 8-byte Folded Spill
	risbgn	%r1, %r5, 62, 191, 0
	stg	%r1, 256(%r15)                  # 8-byte Folded Spill
	risbgn	%r1, %r0, 62, 191, 0
	stg	%r1, 240(%r15)                  # 8-byte Folded Spill
	risbgn	%r1, %r0, 0, 189, 0
	lcgr	%r7, %r1
	stg	%r3, 288(%r15)                  # 8-byte Folded Spill
	risbgn	%r14, %r5, 33, 189, 0
	risbgn	%r8, %r5, 59, 188, 3
	risbgn	%r3, %r0, 59, 188, 3
	lghi	%r12, 0
	vrepib	%v1, 64
	stg	%r5, 296(%r15)                  # 8-byte Folded Spill
	stg	%r7, 272(%r15)                  # 8-byte Folded Spill
	j	.LBB5_3
.LBB5_2:                                #   in Loop: Header=BB5_3 Depth=1
	vaq	%v2, %v2, %v3
	lg	%r1, 280(%r15)                  # 8-byte Folded Reload
	vaq	%v2, %v2, %v5
	la	%r12, 1(%r12)
	cg	%r12, 288(%r15)                 # 8-byte Folded Reload
	vsteg	%v2, 0(%r1), 1
	lg	%r1, 312(%r15)                  # 8-byte Folded Reload
	vsteg	%v2, 0(%r1), 0
	je	.LBB5_16
.LBB5_3:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB5_5 Depth 2
                                        #     Child Loop BB5_8 Depth 2
                                        #     Child Loop BB5_12 Depth 2
                                        #     Child Loop BB5_15 Depth 2
	lg	%r13, 304(%r15)                 # 8-byte Folded Reload
	sllg	%r1, %r12, 3
	vgbm	%v3, 0
	vleg	%v3, 0(%r1,%r13), 1
	vgbm	%v2, 0
	lghi	%r9, 0
	clijl	%r5, 4, .LBB5_6
# %bb.4:                                #   in Loop: Header=BB5_3 Depth=1
	lghi	%r13, 24
.LBB5_5:                                #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	vlgvg	%r11, %v3, 1
	lgr	%r6, %r10
	lgr	%r7, %r11
	mlg	%r6, -24(%r13,%r2)
	lgr	%r0, %r10
	lgr	%r1, %r11
	vlvgp	%v4, %r6, %r7
	mlg	%r0, -16(%r13,%r2)
	la	%r7, 136(%r13,%r15)
	vgbm	%v5, 0
	vleg	%v5, 0(%r7), 1
	vaq	%v2, %v2, %v5
	vaq	%v2, %v2, %v4
	vlvgp	%v4, %r0, %r1
	la	%r1, 144(%r13,%r15)
	vgbm	%v5, 0
	vleg	%v5, 0(%r1), 1
	vsteg	%v2, 0(%r7), 1
	vsrlb	%v2, %v2, %v1
	vaq	%v2, %v2, %v5
	vaq	%v2, %v2, %v4
	vsteg	%v2, 0(%r1), 1
	lgr	%r0, %r10
	lgr	%r1, %r11
	vgbm	%v5, 0
	vsrlb	%v2, %v2, %v1
	mlg	%r0, -8(%r13,%r2)
	mlg	%r10, 0(%r13,%r2)
	vlvgp	%v4, %r0, %r1
	la	%r1, 152(%r13,%r15)
	vleg	%v5, 0(%r1), 1
	vaq	%v2, %v2, %v5
	vgbm	%v5, 0
	vleg	%v5, 160(%r13,%r15), 1
	vaq	%v2, %v2, %v4
	vsteg	%v2, 0(%r1), 1
	vsrlb	%v2, %v2, %v1
	vlvgp	%v4, %r10, %r11
	la	%r9, 4(%r9)
	vaq	%v2, %v2, %v5
	vaq	%v2, %v2, %v4
	vsteg	%v2, 160(%r13,%r15), 1
	la	%r13, 32(%r13)
	vsrlb	%v2, %v2, %v1
	cgrjlh	%r14, %r9, .LBB5_5
.LBB5_6:                                #   in Loop: Header=BB5_3 Depth=1
	cghsi	256(%r15), 0                    # 8-byte Folded Reload
	je	.LBB5_9
# %bb.7:                                #   in Loop: Header=BB5_3 Depth=1
	sllg	%r13, %r9, 3
	la	%r1, 160(%r13,%r15)
	agr	%r13, %r2
	lghi	%r9, 0
.LBB5_8:                                #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	vlgvg	%r7, %v3, 1
	vgbm	%v5, 0
	vleg	%v5, 0(%r9,%r1), 1
	mlg	%r6, 0(%r9,%r13)
	vlvgp	%v4, %r6, %r7
	vaq	%v2, %v2, %v5
	vaq	%v2, %v2, %v4
	vsteg	%v2, 0(%r9,%r1), 1
	vsrlb	%v2, %v2, %v1
	la	%r9, 8(%r9)
	cgrjlh	%r8, %r9, .LBB5_8
.LBB5_9:                                #   in Loop: Header=BB5_3 Depth=1
	vgbm	%v4, 0
	vleg	%v4, 160(%r15), 1
	vlgvg	%r0, %v4, 1
	msg	%r0, 264(%r15)                  # 8-byte Folded Reload
	vlgvg	%r7, %v0, 1
	lg	%r1, 312(%r15)                  # 8-byte Folded Reload
	mlgr	%r6, %r0
	vlvgp	%v5, %r6, %r7
	vgbm	%v3, 0
	vleg	%v3, 0(%r1), 1
	vaq	%v4, %v5, %v4
	lg	%r5, 296(%r15)                  # 8-byte Folded Reload
	vsrlb	%v5, %v4, %v1
	cije	%r5, 1, .LBB5_2
# %bb.10:                               #   in Loop: Header=BB5_3 Depth=1
	clghsi	248(%r15), 3                    # 8-byte Folded Reload
	lg	%r7, 272(%r15)                  # 8-byte Folded Reload
	vgbm	%v4, 0
	vlvgg	%v4, %r0, 1
	lghi	%r0, 1
	jl	.LBB5_13
# %bb.11:                               #   in Loop: Header=BB5_3 Depth=1
	lghi	%r13, 1
	lghi	%r9, 0
.LBB5_12:                               #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r11, 8(%r9,%r4)
	vlgvg	%r0, %v4, 1
	vgbm	%v7, 0
	mlgr	%r10, %r0
	vlvgp	%v6, %r10, %r11
	lg	%r11, 16(%r9,%r4)
	vleg	%v7, 168(%r9,%r15), 1
	mlgr	%r10, %r0
	vaq	%v5, %v5, %v7
	vaq	%v5, %v5, %v6
	vlvgp	%v6, %r10, %r11
	lg	%r11, 24(%r9,%r4)
	vgbm	%v7, 0
	vleg	%v7, 176(%r9,%r15), 1
	mlgr	%r10, %r0
	vsteg	%v5, 160(%r9,%r15), 1
	vsrlb	%v5, %v5, %v1
	vaq	%v5, %v5, %v7
	vaq	%v5, %v5, %v6
	vlvgp	%v6, %r10, %r11
	lg	%r11, 32(%r9,%r4)
	mlgr	%r10, %r0
	vgbm	%v7, 0
	vleg	%v7, 184(%r9,%r15), 1
	vsteg	%v5, 168(%r9,%r15), 1
	vsrlb	%v5, %v5, %v1
	vaq	%v5, %v5, %v7
	vgbm	%v7, 0
	vleg	%v7, 192(%r9,%r15), 1
	vaq	%v5, %v5, %v6
	vsteg	%v5, 176(%r9,%r15), 1
	vsrlb	%v5, %v5, %v1
	vlvgp	%v6, %r10, %r11
	la	%r0, 4(%r13)
	vaq	%v5, %v5, %v7
	la	%r1, 4(%r13,%r7)
	lgr	%r13, %r0
	vaq	%v5, %v5, %v6
	vsteg	%v5, 184(%r9,%r15), 1
	la	%r9, 32(%r9)
	vsrlb	%v5, %v5, %v1
	cgijlh	%r1, 1, .LBB5_12
.LBB5_13:                               #   in Loop: Header=BB5_3 Depth=1
	cghsi	240(%r15), 0                    # 8-byte Folded Reload
	je	.LBB5_2
# %bb.14:                               #   in Loop: Header=BB5_3 Depth=1
	sllg	%r13, %r0, 3
	la	%r1, 160(%r13,%r15)
	agr	%r13, %r4
	lghi	%r9, 0
.LBB5_15:                               #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r11, 0(%r9,%r13)
	vlgvg	%r0, %v4, 1
	vgbm	%v7, 0
	mlgr	%r10, %r0
	vleg	%v7, 0(%r9,%r1), 1
	vlvgp	%v6, %r10, %r11
	vaq	%v5, %v5, %v7
	vaq	%v5, %v5, %v6
	lay	%r11, -8(%r9,%r1)
	vsteg	%v5, 0(%r11), 1
	vsrlb	%v5, %v5, %v1
	la	%r9, 8(%r9)
	cgrjlh	%r3, %r9, .LBB5_15
	j	.LBB5_2
.LBB5_16:
	vl	%v3, 160(%r15), 3
	vl	%v4, 176(%r15), 3
	vl	%v2, 192(%r15), 3
	vl	%v1, 208(%r15), 3
	lg	%r0, 224(%r15)
	j	.LBB5_18
.LBB5_17:
	vgbm	%v4, 0
	vgbm	%v2, 0
	vgbm	%v1, 0
	lghi	%r0, 0
.LBB5_18:
	vlgvg	%r1, %v3, 0
	vgbm	%v6, 0
	vlvgg	%v6, %r1, 1
	vlgvg	%r1, %v3, 1
	vgbm	%v17, 0
	vleg	%v17, 8(%r4), 1
	vgbm	%v16, 0
	vlvgg	%v16, %r1, 1
	vlgvg	%r1, %v4, 0
	vgbm	%v18, 0
	vleg	%v18, 16(%r4), 1
	vsq	%v16, %v16, %v17
	vgbm	%v17, 0
	vlvgg	%v17, %r1, 1
	vlgvg	%r1, %v4, 1
	vgbm	%v19, 0
	vleg	%v19, 24(%r4), 1
	vsq	%v17, %v17, %v18
	vgbm	%v18, 0
	vlvgg	%v18, %r1, 1
	vlgvg	%r1, %v2, 0
	vgbm	%v20, 0
	vleg	%v20, 32(%r4), 1
	vsq	%v18, %v18, %v19
	vgbm	%v19, 0
	vlvgg	%v19, %r1, 1
	vlgvg	%r1, %v2, 1
	vgbm	%v21, 0
	vleg	%v21, 40(%r4), 1
	vsq	%v6, %v6, %v0
	vlgvg	%r3, %v6, 1
	vrepib	%v0, 64
	vsq	%v19, %v19, %v20
	vgbm	%v20, 0
	vlvgg	%v20, %r1, 1
	vlgvg	%r1, %v1, 0
	vgbm	%v22, 0
	vleg	%v22, 48(%r4), 1
	vsq	%v20, %v20, %v21
	vgbm	%v21, 0
	vlvgg	%v21, %r1, 1
	vlgvg	%r1, %v1, 1
	vsq	%v21, %v21, %v22
	vgbm	%v22, 0
	vlvgg	%v22, %r1, 1
	vgbm	%v23, 0
	vleg	%v23, 56(%r4), 1
	vgbm	%v5, 0
	vleg	%v5, 64(%r4), 1
	vsq	%v22, %v22, %v23
	vgbm	%v23, 0
	vlvgg	%v23, %r0, 1
	vsq	%v5, %v23, %v5
	vsrab	%v7, %v6, %v0
	vaq	%v7, %v16, %v7
	vlgvg	%r1, %v7, 1
	vlvgp	%v6, %r3, %r1
	vx	%v3, %v3, %v6
	vsrab	%v16, %v7, %v0
	vaq	%v7, %v17, %v16
	vlgvg	%r1, %v7, 1
	vsrab	%v16, %v7, %v0
	vaq	%v16, %v18, %v16
	vlgvg	%r3, %v16, 1
	vlvgp	%v7, %r1, %r3
	vx	%v4, %v4, %v7
	vsrab	%v16, %v16, %v0
	vaq	%v16, %v19, %v16
	vlgvg	%r1, %v16, 1
	vsrab	%v17, %v16, %v0
	vaq	%v17, %v20, %v17
	vlgvg	%r3, %v17, 1
	vlvgp	%v16, %r1, %r3
	vx	%v2, %v2, %v16
	vsrab	%v17, %v17, %v0
	vaq	%v17, %v21, %v17
	vlgvg	%r1, %v17, 1
	vsrab	%v18, %v17, %v0
	vaq	%v18, %v22, %v18
	vlgvg	%r3, %v18, 1
	vlvgp	%v17, %r1, %r3
	vx	%v1, %v1, %v17
	vsrab	%v0, %v18, %v0
	vaq	%v0, %v5, %v0
	vlgvg	%r1, %v0, 1
	vlgvg	%r3, %v0, 0
	#APP
	#NO_APP
	vlvgp	%v0, %r3, %r3
	xgr	%r0, %r1
	ngr	%r0, %r3
	xgr	%r0, %r1
	stg	%r0, 64(%r2)
	vn	%v3, %v0, %v3
	vx	%v3, %v3, %v6
	vst	%v3, 0(%r2), 3
	vn	%v3, %v0, %v4
	vn	%v2, %v0, %v2
	vn	%v0, %v1, %v0
	vx	%v3, %v3, %v7
	vst	%v3, 16(%r2), 3
	vx	%v2, %v2, %v16
	vst	%v2, 32(%r2), 3
	vx	%v0, %v0, %v17
	vst	%v0, 48(%r2), 3
	lmg	%r6, %r15, 368(%r15)
	br	%r14
.Lfunc_end5:
	.size	fastp_mul, .Lfunc_end5-fastp_mul
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_inverse
.LCPI6_0:
	.quad	8                               # 0x8
	.quad	12                              # 0xc
.LCPI6_1:
	.quad	56                              # 0x38
	.quad	52                              # 0x34
.LCPI6_2:
	.quad	16                              # 0x10
	.quad	20                              # 0x14
.LCPI6_3:
	.quad	48                              # 0x30
	.quad	44                              # 0x2c
.LCPI6_4:
	.quad	24                              # 0x18
	.quad	28                              # 0x1c
.LCPI6_5:
	.quad	40                              # 0x28
	.quad	36                              # 0x24
.LCPI6_6:
	.quad	4                               # 0x4
	.quad	8                               # 0x8
.LCPI6_7:
	.quad	12                              # 0xc
	.quad	16                              # 0x10
.LCPI6_8:
	.quad	20                              # 0x14
	.quad	24                              # 0x18
	.text
	.hidden	fastp_inverse
	.globl	fastp_inverse
	.p2align	4
	.type	fastp_inverse,@function
fastp_inverse:                          # @fastp_inverse
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	aghi	%r15, -872
	lg	%r1, 8(%r3)
	lg	%r0, 0(%r3)
	stg	%r2, 472(%r15)                  # 8-byte Folded Spill
	sllg	%r2, %r1, 4
	vgmg	%v1, 4, 63
	rosbg	%r2, %r0, 60, 63, 4
	vlvgp	%v0, %r0, %r2
	llihf	%r7, 1431655765
	oilf	%r7, 1431655765
	#APP
	#NO_APP
	vn	%v2, %v0, %v1
	vlvgp	%v0, %r7, %r7
	vx	%v2, %v2, %v0
	vst	%v2, 184(%r15), 3
	vl	%v2, 16(%r3), 3
	vlvgp	%v3, %r1, %r1
	larl	%r1, .LCPI6_0
	vl	%v4, 0(%r1), 3
	larl	%r1, .LCPI6_1
	vl	%v5, 0(%r1), 3
	vmrhg	%v3, %v3, %v2
	veslvg	%v4, %v2, %v4
	vesrlvg	%v3, %v3, %v5
	vo	%v3, %v4, %v3
	vn	%v3, %v3, %v1
	vx	%v3, %v3, %v0
	vst	%v3, 200(%r15), 3
	vl	%v3, 32(%r3), 3
	larl	%r1, .LCPI6_2
	vl	%v4, 0(%r1), 3
	larl	%r1, .LCPI6_3
	vl	%v5, 0(%r1), 3
	vpdi	%v2, %v2, %v3, 4
	veslvg	%v4, %v3, %v4
	vesrlvg	%v2, %v2, %v5
	vo	%v2, %v4, %v2
	vn	%v2, %v2, %v1
	vx	%v2, %v2, %v0
	vst	%v2, 216(%r15), 3
	vl	%v2, 48(%r3), 3
	larl	%r1, .LCPI6_4
	vl	%v4, 0(%r1), 3
	larl	%r1, .LCPI6_5
	vl	%v5, 0(%r1), 3
	vlgvg	%r1, %v2, 1
	lg	%r0, 64(%r3)
	srlg	%r1, %r1, 32
	sllg	%r0, %r0, 32
	lr	%r0, %r1
	lgr	%r1, %r7
	rxsbg	%r1, %r0, 4, 63, 0
	lgr	%r0, %r7
	xg	%r0, 160(%r4)
	stg	%r0, 400(%r15)
	lgr	%r0, %r7
	xg	%r0, 240(%r4)
	stg	%r0, 328(%r15)
	lgr	%r0, %r7
	xg	%r0, 168(%r4)
	stg	%r0, 408(%r15)
	lgr	%r0, %r7
	xg	%r0, 248(%r4)
	stg	%r0, 336(%r15)
	lgr	%r0, %r7
	xg	%r0, 176(%r4)
	stg	%r0, 416(%r15)
	vpdi	%v3, %v3, %v2, 4
	lgr	%r0, %r7
	veslvg	%v4, %v2, %v4
	vesrlvg	%v3, %v3, %v5
	xg	%r0, 256(%r4)
	stg	%r0, 344(%r15)
	vo	%v3, %v4, %v3
	lgr	%r0, %r7
	vn	%v1, %v3, %v1
	vx	%v1, %v1, %v0
	xg	%r0, 184(%r4)
	stg	%r0, 424(%r15)
	vst	%v1, 232(%r15), 3
	lgr	%r0, %r7
	stg	%r1, 248(%r15)
	stg	%r7, 256(%r15)
	xg	%r0, 264(%r4)
	stg	%r0, 352(%r15)
	stg	%r7, 264(%r15)
	lgr	%r0, %r7
	xg	%r0, 192(%r4)
	stg	%r0, 432(%r15)
	lgr	%r0, %r7
	xg	%r0, 272(%r4)
	stg	%r0, 360(%r15)
	lgr	%r0, %r7
	xg	%r0, 200(%r4)
	stg	%r0, 440(%r15)
	lgr	%r0, %r7
	xg	%r0, 280(%r4)
	stg	%r0, 368(%r15)
	lgr	%r0, %r7
	xg	%r0, 208(%r4)
	stg	%r0, 448(%r15)
	lgr	%r0, %r7
	xg	%r0, 288(%r4)
	stg	%r0, 376(%r15)
	lgr	%r0, %r7
	xg	%r0, 216(%r4)
	stg	%r0, 456(%r15)
	lgr	%r0, %r7
	xg	%r0, 296(%r4)
	stg	%r0, 384(%r15)
	lgr	%r0, %r7
	xg	%r0, 224(%r4)
	stg	%r0, 464(%r15)
	lgr	%r0, %r7
	xg	%r0, 304(%r4)
	stg	%r0, 392(%r15)
	lgfr	%r0, %r5
	stg	%r7, 272(%r15)
	stg	%r7, 280(%r15)
	stg	%r7, 288(%r15)
	stg	%r7, 296(%r15)
	stg	%r7, 304(%r15)
	stg	%r7, 312(%r15)
	stg	%r7, 320(%r15)
	stg	%r4, 608(%r15)                  # 8-byte Folded Spill
	stg	%r5, 600(%r15)                  # 8-byte Folded Spill
	stg	%r0, 480(%r15)                  # 8-byte Folded Spill
	stg	%r7, 856(%r15)                  # 8-byte Folded Spill
	cije	%r6, 0, .LBB6_36
# %bb.1:
	lghi	%r8, -1
	vrepib	%v1, 60
	mvc	168(8,%r15), 1032(%r15)
	vrepib	%v2, 64
	lg	%r0, 480(%r15)                  # 8-byte Folded Reload
	sllg	%r1, %r0, 3
	la	%r2, 392(%r1,%r15)
	stg	%r2, 552(%r15)                  # 8-byte Folded Spill
	la	%r2, 176(%r1,%r15)
	stg	%r2, 544(%r15)                  # 8-byte Folded Spill
	lg	%r2, 608(%r15)                  # 8-byte Folded Reload
	la	%r2, 80(%r2)
	stg	%r2, 512(%r15)                  # 8-byte Folded Spill
	la	%r2, 248(%r1,%r15)
	la	%r1, 320(%r1,%r15)
	stg	%r2, 536(%r15)                  # 8-byte Folded Spill
	lg	%r2, 600(%r15)                  # 8-byte Folded Reload
	stg	%r1, 528(%r15)                  # 8-byte Folded Spill
	llgfr	%r1, %r2
	lay	%r0, -1(%r1)
	stg	%r1, 520(%r15)                  # 8-byte Folded Spill
	lay	%r1, -2(%r1)
	stg	%r0, 488(%r15)                  # 8-byte Folded Spill
	risbgn	%r0, %r0, 0, 190, 0
	lcgr	%r14, %r0
	stg	%r1, 160(%r15)                  # 8-byte Folded Spill
	risbgn	%r1, %r2, 32, 190, 0
	stg	%r1, 504(%r15)                  # 8-byte Folded Spill
	stg	%r14, 648(%r15)                 # 8-byte Folded Spill
	j	.LBB6_4
.LBB6_2:                                #   in Loop: Header=BB6_4 Depth=1
	cgije	%r0, 0, .LBB6_36
.LBB6_3:                                #   in Loop: Header=BB6_4 Depth=1
	cije	%r6, 0, .LBB6_36
.LBB6_4:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB6_5 Depth 2
                                        #     Child Loop BB6_7 Depth 2
                                        #     Child Loop BB6_14 Depth 2
                                        #     Child Loop BB6_23 Depth 2
                                        #     Child Loop BB6_32 Depth 2
                                        #     Child Loop BB6_35 Depth 2
	lgr	%r10, %r7
	xg	%r10, 184(%r15)
	lgr	%r5, %r7
	xg	%r5, 400(%r15)
	risbgn	%r0, %r10, 34, 191, 0
	lgr	%r1, %r0
	risbgn	%r3, %r5, 34, 191, 0
	risbgn	%r2, %r5, 35, 191, 63
	oihh	%r1, 8192
	lhi	%r4, 30
	stg	%r6, 592(%r15)                  # 8-byte Folded Spill
.LBB6_5:                                #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	risbgn	%r12, %r1, 63, 191, 0
	srag	%r13, %r8, 63
	#APP
	#NO_APP
	lcgr	%r12, %r12
	#APP
	#NO_APP
	ngrk	%r11, %r12, %r13
	xgr	%r13, %r2
	srag	%r1, %r1, 1
	ngr	%r13, %r12
	sgr	%r1, %r13
	ngrk	%r13, %r1, %r11
	xgr	%r11, %r8
	sgr	%r2, %r13
	aghik	%r8, %r11, -1
	brct	%r4, .LBB6_5
# %bb.6:                                #   in Loop: Header=BB6_4 Depth=1
	lgr	%r4, %r3
	stg	%r10, 832(%r15)                 # 8-byte Folded Spill
	mghi	%r4, 3
	xilf	%r4, 2
	lgr	%r13, %r4
	msgr	%r13, %r3
	lghi	%r12, 2
	sgrk	%r13, %r12, %r13
	msgr	%r13, %r4
	lgr	%r4, %r13
	msgr	%r4, %r3
	sgrk	%r4, %r12, %r4
	msgr	%r4, %r13
	msgr	%r3, %r4
	sgrk	%r3, %r12, %r3
	sllg	%r12, %r2, 31
	agfi	%r2, 536870912
	srag	%r13, %r2, 30
	stg	%r13, 864(%r15)                 # 8-byte Folded Spill
	sllg	%r2, %r1, 30
	agfi	%r1, 1073741824
	srag	%r11, %r1, 31
	stg	%r11, 840(%r15)                 # 8-byte Folded Spill
	lgr	%r1, %r13
	msgr	%r1, %r0
	msgr	%r3, %r4
	oilh	%r12, 16384
	sgr	%r12, %r1
	sllg	%r1, %r3, 32
	msgr	%r12, %r1
	msgr	%r0, %r11
	srag	%r3, %r12, 32
	stg	%r3, 824(%r15)                  # 8-byte Folded Spill
	sgr	%r2, %r0
	msgr	%r2, %r1
	lgr	%r0, %r3
	lgr	%r1, %r13
	msgr	%r0, %r5
	msgr	%r1, %r10
	srag	%r9, %r2, 32
	agr	%r0, %r1
	lgr	%r1, %r9
	lgr	%r3, %r11
	msgr	%r1, %r5
	msgr	%r3, %r10
	agr	%r1, %r3
	risbgn	%r1, %r1, 34, 191, 34
	risbgn	%r12, %r0, 34, 191, 34
	risbgn	%r4, %r0, 35, 191, 33
	lgr	%r0, %r1
	oihh	%r0, 8192
	lhi	%r11, 30
.LBB6_7:                                #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	risbgn	%r10, %r0, 63, 191, 0
	srag	%r3, %r8, 63
	#APP
	#NO_APP
	lgr	%r13, %r8
	lcgr	%r10, %r10
	#APP
	#NO_APP
	ngrk	%r8, %r10, %r3
	xgr	%r3, %r4
	srag	%r0, %r0, 1
	ngr	%r3, %r10
	sgr	%r0, %r3
	ngrk	%r3, %r0, %r8
	xgr	%r8, %r13
	sgr	%r4, %r3
	aghi	%r8, -1
	brct	%r11, .LBB6_7
# %bb.8:                                #   in Loop: Header=BB6_4 Depth=1
	lg	%r6, 592(%r15)                  # 8-byte Folded Reload
	lg	%r3, 600(%r15)                  # 8-byte Folded Reload
	ahi	%r6, -1
	cijle	%r3, 0, .LBB6_11
# %bb.9:                                #   in Loop: Header=BB6_4 Depth=1
	lg	%r2, 824(%r15)                  # 8-byte Folded Reload
	stg	%r8, 584(%r15)                  # 8-byte Folded Spill
	lgr	%r3, %r12
	stg	%r6, 592(%r15)                  # 8-byte Folded Spill
	mghi	%r3, 3
	xilf	%r3, 2
	lgr	%r11, %r3
	msgr	%r11, %r12
	lghi	%r14, 2
	sgrk	%r11, %r14, %r11
	msgr	%r11, %r3
	lgr	%r3, %r11
	msgr	%r3, %r12
	sgrk	%r3, %r14, %r3
	msgr	%r3, %r11
	msgr	%r12, %r3
	sllg	%r11, %r4, 31
	agfi	%r4, 536870912
	srag	%r4, %r4, 30
	sgrk	%r12, %r14, %r12
	lgr	%r10, %r4
	msgr	%r10, %r1
	msgr	%r12, %r3
	oilh	%r11, 16384
	sgrk	%r10, %r11, %r10
	sllg	%r11, %r12, 32
	msgr	%r10, %r11
	srag	%r8, %r10, 32
	lgr	%r3, %r8
	lgr	%r10, %r4
	msgr	%r3, %r2
	msgr	%r10, %r9
	agrk	%r14, %r3, %r10
	stg	%r14, 640(%r15)                 # 8-byte Folded Spill
	lgr	%r7, %r5
	stg	%r6, 808(%r15)                  # 16-byte Folded Spill
	stg	%r7, 816(%r15)                  # 16-byte Folded Spill
	srag	%r13, %r14, 63
	mlgr	%r6, %r14
	stg	%r13, 632(%r15)                 # 8-byte Folded Spill
	srag	%r3, %r5, 63
	stg	%r3, 792(%r15)                  # 8-byte Folded Spill
	ngr	%r3, %r14
	ngrk	%r14, %r5, %r13
	agr	%r3, %r14
	sgrk	%r3, %r6, %r3
	vlvgp	%v3, %r3, %r7
	sllg	%r3, %r0, 30
	agfi	%r0, 1073741824
	lgr	%r14, %r1
	srag	%r1, %r0, 31
	msgr	%r14, %r1
	sgr	%r3, %r14
	msgr	%r3, %r11
	msg	%r8, 864(%r15)                  # 8-byte Folded Reload
	msg	%r4, 840(%r15)                  # 8-byte Folded Reload
	srag	%r7, %r3, 32
	msgr	%r2, %r7
	msgr	%r9, %r1
	agrk	%r10, %r8, %r4
	lg	%r4, 832(%r15)                  # 8-byte Folded Reload
	lg	%r8, 808(%r15)                  # 16-byte Folded Reload
	lgr	%r13, %r4
	agrk	%r0, %r2, %r9
	lg	%r9, 816(%r15)                  # 16-byte Folded Reload
	lgr	%r2, %r12
	mlgr	%r8, %r0
	lgr	%r3, %r13
	msg	%r7, 864(%r15)                  # 8-byte Folded Reload
	msg	%r1, 840(%r15)                  # 8-byte Folded Reload
	mlgr	%r2, %r10
	srag	%r6, %r10, 63
	vlvgp	%v5, %r6, %r10
	srag	%r14, %r4, 63
	stg	%r14, 824(%r15)                 # 8-byte Folded Spill
	ngr	%r14, %r10
	ngrk	%r11, %r4, %r6
	agr	%r14, %r11
	sgrk	%r14, %r2, %r14
	vlvgp	%v7, %r14, %r3
	lg	%r2, 792(%r15)                  # 8-byte Folded Reload
	vaq	%v7, %v3, %v7
	vsrlb	%v7, %v7, %v1
	vsrl	%v7, %v7, %v1
	srag	%r11, %r0, 63
	ngr	%r2, %r0
	ngr	%r5, %r11
	agr	%r5, %r2
	sgrk	%r5, %r8, %r5
	vlvgp	%v16, %r5, %r9
	agrk	%r5, %r7, %r1
	lg	%r7, 824(%r15)                  # 8-byte Folded Reload
	mlgr	%r12, %r5
	lg	%r1, 608(%r15)                  # 8-byte Folded Reload
	srag	%r14, %r5, 63
	vlvgp	%v3, %r14, %r5
	mvc	176(8,%r15), 72(%r1)            # 8-byte Folded Spill
	stg	%r6, 568(%r15)                  # 8-byte Folded Spill
	vlgvg	%r6, %v7, 1
	lg	%r1, 632(%r15)                  # 8-byte Folded Reload
	stg	%r10, 624(%r15)                 # 8-byte Folded Spill
	stg	%r11, 560(%r15)                 # 8-byte Folded Spill
	stg	%r5, 616(%r15)                  # 8-byte Folded Spill
	stg	%r14, 576(%r15)                 # 8-byte Folded Spill
	lgr	%r2, %r0
	vlvgp	%v4, %r11, %r2
	ngr	%r7, %r5
	ngrk	%r0, %r4, %r14
	agr	%r0, %r7
	sgrk	%r0, %r12, %r0
	vlvgp	%v17, %r0, %r13
	vaq	%v16, %v16, %v17
	vsrlb	%v7, %v16, %v1
	lg	%r0, 640(%r15)                  # 8-byte Folded Reload
	vsrl	%v7, %v7, %v1
	vlvgp	%v6, %r1, %r0
	vlgvg	%r0, %v7, 1
	stg	%r0, 832(%r15)                  # 8-byte Folded Spill
	lg	%r0, 600(%r15)                  # 8-byte Folded Reload
	cijlh	%r0, 1, .LBB6_12
# %bb.10:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r7, 856(%r15)                  # 8-byte Folded Reload
	lg	%r1, 552(%r15)                  # 8-byte Folded Reload
	xgrk	%r0, %r7, %r6
	stg	%r0, 0(%r1)
	lg	%r0, 832(%r15)                  # 8-byte Folded Reload
	lg	%r1, 544(%r15)                  # 8-byte Folded Reload
	xgr	%r0, %r7
	stg	%r0, 0(%r1)
	lgr	%r6, %r2
	j	.LBB6_19
.LBB6_11:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 552(%r15)                  # 8-byte Folded Reload
	stg	%r7, 0(%r1)
	lg	%r1, 544(%r15)                  # 8-byte Folded Reload
	stg	%r7, 0(%r1)
	lghi	%r2, 0
	lghi	%r5, 0
	j	.LBB6_28
.LBB6_12:                               #   in Loop: Header=BB6_4 Depth=1
	cghsi	160(%r15), 0                    # 8-byte Folded Reload
	lg	%r7, 856(%r15)                  # 8-byte Folded Reload
	stg	%r2, 496(%r15)                  # 8-byte Folded Spill
	je	.LBB6_15
# %bb.13:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r1, 1
	lghi	%r2, 0
.LBB6_14:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r0, 856(%r15)                  # 8-byte Folded Reload
	lgr	%r13, %r0
	xg	%r13, 408(%r2,%r15)
	vlgvg	%r7, %v6, 1
	srag	%r14, %r7, 63
	stg	%r1, 808(%r15)                  # 8-byte Folded Spill
	ngrk	%r1, %r13, %r14
	stg	%r1, 792(%r15)                  # 8-byte Folded Spill
	vlgvg	%r1, %v4, 1
	stg	%r2, 864(%r15)                  # 8-byte Folded Spill
	lgr	%r2, %r12
	lgr	%r3, %r13
	mlgr	%r2, %r7
	srag	%r4, %r13, 63
	lgr	%r10, %r12
	lgr	%r11, %r13
	srag	%r13, %r1, 63
	ngrk	%r5, %r11, %r13
	stg	%r5, 752(%r15)                  # 8-byte Folded Spill
	mlgr	%r10, %r1
	lgr	%r5, %r1
	lg	%r0, 856(%r15)                  # 8-byte Folded Reload
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	stg	%r2, 736(%r15)                  # 16-byte Folded Spill
	stg	%r3, 744(%r15)                  # 16-byte Folded Spill
	lgr	%r3, %r0
	xg	%r3, 192(%r1,%r15)
	stg	%r10, 696(%r15)                 # 16-byte Folded Spill
	stg	%r11, 704(%r15)                 # 16-byte Folded Spill
	vlgvg	%r10, %v5, 1
	vlgvg	%r0, %v3, 1
	lgr	%r8, %r2
	lgr	%r9, %r3
	srag	%r1, %r3, 63
	stg	%r1, 712(%r15)                  # 8-byte Folded Spill
	mlgr	%r8, %r10
	stg	%r0, 840(%r15)                  # 8-byte Folded Spill
	stg	%r8, 680(%r15)                  # 16-byte Folded Spill
	stg	%r9, 688(%r15)                  # 16-byte Folded Spill
	srag	%r1, %r10, 63
	stg	%r1, 760(%r15)                  # 8-byte Folded Spill
	stg	%r6, 824(%r15)                  # 8-byte Folded Spill
	ngr	%r1, %r3
	stg	%r1, 720(%r15)                  # 8-byte Folded Spill
	srag	%r1, %r0, 63
	stg	%r1, 776(%r15)                  # 8-byte Folded Spill
	ngr	%r1, %r3
	stg	%r1, 728(%r15)                  # 8-byte Folded Spill
	mlgr	%r2, %r0
	lg	%r0, 856(%r15)                  # 8-byte Folded Reload
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	lgr	%r9, %r0
	xg	%r9, 416(%r1,%r15)
	lg	%r1, 744(%r15)                  # 16-byte Folded Reload
	srag	%r0, %r9, 63
	stg	%r0, 656(%r15)                  # 8-byte Folded Spill
	lg	%r0, 736(%r15)                  # 16-byte Folded Reload
	ngrk	%r11, %r4, %r7
	ag	%r11, 792(%r15)                 # 8-byte Folded Reload
	ngr	%r14, %r9
	stg	%r14, 672(%r15)                 # 8-byte Folded Spill
	ngr	%r13, %r9
	stg	%r13, 664(%r15)                 # 8-byte Folded Spill
	lgr	%r12, %r8
	lgr	%r13, %r9
	lgr	%r14, %r5
	sgrk	%r11, %r0, %r11
	mlgr	%r8, %r5
	mlgr	%r12, %r7
	vlvgp	%v7, %r11, %r1
	lg	%r0, 680(%r15)                  # 16-byte Folded Reload
	lg	%r1, 688(%r15)                  # 16-byte Folded Reload
	lgr	%r5, %r10
	lg	%r10, 712(%r15)                 # 8-byte Folded Reload
	ngrk	%r11, %r10, %r5
	ag	%r11, 720(%r15)                 # 8-byte Folded Reload
	sgrk	%r11, %r0, %r11
	vlvgp	%v16, %r11, %r1
	lg	%r0, 696(%r15)                  # 16-byte Folded Reload
	lg	%r1, 704(%r15)                  # 16-byte Folded Reload
	ngr	%r4, %r14
	ag	%r4, 752(%r15)                  # 8-byte Folded Reload
	sgrk	%r4, %r0, %r4
	vlvgp	%v17, %r4, %r1
	lg	%r4, 840(%r15)                  # 8-byte Folded Reload
	lg	%r0, 656(%r15)                  # 8-byte Folded Reload
	lg	%r1, 824(%r15)                  # 8-byte Folded Reload
	ngr	%r4, %r10
	ag	%r4, 728(%r15)                  # 8-byte Folded Reload
	sgrk	%r4, %r2, %r4
	vlvgp	%v18, %r4, %r3
	lg	%r2, 856(%r15)                  # 8-byte Folded Reload
	lg	%r4, 864(%r15)                  # 8-byte Folded Reload
	lgr	%r3, %r2
	xg	%r3, 200(%r4,%r15)
	lgr	%r11, %r14
	lgr	%r14, %r7
	ngrk	%r4, %r0, %r14
	ag	%r4, 672(%r15)                  # 8-byte Folded Reload
	lgr	%r6, %r2
	lgr	%r7, %r3
	sgrk	%r4, %r12, %r4
	mlgr	%r6, %r5
	vlvgp	%v19, %r4, %r13
	srag	%r4, %r3, 63
	ngrk	%r13, %r4, %r5
	lg	%r5, 760(%r15)                  # 8-byte Folded Reload
	ngrk	%r14, %r0, %r11
	ag	%r14, 664(%r15)                 # 8-byte Folded Reload
	ngr	%r5, %r3
	agr	%r5, %r13
	srag	%r0, %r1, 63
	vlvgp	%v22, %r0, %r1
	vaq	%v7, %v7, %v22
	vaq	%v7, %v7, %v16
	lg	%r1, 776(%r15)                  # 8-byte Folded Reload
	sgrk	%r5, %r6, %r5
	vlvgp	%v20, %r5, %r7
	lg	%r7, 856(%r15)                  # 8-byte Folded Reload
	sgrk	%r5, %r8, %r14
	lg	%r14, 832(%r15)                 # 8-byte Folded Reload
	vlvgp	%v21, %r5, %r9
	lg	%r5, 840(%r15)                  # 8-byte Folded Reload
	srag	%r0, %r14, 63
	vlvgp	%v23, %r0, %r14
	vlgvg	%r0, %v7, 1
	vaq	%v16, %v17, %v23
	lg	%r14, 864(%r15)                 # 8-byte Folded Reload
	vaq	%v16, %v16, %v18
	vsrlb	%v7, %v7, %v1
	vsrl	%v7, %v7, %v1
	vrepg	%v7, %v7, 1
	vsrab	%v7, %v7, %v2
	vaq	%v7, %v19, %v7
	vaq	%v7, %v7, %v20
	nihh	%r0, 4095
	ngr	%r1, %r3
	xgr	%r0, %r7
	stg	%r0, 400(%r14,%r15)
	mlgr	%r2, %r5
	vlgvg	%r0, %v16, 1
	vsrlb	%v16, %v16, %v1
	vsrl	%v16, %v16, %v1
	lg	%r14, 864(%r15)                 # 8-byte Folded Reload
	vrepg	%v16, %v16, 1
	vsrab	%v16, %v16, %v2
	vaq	%v16, %v21, %v16
	nihh	%r0, 4095
	ngr	%r4, %r5
	xgr	%r0, %r7
	stg	%r0, 184(%r14,%r15)
	agr	%r1, %r4
	sgrk	%r0, %r2, %r1
	vlvgp	%v17, %r0, %r3
	vaq	%v16, %v16, %v17
	vsrlb	%v18, %v16, %v1
	vsrl	%v18, %v18, %v1
	vlgvg	%r0, %v18, 1
	stg	%r0, 832(%r15)                  # 8-byte Folded Spill
	vlgvg	%r0, %v7, 1
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	vsrlb	%v17, %v7, %v1
	lg	%r2, 808(%r15)                  # 8-byte Folded Reload
	vsrl	%v17, %v17, %v1
	vlgvg	%r6, %v17, 1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 408(%r1,%r15)
	vlgvg	%r0, %v16, 1
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 192(%r1,%r15)
	lg	%r1, 648(%r15)                  # 8-byte Folded Reload
	la	%r0, 2(%r2)
	la	%r1, 2(%r2,%r1)
	lg	%r2, 864(%r15)                  # 8-byte Folded Reload
	cghi	%r1, 1
	lgr	%r1, %r0
	la	%r2, 16(%r2)
	jlh	.LBB6_14
	j	.LBB6_16
.LBB6_15:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r0, 1
.LBB6_16:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 488(%r15)                  # 8-byte Folded Reload
	tmll	%r1, 1
	je	.LBB6_18
# %bb.17:                               #   in Loop: Header=BB6_4 Depth=1
	sllg	%r1, %r0, 3
	lgr	%r9, %r7
	xg	%r9, 400(%r1,%r15)
	vlgvg	%r14, %v6, 1
	lgr	%r10, %r8
	lgr	%r11, %r9
	mlgr	%r10, %r14
	srag	%r0, %r14, 63
	ngrk	%r13, %r9, %r0
	srag	%r0, %r9, 63
	lgr	%r3, %r7
	xg	%r3, 184(%r1,%r15)
	ngrk	%r12, %r0, %r14
	agr	%r13, %r12
	sgrk	%r14, %r10, %r13
	vlgvg	%r13, %v5, 1
	vlvgp	%v7, %r14, %r11
	lgr	%r10, %r2
	lgr	%r11, %r3
	mlgr	%r10, %r13
	srag	%r14, %r13, 63
	ngrk	%r12, %r3, %r14
	srag	%r14, %r3, 63
	ngr	%r13, %r14
	agr	%r13, %r12
	sgrk	%r13, %r10, %r13
	vlvgp	%v16, %r13, %r11
	srag	%r13, %r6, 63
	vlvgp	%v17, %r13, %r6
	vlgvg	%r13, %v4, 1
	vaq	%v7, %v7, %v17
	vaq	%v7, %v7, %v16
	srag	%r12, %r13, 63
	ngr	%r12, %r9
	ngr	%r0, %r13
	mlgr	%r8, %r13
	vlgvg	%r13, %v3, 1
	agr	%r0, %r12
	srag	%r12, %r13, 63
	ngr	%r12, %r3
	ngr	%r14, %r13
	sgrk	%r0, %r8, %r0
	mlgr	%r2, %r13
	vlvgp	%v16, %r0, %r9
	agr	%r14, %r12
	sgrk	%r0, %r2, %r14
	vlvgp	%v17, %r0, %r3
	lg	%r2, 832(%r15)                  # 8-byte Folded Reload
	srag	%r0, %r2, 63
	vlvgp	%v18, %r0, %r2
	vaq	%v16, %v16, %v18
	vaq	%v16, %v16, %v17
	vsrlb	%v17, %v7, %v1
	vsrl	%v17, %v17, %v1
	vlgvg	%r6, %v17, 1
	vsrlb	%v17, %v16, %v1
	vsrl	%v17, %v17, %v1
	vlgvg	%r0, %v17, 1
	stg	%r0, 832(%r15)                  # 8-byte Folded Spill
	vlgvg	%r0, %v16, 1
	vlgvg	%r2, %v7, 1
	nihh	%r2, 4095
	nihh	%r0, 4095
	xgr	%r2, %r7
	stg	%r2, 392(%r1,%r15)
	xgr	%r0, %r7
	stg	%r0, 176(%r1,%r15)
.LBB6_18:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 552(%r15)                  # 8-byte Folded Reload
	xgrk	%r0, %r7, %r6
	stg	%r0, 0(%r1)
	lg	%r0, 832(%r15)                  # 8-byte Folded Reload
	lg	%r1, 544(%r15)                  # 8-byte Folded Reload
	xgr	%r0, %r7
	stg	%r0, 0(%r1)
	lg	%r0, 600(%r15)                  # 8-byte Folded Reload
	lg	%r6, 496(%r15)                  # 8-byte Folded Reload
	cijle	%r0, 0, .LBB6_24
.LBB6_19:                               #   in Loop: Header=BB6_4 Depth=1
	lgr	%r1, %r7
	xg	%r1, 256(%r15)
	lg	%r8, 640(%r15)                  # 8-byte Folded Reload
	lgr	%r4, %r0
	lgr	%r5, %r1
	lgr	%r3, %r7
	mlgr	%r4, %r8
	xg	%r3, 328(%r15)
	lg	%r9, 624(%r15)                  # 8-byte Folded Reload
	lg	%r14, 632(%r15)                 # 8-byte Folded Reload
	lgr	%r12, %r2
	lgr	%r13, %r3
	srag	%r11, %r1, 63
	mlgr	%r12, %r9
	ngr	%r14, %r1
	ngrk	%r10, %r11, %r8
	agr	%r14, %r10
	lg	%r10, 176(%r15)                 # 8-byte Folded Reload
	sgrk	%r14, %r4, %r14
	vlvgp	%v7, %r14, %r5
	lg	%r4, 568(%r15)                  # 8-byte Folded Reload
	srag	%r5, %r3, 63
	ngr	%r4, %r3
	ngrk	%r14, %r5, %r9
	agr	%r4, %r14
	sgrk	%r4, %r12, %r4
	vlvgp	%v16, %r4, %r13
	lg	%r13, 560(%r15)                 # 8-byte Folded Reload
	vaq	%v7, %v7, %v16
	lgr	%r4, %r1
	lgr	%r14, %r1
	ngr	%r13, %r1
	mlgr	%r0, %r6
	ngr	%r11, %r6
	agr	%r13, %r11
	lg	%r11, 616(%r15)                 # 8-byte Folded Reload
	sgrk	%r13, %r0, %r13
	vlvgp	%v17, %r13, %r1
	lgr	%r0, %r3
	msgr	%r0, %r9
	msgr	%r14, %r8
	agr	%r0, %r14
	lg	%r14, 576(%r15)                 # 8-byte Folded Reload
	lgr	%r1, %r3
	ngr	%r14, %r3
	mlgr	%r2, %r11
	msgr	%r1, %r11
	msgr	%r4, %r6
	ngr	%r5, %r11
	agr	%r5, %r14
	sgrk	%r5, %r2, %r5
	vlvgp	%v18, %r5, %r3
	lg	%r2, 512(%r15)                  # 8-byte Folded Reload
	lg	%r3, 0(%r2)
	vaq	%v17, %v17, %v18
	msgr	%r0, %r10
	agr	%r4, %r1
	lg	%r1, 600(%r15)                  # 8-byte Folded Reload
	msgr	%r4, %r10
	nihh	%r0, 4095
	lgr	%r12, %r2
	lgr	%r13, %r3
	nihh	%r4, 4095
	mlgr	%r12, %r0
	mlgr	%r2, %r4
	vlvgp	%v19, %r12, %r13
	vaq	%v7, %v7, %v19
	vlvgp	%v16, %r2, %r3
	vsrlb	%v7, %v7, %v1
	vaq	%v16, %v17, %v16
	vsrl	%v7, %v7, %v1
	vlgvg	%r5, %v7, 1
	vsrlb	%v7, %v16, %v1
	vsrl	%v7, %v7, %v1
	vlgvg	%r2, %v7, 1
	cijlh	%r1, 1, .LBB6_21
# %bb.20:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 536(%r15)                  # 8-byte Folded Reload
	lg	%r6, 592(%r15)                  # 8-byte Folded Reload
	lg	%r8, 584(%r15)                  # 8-byte Folded Reload
	xgrk	%r0, %r7, %r5
	stg	%r0, 0(%r1)
	lg	%r1, 528(%r15)                  # 8-byte Folded Reload
	xgrk	%r0, %r7, %r2
	stg	%r0, 0(%r1)
	lg	%r0, 168(%r15)                  # 8-byte Folded Reload
	cijlh	%r0, 0, .LBB6_30
	j	.LBB6_3
.LBB6_21:                               #   in Loop: Header=BB6_4 Depth=1
	cghsi	160(%r15), 0                    # 8-byte Folded Reload
	vgbm	%v16, 0
	vgbm	%v7, 0
	vlvgg	%v16, %r0, 1
	vlvgg	%v7, %r4, 1
	je	.LBB6_25
# %bb.22:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r3, 1
	lghi	%r1, 0
.LBB6_23:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r4, 608(%r15)                  # 8-byte Folded Reload
	lg	%r13, 88(%r1,%r4)
	vlgvg	%r0, %v16, 1
	stg	%r2, 824(%r15)                  # 8-byte Folded Spill
	stg	%r3, 808(%r15)                  # 8-byte Folded Spill
	stg	%r12, 840(%r15)                 # 16-byte Folded Spill
	stg	%r13, 848(%r15)                 # 16-byte Folded Spill
	lgr	%r3, %r7
	xg	%r3, 264(%r1,%r15)
	mlgr	%r12, %r0
	lg	%r11, 96(%r1,%r4)
	stg	%r5, 736(%r15)                  # 8-byte Folded Spill
	vlgvg	%r5, %v6, 1
	stg	%r1, 864(%r15)                  # 8-byte Folded Spill
	stg	%r10, 792(%r15)                 # 16-byte Folded Spill
	stg	%r11, 800(%r15)                 # 16-byte Folded Spill
	mlgr	%r10, %r0
	srag	%r0, %r3, 63
	lg	%r14, 864(%r15)                 # 8-byte Folded Reload
	stg	%r0, 656(%r15)                  # 8-byte Folded Spill
	srag	%r0, %r5, 63
	stg	%r0, 712(%r15)                  # 8-byte Folded Spill
	ngr	%r0, %r3
	stg	%r0, 640(%r15)                  # 8-byte Folded Spill
	vlgvg	%r0, %v4, 1
	stg	%r12, 760(%r15)                 # 16-byte Folded Spill
	stg	%r13, 768(%r15)                 # 16-byte Folded Spill
	lgr	%r13, %r7
	xg	%r13, 336(%r14,%r15)
	vlgvg	%r7, %v5, 1
	vlgvg	%r1, %v3, 1
	srag	%r4, %r0, 63
	stg	%r0, 832(%r15)                  # 8-byte Folded Spill
	stg	%r4, 696(%r15)                  # 8-byte Folded Spill
	ngr	%r4, %r3
	lgr	%r8, %r2
	lgr	%r9, %r3
	stg	%r10, 776(%r15)                 # 16-byte Folded Spill
	mlgr	%r2, %r0
	mlgr	%r8, %r5
	srag	%r0, %r7, 63
	stg	%r0, 680(%r15)                  # 8-byte Folded Spill
	ngr	%r0, %r13
	stg	%r0, 624(%r15)                  # 8-byte Folded Spill
	srag	%r0, %r1, 63
	stg	%r0, 672(%r15)                  # 8-byte Folded Spill
	ngr	%r0, %r13
	stg	%r11, 784(%r15)                 # 16-byte Folded Spill
	stg	%r4, 728(%r15)                  # 8-byte Folded Spill
	srag	%r6, %r13, 63
	stg	%r0, 720(%r15)                  # 8-byte Folded Spill
	lgr	%r10, %r12
	lgr	%r11, %r13
	lgr	%r14, %r1
	stg	%r1, 616(%r15)                  # 8-byte Folded Spill
	mlgr	%r12, %r1
	mlgr	%r10, %r7
	vlgvg	%r4, %v7, 1
	lg	%r0, 840(%r15)                  # 16-byte Folded Reload
	lg	%r1, 848(%r15)                  # 16-byte Folded Reload
	mlgr	%r0, %r4
	stg	%r0, 840(%r15)                  # 16-byte Folded Spill
	stg	%r1, 848(%r15)                  # 16-byte Folded Spill
	lg	%r1, 656(%r15)                  # 8-byte Folded Reload
	stg	%r5, 632(%r15)                  # 8-byte Folded Spill
	stg	%r4, 752(%r15)                  # 8-byte Folded Spill
	ngrk	%r0, %r1, %r5
	ag	%r0, 640(%r15)                  # 8-byte Folded Reload
	lg	%r5, 832(%r15)                  # 8-byte Folded Reload
	sgrk	%r0, %r8, %r0
	vlvgp	%v17, %r0, %r9
	ngrk	%r0, %r6, %r7
	lg	%r4, 864(%r15)                  # 8-byte Folded Reload
	stg	%r6, 664(%r15)                  # 8-byte Folded Spill
	ngr	%r1, %r5
	ag	%r0, 624(%r15)                  # 8-byte Folded Reload
	stg	%r1, 624(%r15)                  # 8-byte Folded Spill
	sgrk	%r0, %r10, %r0
	vlvgp	%v18, %r0, %r11
	lg	%r0, 856(%r15)                  # 8-byte Folded Reload
	lgr	%r1, %r0
	xg	%r1, 272(%r4,%r15)
	lg	%r4, 712(%r15)                  # 8-byte Folded Reload
	ngr	%r4, %r1
	lgr	%r10, %r0
	stg	%r4, 656(%r15)                  # 8-byte Folded Spill
	lg	%r4, 696(%r15)                  # 8-byte Folded Reload
	ngr	%r4, %r1
	lgr	%r11, %r1
	stg	%r4, 712(%r15)                  # 8-byte Folded Spill
	lg	%r6, 728(%r15)                  # 8-byte Folded Reload
	srag	%r4, %r1, 63
	stg	%r4, 640(%r15)                  # 8-byte Folded Spill
	lg	%r4, 856(%r15)                  # 8-byte Folded Reload
	mlgr	%r0, %r5
	lgr	%r9, %r4
	lg	%r4, 864(%r15)                  # 8-byte Folded Reload
	ag	%r6, 624(%r15)                  # 8-byte Folded Reload
	xg	%r9, 344(%r4,%r15)
	lg	%r4, 680(%r15)                  # 8-byte Folded Reload
	sgrk	%r6, %r2, %r6
	vlvgp	%v19, %r6, %r3
	ngr	%r4, %r9
	lg	%r3, 616(%r15)                  # 8-byte Folded Reload
	lg	%r2, 664(%r15)                  # 8-byte Folded Reload
	ngr	%r2, %r3
	lgr	%r5, %r9
	stg	%r4, 680(%r15)                  # 8-byte Folded Spill
	lg	%r4, 672(%r15)                  # 8-byte Folded Reload
	ngr	%r4, %r9
	ag	%r2, 720(%r15)                  # 8-byte Folded Reload
	stg	%r4, 696(%r15)                  # 8-byte Folded Spill
	srag	%r4, %r9, 63
	sgrk	%r2, %r12, %r2
	stg	%r4, 672(%r15)                  # 8-byte Folded Spill
	vlvgp	%v20, %r2, %r13
	lg	%r13, 640(%r15)                 # 8-byte Folded Reload
	lgr	%r4, %r8
	mlgr	%r8, %r14
	mlgr	%r4, %r7
	lg	%r14, 632(%r15)                 # 8-byte Folded Reload
	ngrk	%r2, %r13, %r14
	ag	%r2, 656(%r15)                  # 8-byte Folded Reload
	mlgr	%r10, %r14
	lg	%r14, 672(%r15)                 # 8-byte Folded Reload
	ngr	%r7, %r14
	ag	%r7, 680(%r15)                  # 8-byte Folded Reload
	sgrk	%r2, %r10, %r2
	vlvgp	%v21, %r2, %r11
	sgrk	%r2, %r4, %r7
	vlvgp	%v22, %r2, %r5
	lg	%r2, 832(%r15)                  # 8-byte Folded Reload
	lg	%r7, 856(%r15)                  # 8-byte Folded Reload
	ngr	%r2, %r13
	ag	%r2, 712(%r15)                  # 8-byte Folded Reload
	ngr	%r14, %r3
	lg	%r3, 800(%r15)                  # 16-byte Folded Reload
	ag	%r14, 696(%r15)                 # 8-byte Folded Reload
	sgrk	%r2, %r0, %r2
	vlvgp	%v23, %r2, %r1
	lg	%r1, 736(%r15)                  # 8-byte Folded Reload
	lg	%r2, 792(%r15)                  # 16-byte Folded Reload
	mlg	%r2, 752(%r15)                  # 8-byte Folded Reload
	sgrk	%r0, %r8, %r14
	vlvgp	%v24, %r0, %r9
	lg	%r14, 648(%r15)                 # 8-byte Folded Reload
	srag	%r0, %r1, 63
	vlvgp	%v25, %r0, %r1
	lg	%r1, 824(%r15)                  # 8-byte Folded Reload
	vaq	%v17, %v17, %v25
	vaq	%v17, %v17, %v18
	srag	%r0, %r1, 63
	vlvgp	%v26, %r0, %r1
	lg	%r0, 760(%r15)                  # 16-byte Folded Reload
	lg	%r1, 768(%r15)                  # 16-byte Folded Reload
	vlvgp	%v27, %r0, %r1
	lg	%r0, 840(%r15)                  # 16-byte Folded Reload
	lg	%r1, 848(%r15)                  # 16-byte Folded Reload
	vlvgp	%v28, %r0, %r1
	lg	%r0, 776(%r15)                  # 16-byte Folded Reload
	lg	%r1, 784(%r15)                  # 16-byte Folded Reload
	vaq	%v17, %v17, %v27
	vlvgp	%v29, %r0, %r1
	vaq	%v18, %v19, %v26
	vlgvg	%r0, %v17, 1
	vsrlb	%v17, %v17, %v1
	vaq	%v18, %v18, %v20
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	vsrl	%v17, %v17, %v1
	vaq	%v18, %v18, %v28
	vrepg	%v17, %v17, 1
	vsrab	%v17, %v17, %v2
	vaq	%v17, %v21, %v17
	vaq	%v17, %v17, %v22
	vaq	%v17, %v17, %v29
	vlvgp	%v19, %r2, %r3
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 256(%r1,%r15)
	vlgvg	%r0, %v18, 1
	vsrlb	%v18, %v18, %v1
	vsrl	%v18, %v18, %v1
	vrepg	%v18, %v18, 1
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	vsrab	%v18, %v18, %v2
	vaq	%v18, %v23, %v18
	vaq	%v18, %v18, %v24
	vaq	%v18, %v18, %v19
	vsrlb	%v19, %v17, %v1
	vsrlb	%v20, %v18, %v1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 328(%r1,%r15)
	vlgvg	%r0, %v17, 1
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	vsrl	%v19, %v19, %v1
	vsrl	%v20, %v20, %v1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 264(%r1,%r15)
	vlgvg	%r0, %v18, 1
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	vlgvg	%r2, %v20, 1
	vlgvg	%r5, %v19, 1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 336(%r1,%r15)
	lg	%r1, 808(%r15)                  # 8-byte Folded Reload
	la	%r0, 2(%r1)
	la	%r1, 2(%r1,%r14)
	cghi	%r1, 1
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	lgr	%r3, %r0
	la	%r1, 16(%r1)
	jlh	.LBB6_23
	j	.LBB6_26
.LBB6_24:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r6, 592(%r15)                  # 8-byte Folded Reload
	lg	%r8, 584(%r15)                  # 8-byte Folded Reload
	lghi	%r2, 0
	lghi	%r5, 0
	j	.LBB6_28
.LBB6_25:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r0, 1
.LBB6_26:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 488(%r15)                  # 8-byte Folded Reload
	lg	%r6, 592(%r15)                  # 8-byte Folded Reload
	lg	%r8, 584(%r15)                  # 8-byte Folded Reload
	tmll	%r1, 1
	je	.LBB6_28
# %bb.27:                               #   in Loop: Header=BB6_4 Depth=1
	sllg	%r3, %r0, 3
	lgr	%r13, %r7
	xg	%r13, 256(%r3,%r15)
	vlgvg	%r1, %v6, 1
	lgr	%r10, %r12
	lgr	%r11, %r13
	mlgr	%r10, %r1
	srag	%r0, %r1, 63
	stg	%r2, 824(%r15)                  # 8-byte Folded Spill
	ngrk	%r2, %r13, %r0
	srag	%r0, %r13, 63
	ngr	%r1, %r0
	lgr	%r6, %r5
	lgr	%r5, %r7
	xg	%r5, 328(%r3,%r15)
	lg	%r8, 584(%r15)                  # 8-byte Folded Reload
	agr	%r1, %r2
	vlgvg	%r2, %v5, 1
	sgrk	%r1, %r10, %r1
	vlvgp	%v6, %r1, %r11
	srag	%r1, %r2, 63
	ngrk	%r14, %r5, %r1
	srag	%r1, %r5, 63
	lgr	%r10, %r4
	lgr	%r11, %r5
	mlgr	%r10, %r2
	ngr	%r2, %r1
	agr	%r2, %r14
	vlgvg	%r14, %v4, 1
	srag	%r9, %r14, 63
	ngr	%r9, %r13
	ngr	%r0, %r14
	mlgr	%r12, %r14
	agr	%r0, %r9
	sgrk	%r0, %r12, %r0
	vlvgp	%v17, %r0, %r13
	vlgvg	%r0, %v3, 1
	sgrk	%r2, %r10, %r2
	vlvgp	%v4, %r2, %r11
	srag	%r2, %r6, 63
	vlvgp	%v5, %r2, %r6
	vaq	%v5, %v6, %v5
	vaq	%v4, %v5, %v4
	lg	%r6, 592(%r15)                  # 8-byte Folded Reload
	srag	%r2, %r0, 63
	ngr	%r2, %r5
	ngr	%r1, %r0
	agr	%r1, %r2
	mlgr	%r4, %r0
	sgrk	%r0, %r4, %r1
	lg	%r1, 512(%r15)                  # 8-byte Folded Reload
	vlvgp	%v3, %r0, %r5
	lg	%r5, 824(%r15)                  # 8-byte Folded Reload
	lg	%r1, 0(%r3,%r1)
	vlgvg	%r4, %v16, 1
	srag	%r2, %r5, 63
	vlvgp	%v16, %r2, %r5
	vlgvg	%r2, %v7, 1
	vaq	%v6, %v17, %v16
	vaq	%v3, %v6, %v3
	lgr	%r12, %r0
	lgr	%r13, %r1
	mlgr	%r12, %r4
	mlgr	%r0, %r2
	vlvgp	%v18, %r12, %r13
	vlvgp	%v5, %r0, %r1
	vaq	%v4, %v4, %v18
	vaq	%v3, %v3, %v5
	vsrlb	%v5, %v4, %v1
	vsrl	%v5, %v5, %v1
	vlgvg	%r5, %v5, 1
	vsrlb	%v5, %v3, %v1
	vsrl	%v5, %v5, %v1
	vlgvg	%r0, %v3, 1
	vlgvg	%r1, %v4, 1
	vlgvg	%r2, %v5, 1
	nihh	%r1, 4095
	nihh	%r0, 4095
	xgr	%r1, %r7
	stg	%r1, 248(%r3,%r15)
	xgr	%r0, %r7
	stg	%r0, 320(%r3,%r15)
.LBB6_28:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 536(%r15)                  # 8-byte Folded Reload
	xgrk	%r0, %r5, %r7
	stg	%r0, 0(%r1)
	lg	%r1, 528(%r15)                  # 8-byte Folded Reload
	xgrk	%r0, %r2, %r7
	stg	%r0, 0(%r1)
	lg	%r0, 168(%r15)                  # 8-byte Folded Reload
	cije	%r0, 0, .LBB6_3
# %bb.29:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 600(%r15)                  # 8-byte Folded Reload
	cijle	%r0, 0, .LBB6_36
.LBB6_30:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 600(%r15)                  # 8-byte Folded Reload
	lghi	%r2, 0
	clfi	%r0, 2
	lghi	%r0, 0
	jl	.LBB6_34
# %bb.31:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 504(%r15)                  # 8-byte Folded Reload
	vgbm	%v3, 0
	la	%r1, 184(%r15)
.LBB6_32:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	vl	%v4, 0(%r1), 3
	vx	%v4, %v4, %v0
	vo	%v3, %v4, %v3
	la	%r1, 16(%r1)
	aghi	%r0, -2
	jlh	.LBB6_32
# %bb.33:                               #   in Loop: Header=BB6_4 Depth=1
	vrepg	%v4, %v3, 1
	vo	%v3, %v3, %v4
	lg	%r2, 504(%r15)                  # 8-byte Folded Reload
	cg	%r2, 520(%r15)                  # 8-byte Folded Reload
	vlgvg	%r0, %v3, 0
	je	.LBB6_2
.LBB6_34:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 520(%r15)                  # 8-byte Folded Reload
	sgr	%r1, %r2
	sllg	%r2, %r2, 3
	la	%r2, 184(%r2,%r15)
.LBB6_35:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r3, %r7
	xg	%r3, 0(%r2)
	ogr	%r0, %r3
	la	%r2, 8(%r2)
	brctg	%r1, .LBB6_35
	j	.LBB6_2
.LBB6_36:
	lg	%r10, 608(%r15)                 # 8-byte Folded Reload
	lgr	%r1, %r7
	xg	%r1, 88(%r10)
	stg	%r1, 336(%r15)
	lgr	%r1, %r7
	xg	%r1, 96(%r10)
	stg	%r1, 344(%r15)
	lgr	%r1, %r7
	xg	%r1, 104(%r10)
	stg	%r1, 352(%r15)
	lgr	%r1, %r7
	xg	%r1, 112(%r10)
	stg	%r1, 360(%r15)
	lgr	%r1, %r7
	xg	%r1, 120(%r10)
	stg	%r1, 368(%r15)
	lgr	%r1, %r7
	xg	%r1, 128(%r10)
	stg	%r1, 376(%r15)
	lgr	%r1, %r7
	xg	%r1, 136(%r10)
	stg	%r1, 384(%r15)
	lgr	%r1, %r7
	xg	%r1, 144(%r10)
	lg	%r0, 400(%r15)
	vrepib	%v1, 64
	vlrepg	%v2, 80(%r10)
	stg	%r1, 392(%r15)
	lg	%r1, 600(%r15)                  # 8-byte Folded Reload
	cijle	%r1, 0, .LBB6_40
# %bb.37:
	lgr	%r13, %r7
	xgr	%r0, %r7
	risbgn	%r0, %r0, 8, 136, 54
	llihh	%r1, 64
	sgrk	%r0, %r1, %r0
	vsrab	%v2, %v2, %v1
	vlgvg	%r3, %v2, 1
	vrepib	%v4, 59
	vslb	%v2, %v2, %v4
	xg	%r13, 256(%r15)
	vsl	%v2, %v2, %v4
	lgr	%r5, %r13
	msgr	%r5, %r0
	sllg	%r1, %r3, 59
	agr	%r1, %r5
	msg	%r1, 72(%r10)
	srag	%r4, %r0, 63
	srag	%r14, %r13, 63
	ngrk	%r11, %r13, %r4
	risbgn	%r5, %r1, 4, 137, 0
	ngr	%r14, %r0
	mlgr	%r12, %r0
	mlgr	%r2, %r5
	vlvgp	%v4, %r2, %r3
	lg	%r2, 600(%r15)                  # 8-byte Folded Reload
	agr	%r14, %r11
	sgrk	%r1, %r12, %r14
	vlvgp	%v3, %r1, %r13
	vaq	%v2, %v3, %v2
	vaq	%v2, %v2, %v4
	vrepib	%v3, 60
	vsrlb	%v2, %v2, %v3
	vsrl	%v2, %v2, %v3
	vlgvg	%r1, %v2, 1
	cije	%r2, 1, .LBB6_45
# %bb.38:
	lg	%r2, 600(%r15)                  # 8-byte Folded Reload
	vlvgp	%v3, %r4, %r0
	vgbm	%v2, 0
	vlvgg	%v2, %r5, 1
	llgfr	%r0, %r2
	aghi	%r0, -1
	stg	%r0, 792(%r15)                  # 8-byte Folded Spill
	cijlh	%r2, 2, .LBB6_41
# %bb.39:
	lghi	%r0, 1
	j	.LBB6_43
.LBB6_40:
	lghi	%r1, 0
	j	.LBB6_45
.LBB6_41:
	vlgvg	%r14, %v3, 1
	vrepib	%v4, 59
	vrepib	%v5, 60
	vrepib	%v6, 64
	risbgn	%r0, %r0, 0, 190, 0
	lcgr	%r2, %r0
	stg	%r2, 832(%r15)                  # 8-byte Folded Spill
	srag	%r0, %r14, 63
	stg	%r0, 824(%r15)                  # 8-byte Folded Spill
	vlgvg	%r0, %v2, 1
	stg	%r0, 808(%r15)                  # 8-byte Folded Spill
	lghi	%r12, 1
	lghi	%r5, 0
.LBB6_42:                               # =>This Inner Loop Header: Depth=1
	lgr	%r9, %r7
	xg	%r9, 264(%r5,%r15)
	lg	%r4, 824(%r15)                  # 8-byte Folded Reload
	lg	%r2, 608(%r15)                  # 8-byte Folded Reload
	srag	%r0, %r9, 63
	stg	%r0, 864(%r15)                  # 8-byte Folded Spill
	ngrk	%r0, %r9, %r4
	stg	%r0, 840(%r15)                  # 8-byte Folded Spill
	lg	%r7, 88(%r5,%r2)
	mlgr	%r8, %r14
	lg	%r0, 808(%r15)                  # 8-byte Folded Reload
	lg	%r3, 96(%r5,%r2)
	lg	%r10, 856(%r15)                 # 8-byte Folded Reload
	mlgr	%r6, %r0
	mlgr	%r2, %r0
	xg	%r10, 336(%r5,%r15)
	lg	%r0, 856(%r15)                  # 8-byte Folded Reload
	srag	%r11, %r10, 63
	vlvgp	%v7, %r11, %r10
	lgr	%r11, %r0
	xg	%r11, 272(%r5,%r15)
	ngrk	%r0, %r11, %r4
	srag	%r4, %r1, 63
	vlvgp	%v16, %r4, %r1
	lg	%r1, 864(%r15)                  # 8-byte Folded Reload
	ngr	%r1, %r14
	ag	%r1, 840(%r15)                  # 8-byte Folded Reload
	srag	%r13, %r11, 63
	sgrk	%r1, %r8, %r1
	vlvgp	%v17, %r1, %r9
	mlgr	%r10, %r14
	vslb	%v7, %v7, %v4
	vlvgp	%v18, %r6, %r7
	lg	%r7, 856(%r15)                  # 8-byte Folded Reload
	vsl	%v7, %v7, %v4
	vaq	%v16, %v17, %v16
	vaq	%v7, %v16, %v7
	ngr	%r13, %r14
	vaq	%v7, %v7, %v18
	agr	%r0, %r13
	lgr	%r1, %r7
	vlvgp	%v18, %r2, %r3
	lg	%r2, 832(%r15)                  # 8-byte Folded Reload
	xg	%r1, 344(%r5,%r15)
	stg	%r7, 328(%r5,%r15)
	stg	%r7, 336(%r5,%r15)
	sgrk	%r0, %r10, %r0
	vlvgp	%v16, %r0, %r11
	vlgvg	%r0, %v7, 1
	vsrlb	%v7, %v7, %v5
	srag	%r4, %r1, 63
	vsrl	%v7, %v7, %v5
	vlvgp	%v17, %r4, %r1
	vrepg	%v7, %v7, 1
	vslb	%v17, %v17, %v4
	vsrab	%v7, %v7, %v6
	vsl	%v17, %v17, %v4
	vaq	%v7, %v16, %v7
	vaq	%v7, %v7, %v17
	vaq	%v7, %v7, %v18
	nihh	%r0, 4095
	xgr	%r0, %r7
	vsrlb	%v16, %v7, %v5
	stg	%r0, 256(%r5,%r15)
	vlgvg	%r0, %v7, 1
	nihh	%r0, 4095
	xgr	%r0, %r7
	vsrl	%v16, %v16, %v5
	vlgvg	%r1, %v16, 1
	stg	%r0, 264(%r5,%r15)
	la	%r0, 2(%r12)
	la	%r2, 2(%r12,%r2)
	lgr	%r12, %r0
	la	%r5, 16(%r5)
	cgijlh	%r2, 1, .LBB6_42
.LBB6_43:
	lg	%r2, 792(%r15)                  # 8-byte Folded Reload
	tmll	%r2, 1
	je	.LBB6_45
# %bb.44:
	lg	%r2, 608(%r15)                  # 8-byte Folded Reload
	la	%r3, 80(%r2)
	sllg	%r2, %r0, 3
	lgr	%r5, %r7
	xg	%r5, 256(%r2,%r15)
	vlgvg	%r14, %v3, 1
	srag	%r13, %r14, 63
	ngr	%r13, %r5
	srag	%r12, %r5, 63
	mlgr	%r4, %r14
	lgr	%r0, %r7
	xg	%r0, 328(%r2,%r15)
	ngr	%r12, %r14
	agr	%r13, %r12
	sgrk	%r14, %r4, %r13
	vlvgp	%v3, %r14, %r5
	srag	%r4, %r0, 63
	vlvgp	%v4, %r4, %r0
	lg	%r5, 0(%r2,%r3)
	vlgvg	%r0, %v2, 1
	vrepib	%v2, 59
	vslb	%v4, %v4, %v2
	mlgr	%r4, %r0
	srag	%r0, %r1, 63
	vsl	%v2, %v4, %v2
	vlvgp	%v4, %r0, %r1
	vaq	%v3, %v3, %v4
	vlvgp	%v5, %r4, %r5
	vaq	%v2, %v3, %v2
	vaq	%v2, %v2, %v5
	vrepib	%v3, 60
	vsrlb	%v4, %v2, %v3
	vsrl	%v3, %v4, %v3
	vlgvg	%r0, %v2, 1
	vlgvg	%r1, %v3, 1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 248(%r2,%r15)
	stg	%r7, 320(%r2,%r15)
.LBB6_45:
	lg	%r0, 480(%r15)                  # 8-byte Folded Reload
	xgr	%r1, %r7
	sllg	%r2, %r0, 3
	stg	%r1, 248(%r2,%r15)
	lg	%r5, 608(%r15)                  # 8-byte Folded Reload
	lgr	%r3, %r7
	xg	%r3, 256(%r15)
	lgr	%r4, %r7
	xg	%r4, 264(%r15)
	rosbg	%r3, %r4, 0, 3, 60
	vgbm	%v4, 0
	vleg	%v4, 0(%r5), 1
	vgbm	%v3, 0
	xg	%r7, 320(%r15)
	vlvgg	%v3, %r3, 1
	vgbm	%v19, 0
	vleg	%v19, 64(%r5), 1
	vsq	%v3, %v3, %v4
	vlgvg	%r2, %v3, 1
	vsrab	%v17, %v3, %v1
	vgbm	%v3, 0
	srlg	%r0, %r7, 32
	vlvgg	%v3, %r0, 1
	vsq	%v3, %v3, %v19
	vl	%v19, 272(%r15), 3
	vl	%v21, 288(%r15), 3
	vx	%v19, %v19, %v0
	vpdi	%v20, %v19, %v19, 4
	vx	%v21, %v21, %v0
	vmrhg	%v22, %v20, %v21
	vlvgg	%v20, %r4, 0
	larl	%r4, .LCPI6_6
	vl	%v23, 0(%r4), 3
	larl	%r4, .LCPI6_1
	vesrlvg	%v20, %v20, %v23
	vl	%v23, 0(%r4), 3
	veslvg	%v19, %v19, %v23
	vo	%v19, %v19, %v20
	vgbm	%v18, 0
	vleg	%v18, 8(%r5), 1
	vlgvg	%r4, %v19, 0
	vgbm	%v20, 0
	vlvgg	%v20, %r4, 1
	vlgvg	%r4, %v19, 1
	vgbm	%v16, 0
	sllg	%r1, %r7, 32
	xgr	%r3, %r2
	vleg	%v16, 16(%r5), 1
	vsq	%v18, %v20, %v18
	vaq	%v17, %v18, %v17
	vgbm	%v20, 0
	vlvgg	%v20, %r4, 1
	vlgvg	%r4, %v17, 1
	vsq	%v16, %v20, %v16
	vgbm	%v6, 0
	vleg	%v6, 24(%r5), 1
	vgbm	%v7, 0
	vleg	%v7, 32(%r5), 1
	vgbm	%v4, 0
	vleg	%v4, 40(%r5), 1
	vgbm	%v5, 0
	vleg	%v5, 48(%r5), 1
	vgbm	%v23, 0
	vleg	%v23, 56(%r5), 1
	vgbm	%v2, 0
	vsrab	%v18, %v17, %v1
	vaq	%v18, %v16, %v18
	vlgvg	%r5, %v18, 1
	vlvgp	%v16, %r4, %r5
	larl	%r4, .LCPI6_3
	vx	%v17, %v19, %v16
	vl	%v19, 0(%r4), 3
	larl	%r4, .LCPI6_7
	vl	%v20, 0(%r4), 3
	veslvg	%v19, %v21, %v19
	vesrlvg	%v20, %v22, %v20
	vo	%v19, %v19, %v20
	vlgvg	%r4, %v19, 1
	vgbm	%v20, 0
	vlvgg	%v20, %r4, 1
	vlgvg	%r4, %v19, 0
	vsq	%v7, %v20, %v7
	vgbm	%v20, 0
	vlvgg	%v20, %r4, 1
	vsq	%v6, %v20, %v6
	vsrab	%v18, %v18, %v1
	vaq	%v6, %v6, %v18
	vlgvg	%r4, %v6, 1
	vsrab	%v18, %v6, %v1
	vaq	%v7, %v7, %v18
	vlgvg	%r5, %v7, 1
	vlvgp	%v6, %r4, %r5
	larl	%r4, .LCPI6_5
	vx	%v18, %v19, %v6
	vl	%v19, 304(%r15), 3
	vx	%v0, %v19, %v0
	vl	%v19, 0(%r4), 3
	vlgvg	%r4, %v0, 1
	rosbg	%r1, %r4, 28, 63, 36
	larl	%r4, .LCPI6_8
	vl	%v20, 0(%r4), 3
	veslvg	%v19, %v0, %v19
	vpdi	%v0, %v21, %v0, 4
	vesrlvg	%v0, %v0, %v20
	vo	%v0, %v19, %v0
	vlgvg	%r4, %v0, 1
	vgbm	%v19, 0
	vlvgg	%v19, %r4, 1
	vlgvg	%r4, %v0, 0
	vlvgg	%v2, %r4, 1
	vsq	%v2, %v2, %v4
	vsq	%v5, %v19, %v5
	vgbm	%v19, 0
	vlvgg	%v19, %r1, 1
	vsq	%v19, %v19, %v23
	vsrab	%v7, %v7, %v1
	vaq	%v2, %v2, %v7
	vlgvg	%r4, %v2, 1
	vsrab	%v4, %v2, %v1
	vaq	%v4, %v5, %v4
	vlgvg	%r5, %v4, 1
	vlvgp	%v2, %r4, %r5
	vx	%v0, %v0, %v2
	vsrab	%v4, %v4, %v1
	vaq	%v4, %v19, %v4
	vlgvg	%r4, %v4, 1
	vsrab	%v1, %v4, %v1
	vaq	%v1, %v3, %v1
	vlgvg	%r5, %v1, 1
	vlvgp	%v3, %r4, %r5
	vlgvg	%r4, %v1, 0
	#APP
	#NO_APP
	vlvgp	%v1, %r4, %r4
	ngr	%r3, %r4
	xgr	%r2, %r3
	lg	%r3, 472(%r15)                  # 8-byte Folded Reload
	stg	%r2, 0(%r3)
	vn	%v0, %v1, %v0
	vx	%v0, %v0, %v2
	vst	%v0, 40(%r3), 3
	vlvgp	%v0, %r1, %r0
	vn	%v4, %v1, %v17
	vx	%v4, %v4, %v16
	vst	%v4, 8(%r3), 3
	vx	%v0, %v0, %v3
	vn	%v4, %v1, %v18
	vn	%v0, %v0, %v1
	vx	%v4, %v4, %v6
	vst	%v4, 24(%r3), 3
	vx	%v0, %v0, %v3
	vst	%v0, 56(%r3), 3
	lmg	%r6, %r15, 920(%r15)
	br	%r14
.Lfunc_end6:
	.size	fastp_inverse, .Lfunc_end6-fastp_inverse
                                        # -- End function
	.hidden	fastp_power_of_two              # -- Begin function fastp_power_of_two
	.globl	fastp_power_of_two
	.p2align	4
	.type	fastp_power_of_two,@function
fastp_power_of_two:                     # @fastp_power_of_two
# %bb.0:
	stmg	%r11, %r15, 88(%r15)
	aghi	%r15, -160
	lgr	%r13, %r4
	lgr	%r11, %r3
	lghi	%r3, 0
	lghi	%r4, 72
	lgr	%r12, %r2
	brasl	%r14, memset@PLT
	mvghi	0(%r12), 1
	cijle	%r11, 0, .LBB7_3
# %bb.1:
	vl	%v1, 8(%r12), 3
	vl	%v6, 24(%r12), 3
	vl	%v5, 40(%r12), 3
	vl	%v4, 56(%r12), 3
	vrepib	%v0, 64
	ahi	%r11, 1
	lghi	%r1, 1
.LBB7_2:                                # =>This Inner Loop Header: Depth=1
	vpdi	%v2, %v1, %v1, 4
	vmrhg	%v3, %v2, %v6
	vlvgg	%v2, %r1, 0
	vesrlg	%v2, %v2, 63
	veslg	%v1, %v1, 1
	vo	%v1, %v1, %v2
	vesrlg	%v2, %v3, 63
	veslg	%v3, %v6, 1
	vo	%v2, %v3, %v2
	vpdi	%v3, %v6, %v5, 4
	veslg	%v6, %v5, 1
	vpdi	%v5, %v5, %v4, 4
	vesrlg	%v3, %v3, 63
	vesrlg	%v5, %v5, 63
	sllg	%r0, %r1, 1
	veslg	%v4, %v4, 1
	stg	%r0, 0(%r12)
	vst	%v1, 8(%r12), 3
	vo	%v3, %v6, %v3
	vst	%v2, 24(%r12), 3
	vst	%v3, 40(%r12), 3
	vo	%v4, %v4, %v5
	vst	%v4, 56(%r12), 3
	vlgvg	%r1, %v1, 0
	vgbm	%v23, 0
	vlgvg	%r2, %v1, 1
	vlgvg	%r3, %v2, 0
	vleg	%v23, 8(%r13), 1
	vlgvg	%r4, %v3, 0
	ahi	%r11, -1
	vgbm	%v16, 0
	vlvgg	%v16, %r1, 1
	vlgvg	%r1, %v4, 0
	vsq	%v16, %v16, %v23
	vgbm	%v23, 0
	vleg	%v23, 16(%r13), 1
	vgbm	%v17, 0
	vlvgg	%v17, %r2, 1
	vsq	%v17, %v17, %v23
	vgbm	%v23, 0
	vleg	%v23, 24(%r13), 1
	vgbm	%v18, 0
	vlvgg	%v18, %r3, 1
	vsq	%v18, %v18, %v23
	vgbm	%v23, 0
	vleg	%v23, 40(%r13), 1
	vgbm	%v6, 0
	vlvgg	%v6, %r4, 1
	vlgvg	%r4, %v3, 1
	vgbm	%v22, 0
	vleg	%v22, 0(%r13), 1
	vsq	%v6, %v6, %v23
	vgbm	%v23, 0
	vleg	%v23, 56(%r13), 1
	vgbm	%v7, 0
	vlvgg	%v7, %r0, 1
	vgbm	%v5, 0
	vlvgg	%v5, %r1, 1
	vlgvg	%r1, %v4, 1
	vsq	%v7, %v7, %v22
	vsq	%v5, %v5, %v23
	vgbm	%v23, 0
	vleg	%v23, 64(%r13), 1
	vgbm	%v21, 0
	vlvgg	%v21, %r1, 1
	vlgvg	%r1, %v7, 1
	xgr	%r0, %r1
	vgbm	%v19, 0
	vlvgg	%v19, %r4, 1
	vlgvg	%r4, %v2, 1
	vgbm	%v24, 0
	vleg	%v24, 32(%r13), 1
	vgbm	%v20, 0
	vlvgg	%v20, %r4, 1
	vsq	%v20, %v20, %v24
	vgbm	%v24, 0
	vleg	%v24, 48(%r13), 1
	vsq	%v19, %v19, %v24
	vsrab	%v22, %v7, %v0
	vaq	%v16, %v16, %v22
	vlgvg	%r2, %v16, 1
	vsq	%v7, %v21, %v23
	vsrab	%v21, %v16, %v0
	vaq	%v17, %v21, %v17
	vlgvg	%r3, %v17, 1
	vsrab	%v16, %v17, %v0
	vaq	%v16, %v16, %v18
	vlvgp	%v18, %r2, %r3
	vlgvg	%r2, %v16, 1
	vx	%v1, %v1, %v18
	vsrab	%v17, %v16, %v0
	vaq	%v17, %v17, %v20
	vlgvg	%r3, %v17, 1
	vsrab	%v16, %v17, %v0
	vaq	%v6, %v16, %v6
	vlvgp	%v16, %r2, %r3
	vlgvg	%r2, %v6, 1
	vx	%v2, %v2, %v16
	vsrab	%v17, %v6, %v0
	vaq	%v17, %v17, %v19
	vlgvg	%r3, %v17, 1
	vsrab	%v6, %v17, %v0
	vlvgp	%v17, %r2, %r3
	vaq	%v5, %v6, %v5
	vlgvg	%r2, %v5, 1
	vsrab	%v6, %v5, %v0
	vaq	%v6, %v6, %v7
	vlgvg	%r3, %v6, 1
	vlvgp	%v7, %r2, %r3
	vlgvg	%r2, %v6, 0
	#APP
	#NO_APP
	vlvgp	%v19, %r2, %r2
	ngr	%r0, %r2
	xgr	%r1, %r0
	stg	%r1, 0(%r12)
	vn	%v2, %v2, %v19
	vx	%v6, %v2, %v16
	vst	%v6, 24(%r12), 3
	vx	%v2, %v3, %v17
	vn	%v2, %v2, %v19
	vx	%v5, %v2, %v17
	vst	%v5, 40(%r12), 3
	vx	%v2, %v4, %v7
	vn	%v1, %v19, %v1
	vn	%v2, %v2, %v19
	vx	%v1, %v1, %v18
	vst	%v1, 8(%r12), 3
	vx	%v4, %v2, %v7
	vst	%v4, 56(%r12), 3
	clijh	%r11, 1, .LBB7_2
.LBB7_3:
	lmg	%r11, %r15, 248(%r15)
	br	%r14
.Lfunc_end7:
	.size	fastp_power_of_two, .Lfunc_end7-fastp_power_of_two
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_new_modulus
.LCPI8_0:
	.quad	8                               # 0x8
	.quad	12                              # 0xc
.LCPI8_1:
	.quad	56                              # 0x38
	.quad	52                              # 0x34
.LCPI8_2:
	.quad	16                              # 0x10
	.quad	20                              # 0x14
.LCPI8_3:
	.quad	48                              # 0x30
	.quad	44                              # 0x2c
.LCPI8_4:
	.quad	24                              # 0x18
	.quad	28                              # 0x1c
.LCPI8_5:
	.quad	40                              # 0x28
	.quad	36                              # 0x24
	.text
	.hidden	fastp_new_modulus
	.globl	fastp_new_modulus
	.p2align	4
	.type	fastp_new_modulus,@function
fastp_new_modulus:                      # @fastp_new_modulus
# %bb.0:
	stmg	%r10, %r15, 80(%r15)
	aghi	%r15, -232
	lg	%r0, 0(%r2)
	lgr	%r1, %r0
	msgr	%r1, %r0
	lgr	%r13, %r2
	lghi	%r2, 2
	sgrk	%r1, %r2, %r1
	msgr	%r1, %r0
	lgr	%r12, %r3
	lgr	%r3, %r1
	msgr	%r3, %r0
	sgrk	%r3, %r2, %r3
	msgr	%r3, %r1
	lgr	%r1, %r3
	vgmg	%v1, 4, 63
	msgr	%r1, %r0
	sgrk	%r1, %r2, %r1
	msgr	%r1, %r3
	lgr	%r3, %r1
	msgr	%r3, %r0
	sgr	%r2, %r3
	msgr	%r2, %r1
	lgr	%r1, %r2
	msgr	%r1, %r0
	aghi	%r1, -2
	msgr	%r1, %r2
	stg	%r1, 72(%r13)
	lg	%r1, 8(%r13)
	vlvgp	%v2, %r1, %r1
	sllg	%r2, %r1, 4
	rosbg	%r2, %r0, 60, 63, 4
	vlvgp	%v0, %r0, %r2
	vn	%v0, %v0, %v1
	vst	%v0, 80(%r13), 3
	vl	%v0, 16(%r13), 3
	vmrhg	%v2, %v2, %v0
	lg	%r0, 64(%r13)
	larl	%r1, .LCPI8_0
	vl	%v3, 0(%r1), 3
	veslvg	%v3, %v0, %v3
	larl	%r1, .LCPI8_1
	vl	%v4, 0(%r1), 3
	vesrlvg	%v2, %v2, %v4
	vo	%v2, %v3, %v2
	vn	%v2, %v2, %v1
	vst	%v2, 96(%r13), 3
	vl	%v2, 32(%r13), 3
	vpdi	%v0, %v0, %v2, 4
	larl	%r1, .LCPI8_2
	vl	%v3, 0(%r1), 3
	veslvg	%v3, %v2, %v3
	larl	%r1, .LCPI8_3
	vl	%v4, 0(%r1), 3
	vesrlvg	%v0, %v0, %v4
	vo	%v0, %v3, %v0
	vn	%v0, %v0, %v1
	vst	%v0, 112(%r13), 3
	vl	%v0, 48(%r13), 3
	vpdi	%v2, %v2, %v0, 4
	larl	%r1, .LCPI8_4
	vl	%v3, 0(%r1), 3
	veslvg	%v3, %v0, %v3
	larl	%r1, .LCPI8_5
	vl	%v4, 0(%r1), 3
	vlgvg	%r1, %v0, 1
	vesrlvg	%v2, %v2, %v4
	vo	%v2, %v3, %v2
	vn	%v1, %v2, %v1
	vst	%v1, 128(%r13), 3
	srlg	%r1, %r1, 32
	sllg	%r0, %r0, 32
	lr	%r0, %r1
	la	%r10, 160(%r13)
	lgr	%r11, %r4
	la	%r3, 80(%r13)
	nihh	%r0, 4095
	stg	%r0, 144(%r13)
	lgr	%r2, %r10
	lghi	%r4, 72
	brasl	%r14, memcpy@PLT
	cijle	%r11, 0, .LBB8_3
# %bb.1:
	lghi	%r1, 0
	sg	%r1, 0(%r10)
	cijlh	%r11, 1, .LBB8_4
# %bb.2:
	lgr	%r3, %r1
	j	.LBB8_11
.LBB8_3:
	lghi	%r3, 0
	j	.LBB8_11
.LBB8_4:
	llgfr	%r3, %r11
	lay	%r2, -1(%r3)
	lay	%r3, -2(%r3)
	risbgn	%r0, %r2, 62, 191, 0
	clgijhe	%r3, 3, .LBB8_6
# %bb.5:
	lghi	%r5, 1
	j	.LBB8_8
.LBB8_6:
	nill	%r2, 65532
	vrepib	%v0, 60
	vrepib	%v1, 64
	lcgr	%r2, %r2
	lghi	%r4, 1
	lgr	%r3, %r13
.LBB8_7:                                # =>This Inner Loop Header: Depth=1
	vlrepg	%v2, 168(%r3)
	vslb	%v2, %v2, %v0
	srag	%r5, %r1, 63
	vlvgp	%v3, %r5, %r1
	vsl	%v2, %v2, %v0
	vsq	%v2, %v3, %v2
	vsrlb	%v2, %v2, %v0
	vlrepg	%v3, 176(%r3)
	vsrl	%v2, %v2, %v0
	vlgvg	%r5, %v2, 1
	vrepg	%v2, %v2, 1
	vslb	%v3, %v3, %v0
	vsrab	%v2, %v2, %v1
	vsl	%v3, %v3, %v0
	nihh	%r1, 4095
	vsq	%v2, %v2, %v3
	vlrepg	%v3, 184(%r3)
	stg	%r1, 160(%r3)
	vsrlb	%v2, %v2, %v0
	nihh	%r5, 4095
	stg	%r5, 168(%r3)
	vsrl	%v2, %v2, %v0
	vlgvg	%r1, %v2, 1
	nihh	%r1, 4095
	stg	%r1, 176(%r3)
	vrepg	%v2, %v2, 1
	vslb	%v3, %v3, %v0
	vsl	%v3, %v3, %v0
	vsrab	%v2, %v2, %v1
	vsq	%v2, %v2, %v3
	vlrepg	%v3, 192(%r3)
	vsrlb	%v2, %v2, %v0
	vsrl	%v2, %v2, %v0
	vlgvg	%r5, %v2, 1
	nihh	%r5, 4095
	stg	%r5, 184(%r3)
	la	%r5, 4(%r4)
	la	%r4, 4(%r4,%r2)
	la	%r3, 32(%r3)
	cghi	%r4, 1
	lgr	%r4, %r5
	vrepg	%v2, %v2, 1
	vslb	%v3, %v3, %v0
	vsl	%v3, %v3, %v0
	vsrab	%v2, %v2, %v1
	vsq	%v2, %v2, %v3
	vsrlb	%v2, %v2, %v0
	vsrl	%v2, %v2, %v0
	vlgvg	%r1, %v2, 1
	jlh	.LBB8_7
.LBB8_8:
	lgr	%r3, %r1
	cgije	%r0, 0, .LBB8_11
# %bb.9:
	sllg	%r2, %r5, 3
	vrepib	%v0, 60
	agr	%r2, %r13
.LBB8_10:                               # =>This Inner Loop Header: Depth=1
	vlrepg	%v1, 160(%r2)
	vslb	%v1, %v1, %v0
	srag	%r3, %r1, 63
	vlvgp	%v2, %r3, %r1
	vsl	%v1, %v1, %v0
	vsq	%v1, %v2, %v1
	vsrlb	%v1, %v1, %v0
	vsrl	%v1, %v1, %v0
	vlgvg	%r3, %v1, 1
	nihh	%r1, 4095
	stg	%r1, 152(%r2)
	la	%r2, 8(%r2)
	lgr	%r1, %r3
	brctg	%r0, .LBB8_10
.LBB8_11:
	lgfr	%r0, %r11
	sllg	%r1, %r0, 3
	stg	%r3, -8(%r1,%r10)
	la	%r2, 160(%r15)
	lghi	%r3, 0
	lghi	%r4, 72
	brasl	%r14, memset@PLT
	cijle	%r12, -6, .LBB8_14
# %bb.12:
	vgbm	%v0, 0
	vgbm	%v2, 0
	vleg	%v2, 0(%r13), 1
	vgbm	%v3, 0
	vleg	%v3, 8(%r13), 1
	vgbm	%v4, 0
	vleg	%v4, 16(%r13), 1
	vgbm	%v5, 0
	vleg	%v5, 24(%r13), 1
	vgbm	%v6, 0
	vleg	%v6, 32(%r13), 1
	vgbm	%v7, 0
	vleg	%v7, 40(%r13), 1
	vlrepg	%v19, 224(%r15)
	vgbm	%v16, 0
	vl	%v21, 176(%r15), 3
	vl	%v18, 192(%r15), 3
	vleg	%v16, 48(%r13), 1
	vl	%v1, 208(%r15), 3
	ahi	%r12, 7
	vgbm	%v17, 0
	lghi	%r0, 1
	vleg	%v17, 56(%r13), 1
	vleg	%v0, 64(%r13), 1
	vleg	%v19, 168(%r15), 1
	vrepib	%v20, 64
.LBB8_13:                               # =>This Inner Loop Header: Depth=1
	vpdi	%v22, %v21, %v21, 4
	vmrlg	%v23, %v19, %v22
	vesrlg	%v23, %v23, 63
	veslg	%v21, %v21, 1
	vo	%v21, %v21, %v23
	vmrhg	%v22, %v22, %v18
	veslg	%v26, %v18, 1
	vpdi	%v18, %v18, %v1, 4
	veslg	%v28, %v1, 1
	vrepg	%v1, %v1, 1
	vlgvg	%r3, %v21, 0
	vlvgg	%v1, %r0, 1
	vesrlg	%v1, %v1, 63
	veslg	%v19, %v19, 1
	vgbm	%v24, 0
	vo	%v1, %v19, %v1
	vlvgg	%v24, %r3, 1
	vlgvg	%r3, %v21, 1
	vgbm	%v23, 0
	sllg	%r2, %r0, 1
	vlgvg	%r0, %v1, 1
	vesrlg	%v22, %v22, 63
	vlvgg	%v23, %r2, 1
	ahi	%r12, -1
	vgbm	%v25, 0
	vlvgg	%v25, %r3, 1
	vo	%v22, %v26, %v22
	vlgvg	%r3, %v22, 0
	vsq	%v23, %v23, %v2
	vlgvg	%r1, %v23, 1
	xgr	%r2, %r1
	vgbm	%v19, 0
	vlvgg	%v19, %r0, 1
	vlgvg	%r0, %v1, 0
	vgbm	%v26, 0
	vlvgg	%v26, %r3, 1
	vlgvg	%r3, %v22, 1
	vsq	%v19, %v19, %v3
	vesrlg	%v18, %v18, 63
	vgbm	%v27, 0
	vlvgg	%v27, %r3, 1
	vo	%v28, %v28, %v18
	vlgvg	%r3, %v28, 0
	vsq	%v24, %v24, %v4
	vgbm	%v18, 0
	vlvgg	%v18, %r3, 1
	vlgvg	%r3, %v28, 1
	vsq	%v25, %v25, %v5
	vgbm	%v29, 0
	vlvgg	%v29, %r3, 1
	vsq	%v26, %v26, %v6
	vgbm	%v30, 0
	vlvgg	%v30, %r0, 1
	vsq	%v27, %v27, %v7
	vsq	%v18, %v18, %v16
	vsq	%v29, %v29, %v17
	vsq	%v30, %v30, %v0
	vsrab	%v23, %v23, %v20
	vaq	%v19, %v19, %v23
	vsrab	%v23, %v19, %v20
	vaq	%v23, %v23, %v24
	vlgvg	%r0, %v23, 1
	vsrab	%v24, %v23, %v20
	vaq	%v24, %v24, %v25
	vlgvg	%r3, %v24, 1
	vlvgp	%v23, %r0, %r3
	vx	%v21, %v21, %v23
	vsrab	%v24, %v24, %v20
	vaq	%v24, %v24, %v26
	vlgvg	%r0, %v24, 1
	vsrab	%v25, %v24, %v20
	vaq	%v25, %v25, %v27
	vlgvg	%r3, %v25, 1
	vlvgp	%v24, %r0, %r3
	vx	%v22, %v22, %v24
	vsrab	%v25, %v25, %v20
	vaq	%v18, %v25, %v18
	vlgvg	%r0, %v18, 1
	vsrab	%v25, %v18, %v20
	vaq	%v25, %v25, %v29
	vlgvg	%r3, %v25, 1
	vlvgp	%v26, %r0, %r3
	vlgvg	%r0, %v19, 1
	vsrab	%v18, %v25, %v20
	vaq	%v18, %v18, %v30
	vlgvg	%r3, %v18, 1
	vlvgp	%v19, %r3, %r0
	vlgvg	%r3, %v18, 0
	#APP
	#NO_APP
	vlvgp	%v25, %r3, %r3
	ngrk	%r0, %r3, %r2
	xgr	%r0, %r1
	vx	%v1, %v1, %v19
	vn	%v27, %v1, %v25
	vn	%v1, %v25, %v21
	vx	%v21, %v1, %v23
	vn	%v1, %v22, %v25
	vx	%v18, %v1, %v24
	vx	%v1, %v28, %v26
	vn	%v1, %v1, %v25
	vx	%v1, %v1, %v26
	vx	%v19, %v27, %v19
	clijh	%r12, 1, .LBB8_13
	j	.LBB8_15
.LBB8_14:
	vlrepg	%v19, 224(%r15)
	vleg	%v19, 168(%r15), 1
	vl	%v21, 176(%r15), 3
	vl	%v18, 192(%r15), 3
	vl	%v1, 208(%r15), 3
	lghi	%r0, 1
.LBB8_15:
	vlgvg	%r1, %v19, 1
	sllg	%r1, %r1, 4
	vgmg	%v2, 4, 63
	rosbg	%r1, %r0, 60, 63, 4
	vlvgp	%v0, %r0, %r1
	vn	%v0, %v0, %v2
	larl	%r1, .LCPI8_0
	vl	%v4, 0(%r1), 3
	larl	%r1, .LCPI8_1
	vst	%v0, 240(%r13), 3
	vpdi	%v0, %v21, %v21, 4
	vl	%v5, 0(%r1), 3
	vmrlg	%v3, %v19, %v0
	veslvg	%v4, %v21, %v4
	vesrlvg	%v3, %v3, %v5
	vo	%v3, %v4, %v3
	vn	%v3, %v3, %v2
	larl	%r1, .LCPI8_2
	vst	%v3, 256(%r13), 3
	vl	%v3, 0(%r1), 3
	larl	%r1, .LCPI8_3
	vl	%v4, 0(%r1), 3
	vmrhg	%v0, %v0, %v18
	veslvg	%v3, %v18, %v3
	vesrlvg	%v0, %v0, %v4
	vo	%v0, %v3, %v0
	larl	%r1, .LCPI8_5
	vn	%v0, %v0, %v2
	vl	%v3, 0(%r1), 3
	vst	%v0, 272(%r13), 3
	vpdi	%v0, %v18, %v1, 4
	larl	%r1, .LCPI8_4
	vesrlvg	%v0, %v0, %v3
	vl	%v3, 0(%r1), 3
	vlgvg	%r0, %v1, 1
	veslvg	%v3, %v1, %v3
	vlgvg	%r1, %v19, 0
	vo	%v0, %v3, %v0
	srlg	%r0, %r0, 32
	vn	%v0, %v0, %v2
	sllg	%r1, %r1, 32
	lr	%r1, %r0
	nihh	%r1, 4095
	vst	%v0, 288(%r13), 3
	stg	%r1, 304(%r13)
	lmg	%r10, %r15, 312(%r15)
	br	%r14
.Lfunc_end8:
	.size	fastp_new_modulus, .Lfunc_end8-fastp_new_modulus
                                        # -- End function
	.ident	"Ubuntu clang version 18.1.3 (1ubuntu1)"
	.section	".note.GNU-stack","",@progbits
	.addrsig
