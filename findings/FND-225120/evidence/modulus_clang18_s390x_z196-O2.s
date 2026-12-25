	.text
	.file	"modulus.c"
	.hidden	fastp_set_bytes                 # -- Begin function fastp_set_bytes
	.globl	fastp_set_bytes
	.p2align	4
	.type	fastp_set_bytes,@function
fastp_set_bytes:                        # @fastp_set_bytes
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	aghi	%r15, -192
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
	lghi	%r10, 7
	locgrl	%r10, %r0
	sllg	%r6, %r14, 3
	lcgr	%r13, %r6
	aghi	%r13, -1
	agr	%r13, %r4
	clgfi	%r13, 7
	lghi	%r8, 7
	lghi	%r9, 0
	locgrl	%r8, %r13
	cgrjhe	%r6, %r4, .LBB0_1
# %bb.3:                                #   in Loop: Header=BB0_2 Depth=1
	lgr	%r7, %r12
	clgijl	%r13, 3, .LBB0_7
# %bb.4:                                #   in Loop: Header=BB0_2 Depth=1
	la	%r13, 1(%r10)
	risbg	%r13, %r13, 60, 189, 0
	stg	%r6, 176(%r15)                  # 8-byte Folded Spill
	lcgr	%r6, %r13
	lghi	%r7, 0
	stg	%r5, 184(%r15)                  # 8-byte Folded Spill
.LBB0_5:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lay	%r2, -1(%r7,%r1)
	lgfr	%r2, %r2
	llgc	%r2, 0(%r2,%r3)
	ahik	%r13, %r5, -24
	la	%r11, 0(%r7,%r1)
	nill	%r13, 32
	sllg	%r2, %r2, 0(%r13)
	lgr	%r13, %r11
	algfi	%r13, 4294967294
	lgfr	%r13, %r13
	llgc	%r13, 0(%r13,%r3)
	ogr	%r2, %r9
	ahik	%r9, %r5, -16
	nill	%r9, 40
	sllg	%r13, %r13, 0(%r9)
	ogr	%r2, %r13
	lgr	%r13, %r11
	algfi	%r13, 4294967293
	lgfr	%r13, %r13
	llgc	%r13, 0(%r13,%r3)
	ahik	%r9, %r5, -8
	nill	%r9, 48
	sllg	%r13, %r13, 0(%r9)
	algfi	%r11, 4294967292
	ogr	%r2, %r13
	lgfr	%r13, %r11
	llgc	%r13, 0(%r13,%r3)
	lr	%r11, %r5
	nill	%r11, 56
	sllg	%r9, %r13, 0(%r11)
	ogr	%r9, %r2
	lay	%r7, -4(%r7)
	la	%r5, 32(%r5)
	cgrjlh	%r6, %r7, .LBB0_5
# %bb.6:                                #   in Loop: Header=BB0_2 Depth=1
	lg	%r2, 168(%r15)                  # 8-byte Folded Reload
	lg	%r5, 184(%r15)                  # 8-byte Folded Reload
	lg	%r6, 176(%r15)                  # 8-byte Folded Reload
	sgrk	%r7, %r12, %r7
.LBB0_7:                                #   in Loop: Header=BB0_2 Depth=1
	la	%r13, 1(%r8)
	tmll	%r13, 3
	je	.LBB0_1
# %bb.8:                                #   in Loop: Header=BB0_2 Depth=1
	ahi	%r10, 1
	risbg	%r13, %r10, 62, 191, 0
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
	lmg	%r6, %r15, 240(%r15)
	br	%r14
.Lfunc_end0:
	.size	fastp_set_bytes, .Lfunc_end0-fastp_set_bytes
                                        # -- End function
	.hidden	fastp_add                       # -- Begin function fastp_add
	.globl	fastp_add
	.p2align	4
	.type	fastp_add,@function
fastp_add:                              # @fastp_add
# %bb.0:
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
	stg	%r3, 64(%r2)
	alcgr	%r0, %r1
	lgr	%r2, %r0
	br	%r14
.Lfunc_end1:
	.size	fastp_add, .Lfunc_end1-fastp_add
                                        # -- End function
	.hidden	fastp_sub                       # -- Begin function fastp_sub
	.globl	fastp_sub
	.p2align	4
	.type	fastp_sub,@function
fastp_sub:                              # @fastp_sub
# %bb.0:
	lg	%r0, 0(%r3)
	slg	%r0, 0(%r4)
	lghi	%r1, 0
	slbgr	%r1, %r1
	stg	%r0, 0(%r2)
	risbg	%r0, %r1, 63, 191, 0
	alg	%r0, 8(%r4)
	lg	%r1, 8(%r3)
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	slgr	%r1, %r0
	lghi	%r0, 0
	slbgr	%r0, %r5
	stg	%r1, 8(%r2)
	risbg	%r0, %r0, 63, 191, 0
	alg	%r0, 16(%r4)
	lg	%r1, 16(%r3)
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	slgr	%r1, %r0
	lghi	%r0, 0
	slbgr	%r0, %r5
	stg	%r1, 16(%r2)
	lg	%r1, 24(%r3)
	risbg	%r0, %r0, 63, 191, 0
	alg	%r0, 24(%r4)
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	slgr	%r1, %r0
	lghi	%r0, 0
	slbgr	%r0, %r5
	stg	%r1, 24(%r2)
	lg	%r1, 32(%r3)
	risbg	%r0, %r0, 63, 191, 0
	alg	%r0, 32(%r4)
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	slgr	%r1, %r0
	lghi	%r0, 0
	slbgr	%r0, %r5
	stg	%r1, 32(%r2)
	lg	%r1, 40(%r3)
	risbg	%r0, %r0, 63, 191, 0
	alg	%r0, 40(%r4)
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	slgr	%r1, %r0
	lghi	%r0, 0
	slbgr	%r0, %r5
	stg	%r1, 40(%r2)
	lg	%r1, 48(%r3)
	risbg	%r0, %r0, 63, 191, 0
	alg	%r0, 48(%r4)
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	slgr	%r1, %r0
	lghi	%r0, 0
	slbgr	%r0, %r5
	stg	%r1, 48(%r2)
	lg	%r1, 56(%r3)
	risbg	%r0, %r0, 63, 191, 0
	alg	%r0, 56(%r4)
	ipm	%r5
	risbg	%r5, %r5, 63, 191, 35
	slgr	%r1, %r0
	lghi	%r0, 0
	slbgr	%r0, %r5
	stg	%r1, 56(%r2)
	lg	%r3, 64(%r3)
	risbg	%r0, %r0, 63, 191, 0
	alg	%r0, 64(%r4)
	lghi	%r5, 0
	ipm	%r1
	risbg	%r1, %r1, 63, 191, 35
	slgr	%r3, %r0
	stg	%r3, 64(%r2)
	slbgr	%r5, %r1
	risbg	%r2, %r5, 63, 191, 0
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
	stmg	%r8, %r15, 64(%r15)
	lg	%r10, 0(%r2)
	lg	%r9, 8(%r2)
	lg	%r11, 16(%r2)
	lg	%r12, 24(%r2)
	lg	%r13, 32(%r2)
	ogrk	%r0, %r9, %r10
	lg	%r14, 40(%r2)
	ogr	%r0, %r11
	lg	%r5, 48(%r2)
	ogr	%r0, %r12
	lg	%r4, 56(%r2)
	ogr	%r0, %r13
	lg	%r1, 64(%r2)
	ogr	%r0, %r14
	ogr	%r0, %r5
	ogr	%r0, %r4
	ogr	%r0, %r1
	slg	%r10, 0(%r3)
	lghi	%r2, 0
	lghi	%r8, 0
	slbgr	%r2, %r2
	srag	%r10, %r2, 63
	slg	%r9, 8(%r3)
	slbgr	%r8, %r8
	algr	%r2, %r9
	alcgr	%r8, %r10
	srag	%r2, %r8, 63
	slg	%r11, 16(%r3)
	lghi	%r10, 0
	slbgr	%r10, %r10
	algr	%r11, %r8
	lghi	%r11, 0
	alcgr	%r10, %r2
	srag	%r2, %r10, 63
	slg	%r12, 24(%r3)
	slbgr	%r11, %r11
	algr	%r12, %r10
	lghi	%r12, 0
	alcgr	%r11, %r2
	srag	%r2, %r11, 63
	slg	%r13, 32(%r3)
	slbgr	%r12, %r12
	algr	%r13, %r11
	lghi	%r13, 0
	alcgr	%r12, %r2
	srag	%r2, %r12, 63
	slg	%r14, 40(%r3)
	slbgr	%r13, %r13
	algr	%r14, %r12
	lghi	%r14, 0
	alcgr	%r13, %r2
	srag	%r2, %r13, 63
	slg	%r5, 48(%r3)
	slbgr	%r14, %r14
	algr	%r5, %r13
	lghi	%r5, 0
	alcgr	%r14, %r2
	srag	%r2, %r14, 63
	slg	%r4, 56(%r3)
	slbgr	%r5, %r5
	algr	%r4, %r14
	lghi	%r4, 0
	alcgr	%r5, %r2
	srag	%r2, %r5, 63
	slg	%r1, 64(%r3)
	lghi	%r3, 0
	slbgr	%r3, %r3
	algr	%r1, %r5
	alcgr	%r3, %r2
	risbg	%r2, %r3, 63, 191, 0
	cghi	%r0, 0
	locgre	%r2, %r4
	lmg	%r8, %r15, 64(%r15)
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
	stmg	%r6, %r15, 48(%r15)
	lg	%r1, 0(%r3)
	lgr	%r0, %r1
	slg	%r0, 0(%r4)
	lghi	%r5, 0
	lg	%r13, 8(%r3)
	lghi	%r12, 0
	slbgr	%r5, %r5
	srag	%r14, %r5, 63
	slg	%r13, 8(%r4)
	lghi	%r11, 0
	slbgr	%r12, %r12
	algr	%r5, %r13
	lghi	%r10, 0
	lghi	%r9, 0
	alcgr	%r12, %r14
	lg	%r14, 16(%r3)
	srag	%r13, %r12, 63
	slg	%r14, 16(%r4)
	slbgr	%r11, %r11
	algr	%r14, %r12
	lghi	%r8, 0
	lghi	%r7, 0
	alcgr	%r11, %r13
	lg	%r13, 24(%r3)
	srag	%r12, %r11, 63
	slg	%r13, 24(%r4)
	slbgr	%r10, %r10
	algr	%r13, %r11
	lghi	%r6, 0
	alcgr	%r10, %r12
	lg	%r12, 32(%r3)
	srag	%r11, %r10, 63
	slg	%r12, 32(%r4)
	slbgr	%r9, %r9
	algr	%r12, %r10
	alcgr	%r9, %r11
	lg	%r11, 40(%r3)
	srag	%r10, %r9, 63
	slg	%r11, 40(%r4)
	slbgr	%r8, %r8
	algr	%r11, %r9
	alcgr	%r8, %r10
	lg	%r10, 48(%r3)
	srag	%r9, %r8, 63
	slg	%r10, 48(%r4)
	slbgr	%r7, %r7
	algr	%r10, %r8
	alcgr	%r7, %r9
	lg	%r9, 56(%r3)
	srag	%r8, %r7, 63
	slg	%r9, 56(%r4)
	slbgr	%r6, %r6
	algr	%r9, %r7
	alcgr	%r6, %r8
	lg	%r8, 64(%r3)
	srag	%r7, %r6, 63
	slg	%r8, 64(%r4)
	lghi	%r4, 0
	slbgr	%r4, %r4
	algr	%r8, %r6
	alcgr	%r4, %r7
	#APP
	#NO_APP
	xgr	%r1, %r0
	ngr	%r1, %r4
	xgr	%r0, %r1
	stg	%r0, 0(%r2)
	lgr	%r0, %r5
	xg	%r0, 8(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r5
	stg	%r0, 8(%r2)
	lgr	%r0, %r14
	xg	%r0, 16(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r14
	stg	%r0, 16(%r2)
	lgr	%r0, %r13
	xg	%r0, 24(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r13
	stg	%r0, 24(%r2)
	lgr	%r0, %r12
	xg	%r0, 32(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r12
	stg	%r0, 32(%r2)
	lgr	%r0, %r11
	xg	%r0, 40(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r11
	stg	%r0, 40(%r2)
	lgr	%r0, %r10
	xg	%r0, 48(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r10
	stg	%r0, 48(%r2)
	lgr	%r0, %r9
	xg	%r0, 56(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r9
	stg	%r0, 56(%r2)
	lgr	%r0, %r8
	xg	%r0, 64(%r3)
	ngr	%r0, %r4
	xgr	%r0, %r8
	stg	%r0, 64(%r2)
	lmg	%r6, %r15, 48(%r15)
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
	aghi	%r15, -384
	stg	%r3, 352(%r15)                  # 8-byte Folded Spill
	xc	208(80,%r15), 208(%r15)
	lg	%r3, 0(%r4)
	cijle	%r5, 0, .LBB5_21
# %bb.1:
	risbg	%r1, %r5, 29, 188, 3
	la	%r1, 208(%r1,%r15)
	ahik	%r0, %r5, -1
	stg	%r1, 376(%r15)                  # 8-byte Folded Spill
	risbg	%r1, %r0, 29, 188, 3
	llgfr	%r14, %r5
	mvc	200(8,%r15), 72(%r4)            # 8-byte Folded Spill
	la	%r1, 208(%r1,%r15)
	stg	%r1, 336(%r15)                  # 8-byte Folded Spill
	lay	%r1, -2(%r14)
	stg	%r1, 184(%r15)                  # 8-byte Folded Spill
	risbg	%r1, %r5, 62, 191, 0
	lay	%r0, -1(%r14)
	stg	%r1, 192(%r15)                  # 8-byte Folded Spill
	risbg	%r1, %r5, 33, 189, 0
	stg	%r1, 168(%r15)                  # 8-byte Folded Spill
	risbg	%r1, %r0, 62, 191, 0
	stg	%r1, 176(%r15)                  # 8-byte Folded Spill
	risbg	%r1, %r0, 0, 189, 0
	lcgr	%r1, %r1
	risbg	%r0, %r0, 59, 188, 3
	risbg	%r9, %r5, 59, 188, 3
	stg	%r1, 304(%r15)                  # 8-byte Folded Spill
	stg	%r0, 160(%r15)                  # 8-byte Folded Spill
	lgr	%r1, %r3
	stg	%r14, 344(%r15)                 # 8-byte Folded Spill
	lghi	%r14, 0
	stg	%r3, 288(%r15)                  # 8-byte Folded Spill
	stg	%r0, 320(%r15)                  # 16-byte Folded Spill
	stg	%r1, 328(%r15)                  # 16-byte Folded Spill
	stg	%r5, 360(%r15)                  # 8-byte Folded Spill
	stg	%r9, 296(%r15)                  # 8-byte Folded Spill
	j	.LBB5_3
.LBB5_2:                                #   in Loop: Header=BB5_3 Depth=1
	lg	%r14, 368(%r15)                 # 8-byte Folded Reload
	lg	%r5, 336(%r15)                  # 8-byte Folded Reload
	algr	%r1, %r8
	alcgr	%r3, %r13
	la	%r14, 1(%r14)
	cg	%r14, 344(%r15)                 # 8-byte Folded Reload
	stg	%r1, 0(%r5)
	lg	%r1, 376(%r15)                  # 8-byte Folded Reload
	lg	%r5, 360(%r15)                  # 8-byte Folded Reload
	stg	%r3, 0(%r1)
	je	.LBB5_20
.LBB5_3:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB5_6 Depth 2
                                        #     Child Loop BB5_10 Depth 2
                                        #     Child Loop BB5_15 Depth 2
                                        #     Child Loop BB5_19 Depth 2
	lg	%r3, 352(%r15)                  # 8-byte Folded Reload
	sllg	%r1, %r14, 3
	lg	%r0, 0(%r1,%r3)
	stg	%r14, 368(%r15)                 # 8-byte Folded Spill
	clijhe	%r5, 4, .LBB5_5
# %bb.4:                                #   in Loop: Header=BB5_3 Depth=1
	lghi	%r14, 0
	lghi	%r1, 0
	lghi	%r8, 0
	j	.LBB5_8
.LBB5_5:                                #   in Loop: Header=BB5_3 Depth=1
	lghi	%r1, 0
	lghi	%r3, 24
	lgr	%r11, %r0
	lghi	%r14, 0
	lghi	%r8, 0
	stg	%r0, 312(%r15)                  # 8-byte Folded Spill
.LBB5_6:                                #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r12, %r10
	lgr	%r13, %r11
	alg	%r8, 184(%r3,%r15)
	mlg	%r12, -24(%r3,%r2)
	lgr	%r5, %r1
	la	%r14, 4(%r14)
	alcgr	%r5, %r1
	algrk	%r6, %r8, %r13
	stg	%r6, 184(%r3,%r15)
	alcgr	%r5, %r12
	lgr	%r12, %r10
	lgr	%r13, %r11
	alg	%r5, 192(%r3,%r15)
	mlg	%r12, -16(%r3,%r2)
	ipm	%r8
	risbg	%r8, %r8, 63, 191, 35
	algr	%r5, %r13
	stg	%r5, 192(%r3,%r15)
	alcgr	%r8, %r12
	lgr	%r12, %r10
	lgr	%r13, %r11
	alg	%r8, 200(%r3,%r15)
	mlg	%r12, -8(%r3,%r2)
	ipm	%r7
	risbg	%r7, %r7, 63, 191, 35
	algrk	%r0, %r8, %r13
	stg	%r0, 200(%r3,%r15)
	alcgr	%r7, %r12
	lgr	%r12, %r10
	lgr	%r13, %r11
	alg	%r7, 208(%r3,%r15)
	mlg	%r12, 0(%r3,%r2)
	ipm	%r8
	risbg	%r8, %r8, 63, 191, 35
	algr	%r7, %r13
	stg	%r7, 208(%r3,%r15)
	alcgr	%r8, %r12
	cg	%r14, 168(%r15)                 # 8-byte Folded Reload
	la	%r3, 32(%r3)
	jlh	.LBB5_6
# %bb.7:                                #   in Loop: Header=BB5_3 Depth=1
	lg	%r5, 360(%r15)                  # 8-byte Folded Reload
	lg	%r0, 312(%r15)                  # 8-byte Folded Reload
.LBB5_8:                                #   in Loop: Header=BB5_3 Depth=1
	cghsi	192(%r15), 0                    # 8-byte Folded Reload
	lgr	%r3, %r1
	je	.LBB5_11
# %bb.9:                                #   in Loop: Header=BB5_3 Depth=1
	sllg	%r13, %r14, 3
	la	%r14, 208(%r13,%r15)
	agr	%r13, %r2
	lghi	%r3, 0
	lgr	%r7, %r0
	lghi	%r12, 0
.LBB5_10:                               #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r10, %r6
	lgr	%r11, %r7
	alg	%r8, 0(%r12,%r14)
	mlg	%r10, 0(%r12,%r13)
	alcgr	%r1, %r3
	algrk	%r0, %r8, %r11
	lgr	%r8, %r1
	stg	%r0, 0(%r12,%r14)
	alcgr	%r8, %r10
	la	%r12, 8(%r12)
	lghi	%r1, 0
	cgrjlh	%r9, %r12, .LBB5_10
.LBB5_11:                               #   in Loop: Header=BB5_3 Depth=1
	lg	%r1, 376(%r15)                  # 8-byte Folded Reload
	alg	%r8, 0(%r1)
	lg	%r1, 208(%r15)
	lg	%r0, 200(%r15)                  # 8-byte Folded Reload
	msgr	%r0, %r1
	lg	%r10, 320(%r15)                 # 16-byte Folded Reload
	lg	%r11, 328(%r15)                 # 16-byte Folded Reload
	lghi	%r13, 0
	mlgr	%r10, %r0
	alcgr	%r3, %r13
	algr	%r1, %r11
	lgr	%r1, %r10
	alcgr	%r1, %r13
	cije	%r5, 1, .LBB5_2
# %bb.12:                               #   in Loop: Header=BB5_3 Depth=1
	clghsi	184(%r15), 3                    # 8-byte Folded Reload
	lghi	%r12, 1
	jhe	.LBB5_14
# %bb.13:                               #   in Loop: Header=BB5_3 Depth=1
	lghi	%r14, 0
	j	.LBB5_17
.LBB5_14:                               #   in Loop: Header=BB5_3 Depth=1
	lg	%r9, 304(%r15)                  # 8-byte Folded Reload
	lghi	%r14, 0
	lghi	%r6, 0
.LBB5_15:                               #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r11, 8(%r6,%r4)
	alg	%r1, 216(%r6,%r15)
	mlgr	%r10, %r0
	alcgr	%r13, %r14
	algr	%r1, %r11
	stg	%r1, 208(%r6,%r15)
	alcgr	%r13, %r10
	lg	%r11, 16(%r6,%r4)
	alg	%r13, 224(%r6,%r15)
	ipm	%r5
	mlgr	%r10, %r0
	risbg	%r5, %r5, 63, 191, 35
	algr	%r13, %r11
	stg	%r13, 216(%r6,%r15)
	alcgr	%r5, %r10
	lg	%r11, 24(%r6,%r4)
	alg	%r5, 232(%r6,%r15)
	ipm	%r7
	mlgr	%r10, %r0
	risbg	%r7, %r7, 63, 191, 35
	algr	%r5, %r11
	stg	%r5, 224(%r6,%r15)
	alcgr	%r7, %r10
	lg	%r11, 32(%r6,%r4)
	alg	%r7, 240(%r6,%r15)
	ipm	%r1
	mlgr	%r10, %r0
	risbg	%r1, %r1, 63, 191, 35
	algr	%r7, %r11
	stg	%r7, 232(%r6,%r15)
	alcgr	%r1, %r10
	la	%r5, 4(%r12,%r9)
	la	%r12, 4(%r12)
	la	%r6, 32(%r6)
	lghi	%r13, 0
	cgijlh	%r5, 1, .LBB5_15
# %bb.16:                               #   in Loop: Header=BB5_3 Depth=1
	lg	%r9, 296(%r15)                  # 8-byte Folded Reload
.LBB5_17:                               #   in Loop: Header=BB5_3 Depth=1
	cghsi	176(%r15), 0                    # 8-byte Folded Reload
	lgr	%r13, %r14
	je	.LBB5_2
# %bb.18:                               #   in Loop: Header=BB5_3 Depth=1
	sllg	%r6, %r12, 3
	la	%r12, 208(%r6,%r15)
	agr	%r6, %r4
	lghi	%r13, 0
	lghi	%r5, 0
.LBB5_19:                               #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r11, 0(%r5,%r6)
	alg	%r1, 0(%r5,%r12)
	mlgr	%r10, %r0
	alcgr	%r14, %r13
	algrk	%r7, %r1, %r11
	lgr	%r1, %r14
	stg	%r7, -8(%r5,%r12)
	alcgr	%r1, %r10
	la	%r5, 8(%r5)
	cg	%r5, 160(%r15)                  # 8-byte Folded Reload
	lghi	%r14, 0
	jlh	.LBB5_19
	j	.LBB5_2
.LBB5_20:
	mvc	160(8,%r15), 264(%r15)          # 8-byte Folded Spill
	mvc	168(8,%r15), 272(%r15)          # 8-byte Folded Spill
	lg	%r10, 208(%r15)
	lg	%r11, 216(%r15)
	lghi	%r0, 0
	lg	%r9, 224(%r15)
	lg	%r5, 232(%r15)
	lg	%r13, 240(%r15)
	lg	%r14, 248(%r15)
	lg	%r12, 256(%r15)
	lg	%r3, 288(%r15)                  # 8-byte Folded Reload
	j	.LBB5_22
.LBB5_21:
	lghi	%r0, 0
	lghi	%r12, 0
	lghi	%r14, 0
	lghi	%r13, 0
	lghi	%r5, 0
	lghi	%r9, 0
	lghi	%r11, 0
	lghi	%r10, 0
	mvghi	168(%r15), 0                    # 8-byte Folded Spill
	mvghi	160(%r15), 0                    # 8-byte Folded Spill
.LBB5_22:
	slgrk	%r1, %r10, %r3
	lghi	%r8, 0
	stg	%r1, 376(%r15)                  # 8-byte Folded Spill
	slbgr	%r8, %r0
	srag	%r0, %r8, 63
	lgr	%r1, %r11
	slg	%r1, 8(%r4)
	lghi	%r7, 0
	lghi	%r6, 0
	lghi	%r3, 0
	slbgr	%r7, %r7
	algr	%r1, %r8
	stg	%r1, 368(%r15)                  # 8-byte Folded Spill
	lgr	%r1, %r9
	alcgr	%r7, %r0
	srag	%r0, %r7, 63
	slg	%r1, 16(%r4)
	stg	%r5, 344(%r15)                  # 8-byte Folded Spill
	slbgr	%r6, %r6
	algr	%r1, %r7
	stg	%r1, 360(%r15)                  # 8-byte Folded Spill
	lgr	%r1, %r5
	alcgr	%r6, %r0
	srag	%r0, %r6, 63
	slg	%r1, 24(%r4)
	lghi	%r5, 0
	slbgr	%r3, %r3
	algr	%r6, %r1
	stg	%r14, 352(%r15)                 # 8-byte Folded Spill
	stg	%r13, 336(%r15)                 # 8-byte Folded Spill
	alcgr	%r3, %r0
	srag	%r1, %r3, 63
	lgr	%r0, %r13
	slg	%r0, 32(%r4)
	slbgr	%r5, %r5
	algr	%r0, %r3
	lgr	%r7, %r9
	stg	%r12, 200(%r15)                 # 8-byte Folded Spill
	alcgr	%r5, %r1
	srag	%r3, %r5, 63
	lgr	%r1, %r14
	slg	%r1, 40(%r4)
	lghi	%r14, 0
	slbgr	%r14, %r14
	algrk	%r8, %r1, %r5
	lg	%r1, 168(%r15)                  # 8-byte Folded Reload
	lghi	%r5, 0
	alcgr	%r14, %r3
	srag	%r13, %r14, 63
	lgr	%r3, %r12
	slg	%r3, 48(%r4)
	slbgr	%r5, %r5
	algrk	%r9, %r3, %r14
	lg	%r3, 160(%r15)                  # 8-byte Folded Reload
	lghi	%r14, 0
	alcgr	%r5, %r13
	srag	%r12, %r5, 63
	lgr	%r13, %r3
	slg	%r13, 56(%r4)
	slbgr	%r14, %r14
	algr	%r5, %r13
	alcgr	%r14, %r12
	srag	%r13, %r14, 63
	lgr	%r12, %r1
	slg	%r12, 64(%r4)
	lghi	%r4, 0
	slbgr	%r4, %r4
	algr	%r14, %r12
	lg	%r12, 360(%r15)                 # 8-byte Folded Reload
	alcgr	%r4, %r13
	lg	%r13, 376(%r15)                 # 8-byte Folded Reload
	#APP
	#NO_APP
	xgr	%r10, %r13
	ngr	%r10, %r4
	xgr	%r10, %r13
	lg	%r13, 368(%r15)                 # 8-byte Folded Reload
	xgr	%r11, %r13
	ngr	%r11, %r4
	xgr	%r11, %r13
	xgrk	%r13, %r7, %r12
	ngr	%r13, %r4
	xgr	%r13, %r12
	stg	%r13, 16(%r2)
	lg	%r13, 344(%r15)                 # 8-byte Folded Reload
	xgr	%r13, %r6
	ngr	%r13, %r4
	xgr	%r13, %r6
	stg	%r13, 24(%r2)
	lg	%r13, 336(%r15)                 # 8-byte Folded Reload
	xgr	%r13, %r0
	ngr	%r13, %r4
	xgr	%r0, %r13
	stg	%r0, 32(%r2)
	lg	%r0, 352(%r15)                  # 8-byte Folded Reload
	xgr	%r0, %r8
	ngr	%r0, %r4
	xgr	%r0, %r8
	stg	%r0, 40(%r2)
	lg	%r0, 200(%r15)                  # 8-byte Folded Reload
	xgr	%r0, %r9
	ngr	%r0, %r4
	xgr	%r0, %r9
	stg	%r0, 48(%r2)
	xgrk	%r0, %r3, %r5
	ngr	%r0, %r4
	xgr	%r0, %r5
	stg	%r0, 56(%r2)
	xgrk	%r0, %r1, %r14
	ngr	%r0, %r4
	xgr	%r0, %r14
	stg	%r10, 0(%r2)
	stg	%r11, 8(%r2)
	stg	%r0, 64(%r2)
	lmg	%r6, %r15, 432(%r15)
	br	%r14
.Lfunc_end5:
	.size	fastp_mul, .Lfunc_end5-fastp_mul
                                        # -- End function
	.hidden	fastp_inverse                   # -- Begin function fastp_inverse
	.globl	fastp_inverse
	.p2align	4
	.type	fastp_inverse,@function
fastp_inverse:                          # @fastp_inverse
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	aghi	%r15, -728
	lg	%r13, 8(%r3)
	lg	%r1, 0(%r3)
	sllg	%r12, %r13, 4
	llihf	%r14, 1431655765
	oilf	%r14, 1431655765
	rosbg	%r12, %r1, 60, 63, 4
	#APP
	#NO_APP
	lgr	%r0, %r14
	lgr	%r8, %r14
	stg	%r2, 472(%r15)                  # 8-byte Folded Spill
	rxsbg	%r0, %r1, 4, 63, 0
	lgr	%r1, %r14
	stg	%r0, 184(%r15)
	lgr	%r0, %r14
	rxsbg	%r1, %r12, 4, 63, 0
	lg	%r12, 16(%r3)
	sllg	%r11, %r12, 8
	stg	%r1, 192(%r15)
	rosbg	%r11, %r13, 56, 63, 8
	lg	%r1, 48(%r3)
	lgr	%r13, %r14
	sllg	%r2, %r1, 24
	rxsbg	%r13, %r11, 4, 63, 0
	lg	%r11, 24(%r3)
	sllg	%r10, %r11, 12
	stg	%r13, 200(%r15)
	rosbg	%r10, %r12, 52, 63, 12
	lgr	%r12, %r14
	stg	%r14, 328(%r15)
	stg	%r14, 336(%r15)
	rxsbg	%r12, %r10, 4, 63, 0
	lg	%r10, 32(%r3)
	sllg	%r9, %r10, 16
	stg	%r12, 208(%r15)
	rosbg	%r9, %r11, 48, 63, 16
	rxsbg	%r8, %r9, 4, 63, 0
	lg	%r9, 40(%r3)
	lgr	%r12, %r14
	sllg	%r11, %r9, 20
	rosbg	%r2, %r9, 40, 63, 24
	rxsbg	%r12, %r2, 4, 63, 0
	rosbg	%r11, %r10, 44, 63, 20
	rxsbg	%r0, %r11, 4, 63, 0
	lg	%r2, 56(%r3)
	sllg	%r13, %r2, 28
	stg	%r0, 224(%r15)
	rosbg	%r13, %r1, 36, 63, 28
	lgr	%r0, %r14
	srlg	%r1, %r2, 32
	stg	%r8, 216(%r15)
	rxsbg	%r0, %r13, 4, 63, 0
	stg	%r0, 240(%r15)
	lg	%r0, 64(%r3)
	sllg	%r0, %r0, 32
	lr	%r0, %r1
	lgr	%r1, %r14
	stg	%r12, 232(%r15)
	rxsbg	%r1, %r0, 4, 63, 0
	lgr	%r0, %r14
	xg	%r0, 160(%r4)
	stg	%r0, 400(%r15)
	lgr	%r0, %r14
	xg	%r0, 240(%r4)
	stg	%r0, 256(%r15)
	lgr	%r0, %r14
	xg	%r0, 168(%r4)
	stg	%r0, 408(%r15)
	lgr	%r0, %r14
	xg	%r0, 248(%r4)
	stg	%r0, 264(%r15)
	lgr	%r0, %r14
	xg	%r0, 176(%r4)
	stg	%r0, 416(%r15)
	lgr	%r0, %r14
	xg	%r0, 256(%r4)
	stg	%r0, 272(%r15)
	lgr	%r0, %r14
	xg	%r0, 184(%r4)
	stg	%r0, 424(%r15)
	lgr	%r0, %r14
	xg	%r0, 264(%r4)
	stg	%r0, 280(%r15)
	lgr	%r0, %r14
	xg	%r0, 192(%r4)
	stg	%r0, 432(%r15)
	lgr	%r0, %r14
	xg	%r0, 272(%r4)
	stg	%r0, 288(%r15)
	lgr	%r0, %r14
	xg	%r0, 200(%r4)
	stg	%r0, 440(%r15)
	lgr	%r0, %r14
	xg	%r0, 280(%r4)
	stg	%r0, 296(%r15)
	lgr	%r0, %r14
	xg	%r0, 208(%r4)
	stg	%r0, 448(%r15)
	lgr	%r0, %r14
	xg	%r0, 288(%r4)
	stg	%r0, 304(%r15)
	lgr	%r0, %r14
	xg	%r0, 216(%r4)
	stg	%r0, 456(%r15)
	lgr	%r0, %r14
	xg	%r0, 296(%r4)
	stg	%r0, 312(%r15)
	lgr	%r0, %r14
	xg	%r0, 224(%r4)
	stg	%r0, 464(%r15)
	lgr	%r0, %r14
	xg	%r0, 304(%r4)
	stg	%r0, 320(%r15)
	lgfr	%r0, %r5
	stg	%r1, 248(%r15)
	stg	%r14, 344(%r15)
	stg	%r14, 352(%r15)
	stg	%r14, 360(%r15)
	stg	%r14, 368(%r15)
	stg	%r14, 376(%r15)
	stg	%r14, 384(%r15)
	stg	%r14, 392(%r15)
	stg	%r6, 544(%r15)                  # 8-byte Folded Spill
	stg	%r5, 552(%r15)                  # 8-byte Folded Spill
	stg	%r0, 480(%r15)                  # 8-byte Folded Spill
	stg	%r14, 704(%r15)                 # 8-byte Folded Spill
	stg	%r4, 568(%r15)                  # 8-byte Folded Spill
	cije	%r6, 0, .LBB6_32
# %bb.1:
	mvc	168(8,%r15), 888(%r15)
	lg	%r0, 480(%r15)                  # 8-byte Folded Reload
	sllg	%r1, %r0, 3
	lg	%r0, 552(%r15)                  # 8-byte Folded Reload
	la	%r2, 392(%r1,%r15)
	stg	%r2, 520(%r15)                  # 8-byte Folded Spill
	la	%r2, 176(%r1,%r15)
	stg	%r2, 512(%r15)                  # 8-byte Folded Spill
	la	%r2, 320(%r1,%r15)
	la	%r1, 248(%r1,%r15)
	stg	%r1, 496(%r15)                  # 8-byte Folded Spill
	llgfr	%r1, %r0
	stg	%r2, 504(%r15)                  # 8-byte Folded Spill
	lay	%r1, -1(%r1)
	risbg	%r2, %r0, 62, 191, 0
	risbg	%r0, %r0, 32, 189, 0
	stg	%r0, 488(%r15)                  # 8-byte Folded Spill
	risbg	%r0, %r1, 0, 190, 0
	lcgr	%r5, %r0
	stg	%r2, 160(%r15)                  # 8-byte Folded Spill
	stg	%r1, 176(%r15)                  # 8-byte Folded Spill
	lghi	%r6, -1
	stg	%r5, 560(%r15)                  # 8-byte Folded Spill
	j	.LBB6_4
.LBB6_2:                                #   in Loop: Header=BB6_4 Depth=1
	cgije	%r1, 0, .LBB6_32
.LBB6_3:                                #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 544(%r15)                  # 8-byte Folded Reload
	cije	%r0, 0, .LBB6_32
.LBB6_4:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB6_5 Depth 2
                                        #     Child Loop BB6_7 Depth 2
                                        #     Child Loop BB6_15 Depth 2
                                        #     Child Loop BB6_23 Depth 2
                                        #     Child Loop BB6_28 Depth 2
                                        #     Child Loop BB6_31 Depth 2
	lgr	%r9, %r14
	xg	%r9, 184(%r15)
	lgr	%r4, %r14
	xg	%r4, 400(%r15)
	risbg	%r2, %r9, 34, 191, 0
	lgr	%r0, %r2
	risbg	%r5, %r4, 34, 191, 0
	risbg	%r1, %r4, 35, 191, 63
	oihh	%r0, 8192
	lhi	%r13, 30
.LBB6_5:                                #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	risbg	%r11, %r0, 63, 191, 0
	srag	%r12, %r6, 63
	#APP
	#NO_APP
	lcgr	%r11, %r11
	#APP
	#NO_APP
	ngrk	%r10, %r11, %r12
	xgr	%r12, %r1
	srag	%r0, %r0, 1
	ngr	%r12, %r11
	sgr	%r0, %r12
	ngrk	%r12, %r0, %r10
	xgrk	%r3, %r10, %r6
	sgr	%r1, %r12
	aghik	%r6, %r3, -1
	brct	%r13, .LBB6_5
# %bb.6:                                #   in Loop: Header=BB6_4 Depth=1
	lgr	%r13, %r5
	mghi	%r13, 3
	xilf	%r13, 2
	lgr	%r12, %r13
	msgr	%r12, %r5
	lghi	%r11, 2
	sgrk	%r12, %r11, %r12
	msgr	%r12, %r13
	lgr	%r13, %r12
	msgr	%r13, %r5
	sgrk	%r13, %r11, %r13
	msgr	%r13, %r12
	msgr	%r5, %r13
	sllg	%r10, %r1, 31
	agfi	%r1, 536870912
	srag	%r3, %r1, 30
	sllg	%r1, %r0, 30
	agfi	%r0, 1073741824
	sgr	%r11, %r5
	srag	%r12, %r0, 31
	lgr	%r0, %r3
	msgr	%r0, %r2
	msgr	%r11, %r13
	msgr	%r2, %r12
	oilh	%r10, 16384
	sgr	%r10, %r0
	sllg	%r0, %r11, 32
	msgr	%r10, %r0
	sgr	%r1, %r2
	msgr	%r1, %r0
	srag	%r13, %r10, 32
	srag	%r11, %r1, 32
	lgr	%r0, %r13
	lgr	%r1, %r3
	msgr	%r0, %r4
	msgr	%r1, %r9
	agr	%r0, %r1
	lgr	%r1, %r11
	lgr	%r2, %r12
	msgr	%r1, %r4
	msgr	%r2, %r9
	agr	%r1, %r2
	risbg	%r2, %r1, 34, 191, 34
	risbg	%r10, %r0, 34, 191, 34
	risbg	%r1, %r0, 35, 191, 33
	lgr	%r0, %r2
	stg	%r9, 712(%r15)                  # 8-byte Folded Spill
	oihh	%r0, 8192
	lhi	%r9, 30
	stg	%r3, 696(%r15)                  # 8-byte Folded Spill
.LBB6_7:                                #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	risbg	%r7, %r0, 63, 191, 0
	srag	%r8, %r6, 63
	#APP
	#NO_APP
	lcgr	%r7, %r7
	#APP
	#NO_APP
	ngrk	%r5, %r7, %r8
	xgr	%r8, %r1
	srag	%r0, %r0, 1
	ngr	%r8, %r7
	sgr	%r0, %r8
	ngrk	%r8, %r0, %r5
	xgrk	%r3, %r5, %r6
	sgr	%r1, %r8
	aghik	%r6, %r3, -1
	brct	%r9, .LBB6_7
# %bb.8:                                #   in Loop: Header=BB6_4 Depth=1
	lg	%r3, 544(%r15)                  # 8-byte Folded Reload
	ahi	%r3, -1
	stg	%r3, 544(%r15)                  # 8-byte Folded Spill
	lg	%r3, 552(%r15)                  # 8-byte Folded Reload
	stg	%r6, 536(%r15)                  # 8-byte Folded Spill
	cijle	%r3, 0, .LBB6_12
# %bb.9:                                #   in Loop: Header=BB6_4 Depth=1
	lgr	%r5, %r10
	mghi	%r5, 3
	xilf	%r5, 2
	lgr	%r9, %r5
	msgr	%r9, %r10
	lghi	%r8, 2
	sgrk	%r9, %r8, %r9
	msgr	%r9, %r5
	lgr	%r5, %r9
	msgr	%r5, %r10
	sgrk	%r5, %r8, %r5
	msgr	%r5, %r9
	msgr	%r10, %r5
	sllg	%r9, %r1, 31
	agfi	%r1, 536870912
	srag	%r1, %r1, 30
	sgrk	%r10, %r8, %r10
	lgr	%r7, %r1
	msgr	%r7, %r2
	msgr	%r10, %r5
	sllg	%r8, %r0, 30
	agfi	%r0, 1073741824
	oilh	%r9, 16384
	srag	%r0, %r0, 31
	sgr	%r9, %r7
	sllg	%r5, %r10, 32
	msgr	%r9, %r5
	msgr	%r2, %r0
	srag	%r10, %r9, 32
	sgr	%r8, %r2
	msgr	%r8, %r5
	lgr	%r5, %r10
	lgr	%r9, %r1
	msgr	%r5, %r13
	msgr	%r9, %r11
	agr	%r9, %r5
	lg	%r5, 696(%r15)                  # 8-byte Folded Reload
	srag	%r2, %r8, 32
	msgr	%r13, %r2
	msgr	%r11, %r0
	msgr	%r2, %r5
	msgr	%r0, %r12
	msgr	%r10, %r5
	lg	%r5, 712(%r15)                  # 8-byte Folded Reload
	msgr	%r1, %r12
	agr	%r0, %r2
	agrk	%r3, %r10, %r1
	agr	%r13, %r11
	stg	%r0, 680(%r15)                  # 8-byte Folded Spill
	lgr	%r1, %r4
	stg	%r13, 688(%r15)                 # 8-byte Folded Spill
	srag	%r2, %r4, 63
	srag	%r13, %r9, 63
	lgr	%r10, %r0
	lgr	%r11, %r1
	stg	%r2, 648(%r15)                  # 8-byte Folded Spill
	ngr	%r2, %r9
	mlgr	%r10, %r9
	stg	%r9, 696(%r15)                  # 8-byte Folded Spill
	stg	%r13, 672(%r15)                 # 8-byte Folded Spill
	ngr	%r13, %r4
	srag	%r9, %r5, 63
	srag	%r12, %r3, 63
	agr	%r2, %r13
	ngrk	%r13, %r9, %r3
	stg	%r12, 656(%r15)                 # 8-byte Folded Spill
	ngr	%r12, %r5
	lgr	%r7, %r5
	agrk	%r8, %r12, %r13
	lgr	%r12, %r6
	lgr	%r13, %r7
	stg	%r3, 664(%r15)                  # 8-byte Folded Spill
	sgrk	%r2, %r10, %r2
	mlgr	%r12, %r3
	lg	%r3, 688(%r15)                  # 8-byte Folded Reload
	sgrk	%r8, %r12, %r8
	algr	%r13, %r11
	alcgr	%r2, %r8
	mlgr	%r0, %r3
	lg	%r12, 680(%r15)                 # 8-byte Folded Reload
	lg	%r10, 648(%r15)                 # 8-byte Folded Reload
	srag	%r11, %r3, 63
	mlgr	%r6, %r12
	ngr	%r10, %r3
	lg	%r3, 552(%r15)                  # 8-byte Folded Reload
	ngr	%r4, %r11
	agr	%r4, %r10
	srag	%r10, %r12, 63
	ngr	%r9, %r12
	ngr	%r5, %r10
	agr	%r5, %r9
	sgrk	%r4, %r0, %r4
	sgrk	%r5, %r6, %r5
	algr	%r1, %r7
	srlg	%r8, %r13, 60
	alcgr	%r4, %r5
	rosbg	%r8, %r2, 0, 59, 4
	srlg	%r5, %r1, 60
	lg	%r1, 568(%r15)                  # 8-byte Folded Reload
	lg	%r0, 72(%r1)
	rosbg	%r5, %r4, 0, 59, 4
	stg	%r10, 648(%r15)                 # 8-byte Folded Spill
	stg	%r11, 640(%r15)                 # 8-byte Folded Spill
	stg	%r0, 528(%r15)                  # 8-byte Folded Spill
	cije	%r3, 1, .LBB6_13
# %bb.10:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r0, 1
	cijlh	%r3, 2, .LBB6_14
# %bb.11:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r10, 696(%r15)                 # 8-byte Folded Reload
	j	.LBB6_16
.LBB6_12:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 520(%r15)                  # 8-byte Folded Reload
	stg	%r14, 0(%r1)
	lg	%r1, 512(%r15)                  # 8-byte Folded Reload
	stg	%r14, 0(%r1)
	j	.LBB6_21
.LBB6_13:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 520(%r15)                  # 8-byte Folded Reload
	lg	%r10, 696(%r15)                 # 8-byte Folded Reload
	lg	%r4, 672(%r15)                  # 8-byte Folded Reload
	xgr	%r8, %r14
	stg	%r8, 0(%r1)
	lg	%r1, 512(%r15)                  # 8-byte Folded Reload
	xgrk	%r6, %r14, %r5
	stg	%r6, 0(%r1)
	j	.LBB6_19
.LBB6_14:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r10, 696(%r15)                 # 8-byte Folded Reload
	lghi	%r1, 1
	lghi	%r3, 0
.LBB6_15:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r13, %r14
	xg	%r13, 408(%r3,%r15)
	lg	%r0, 672(%r15)                  # 8-byte Folded Reload
	srag	%r6, %r13, 63
	ngr	%r0, %r13
	ngrk	%r11, %r6, %r10
	agr	%r0, %r11
	lgr	%r10, %r12
	lgr	%r11, %r13
	mlg	%r10, 696(%r15)                 # 8-byte Folded Reload
	stg	%r3, 712(%r15)                  # 8-byte Folded Spill
	stg	%r1, 624(%r15)                  # 8-byte Folded Spill
	lg	%r1, 712(%r15)                  # 8-byte Folded Reload
	lgr	%r3, %r14
	xg	%r3, 192(%r1,%r15)
	lg	%r4, 664(%r15)                  # 8-byte Folded Reload
	sgrk	%r9, %r10, %r0
	lg	%r0, 656(%r15)                  # 8-byte Folded Reload
	srag	%r7, %r3, 63
	ngr	%r0, %r3
	ngrk	%r14, %r7, %r4
	agr	%r14, %r0
	lgr	%r0, %r2
	lgr	%r1, %r3
	mlgr	%r0, %r4
	sgrk	%r4, %r0, %r14
	srag	%r14, %r8, 63
	algr	%r11, %r8
	alcgr	%r9, %r14
	algrk	%r14, %r11, %r1
	lg	%r0, 640(%r15)                  # 8-byte Folded Reload
	lg	%r1, 688(%r15)                  # 8-byte Folded Reload
	alcgr	%r9, %r4
	ngr	%r0, %r13
	mlgr	%r12, %r1
	ngr	%r1, %r6
	lg	%r6, 664(%r15)                  # 8-byte Folded Reload
	agr	%r0, %r1
	lg	%r1, 680(%r15)                  # 8-byte Folded Reload
	sgrk	%r4, %r12, %r0
	lg	%r0, 648(%r15)                  # 8-byte Folded Reload
	ngr	%r0, %r3
	ngr	%r7, %r1
	agr	%r0, %r7
	mlgr	%r2, %r1
	sgrk	%r0, %r2, %r0
	srag	%r1, %r5, 63
	algr	%r13, %r5
	alcgr	%r4, %r1
	lg	%r1, 712(%r15)                  # 8-byte Folded Reload
	algr	%r3, %r13
	lg	%r2, 672(%r15)                  # 8-byte Folded Reload
	alcgr	%r4, %r0
	lg	%r0, 704(%r15)                  # 8-byte Folded Reload
	stg	%r4, 600(%r15)                  # 8-byte Folded Spill
	stg	%r3, 592(%r15)                  # 8-byte Folded Spill
	rxsbg	%r0, %r14, 4, 63, 0
	stg	%r0, 608(%r15)                  # 8-byte Folded Spill
	lg	%r0, 704(%r15)                  # 8-byte Folded Reload
	rxsbg	%r0, %r3, 4, 63, 0
	stg	%r0, 616(%r15)                  # 8-byte Folded Spill
	lg	%r0, 704(%r15)                  # 8-byte Folded Reload
	lgr	%r5, %r0
	lg	%r0, 704(%r15)                  # 8-byte Folded Reload
	xg	%r5, 416(%r1,%r15)
	sllg	%r3, %r9, 4
	srag	%r7, %r3, 63
	lgr	%r11, %r0
	srag	%r0, %r5, 63
	rosbg	%r3, %r14, 60, 63, 4
	lg	%r14, 696(%r15)                 # 8-byte Folded Reload
	ngr	%r2, %r5
	ngr	%r14, %r0
	agrk	%r9, %r2, %r14
	lg	%r2, 712(%r15)                  # 8-byte Folded Reload
	lg	%r14, 656(%r15)                 # 8-byte Folded Reload
	stg	%r0, 576(%r15)                  # 8-byte Folded Spill
	lgr	%r0, %r4
	lgr	%r1, %r5
	mlg	%r0, 696(%r15)                  # 8-byte Folded Reload
	xg	%r11, 200(%r2,%r15)
	lgr	%r12, %r10
	lgr	%r13, %r11
	mlgr	%r12, %r6
	srag	%r8, %r11, 63
	ngr	%r14, %r11
	ngrk	%r2, %r8, %r6
	agr	%r2, %r14
	sgrk	%r9, %r0, %r9
	sgrk	%r2, %r12, %r2
	algrk	%r0, %r1, %r3
	lg	%r1, 640(%r15)                  # 8-byte Folded Reload
	lg	%r3, 600(%r15)                  # 8-byte Folded Reload
	alcgr	%r9, %r7
	algr	%r0, %r13
	lg	%r13, 688(%r15)                 # 8-byte Folded Reload
	lg	%r12, 680(%r15)                 # 8-byte Folded Reload
	alcgr	%r9, %r2
	lg	%r2, 576(%r15)                  # 8-byte Folded Reload
	ngr	%r1, %r5
	ngr	%r2, %r13
	mlgr	%r4, %r13
	agr	%r1, %r2
	lg	%r2, 648(%r15)                  # 8-byte Folded Reload
	ngr	%r2, %r11
	mlgr	%r10, %r12
	ngr	%r8, %r12
	agr	%r2, %r8
	lg	%r8, 592(%r15)                  # 8-byte Folded Reload
	sllg	%r3, %r3, 4
	srag	%r14, %r3, 63
	sgrk	%r1, %r4, %r1
	rosbg	%r3, %r8, 60, 63, 4
	sgrk	%r2, %r10, %r2
	algr	%r3, %r5
	srlg	%r8, %r0, 60
	alcgr	%r1, %r14
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	algr	%r3, %r11
	lg	%r10, 696(%r15)                 # 8-byte Folded Reload
	alcgr	%r1, %r2
	rosbg	%r8, %r9, 0, 59, 4
	lg	%r2, 712(%r15)                  # 8-byte Folded Reload
	srlg	%r5, %r3, 60
	rosbg	%r5, %r1, 0, 59, 4
	lg	%r1, 608(%r15)                  # 8-byte Folded Reload
	stg	%r1, 400(%r2,%r15)
	lg	%r2, 712(%r15)                  # 8-byte Folded Reload
	lgr	%r1, %r14
	rxsbg	%r1, %r0, 4, 63, 0
	lg	%r0, 616(%r15)                  # 8-byte Folded Reload
	stg	%r0, 184(%r2,%r15)
	lg	%r2, 712(%r15)                  # 8-byte Folded Reload
	lgr	%r0, %r14
	stg	%r1, 408(%r2,%r15)
	lg	%r2, 624(%r15)                  # 8-byte Folded Reload
	rxsbg	%r0, %r3, 4, 63, 0
	lg	%r3, 712(%r15)                  # 8-byte Folded Reload
	lg	%r1, 560(%r15)                  # 8-byte Folded Reload
	stg	%r0, 192(%r3,%r15)
	la	%r0, 2(%r2)
	la	%r1, 2(%r2,%r1)
	la	%r3, 16(%r3)
	cghi	%r1, 1
	lgr	%r1, %r0
	jlh	.LBB6_15
.LBB6_16:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 176(%r15)                  # 8-byte Folded Reload
	tmll	%r1, 1
	je	.LBB6_18
# %bb.17:                               #   in Loop: Header=BB6_4 Depth=1
	sllg	%r1, %r0, 3
	lgr	%r13, %r14
	xg	%r13, 400(%r1,%r15)
	lg	%r0, 672(%r15)                  # 8-byte Folded Reload
	srag	%r11, %r13, 63
	stg	%r1, 712(%r15)                  # 8-byte Folded Spill
	lgr	%r3, %r14
	xg	%r3, 184(%r1,%r15)
	ngr	%r0, %r13
	ngrk	%r1, %r11, %r10
	agrk	%r4, %r0, %r1
	lgr	%r0, %r12
	lgr	%r1, %r13
	lg	%r7, 656(%r15)                  # 8-byte Folded Reload
	lg	%r14, 664(%r15)                 # 8-byte Folded Reload
	mlgr	%r0, %r10
	srag	%r10, %r3, 63
	sgrk	%r9, %r0, %r4
	ngr	%r7, %r3
	ngrk	%r4, %r10, %r14
	agr	%r4, %r7
	lgr	%r6, %r2
	lgr	%r7, %r3
	mlgr	%r6, %r14
	sgrk	%r4, %r6, %r4
	srag	%r14, %r8, 63
	algr	%r1, %r8
	alcgr	%r9, %r14
	lg	%r0, 640(%r15)                  # 8-byte Folded Reload
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	algr	%r7, %r1
	alcgr	%r9, %r4
	lg	%r1, 688(%r15)                  # 8-byte Folded Reload
	ngr	%r0, %r13
	ngr	%r11, %r1
	mlgr	%r12, %r1
	lg	%r1, 680(%r15)                  # 8-byte Folded Reload
	agr	%r0, %r11
	sgrk	%r11, %r12, %r0
	lg	%r0, 648(%r15)                  # 8-byte Folded Reload
	ngr	%r0, %r3
	ngr	%r10, %r1
	mlgr	%r2, %r1
	agr	%r0, %r10
	lg	%r10, 696(%r15)                 # 8-byte Folded Reload
	sgrk	%r0, %r2, %r0
	srag	%r1, %r5, 63
	algr	%r5, %r13
	srlg	%r8, %r7, 60
	alcgr	%r11, %r1
	algr	%r3, %r5
	lg	%r2, 712(%r15)                  # 8-byte Folded Reload
	lgr	%r1, %r14
	alcgr	%r11, %r0
	rosbg	%r8, %r9, 0, 59, 4
	rxsbg	%r1, %r3, 4, 63, 0
	lgr	%r0, %r14
	srlg	%r5, %r3, 60
	stg	%r1, 176(%r2,%r15)
	rxsbg	%r0, %r7, 4, 63, 0
	rosbg	%r5, %r11, 0, 59, 4
	stg	%r0, 392(%r2,%r15)
.LBB6_18:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 520(%r15)                  # 8-byte Folded Reload
	xgr	%r8, %r14
	stg	%r8, 0(%r1)
	lg	%r1, 512(%r15)                  # 8-byte Folded Reload
	lg	%r3, 552(%r15)                  # 8-byte Folded Reload
	lg	%r4, 672(%r15)                  # 8-byte Folded Reload
	lg	%r11, 640(%r15)                 # 8-byte Folded Reload
	xgr	%r5, %r14
	stg	%r5, 0(%r1)
	cijle	%r3, 0, .LBB6_21
.LBB6_19:                               #   in Loop: Header=BB6_4 Depth=1
	lgr	%r13, %r14
	xg	%r13, 328(%r15)
	lgr	%r0, %r12
	lgr	%r1, %r13
	ngr	%r4, %r13
	srag	%r3, %r13, 63
	mlgr	%r0, %r10
	ngr	%r11, %r13
	lgr	%r9, %r14
	xg	%r9, 256(%r15)
	mlg	%r12, 688(%r15)                 # 8-byte Folded Reload
	stg	%r11, 608(%r15)                 # 8-byte Folded Spill
	lg	%r11, 664(%r15)                 # 8-byte Folded Reload
	lg	%r14, 680(%r15)                 # 8-byte Folded Reload
	lgr	%r6, %r8
	lg	%r5, 648(%r15)                  # 8-byte Folded Reload
	lgr	%r7, %r9
	mlgr	%r6, %r11
	stg	%r12, 712(%r15)                 # 16-byte Folded Spill
	stg	%r13, 720(%r15)                 # 16-byte Folded Spill
	lgr	%r12, %r8
	lgr	%r13, %r9
	stg	%r3, 616(%r15)                  # 8-byte Folded Spill
	lg	%r3, 656(%r15)                  # 8-byte Folded Reload
	mlgr	%r12, %r14
	ngr	%r3, %r9
	stg	%r3, 600(%r15)                  # 8-byte Folded Spill
	lgr	%r2, %r0
	lgr	%r3, %r1
	stg	%r0, 576(%r15)                  # 16-byte Folded Spill
	stg	%r1, 584(%r15)                  # 16-byte Folded Spill
	lg	%r1, 720(%r15)                  # 16-byte Folded Reload
	lg	%r0, 712(%r15)                  # 16-byte Folded Reload
	stg	%r4, 624(%r15)                  # 8-byte Folded Spill
	lgr	%r4, %r10
	srag	%r10, %r9, 63
	ngr	%r5, %r9
	lg	%r9, 528(%r15)                  # 8-byte Folded Reload
	la	%r8, 0(%r3,%r7)
	lg	%r2, 616(%r15)                  # 8-byte Folded Reload
	lg	%r3, 600(%r15)                  # 8-byte Folded Reload
	stg	%r5, 592(%r15)                  # 8-byte Folded Spill
	la	%r5, 0(%r1,%r13)
	msgr	%r5, %r9
	msgr	%r8, %r9
	lg	%r9, 592(%r15)                  # 8-byte Folded Reload
	ngr	%r4, %r2
	ng	%r2, 688(%r15)                  # 8-byte Folded Reload
	ag	%r4, 624(%r15)                  # 8-byte Folded Reload
	ngr	%r11, %r10
	ag	%r2, 608(%r15)                  # 8-byte Folded Reload
	ngr	%r10, %r14
	agr	%r3, %r11
	lg	%r11, 584(%r15)                 # 16-byte Folded Reload
	agr	%r9, %r10
	lg	%r10, 576(%r15)                 # 16-byte Folded Reload
	nihh	%r5, 4095
	nihh	%r8, 4095
	sgrk	%r4, %r10, %r4
	sgrk	%r3, %r6, %r3
	sgrk	%r2, %r0, %r2
	sgrk	%r9, %r12, %r9
	algr	%r7, %r11
	lgr	%r14, %r8
	alcgr	%r4, %r3
	lg	%r3, 568(%r15)                  # 8-byte Folded Reload
	lg	%r1, 80(%r3)
	lgr	%r10, %r0
	lgr	%r11, %r1
	mlgr	%r10, %r8
	mlgr	%r0, %r5
	algr	%r7, %r11
	alcgr	%r4, %r10
	lg	%r11, 720(%r15)                 # 16-byte Folded Reload
	lg	%r10, 712(%r15)                 # 16-byte Folded Reload
	algr	%r13, %r11
	alcgr	%r2, %r9
	algr	%r13, %r1
	srlg	%r11, %r7, 60
	srlg	%r8, %r13, 60
	alcgr	%r2, %r0
	rosbg	%r11, %r4, 0, 59, 4
	rosbg	%r8, %r2, 0, 59, 4
	lg	%r0, 552(%r15)                  # 8-byte Folded Reload
	cijlh	%r0, 1, .LBB6_22
# %bb.20:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r2, 704(%r15)                  # 8-byte Folded Reload
	lg	%r1, 504(%r15)                  # 8-byte Folded Reload
	lg	%r0, 168(%r15)                  # 8-byte Folded Reload
	lg	%r6, 536(%r15)                  # 8-byte Folded Reload
	xgr	%r11, %r2
	stg	%r11, 0(%r1)
	lg	%r1, 496(%r15)                  # 8-byte Folded Reload
	xgr	%r8, %r2
	lgr	%r14, %r2
	stg	%r8, 0(%r1)
	cijlh	%r0, 0, .LBB6_26
	j	.LBB6_3
.LBB6_21:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r8, 0
	lghi	%r11, 0
	j	.LBB6_24
.LBB6_22:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 176(%r15)                  # 8-byte Folded Reload
	stg	%r14, 600(%r15)                 # 8-byte Folded Spill
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	lghi	%r10, 0
	stg	%r5, 592(%r15)                  # 8-byte Folded Spill
.LBB6_23:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r13, %r14
	xg	%r13, 336(%r10,%r15)
	lg	%r5, 696(%r15)                  # 8-byte Folded Reload
	lgr	%r6, %r12
	lgr	%r7, %r13
	lg	%r2, 672(%r15)                  # 8-byte Folded Reload
	mlgr	%r6, %r5
	srag	%r3, %r13, 63
	stg	%r0, 712(%r15)                  # 8-byte Folded Spill
	lgr	%r1, %r14
	xg	%r1, 264(%r10,%r15)
	ngr	%r2, %r13
	ngrk	%r4, %r3, %r5
	agr	%r2, %r4
	stg	%r6, 624(%r15)                  # 16-byte Folded Spill
	stg	%r7, 632(%r15)                  # 16-byte Folded Spill
	sgrk	%r9, %r6, %r2
	lg	%r2, 656(%r15)                  # 8-byte Folded Reload
	lg	%r7, 664(%r15)                  # 8-byte Folded Reload
	lg	%r6, 624(%r15)                  # 16-byte Folded Reload
	srag	%r14, %r1, 63
	ngr	%r2, %r1
	ngrk	%r4, %r14, %r7
	agr	%r2, %r4
	lgr	%r4, %r0
	lgr	%r5, %r1
	mlgr	%r4, %r7
	lg	%r7, 688(%r15)                  # 8-byte Folded Reload
	sgrk	%r2, %r4, %r2
	stg	%r2, 616(%r15)                  # 8-byte Folded Spill
	lg	%r2, 640(%r15)                  # 8-byte Folded Reload
	ngr	%r2, %r13
	ngr	%r3, %r7
	mlgr	%r12, %r7
	lg	%r7, 680(%r15)                  # 8-byte Folded Reload
	agr	%r2, %r3
	lg	%r3, 648(%r15)                  # 8-byte Folded Reload
	ngr	%r3, %r1
	ngr	%r14, %r7
	agr	%r3, %r14
	mlgr	%r0, %r7
	lg	%r7, 632(%r15)                  # 16-byte Folded Reload
	sgrk	%r3, %r0, %r3
	srag	%r14, %r11, 63
	sgrk	%r2, %r12, %r2
	stg	%r3, 608(%r15)                  # 8-byte Folded Spill
	srag	%r3, %r8, 63
	algr	%r11, %r7
	alcgr	%r9, %r14
	algr	%r11, %r5
	lg	%r4, 568(%r15)                  # 8-byte Folded Reload
	lg	%r7, 88(%r10,%r4)
	alcg	%r9, 616(%r15)                  # 8-byte Folded Reload
	lgr	%r4, %r6
	lgr	%r5, %r7
	mlg	%r4, 600(%r15)                  # 8-byte Folded Reload
	mlg	%r6, 592(%r15)                  # 8-byte Folded Reload
	algrk	%r14, %r11, %r5
	srlg	%r11, %r14, 60
	alcgr	%r9, %r4
	algr	%r13, %r8
	alcgr	%r2, %r3
	algr	%r1, %r13
	lg	%r0, 704(%r15)                  # 8-byte Folded Reload
	alcg	%r2, 608(%r15)                  # 8-byte Folded Reload
	algr	%r1, %r7
	srlg	%r8, %r1, 60
	alcgr	%r2, %r6
	rxsbg	%r0, %r14, 4, 63, 0
	rosbg	%r8, %r2, 0, 59, 4
	rosbg	%r11, %r9, 0, 59, 4
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	lgr	%r2, %r14
	stg	%r0, 328(%r10,%r15)
	rxsbg	%r2, %r1, 4, 63, 0
	lg	%r0, 712(%r15)                  # 8-byte Folded Reload
	stg	%r2, 256(%r10,%r15)
	la	%r10, 8(%r10)
	brctg	%r0, .LBB6_23
.LBB6_24:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 504(%r15)                  # 8-byte Folded Reload
	xgr	%r11, %r14
	stg	%r11, 0(%r1)
	lg	%r1, 496(%r15)                  # 8-byte Folded Reload
	lg	%r0, 168(%r15)                  # 8-byte Folded Reload
	lg	%r6, 536(%r15)                  # 8-byte Folded Reload
	xgr	%r8, %r14
	stg	%r8, 0(%r1)
	cije	%r0, 0, .LBB6_3
# %bb.25:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 552(%r15)                  # 8-byte Folded Reload
	cijle	%r0, 0, .LBB6_32
.LBB6_26:                               #   in Loop: Header=BB6_4 Depth=1
	clghsi	176(%r15), 3                    # 8-byte Folded Reload
	lg	%r3, 488(%r15)                  # 8-byte Folded Reload
	lghi	%r2, 0
	lghi	%r1, 0
	jl	.LBB6_29
# %bb.27:                               #   in Loop: Header=BB6_4 Depth=1
	la	%r4, 184(%r15)
.LBB6_28:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r0, %r14
	xg	%r0, 0(%r4)
	ogr	%r0, %r1
	lgr	%r1, %r14
	xg	%r1, 8(%r4)
	ogr	%r0, %r1
	lgr	%r1, %r14
	xg	%r1, 16(%r4)
	ogr	%r0, %r1
	lgr	%r1, %r14
	xg	%r1, 24(%r4)
	ogr	%r1, %r0
	la	%r2, 4(%r2)
	la	%r4, 32(%r4)
	cgrjlh	%r3, %r2, .LBB6_28
.LBB6_29:                               #   in Loop: Header=BB6_4 Depth=1
	cghsi	160(%r15), 0                    # 8-byte Folded Reload
	je	.LBB6_2
# %bb.30:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 160(%r15)                  # 8-byte Folded Reload
	sllg	%r2, %r2, 3
	la	%r2, 184(%r2,%r15)
.LBB6_31:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r3, %r14
	xg	%r3, 0(%r2)
	ogr	%r1, %r3
	la	%r2, 8(%r2)
	brctg	%r0, .LBB6_31
	j	.LBB6_2
.LBB6_32:
	lg	%r6, 568(%r15)                  # 8-byte Folded Reload
	lgr	%r1, %r14
	xg	%r1, 88(%r6)
	stg	%r1, 264(%r15)
	lgr	%r1, %r14
	xg	%r1, 96(%r6)
	stg	%r1, 272(%r15)
	lgr	%r1, %r14
	xg	%r1, 104(%r6)
	stg	%r1, 280(%r15)
	lgr	%r1, %r14
	xg	%r1, 112(%r6)
	stg	%r1, 288(%r15)
	lgr	%r1, %r14
	lg	%r0, 400(%r15)
	xg	%r1, 120(%r6)
	lg	%r4, 80(%r6)
	lg	%r3, 552(%r15)                  # 8-byte Folded Reload
	stg	%r1, 296(%r15)
	lgr	%r1, %r14
	xg	%r1, 128(%r6)
	stg	%r1, 304(%r15)
	lgr	%r1, %r14
	xg	%r1, 136(%r6)
	stg	%r1, 312(%r15)
	lgr	%r1, %r14
	xg	%r1, 144(%r6)
	lghi	%r5, 0
	stg	%r1, 320(%r15)
	cijle	%r3, 0, .LBB6_41
# %bb.33:
	lgr	%r11, %r14
	xg	%r11, 328(%r15)
	xgr	%r0, %r14
	risbg	%r0, %r0, 8, 136, 54
	llihh	%r2, 64
	sgr	%r2, %r0
	lgr	%r12, %r10
	lgr	%r13, %r11
	srag	%r0, %r2, 63
	mlgr	%r12, %r2
	sllg	%r5, %r4, 59
	srag	%r1, %r11, 63
	ngr	%r11, %r0
	lgr	%r10, %r3
	la	%r3, 0(%r13,%r5)
	msg	%r3, 72(%r6)
	risbg	%r3, %r3, 4, 137, 0
	lgr	%r9, %r4
	srag	%r14, %r4, 63
	mlgr	%r8, %r3
	sllg	%r14, %r14, 59
	ngr	%r1, %r2
	agr	%r1, %r11
	rosbg	%r14, %r4, 5, 63, 59
	sgrk	%r1, %r12, %r1
	algr	%r5, %r13
	alcgr	%r1, %r14
	algr	%r5, %r9
	srlg	%r5, %r5, 60
	alcgr	%r1, %r8
	rosbg	%r5, %r1, 0, 59, 4
	cijlh	%r10, 1, .LBB6_35
# %bb.34:
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	j	.LBB6_41
.LBB6_35:
	llgfr	%r4, %r10
	aghi	%r4, -1
	stg	%r4, 712(%r15)                  # 8-byte Folded Spill
	cijlh	%r10, 2, .LBB6_37
# %bb.36:
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	lghi	%r1, 1
	j	.LBB6_39
.LBB6_37:
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	risbg	%r1, %r4, 0, 190, 0
	lcgr	%r13, %r1
	lghi	%r11, 1
	lghi	%r12, 0
.LBB6_38:                               # =>This Inner Loop Header: Depth=1
	lgr	%r9, %r14
	xg	%r9, 336(%r12,%r15)
	lgr	%r10, %r14
	srag	%r14, %r9, 63
	xg	%r10, 264(%r12,%r15)
	ngrk	%r1, %r9, %r0
	mlgr	%r8, %r2
	ngr	%r14, %r2
	agr	%r1, %r14
	lg	%r14, 568(%r15)                 # 8-byte Folded Reload
	srag	%r7, %r10, 63
	sllg	%r4, %r7, 59
	lg	%r7, 88(%r12,%r14)
	mlgr	%r6, %r3
	rosbg	%r4, %r10, 5, 63, 59
	sgrk	%r1, %r8, %r1
	srag	%r14, %r5, 63
	algr	%r5, %r9
	alcgr	%r1, %r14
	sllg	%r14, %r10, 59
	lg	%r10, 704(%r15)                 # 8-byte Folded Reload
	algr	%r5, %r14
	alcgr	%r1, %r4
	algrk	%r4, %r5, %r7
	lg	%r5, 704(%r15)                  # 8-byte Folded Reload
	lgr	%r9, %r5
	alcgr	%r1, %r6
	rxsbg	%r10, %r4, 4, 63, 0
	lg	%r5, 704(%r15)                  # 8-byte Folded Reload
	xg	%r9, 344(%r12,%r15)
	ngrk	%r14, %r9, %r0
	srag	%r7, %r9, 63
	xg	%r5, 272(%r12,%r15)
	sllg	%r1, %r1, 4
	mlgr	%r8, %r2
	srag	%r6, %r1, 63
	ngr	%r7, %r2
	agr	%r14, %r7
	rosbg	%r1, %r4, 60, 63, 4
	srag	%r4, %r5, 63
	sllg	%r4, %r4, 59
	sgrk	%r14, %r8, %r14
	rosbg	%r4, %r5, 5, 63, 59
	algr	%r1, %r9
	sllg	%r5, %r5, 59
	stg	%r10, 328(%r12,%r15)
	alcgr	%r14, %r6
	lg	%r6, 568(%r15)                  # 8-byte Folded Reload
	algr	%r1, %r5
	alcgr	%r14, %r4
	lg	%r5, 96(%r12,%r6)
	mlgr	%r4, %r3
	algr	%r1, %r5
	alcgr	%r14, %r4
	srlg	%r5, %r1, 60
	rosbg	%r5, %r14, 0, 59, 4
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	lgr	%r4, %r14
	stg	%r14, 256(%r12,%r15)
	rxsbg	%r4, %r1, 4, 63, 0
	la	%r1, 2(%r11)
	stg	%r4, 336(%r12,%r15)
	stg	%r14, 264(%r12,%r15)
	la	%r12, 16(%r12)
	la	%r4, 2(%r11,%r13)
	lgr	%r11, %r1
	cgijlh	%r4, 1, .LBB6_38
.LBB6_39:
	lg	%r4, 712(%r15)                  # 8-byte Folded Reload
	tmll	%r4, 1
	je	.LBB6_41
# %bb.40:
	lg	%r4, 704(%r15)                  # 8-byte Folded Reload
	sllg	%r1, %r1, 3
	lgr	%r13, %r4
	xg	%r13, 328(%r1,%r15)
	lg	%r4, 704(%r15)                  # 8-byte Folded Reload
	xg	%r4, 256(%r1,%r15)
	la	%r14, 80(%r6)
	srag	%r11, %r13, 63
	srag	%r10, %r4, 63
	ngr	%r0, %r13
	sllg	%r9, %r10, 59
	mlgr	%r12, %r2
	rosbg	%r9, %r4, 5, 63, 59
	ngr	%r2, %r11
	lg	%r11, 0(%r1,%r14)
	agr	%r0, %r2
	mlgr	%r10, %r3
	lg	%r14, 704(%r15)                 # 8-byte Folded Reload
	sgrk	%r0, %r12, %r0
	srag	%r2, %r5, 63
	algr	%r5, %r13
	stg	%r14, 248(%r1,%r15)
	alcgr	%r0, %r2
	sllg	%r2, %r4, 59
	algr	%r2, %r5
	alcgr	%r0, %r9
	algr	%r2, %r11
	srlg	%r5, %r2, 60
	alcgr	%r0, %r10
	rosbg	%r5, %r0, 0, 59, 4
	lgr	%r0, %r14
	rxsbg	%r0, %r2, 4, 63, 0
	stg	%r0, 320(%r1,%r15)
.LBB6_41:
	lg	%r0, 480(%r15)                  # 8-byte Folded Reload
	xgr	%r5, %r14
	sllg	%r1, %r0, 3
	stg	%r5, 320(%r1,%r15)
	lgr	%r1, %r14
	xg	%r1, 344(%r15)
	lgr	%r2, %r14
	xg	%r2, 328(%r15)
	lgr	%r0, %r14
	xg	%r0, 336(%r15)
	sllg	%r3, %r1, 56
	lghi	%r8, 0
	rosbg	%r2, %r0, 0, 3, 60
	rosbg	%r3, %r0, 4, 63, 60
	lgr	%r0, %r14
	xg	%r0, 352(%r15)
	sllg	%r4, %r0, 52
	rosbg	%r4, %r1, 8, 63, 56
	lgr	%r1, %r14
	xg	%r1, 360(%r15)
	sllg	%r5, %r1, 48
	rosbg	%r5, %r0, 12, 63, 52
	lgr	%r0, %r14
	xg	%r14, 368(%r15)
	lgr	%r9, %r3
	stg	%r3, 712(%r15)                  # 8-byte Folded Spill
	sllg	%r3, %r14, 44
	lghi	%r7, 0
	rosbg	%r3, %r1, 16, 63, 48
	lgr	%r1, %r0
	xg	%r1, 376(%r15)
	sllg	%r13, %r1, 40
	rosbg	%r13, %r14, 20, 63, 44
	lgr	%r14, %r0
	xg	%r14, 384(%r15)
	xg	%r0, 392(%r15)
	sllg	%r12, %r14, 36
	sllg	%r11, %r0, 32
	lgr	%r10, %r3
	rosbg	%r12, %r1, 24, 63, 40
	rosbg	%r11, %r14, 28, 63, 36
	stg	%r3, 688(%r15)                  # 8-byte Folded Spill
	lgr	%r3, %r2
	slg	%r3, 0(%r6)
	lghi	%r1, 0
	slbgr	%r1, %r1
	srag	%r14, %r1, 63
	slg	%r9, 8(%r6)
	slbgr	%r8, %r8
	algr	%r1, %r9
	stg	%r1, 704(%r15)                  # 8-byte Folded Spill
	lghi	%r9, 0
	alcgr	%r8, %r14
	srag	%r1, %r8, 63
	lgr	%r14, %r4
	slg	%r14, 16(%r6)
	slbgr	%r9, %r9
	algr	%r14, %r8
	stg	%r14, 696(%r15)                 # 8-byte Folded Spill
	lgr	%r14, %r5
	alcgr	%r9, %r1
	srag	%r1, %r9, 63
	slg	%r14, 24(%r6)
	lghi	%r8, 0
	slbgr	%r8, %r8
	algr	%r14, %r9
	stg	%r14, 680(%r15)                 # 8-byte Folded Spill
	lgr	%r14, %r10
	alcgr	%r8, %r1
	srag	%r1, %r8, 63
	slg	%r14, 32(%r6)
	lghi	%r9, 0
	slbgr	%r9, %r9
	algr	%r14, %r8
	stg	%r14, 672(%r15)                 # 8-byte Folded Spill
	lghi	%r8, 0
	alcgr	%r9, %r1
	srag	%r14, %r9, 63
	lgr	%r1, %r13
	slg	%r1, 40(%r6)
	slbgr	%r8, %r8
	algr	%r1, %r9
	lgr	%r9, %r12
	stg	%r1, 664(%r15)                  # 8-byte Folded Spill
	alcgr	%r8, %r14
	srag	%r14, %r8, 63
	slg	%r9, 48(%r6)
	lgr	%r1, %r6
	slbgr	%r7, %r7
	algr	%r9, %r8
	lgr	%r8, %r11
	lghi	%r10, 0
	alcgr	%r7, %r14
	srag	%r14, %r7, 63
	slg	%r8, 56(%r6)
	lghi	%r6, 0
	slbgr	%r6, %r6
	algr	%r8, %r7
	alcgr	%r6, %r14
	srlg	%r14, %r0, 32
	srag	%r0, %r6, 63
	lgr	%r7, %r14
	slg	%r7, 64(%r1)
	lg	%r1, 704(%r15)                  # 8-byte Folded Reload
	slbgr	%r10, %r10
	algr	%r7, %r6
	lg	%r6, 472(%r15)                  # 8-byte Folded Reload
	alcgr	%r10, %r0
	lg	%r0, 712(%r15)                  # 8-byte Folded Reload
	#APP
	#NO_APP
	xgr	%r0, %r1
	ngr	%r0, %r10
	xgr	%r0, %r1
	lg	%r1, 664(%r15)                  # 8-byte Folded Reload
	stg	%r0, 8(%r6)
	lg	%r0, 696(%r15)                  # 8-byte Folded Reload
	xgr	%r4, %r0
	ngr	%r4, %r10
	xgr	%r4, %r0
	lg	%r0, 680(%r15)                  # 8-byte Folded Reload
	xgr	%r2, %r3
	xgr	%r5, %r0
	ngr	%r2, %r10
	ngr	%r5, %r10
	xgr	%r2, %r3
	lg	%r3, 688(%r15)                  # 8-byte Folded Reload
	xgr	%r5, %r0
	lg	%r0, 672(%r15)                  # 8-byte Folded Reload
	xgr	%r3, %r0
	xgr	%r13, %r1
	xgr	%r12, %r9
	xgr	%r11, %r8
	xgr	%r14, %r7
	ngr	%r3, %r10
	ngr	%r13, %r10
	ngr	%r12, %r10
	ngr	%r11, %r10
	ngr	%r14, %r10
	xgr	%r3, %r0
	xgr	%r1, %r13
	xgr	%r12, %r9
	xgr	%r11, %r8
	xgr	%r14, %r7
	stg	%r2, 0(%r6)
	stg	%r4, 16(%r6)
	stg	%r5, 24(%r6)
	stg	%r3, 32(%r6)
	stg	%r1, 40(%r6)
	stg	%r12, 48(%r6)
	stg	%r11, 56(%r6)
	stg	%r14, 64(%r6)
	lmg	%r6, %r15, 776(%r15)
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
	stmg	%r6, %r15, 48(%r15)
	aghi	%r15, -248
	stg	%r4, 160(%r15)                  # 8-byte Folded Spill
	lgr	%r9, %r3
	lghi	%r3, 0
	lghi	%r4, 72
	lgr	%r12, %r2
	brasl	%r14, memset@PLT
	mvghi	0(%r12), 1
	cijle	%r9, 0, .LBB7_3
# %bb.1:
	lg	%r6, 8(%r12)
	lg	%r13, 16(%r12)
	lg	%r1, 24(%r12)
	lg	%r11, 32(%r12)
	lg	%r8, 40(%r12)
	lg	%r7, 48(%r12)
	lg	%r2, 56(%r12)
	lg	%r10, 64(%r12)
	ahik	%r0, %r9, 1
	lghi	%r9, 1
.LBB7_2:                                # =>This Inner Loop Header: Depth=1
	st	%r0, 236(%r15)                  # 4-byte Folded Spill
	sllg	%r0, %r6, 1
	sllg	%r5, %r7, 1
	rosbg	%r0, %r9, 63, 63, 1
	rosbg	%r5, %r8, 63, 63, 1
	lgr	%r3, %r0
	sllg	%r0, %r13, 1
	stg	%r3, 8(%r12)
	rosbg	%r0, %r6, 63, 63, 1
	lgr	%r4, %r0
	sllg	%r0, %r1, 1
	sllg	%r6, %r8, 1
	rosbg	%r0, %r13, 63, 63, 1
	rosbg	%r6, %r11, 63, 63, 1
	lgr	%r14, %r0
	sllg	%r0, %r11, 1
	stg	%r14, 24(%r12)
	rosbg	%r0, %r1, 63, 63, 1
	lgr	%r8, %r14
	stg	%r14, 200(%r15)                 # 8-byte Folded Spill
	sllg	%r14, %r2, 1
	rosbg	%r14, %r7, 63, 63, 1
	lgr	%r1, %r0
	stg	%r0, 32(%r12)
	lgr	%r7, %r0
	stg	%r0, 192(%r15)                  # 8-byte Folded Spill
	sllg	%r0, %r10, 1
	lgr	%r13, %r3
	rosbg	%r0, %r2, 63, 63, 1
	stg	%r3, 224(%r15)                  # 8-byte Folded Spill
	lg	%r3, 160(%r15)                  # 8-byte Folded Reload
	sllg	%r9, %r9, 1
	stg	%r9, 0(%r12)
	stg	%r4, 16(%r12)
	stg	%r6, 40(%r12)
	stg	%r5, 48(%r12)
	stg	%r14, 56(%r12)
	stg	%r0, 64(%r12)
	lgr	%r11, %r4
	stg	%r4, 216(%r15)                  # 8-byte Folded Spill
	lgr	%r4, %r9
	slg	%r4, 0(%r3)
	stg	%r0, 240(%r15)                  # 8-byte Folded Spill
	lghi	%r0, 0
	slbgr	%r0, %r0
	srag	%r1, %r0, 63
	lgr	%r2, %r13
	slg	%r2, 8(%r3)
	lghi	%r13, 0
	stg	%r6, 176(%r15)                  # 8-byte Folded Spill
	lghi	%r10, 0
	slbgr	%r13, %r13
	algr	%r0, %r2
	stg	%r0, 208(%r15)                  # 8-byte Folded Spill
	lgr	%r0, %r11
	alcgr	%r13, %r1
	srag	%r1, %r13, 63
	slg	%r0, 16(%r3)
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r13, %r0
	lgr	%r0, %r8
	alcgr	%r1, %r2
	srag	%r11, %r1, 63
	slg	%r0, 24(%r3)
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r0, %r1
	stg	%r0, 184(%r15)                  # 8-byte Folded Spill
	lgr	%r0, %r7
	alcgr	%r11, %r2
	srag	%r8, %r11, 63
	slg	%r0, 32(%r3)
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r11, %r0
	lgr	%r0, %r5
	lghi	%r1, 0
	alcgr	%r8, %r2
	srag	%r7, %r8, 63
	slg	%r6, 40(%r3)
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r8, %r6
	alcgr	%r7, %r2
	srag	%r2, %r7, 63
	slg	%r0, 48(%r3)
	slbgr	%r10, %r10
	algr	%r7, %r0
	lgr	%r0, %r14
	alcgr	%r2, %r10
	srag	%r10, %r2, 63
	slg	%r0, 56(%r3)
	slbgr	%r1, %r1
	algr	%r0, %r2
	stg	%r0, 168(%r15)                  # 8-byte Folded Spill
	lghi	%r2, 0
	alcgr	%r10, %r1
	lg	%r1, 240(%r15)                  # 8-byte Folded Reload
	srag	%r0, %r10, 63
	slg	%r1, 64(%r3)
	slbgr	%r2, %r2
	lg	%r3, 168(%r15)                  # 8-byte Folded Reload
	algr	%r10, %r1
	lg	%r1, 224(%r15)                  # 8-byte Folded Reload
	alcgr	%r0, %r2
	#APP
	#NO_APP
	lg	%r2, 184(%r15)                  # 8-byte Folded Reload
	xgrk	%r6, %r9, %r4
	ngr	%r6, %r0
	xgrk	%r9, %r6, %r4
	lg	%r6, 208(%r15)                  # 8-byte Folded Reload
	xgr	%r1, %r6
	ngr	%r1, %r0
	xgr	%r6, %r1
	lg	%r1, 216(%r15)                  # 8-byte Folded Reload
	xgr	%r1, %r13
	ngr	%r1, %r0
	xgr	%r13, %r1
	lg	%r1, 200(%r15)                  # 8-byte Folded Reload
	xgr	%r1, %r2
	ngr	%r1, %r0
	xgr	%r1, %r2
	lg	%r2, 192(%r15)                  # 8-byte Folded Reload
	xgr	%r2, %r11
	ngr	%r2, %r0
	xgr	%r11, %r2
	lg	%r2, 176(%r15)                  # 8-byte Folded Reload
	xgr	%r2, %r8
	ngr	%r2, %r0
	xgr	%r14, %r3
	xgr	%r8, %r2
	ngrk	%r2, %r14, %r0
	xgr	%r2, %r3
	lg	%r3, 240(%r15)                  # 8-byte Folded Reload
	xgr	%r5, %r7
	xgr	%r3, %r10
	ngr	%r5, %r0
	ngr	%r0, %r3
	xgr	%r10, %r0
	l	%r0, 236(%r15)                  # 4-byte Folded Reload
	xgr	%r7, %r5
	ahi	%r0, -1
	stg	%r9, 0(%r12)
	stg	%r6, 8(%r12)
	stg	%r13, 16(%r12)
	stg	%r1, 24(%r12)
	stg	%r11, 32(%r12)
	stg	%r8, 40(%r12)
	stg	%r7, 48(%r12)
	stg	%r2, 56(%r12)
	stg	%r10, 64(%r12)
	clijh	%r0, 1, .LBB7_2
.LBB7_3:
	lmg	%r6, %r15, 296(%r15)
	br	%r14
.Lfunc_end7:
	.size	fastp_power_of_two, .Lfunc_end7-fastp_power_of_two
                                        # -- End function
	.hidden	fastp_new_modulus               # -- Begin function fastp_new_modulus
	.globl	fastp_new_modulus
	.p2align	4
	.type	fastp_new_modulus,@function
fastp_new_modulus:                      # @fastp_new_modulus
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	aghi	%r15, -376
	lg	%r0, 0(%r2)
	lgr	%r1, %r0
	msgr	%r1, %r0
	lgr	%r7, %r2
	lghi	%r2, 2
	sgrk	%r1, %r2, %r1
	msgr	%r1, %r0
	lgr	%r12, %r3
	lgr	%r3, %r1
	msgr	%r3, %r0
	sgrk	%r3, %r2, %r3
	msgr	%r3, %r1
	lgr	%r1, %r3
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
	lg	%r2, 8(%r7)
	sllg	%r3, %r2, 4
	rosbg	%r3, %r0, 60, 63, 4
	stg	%r1, 72(%r7)
	risbg	%r1, %r0, 4, 191, 0
	lg	%r0, 16(%r7)
	stg	%r1, 80(%r7)
	sllg	%r1, %r0, 8
	nihh	%r3, 4095
	rosbg	%r1, %r2, 56, 63, 8
	nihh	%r1, 4095
	stg	%r1, 96(%r7)
	lg	%r1, 24(%r7)
	sllg	%r2, %r1, 12
	stg	%r3, 88(%r7)
	lgr	%r11, %r4
	rosbg	%r2, %r0, 52, 63, 12
	lg	%r0, 32(%r7)
	sllg	%r3, %r0, 16
	nihh	%r2, 4095
	rosbg	%r3, %r1, 48, 63, 16
	lg	%r1, 40(%r7)
	stg	%r2, 104(%r7)
	sllg	%r2, %r1, 20
	rosbg	%r2, %r0, 44, 63, 20
	lg	%r0, 48(%r7)
	sllg	%r4, %r0, 24
	nihh	%r3, 4095
	rosbg	%r4, %r1, 40, 63, 24
	lg	%r1, 56(%r7)
	sllg	%r5, %r1, 28
	srlg	%r1, %r1, 32
	rosbg	%r5, %r0, 36, 63, 28
	lg	%r0, 64(%r7)
	nihh	%r2, 4095
	nihh	%r4, 4095
	sllg	%r0, %r0, 32
	lr	%r0, %r1
	la	%r10, 160(%r7)
	stg	%r3, 112(%r7)
	stg	%r2, 120(%r7)
	la	%r3, 80(%r7)
	stg	%r4, 128(%r7)
	nihh	%r5, 4095
	nihh	%r0, 4095
	lgr	%r2, %r10
	lghi	%r4, 72
	stg	%r5, 136(%r7)
	stg	%r0, 144(%r7)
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
	risbg	%r0, %r2, 62, 191, 0
	clgijhe	%r3, 3, .LBB8_6
# %bb.5:
	lghi	%r5, 1
	j	.LBB8_8
.LBB8_6:
	nill	%r2, 65532
	lcgr	%r2, %r2
	lghi	%r4, 1
	lgr	%r3, %r7
.LBB8_7:                                # =>This Inner Loop Header: Depth=1
	lg	%r5, 168(%r3)
	srlg	%r13, %r5, 4
	sllg	%r5, %r5, 60
	srag	%r14, %r1, 63
	slgrk	%r9, %r1, %r5
	slbgr	%r14, %r13
	lg	%r13, 176(%r3)
	sllg	%r5, %r14, 4
	srag	%r14, %r5, 63
	rosbg	%r5, %r9, 60, 63, 4
	srlg	%r9, %r13, 4
	sllg	%r13, %r13, 60
	nihh	%r1, 4095
	slgrk	%r13, %r5, %r13
	stg	%r1, 160(%r3)
	lg	%r1, 192(%r3)
	slbgr	%r14, %r9
	sllg	%r14, %r14, 4
	srag	%r9, %r14, 63
	nihh	%r5, 4095
	rosbg	%r14, %r13, 60, 63, 4
	lg	%r13, 184(%r3)
	srlg	%r8, %r13, 4
	sllg	%r13, %r13, 60
	slgrk	%r13, %r14, %r13
	stg	%r5, 168(%r3)
	srlg	%r5, %r1, 4
	slbgr	%r9, %r8
	sllg	%r9, %r9, 4
	srag	%r8, %r9, 63
	sllg	%r1, %r1, 60
	rosbg	%r9, %r13, 60, 63, 4
	nihh	%r14, 4095
	slgrk	%r1, %r9, %r1
	srlg	%r1, %r1, 60
	slbgr	%r8, %r5
	rosbg	%r1, %r8, 0, 59, 4
	nihh	%r9, 4095
	la	%r5, 4(%r4)
	la	%r4, 4(%r4,%r2)
	stg	%r14, 176(%r3)
	stg	%r9, 184(%r3)
	cghi	%r4, 1
	lgr	%r4, %r5
	la	%r3, 32(%r3)
	jlh	.LBB8_7
.LBB8_8:
	lgr	%r3, %r1
	cgije	%r0, 0, .LBB8_11
# %bb.9:
	sllg	%r2, %r5, 3
	agr	%r2, %r7
.LBB8_10:                               # =>This Inner Loop Header: Depth=1
	lg	%r3, 160(%r2)
	srlg	%r5, %r3, 4
	sllg	%r3, %r3, 60
	srag	%r4, %r1, 63
	slgrk	%r3, %r1, %r3
	srlg	%r3, %r3, 60
	slbgr	%r4, %r5
	rosbg	%r3, %r4, 0, 59, 4
	nihh	%r1, 4095
	stg	%r1, 152(%r2)
	la	%r2, 8(%r2)
	lgr	%r1, %r3
	brctg	%r0, .LBB8_10
.LBB8_11:
	lgfr	%r0, %r11
	sllg	%r1, %r0, 3
	stg	%r3, -8(%r1,%r10)
	la	%r2, 232(%r15)
	lghi	%r3, 0
	lghi	%r4, 72
	brasl	%r14, memset@PLT
	stg	%r7, 304(%r15)                  # 8-byte Folded Spill
	cijle	%r12, -6, .LBB8_14
# %bb.12:
	mvc	224(8,%r15), 0(%r7)             # 8-byte Folded Spill
	mvc	216(8,%r15), 8(%r7)             # 8-byte Folded Spill
	mvc	208(8,%r15), 16(%r7)            # 8-byte Folded Spill
	mvc	200(8,%r15), 24(%r7)            # 8-byte Folded Spill
	mvc	192(8,%r15), 32(%r7)            # 8-byte Folded Spill
	mvc	184(8,%r15), 40(%r7)            # 8-byte Folded Spill
	mvc	176(8,%r15), 48(%r7)            # 8-byte Folded Spill
	mvc	168(8,%r15), 56(%r7)            # 8-byte Folded Spill
	mvc	160(8,%r15), 64(%r7)            # 8-byte Folded Spill
	ahi	%r12, 7
	lghi	%r11, 1
	lg	%r5, 240(%r15)
	lg	%r14, 248(%r15)
	lg	%r10, 256(%r15)
	lg	%r9, 264(%r15)
	lg	%r6, 272(%r15)
	lg	%r8, 280(%r15)
	lg	%r13, 288(%r15)
	lg	%r0, 296(%r15)
.LBB8_13:                               # =>This Inner Loop Header: Depth=1
	sllg	%r0, %r0, 1
	lgr	%r1, %r5
	lgr	%r2, %r14
	rosbg	%r0, %r13, 63, 63, 1
	sllg	%r14, %r14, 1
	stg	%r0, 336(%r15)                  # 8-byte Folded Spill
	lg	%r0, 224(%r15)                  # 8-byte Folded Reload
	rosbg	%r14, %r1, 63, 63, 1
	lgr	%r1, %r10
	sllg	%r10, %r10, 1
	sllg	%r3, %r13, 1
	rosbg	%r10, %r2, 63, 63, 1
	lgr	%r2, %r9
	sllg	%r9, %r9, 1
	sllg	%r5, %r5, 1
	rosbg	%r9, %r1, 63, 63, 1
	rosbg	%r5, %r11, 63, 63, 1
	lgr	%r1, %r8
	sllg	%r7, %r6, 1
	sllg	%r8, %r8, 1
	rosbg	%r3, %r1, 63, 63, 1
	rosbg	%r7, %r2, 63, 63, 1
	rosbg	%r8, %r6, 63, 63, 1
	lg	%r2, 216(%r15)                  # 8-byte Folded Reload
	sllg	%r1, %r11, 1
	slgrk	%r0, %r1, %r0
	stg	%r0, 360(%r15)                  # 8-byte Folded Spill
	lghi	%r0, 0
	stg	%r1, 352(%r15)                  # 8-byte Folded Spill
	slbgr	%r0, %r0
	srag	%r1, %r0, 63
	slgrk	%r2, %r5, %r2
	lghi	%r4, 0
	slbgr	%r4, %r4
	algr	%r0, %r2
	stg	%r0, 344(%r15)                  # 8-byte Folded Spill
	lg	%r0, 208(%r15)                  # 8-byte Folded Reload
	alcgr	%r4, %r1
	srag	%r1, %r4, 63
	slgrk	%r0, %r14, %r0
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r0, %r4
	stg	%r0, 328(%r15)                  # 8-byte Folded Spill
	lg	%r0, 200(%r15)                  # 8-byte Folded Reload
	alcgr	%r1, %r2
	srag	%r13, %r1, 63
	slgrk	%r0, %r10, %r0
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r0, %r1
	lg	%r1, 168(%r15)                  # 8-byte Folded Reload
	stg	%r0, 320(%r15)                  # 8-byte Folded Spill
	alcgr	%r13, %r2
	lg	%r0, 192(%r15)                  # 8-byte Folded Reload
	srag	%r6, %r13, 63
	slgrk	%r0, %r9, %r0
	lghi	%r2, 0
	st	%r12, 372(%r15)                 # 4-byte Folded Spill
	slbgr	%r2, %r2
	algr	%r0, %r13
	stg	%r0, 312(%r15)                  # 8-byte Folded Spill
	lg	%r0, 184(%r15)                  # 8-byte Folded Reload
	alcgr	%r6, %r2
	srag	%r12, %r6, 63
	slgrk	%r0, %r7, %r0
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r6, %r0
	lg	%r0, 176(%r15)                  # 8-byte Folded Reload
	alcgr	%r12, %r2
	srag	%r4, %r12, 63
	slgrk	%r0, %r8, %r0
	lghi	%r2, 0
	slbgr	%r2, %r2
	algr	%r12, %r0
	alcgr	%r4, %r2
	srag	%r0, %r4, 63
	slgrk	%r2, %r3, %r1
	lghi	%r1, 0
	slbgr	%r1, %r1
	algrk	%r13, %r4, %r2
	lg	%r4, 336(%r15)                  # 8-byte Folded Reload
	alcgr	%r0, %r1
	lg	%r1, 160(%r15)                  # 8-byte Folded Reload
	srag	%r2, %r0, 63
	slgrk	%r11, %r4, %r1
	lghi	%r1, 0
	slbgr	%r1, %r1
	algr	%r0, %r11
	lg	%r11, 360(%r15)                 # 8-byte Folded Reload
	alcgr	%r2, %r1
	lg	%r1, 352(%r15)                  # 8-byte Folded Reload
	#APP
	#NO_APP
	xgr	%r1, %r11
	ngr	%r1, %r2
	xgr	%r11, %r1
	lg	%r1, 344(%r15)                  # 8-byte Folded Reload
	xgr	%r5, %r1
	ngr	%r5, %r2
	xgr	%r5, %r1
	lg	%r1, 328(%r15)                  # 8-byte Folded Reload
	xgr	%r14, %r1
	ngr	%r14, %r2
	xgr	%r14, %r1
	lg	%r1, 320(%r15)                  # 8-byte Folded Reload
	xgr	%r10, %r1
	ngr	%r10, %r2
	xgr	%r10, %r1
	lg	%r1, 312(%r15)                  # 8-byte Folded Reload
	xgr	%r8, %r12
	ngr	%r8, %r2
	xgr	%r9, %r1
	xgr	%r8, %r12
	l	%r12, 372(%r15)                 # 4-byte Folded Reload
	ngr	%r9, %r2
	xgr	%r9, %r1
	xgr	%r7, %r6
	xgr	%r3, %r13
	xgrk	%r1, %r4, %r0
	ngr	%r7, %r2
	ngr	%r3, %r2
	ngr	%r1, %r2
	xgr	%r6, %r7
	xgr	%r13, %r3
	xgr	%r0, %r1
	ahi	%r12, -1
	clijh	%r12, 1, .LBB8_13
	j	.LBB8_15
.LBB8_14:
	lg	%r5, 240(%r15)
	lg	%r14, 248(%r15)
	lg	%r10, 256(%r15)
	lg	%r9, 264(%r15)
	lg	%r6, 272(%r15)
	lg	%r8, 280(%r15)
	lg	%r13, 288(%r15)
	lg	%r0, 296(%r15)
	lghi	%r11, 1
.LBB8_15:
	lgr	%r3, %r0
	sllg	%r0, %r5, 4
	lg	%r2, 304(%r15)                  # 8-byte Folded Reload
	rosbg	%r0, %r11, 60, 63, 4
	risbg	%r1, %r11, 4, 191, 0
	stg	%r1, 240(%r2)
	sllg	%r1, %r14, 8
	rosbg	%r1, %r5, 56, 63, 8
	nihh	%r0, 4095
	stg	%r0, 248(%r2)
	sllg	%r0, %r10, 12
	rosbg	%r0, %r14, 52, 63, 12
	nihh	%r1, 4095
	stg	%r1, 256(%r2)
	sllg	%r1, %r9, 16
	rosbg	%r1, %r10, 48, 63, 16
	nihh	%r0, 4095
	stg	%r0, 264(%r2)
	sllg	%r0, %r6, 20
	rosbg	%r0, %r9, 44, 63, 20
	nihh	%r1, 4095
	stg	%r1, 272(%r2)
	sllg	%r1, %r8, 24
	rosbg	%r1, %r6, 40, 63, 24
	nihh	%r0, 4095
	stg	%r0, 280(%r2)
	sllg	%r0, %r13, 28
	rosbg	%r0, %r8, 36, 63, 28
	nihh	%r1, 4095
	stg	%r1, 288(%r2)
	nihh	%r0, 4095
	srlg	%r1, %r13, 32
	stg	%r0, 296(%r2)
	sllg	%r0, %r3, 32
	lr	%r0, %r1
	nihh	%r0, 4095
	stg	%r0, 304(%r2)
	lmg	%r6, %r15, 424(%r15)
	br	%r14
.Lfunc_end8:
	.size	fastp_new_modulus, .Lfunc_end8-fastp_new_modulus
                                        # -- End function
	.ident	"Ubuntu clang version 18.1.3 (1ubuntu1)"
	.section	".note.GNU-stack","",@progbits
	.addrsig
