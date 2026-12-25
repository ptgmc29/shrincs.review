	.file	"modulus.c"
	.file	1 "/home/claude" "src/crypto-notes/notes/000002-fast-p521-p384/code/small/c/modulus.c"
	.file	2 "/usr/local/lib/python3.13/dist-packages/ziglang/lib/libc/include/generic-glibc/bits" "types.h"
	.file	3 "/usr/local/lib/python3.13/dist-packages/ziglang/lib/libc/include/generic-glibc/bits" "stdint-uintn.h"
	.file	4 "/home/claude" "src/crypto-notes/notes/000002-fast-p521-p384/code/small/c/machine.h"
	.file	5 "/usr/local/lib/python3.13/dist-packages/ziglang/lib/libc/include/generic-glibc/bits" "stdint-intn.h"
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_set_bytes
.LCPI0_0:
.LCPI0_1:
	.text
	.hidden	fastp_set_bytes
	.globl	fastp_set_bytes
	.p2align	4
	.type	fastp_set_bytes,@function
fastp_set_bytes:                        # @fastp_set_bytes
.Lfunc_begin0:
	.cfi_startproc
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	.cfi_offset %r6, -112
	.cfi_offset %r7, -104
	.cfi_offset %r8, -96
	.cfi_offset %r9, -88
	.cfi_offset %r10, -80
	.cfi_offset %r11, -72
	.cfi_offset %r12, -64
	.cfi_offset %r13, -56
	.cfi_offset %r14, -48
	.cfi_offset %r15, -40
	aghi	%r15, -216
	.cfi_def_cfa_offset 376
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
	stg	%r2, 184(%r11)                  # 8-byte Spill
	larl	%r2, .LCPI0_0
	vl	%v0, 0(%r2), 3
	larl	%r2, .LCPI0_1
	vl	%v1, 0(%r2), 3
	ahik	%r0, %r4, -1
	stg	%r4, 192(%r11)                  # 8-byte Spill
	ahi	%r4, -4
	st	%r4, 176(%r11)                  # 4-byte Spill
	lghi	%r5, 8
	lghi	%r14, 1
	lghi	%r9, 0
	vrepig	%v2, 56
	vrepig	%v3, 2
	st	%r0, 172(%r11)                  # 4-byte Spill
	risbhg	%r0, %r0, 0, 159, 32
	mvghi	160(%r11), 0                    # 8-byte Folded Spill
	lghi	%r10, 0
	j	.LBB0_2
.LBB0_1:                                #   in Loop: Header=BB0_2 Depth=1
	lg	%r1, 184(%r11)                  # 8-byte Reload
	lg	%r2, 208(%r11)                  # 8-byte Reload
	stg	%r6, 0(%r2,%r1)
	lg	%r1, 160(%r11)                  # 8-byte Reload
	lg	%r9, 200(%r11)                  # 8-byte Reload
	la	%r10, 1(%r10)
	la	%r5, 8(%r5)
	la	%r14, 8(%r14)
	aghi	%r1, -8
	aih	%r0, -8
	stg	%r1, 160(%r11)                  # 8-byte Spill
	cgije	%r10, 9, .LBB0_17
.LBB0_2:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_11 Depth 2
                                        #     Child Loop BB0_7 Depth 2
                                        #     Child Loop BB0_16 Depth 2
	lg	%r1, 192(%r11)                  # 8-byte Reload
	cgr	%r5, %r1
	lgr	%r4, %r1
	locgrl	%r4, %r5
	cgr	%r4, %r14
	lgr	%r13, %r14
	la	%r8, 8(%r9)
	locgrh	%r13, %r4
	cgr	%r8, %r1
	lgr	%r7, %r1
	la	%r2, 8(%r9)
	locgrl	%r7, %r8
	stg	%r2, 200(%r11)                  # 8-byte Spill
	la	%r2, 1(%r9)
	cgr	%r7, %r2
	locgrh	%r2, %r7
	sllg	%r12, %r10, 3
	lghi	%r6, 0
	stg	%r12, 208(%r11)                 # 8-byte Spill
	cgrjhe	%r12, %r1, .LBB0_1
# %bb.3:                                #   in Loop: Header=BB0_2 Depth=1
	lg	%r12, 208(%r11)                 # 8-byte Reload
	lg	%r1, 192(%r11)                  # 8-byte Reload
	ahik	%r0, %r12, 8
	sgrk	%r8, %r2, %r12
	cr	%r0, %r1
	locrhe	%r0, %r1
	st	%r0, 180(%r11)                  # 4-byte Spill
	clgijhe	%r8, 4, .LBB0_8
.LBB0_4:                                #   in Loop: Header=BB0_2 Depth=1
	lgr	%r13, %r9
.LBB0_5:                                #   in Loop: Header=BB0_2 Depth=1
	la	%r2, 1(%r13)
	cgr	%r7, %r2
	locgrle	%r7, %r2
	sgrk	%r1, %r7, %r13
	tmll	%r1, 3
	je	.LBB0_13
# %bb.6:                                #   in Loop: Header=BB0_2 Depth=1
	l	%r0, 172(%r11)                  # 4-byte Reload
	sr	%r0, %r13
	cgr	%r4, %r2
	locgrh	%r2, %r4
	sr	%r2, %r13
	sllg	%r9, %r13, 3
	risbgn	%r2, %r2, 59, 188, 3
	lgr	%r4, %r13
.LBB0_7:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgfr	%r1, %r0
	llgc	%r1, 0(%r1,%r3)
	lr	%r8, %r9
	nill	%r8, 56
	sllg	%r1, %r1, 0(%r8)
	ogr	%r6, %r1
	la	%r4, 1(%r4)
	la	%r9, 8(%r9)
	ahi	%r0, -1
	aghi	%r2, -8
	jlh	.LBB0_7
	j	.LBB0_14
.LBB0_8:                                #   in Loop: Header=BB0_2 Depth=1
	l	%r1, 172(%r11)                  # 4-byte Reload
	sr	%r1, %r12
	lay	%r12, -1(%r8)
	srk	%r0, %r1, %r12
	crjh	%r0, %r1, .LBB0_4
# %bb.9:                                #   in Loop: Header=BB0_2 Depth=1
	clgfi	%r12, 4294967295
	jh	.LBB0_4
# %bb.10:                               #   in Loop: Header=BB0_2 Depth=1
	lg	%r6, 160(%r11)                  # 8-byte Reload
	vlvgp	%v4, %r9, %r9
	risbgn	%r2, %r2, 63, 191, 0
	agr	%r6, %r13
	risbgn	%r1, %r13, 63, 191, 0
	vo	%v5, %v4, %v0
	sgrk	%r13, %r8, %r2
	vgbm	%v4, 0
	sgr	%r6, %r1
	agr	%r13, %r9
	risblg	%r0, %r0, 0, 159, 32
.LBB0_11:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgfr	%r1, %r0
	lay	%r1, -1(%r1,%r3)
	vlreph	%v6, 0(%r1)
	veslg	%v7, %v5, 3
	vn	%v7, %v7, %v2
	vag	%v5, %v5, %v3
	vperm	%v6, %v1, %v6, %v1
	veslvg	%v6, %v6, %v7
	vo	%v4, %v6, %v4
	aghi	%r6, -2
	ahi	%r0, -2
	cgijlh	%r6, 0, .LBB0_11
# %bb.12:                               #   in Loop: Header=BB0_2 Depth=1
	vrepg	%v5, %v4, 1
	vo	%v4, %v4, %v5
	vlgvg	%r6, %v4, 0
	cgije	%r2, 0, .LBB0_1
	j	.LBB0_5
.LBB0_13:                               #   in Loop: Header=BB0_2 Depth=1
	lgr	%r4, %r13
.LBB0_14:                               #   in Loop: Header=BB0_2 Depth=1
	sgr	%r13, %r7
	lghi	%r1, -4
	clgrjh	%r13, %r1, .LBB0_1
# %bb.15:                               #   in Loop: Header=BB0_2 Depth=1
	lgf	%r13, 180(%r11)                 # 4-byte Folded Reload
	l	%r0, 176(%r11)                  # 4-byte Reload
	sllg	%r1, %r4, 3
	la	%r7, 24(%r1)
	sr	%r0, %r4
.LBB0_16:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	ahik	%r1, %r0, 3
	lgfr	%r1, %r1
	llgc	%r1, 0(%r1,%r3)
	ahik	%r2, %r7, -24
	nill	%r2, 56
	ahik	%r9, %r0, 2
	sllg	%r1, %r1, 0(%r2)
	lgfr	%r2, %r9
	llgc	%r2, 0(%r2,%r3)
	ahik	%r9, %r7, -16
	nill	%r9, 56
	sllg	%r2, %r2, 0(%r9)
	ahik	%r9, %r0, 1
	lgfr	%r9, %r9
	llgc	%r9, 0(%r9,%r3)
	ahik	%r8, %r7, -8
	ogr	%r1, %r6
	nill	%r8, 56
	ogr	%r1, %r2
	sllg	%r2, %r9, 0(%r8)
	lgfr	%r9, %r0
	llgc	%r9, 0(%r9,%r3)
	lr	%r8, %r7
	nill	%r8, 56
	ogr	%r1, %r2
	sllg	%r6, %r9, 0(%r8)
	ogr	%r6, %r1
	la	%r4, 4(%r4)
	ahi	%r0, -4
	la	%r7, 32(%r7)
	cgrjl	%r4, %r13, .LBB0_16
	j	.LBB0_1
.LBB0_17:
	lmg	%r6, %r15, 264(%r11)
	br	%r14
.Lfunc_end0:
	.size	fastp_set_bytes, .Lfunc_end0-fastp_set_bytes
	.cfi_endproc
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_add
.LCPI1_0:
	.text
	.hidden	fastp_add
	.globl	fastp_add
	.p2align	4
	.type	fastp_add,@function
fastp_add:                              # @fastp_add
.Lfunc_begin1:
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
	lmg	%r11, %r15, 88(%r11)
	br	%r14
.Lfunc_end1:
	.size	fastp_add, .Lfunc_end1-fastp_add
	.cfi_endproc
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_sub
.LCPI2_0:
	.text
	.hidden	fastp_sub
	.globl	fastp_sub
	.p2align	4
	.type	fastp_sub,@function
fastp_sub:                              # @fastp_sub
.Lfunc_begin2:
	.cfi_startproc
# %bb.0:
	stmg	%r11, %r15, 88(%r15)
	.cfi_offset %r11, -72
	.cfi_offset %r15, -40
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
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
	lmg	%r11, %r15, 88(%r11)
	br	%r14
.Lfunc_end2:
	.size	fastp_sub, .Lfunc_end2-fastp_sub
	.cfi_endproc
                                        # -- End function
	.hidden	fastp_in_range                  # -- Begin function fastp_in_range
	.globl	fastp_in_range
	.p2align	4
	.type	fastp_in_range,@function
fastp_in_range:                         # @fastp_in_range
.Lfunc_begin3:
	.cfi_startproc
# %bb.0:
	stmg	%r11, %r15, 88(%r15)
	.cfi_offset %r11, -72
	.cfi_offset %r15, -40
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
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
	lmg	%r11, %r15, 88(%r11)
	br	%r14
.Lfunc_end3:
	.size	fastp_in_range, .Lfunc_end3-fastp_in_range
	.cfi_endproc
                                        # -- End function
	.hidden	fastp_reduce                    # -- Begin function fastp_reduce
	.globl	fastp_reduce
	.p2align	4
	.type	fastp_reduce,@function
fastp_reduce:                           # @fastp_reduce
.Lfunc_begin4:
	.cfi_startproc
# %bb.0:
	stmg	%r7, %r15, 56(%r15)
	.cfi_offset %r7, -104
	.cfi_offset %r8, -96
	.cfi_offset %r9, -88
	.cfi_offset %r10, -80
	.cfi_offset %r11, -72
	.cfi_offset %r12, -64
	.cfi_offset %r13, -56
	.cfi_offset %r14, -48
	.cfi_offset %r15, -40
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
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
	vsq	%v5, %v5, %v6
	vlgvg	%r0, %v1, 1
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
	vlgvg	%r7, %v0, 1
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
	vlgvg	%r10, %v4, 1
	vgbm	%v5, 0
	vleg	%v5, 56(%r3), 1
	vsq	%v5, %v5, %v6
	vsrab	%v4, %v4, %v3
	vaq	%v4, %v5, %v4
	vlgvg	%r9, %v4, 1
	vsrab	%v3, %v4, %v3
	vgbm	%v4, 0
	vleg	%v4, 64(%r3), 1
	vsq	%v2, %v4, %v2
	vaq	%v2, %v2, %v3
	vlgvg	%r8, %v2, 0
	#APP
	#NO_APP
	ngr	%r7, %r8
	xgr	%r0, %r7
	stg	%r0, 0(%r2)
	lgr	%r0, %r1
	xg	%r0, 8(%r3)
	ngr	%r0, %r8
	xgr	%r0, %r1
	stg	%r0, 8(%r2)
	lgr	%r0, %r5
	xg	%r0, 16(%r3)
	ngr	%r0, %r8
	xgr	%r0, %r5
	stg	%r0, 16(%r2)
	lgr	%r0, %r14
	xg	%r0, 24(%r3)
	ngr	%r0, %r8
	xgr	%r0, %r14
	stg	%r0, 24(%r2)
	lgr	%r0, %r13
	xg	%r0, 32(%r3)
	ngr	%r0, %r8
	xgr	%r0, %r13
	stg	%r0, 32(%r2)
	lgr	%r0, %r12
	xg	%r0, 40(%r3)
	ngr	%r0, %r8
	xgr	%r0, %r12
	stg	%r0, 40(%r2)
	lgr	%r0, %r10
	xg	%r0, 48(%r3)
	ngr	%r0, %r8
	xgr	%r0, %r10
	stg	%r0, 48(%r2)
	lgr	%r0, %r9
	xg	%r0, 56(%r3)
	vlgvg	%r4, %v2, 1
	ngr	%r0, %r8
	xgr	%r0, %r9
	stg	%r0, 56(%r2)
	lgr	%r0, %r4
	xg	%r0, 64(%r3)
	ngr	%r0, %r8
	xgr	%r0, %r4
	stg	%r0, 64(%r2)
	lmg	%r7, %r15, 56(%r11)
	br	%r14
.Lfunc_end4:
	.size	fastp_reduce, .Lfunc_end4-fastp_reduce
	.cfi_endproc
                                        # -- End function
	.hidden	fastp_mul                       # -- Begin function fastp_mul
	.globl	fastp_mul
	.p2align	4
	.type	fastp_mul,@function
fastp_mul:                              # @fastp_mul
.Lfunc_begin5:
	.cfi_startproc
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	.cfi_offset %r6, -112
	.cfi_offset %r7, -104
	.cfi_offset %r8, -96
	.cfi_offset %r9, -88
	.cfi_offset %r10, -80
	.cfi_offset %r11, -72
	.cfi_offset %r12, -64
	.cfi_offset %r13, -56
	.cfi_offset %r14, -48
	.cfi_offset %r15, -40
	aghi	%r15, -312
	.cfi_def_cfa_offset 472
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
	vgbm	%v0, 0
	xc	168(80,%r11), 168(%r11)
	vleg	%v0, 0(%r4), 1
	vgbm	%v1, 0
	lgr	%r12, %r5
	cijle	%r12, 0, .LBB5_17
# %bb.1:
	risbgn	%r1, %r12, 29, 188, 3
	llgfr	%r5, %r12
	la	%r1, 168(%r1,%r11)
	stg	%r1, 304(%r11)                  # 8-byte Spill
	lay	%r0, -1(%r5)
	risbgn	%r1, %r12, 62, 191, 0
	mvc	264(8,%r11), 72(%r4)            # 8-byte Folded Spill
	stg	%r1, 256(%r11)                  # 8-byte Spill
	risbgn	%r1, %r0, 62, 191, 0
	stg	%r1, 248(%r11)                  # 8-byte Spill
	ahik	%r1, %r12, -2
	st	%r1, 164(%r11)                  # 4-byte Spill
	risbgn	%r1, %r0, 0, 189, 0
	lcgr	%r1, %r1
	stg	%r5, 288(%r11)                  # 8-byte Spill
	risbgn	%r10, %r12, 33, 189, 0
	risbgn	%r8, %r12, 59, 188, 3
	stg	%r1, 272(%r11)                  # 8-byte Spill
	risbgn	%r5, %r0, 59, 188, 3
	lghi	%r1, 0
	vrepib	%v1, 64
	stg	%r3, 280(%r11)                  # 8-byte Spill
	j	.LBB5_3
.LBB5_2:                                #   in Loop: Header=BB5_3 Depth=1
	lg	%r14, 304(%r11)                 # 8-byte Reload
	vaq	%v2, %v2, %v3
	vaq	%v2, %v2, %v5
	lay	%r1, -8(%r14)
	vsteg	%v2, 0(%r1), 1
	lg	%r1, 296(%r11)                  # 8-byte Reload
	la	%r1, 1(%r1)
	cg	%r1, 288(%r11)                  # 8-byte Folded Reload
	vsteg	%v2, 0(%r14), 0
	je	.LBB5_16
.LBB5_3:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB5_5 Depth 2
                                        #     Child Loop BB5_8 Depth 2
                                        #     Child Loop BB5_12 Depth 2
                                        #     Child Loop BB5_15 Depth 2
	stg	%r1, 296(%r11)                  # 8-byte Spill
	sllg	%r1, %r1, 3
	vgbm	%v3, 0
	vleg	%v3, 0(%r1,%r3), 1
	vgbm	%v2, 0
	lghi	%r14, 0
	clijl	%r12, 4, .LBB5_7
# %bb.4:                                #   in Loop: Header=BB5_3 Depth=1
	lgr	%r3, %r12
	lghi	%r9, 24
.LBB5_5:                                #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	vlgvg	%r13, %v3, 1
	lgr	%r6, %r12
	lgr	%r7, %r13
	mlg	%r6, -24(%r9,%r2)
	lgr	%r0, %r12
	lgr	%r1, %r13
	vlvgp	%v4, %r6, %r7
	mlg	%r0, -16(%r9,%r2)
	la	%r7, 144(%r9,%r11)
	vgbm	%v5, 0
	vleg	%v5, 0(%r7), 1
	vaq	%v2, %v2, %v5
	vaq	%v2, %v2, %v4
	vlvgp	%v4, %r0, %r1
	la	%r1, 152(%r9,%r11)
	vgbm	%v5, 0
	vleg	%v5, 0(%r1), 1
	vsteg	%v2, 0(%r7), 1
	vsrlb	%v2, %v2, %v1
	vaq	%v2, %v2, %v5
	vaq	%v2, %v2, %v4
	vsteg	%v2, 0(%r1), 1
	lgr	%r0, %r12
	lgr	%r1, %r13
	vgbm	%v5, 0
	vsrlb	%v2, %v2, %v1
	mlg	%r0, -8(%r9,%r2)
	mlg	%r12, 0(%r9,%r2)
	vlvgp	%v4, %r0, %r1
	la	%r1, 160(%r9,%r11)
	vleg	%v5, 0(%r1), 1
	vaq	%v2, %v2, %v5
	vgbm	%v5, 0
	vleg	%v5, 168(%r9,%r11), 1
	vaq	%v2, %v2, %v4
	vsteg	%v2, 0(%r1), 1
	vsrlb	%v2, %v2, %v1
	vlvgp	%v4, %r12, %r13
	la	%r14, 4(%r14)
	vaq	%v2, %v2, %v5
	vaq	%v2, %v2, %v4
	vsteg	%v2, 168(%r9,%r11), 1
	la	%r9, 32(%r9)
	vsrlb	%v2, %v2, %v1
	cgrjlh	%r10, %r14, .LBB5_5
# %bb.6:                                #   in Loop: Header=BB5_3 Depth=1
	cghsi	256(%r11), 0                    # 8-byte Folded Reload
	lgr	%r12, %r3
	lg	%r3, 280(%r11)                  # 8-byte Reload
	je	.LBB5_9
.LBB5_7:                                #   in Loop: Header=BB5_3 Depth=1
	sllg	%r13, %r14, 3
	la	%r1, 168(%r13,%r11)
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
	vleg	%v4, 168(%r11), 1
	vlgvg	%r0, %v4, 1
	msg	%r0, 264(%r11)                  # 8-byte Folded Reload
	vlgvg	%r7, %v0, 1
	lg	%r1, 304(%r11)                  # 8-byte Reload
	mlgr	%r6, %r0
	vlvgp	%v5, %r6, %r7
	vgbm	%v3, 0
	vleg	%v3, 0(%r1), 1
	vaq	%v4, %v5, %v4
	vsrlb	%v5, %v4, %v1
	cije	%r12, 1, .LBB5_2
# %bb.10:                               #   in Loop: Header=BB5_3 Depth=1
	clfhsi	164(%r11), 3                    # 4-byte Folded Reload
	vgbm	%v4, 0
	vlvgg	%v4, %r0, 1
	lghi	%r9, 1
	jl	.LBB5_14
# %bb.11:                               #   in Loop: Header=BB5_3 Depth=1
	lg	%r1, 272(%r11)                  # 8-byte Reload
	lghi	%r13, 0
.LBB5_12:                               #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r7, 8(%r13,%r4)
	vlgvg	%r0, %v4, 1
	vgbm	%v7, 0
	mlgr	%r6, %r0
	vlvgp	%v6, %r6, %r7
	lg	%r7, 16(%r13,%r4)
	vleg	%v7, 176(%r13,%r11), 1
	mlgr	%r6, %r0
	vaq	%v5, %v5, %v7
	vaq	%v5, %v5, %v6
	vlvgp	%v6, %r6, %r7
	lg	%r7, 24(%r13,%r4)
	vgbm	%v7, 0
	vleg	%v7, 184(%r13,%r11), 1
	mlgr	%r6, %r0
	vsteg	%v5, 168(%r13,%r11), 1
	vsrlb	%v5, %v5, %v1
	vaq	%v5, %v5, %v7
	vaq	%v5, %v5, %v6
	vlvgp	%v6, %r6, %r7
	lg	%r7, 32(%r13,%r4)
	mlgr	%r6, %r0
	vgbm	%v7, 0
	vleg	%v7, 192(%r13,%r11), 1
	vsteg	%v5, 176(%r13,%r11), 1
	vsrlb	%v5, %v5, %v1
	vaq	%v5, %v5, %v7
	vgbm	%v7, 0
	vleg	%v7, 200(%r13,%r11), 1
	vaq	%v5, %v5, %v6
	vsteg	%v5, 184(%r13,%r11), 1
	vsrlb	%v5, %v5, %v1
	vlvgp	%v6, %r6, %r7
	la	%r0, 4(%r9,%r1)
	vaq	%v5, %v5, %v7
	la	%r9, 4(%r9)
	vaq	%v5, %v5, %v6
	vsteg	%v5, 192(%r13,%r11), 1
	la	%r13, 32(%r13)
	vsrlb	%v5, %v5, %v1
	cgijlh	%r0, 1, .LBB5_12
# %bb.13:                               #   in Loop: Header=BB5_3 Depth=1
	cghsi	248(%r11), 0                    # 8-byte Folded Reload
	je	.LBB5_2
.LBB5_14:                               #   in Loop: Header=BB5_3 Depth=1
	sllg	%r13, %r9, 3
	la	%r1, 168(%r13,%r11)
	agr	%r13, %r4
	lghi	%r9, 0
.LBB5_15:                               #   Parent Loop BB5_3 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r7, 0(%r9,%r13)
	vlgvg	%r0, %v4, 1
	vgbm	%v7, 0
	mlgr	%r6, %r0
	vleg	%v7, 0(%r9,%r1), 1
	vlvgp	%v6, %r6, %r7
	vaq	%v5, %v5, %v7
	vaq	%v5, %v5, %v6
	lay	%r14, -8(%r9,%r1)
	vsteg	%v5, 0(%r14), 1
	vsrlb	%v5, %v5, %v1
	la	%r9, 8(%r9)
	cgrjlh	%r5, %r9, .LBB5_15
	j	.LBB5_2
.LBB5_16:
	vl	%v1, 168(%r11), 3
	vl	%v2, 184(%r11), 3
	vl	%v3, 200(%r11), 3
	vl	%v4, 216(%r11), 3
	lg	%r0, 232(%r11)
	j	.LBB5_18
.LBB5_17:
	vgbm	%v2, 0
	vgbm	%v3, 0
	vgbm	%v4, 0
	lghi	%r0, 0
.LBB5_18:
	vlgvg	%r1, %v1, 0
	vgbm	%v6, 0
	vlvgg	%v6, %r1, 1
	vlgvg	%r1, %v1, 1
	vgbm	%v17, 0
	vleg	%v17, 8(%r4), 1
	vgbm	%v16, 0
	vlvgg	%v16, %r1, 1
	vlgvg	%r1, %v2, 0
	vgbm	%v18, 0
	vleg	%v18, 16(%r4), 1
	vsq	%v16, %v16, %v17
	vgbm	%v17, 0
	vlvgg	%v17, %r1, 1
	vlgvg	%r1, %v2, 1
	vgbm	%v19, 0
	vleg	%v19, 24(%r4), 1
	vsq	%v17, %v17, %v18
	vgbm	%v18, 0
	vlvgg	%v18, %r1, 1
	vlgvg	%r1, %v3, 0
	vgbm	%v20, 0
	vleg	%v20, 32(%r4), 1
	vsq	%v18, %v18, %v19
	vgbm	%v19, 0
	vlvgg	%v19, %r1, 1
	vlgvg	%r1, %v3, 1
	vgbm	%v21, 0
	vleg	%v21, 40(%r4), 1
	vsq	%v6, %v6, %v0
	vlgvg	%r3, %v6, 1
	vrepib	%v0, 64
	vsq	%v19, %v19, %v20
	vgbm	%v20, 0
	vlvgg	%v20, %r1, 1
	vlgvg	%r1, %v4, 0
	vgbm	%v22, 0
	vleg	%v22, 48(%r4), 1
	vsq	%v20, %v20, %v21
	vgbm	%v21, 0
	vlvgg	%v21, %r1, 1
	vlgvg	%r1, %v4, 1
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
	vsrab	%v16, %v7, %v0
	vaq	%v7, %v17, %v16
	vlgvg	%r1, %v7, 1
	vsrab	%v16, %v7, %v0
	vaq	%v16, %v18, %v16
	vlgvg	%r3, %v16, 1
	vlvgp	%v7, %r1, %r3
	vsrab	%v16, %v16, %v0
	vaq	%v16, %v19, %v16
	vlgvg	%r1, %v16, 1
	vsrab	%v17, %v16, %v0
	vaq	%v17, %v20, %v17
	vlgvg	%r3, %v17, 1
	vlvgp	%v16, %r1, %r3
	vsrab	%v17, %v17, %v0
	vaq	%v17, %v21, %v17
	vlgvg	%r1, %v17, 1
	vsrab	%v18, %v17, %v0
	vaq	%v18, %v22, %v18
	vlgvg	%r3, %v18, 1
	vlvgp	%v17, %r1, %r3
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
	vsel	%v1, %v1, %v6, %v0
	vst	%v1, 0(%r2), 3
	vsel	%v1, %v2, %v7, %v0
	vst	%v1, 16(%r2), 3
	vsel	%v1, %v3, %v16, %v0
	vst	%v1, 32(%r2), 3
	vsel	%v0, %v4, %v17, %v0
	vst	%v0, 48(%r2), 3
	lmg	%r6, %r15, 360(%r11)
	br	%r14
.Lfunc_end5:
	.size	fastp_mul, .Lfunc_end5-fastp_mul
	.cfi_endproc
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_inverse
.LCPI6_0:
.LCPI6_1:
.LCPI6_2:
.LCPI6_3:
.LCPI6_4:
.LCPI6_5:
.LCPI6_6:
.LCPI6_7:
.LCPI6_8:
	.text
	.hidden	fastp_inverse
	.globl	fastp_inverse
	.p2align	4
	.type	fastp_inverse,@function
fastp_inverse:                          # @fastp_inverse
.Lfunc_begin6:
	.cfi_startproc
# %bb.0:
	stmg	%r6, %r15, 48(%r15)
	.cfi_offset %r6, -112
	.cfi_offset %r7, -104
	.cfi_offset %r8, -96
	.cfi_offset %r9, -88
	.cfi_offset %r10, -80
	.cfi_offset %r11, -72
	.cfi_offset %r12, -64
	.cfi_offset %r13, -56
	.cfi_offset %r14, -48
	.cfi_offset %r15, -40
	aghi	%r15, -864
	.cfi_def_cfa_offset 1024
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
	lg	%r1, 8(%r3)
	lg	%r0, 0(%r3)
	sllg	%r1, %r1, 4
	llihf	%r7, 1431655765
	rosbg	%r1, %r0, 60, 63, 4
	vlvgp	%v2, %r0, %r1
	vgmg	%v3, 4, 63
	oilf	%r7, 1431655765
	#APP
	#NO_APP
	vlvgp	%v0, %r7, %r7
	larl	%r1, .LCPI6_0
	vl	%v1, 8(%r3), 3
	vn	%v2, %v2, %v3
	vl	%v4, 0(%r1), 3
	vx	%v2, %v2, %v0
	larl	%r1, .LCPI6_1
	vst	%v2, 176(%r11), 3
	vl	%v2, 16(%r3), 3
	vesrlvg	%v1, %v1, %v4
	vl	%v4, 0(%r1), 3
	veslvg	%v2, %v2, %v4
	vo	%v1, %v2, %v1
	vn	%v1, %v1, %v3
	vx	%v1, %v1, %v0
	larl	%r1, .LCPI6_2
	vst	%v1, 192(%r11), 3
	vl	%v1, 24(%r3), 3
	vl	%v4, 0(%r1), 3
	larl	%r1, .LCPI6_3
	vl	%v2, 32(%r3), 3
	vesrlvg	%v1, %v1, %v4
	vl	%v4, 0(%r1), 3
	veslvg	%v2, %v2, %v4
	vo	%v1, %v2, %v1
	vn	%v1, %v1, %v3
	vx	%v1, %v1, %v0
	larl	%r1, .LCPI6_4
	vst	%v1, 208(%r11), 3
	vl	%v1, 40(%r3), 3
	vl	%v4, 0(%r1), 3
	larl	%r1, .LCPI6_5
	l	%r0, 56(%r3)
	vesrlvg	%v1, %v1, %v4
	vl	%v4, 0(%r1), 3
	lg	%r1, 64(%r3)
	sllg	%r1, %r1, 32
	lr	%r1, %r0
	lgr	%r0, %r7
	vl	%v2, 48(%r3), 3
	rxsbg	%r0, %r1, 4, 63, 0
	stg	%r0, 240(%r11)
	lgr	%r0, %r7
	xg	%r0, 160(%r4)
	stg	%r0, 392(%r11)
	lgr	%r0, %r7
	xg	%r0, 240(%r4)
	stg	%r0, 320(%r11)
	lgr	%r0, %r7
	xg	%r0, 168(%r4)
	stg	%r0, 400(%r11)
	lgr	%r0, %r7
	xg	%r0, 248(%r4)
	stg	%r0, 328(%r11)
	lgr	%r0, %r7
	xg	%r0, 176(%r4)
	veslvg	%v2, %v2, %v4
	stg	%r0, 408(%r11)
	lgr	%r0, %r7
	vo	%v1, %v2, %v1
	xg	%r0, 256(%r4)
	vn	%v1, %v1, %v3
	vx	%v1, %v1, %v0
	stg	%r0, 336(%r11)
	lgr	%r0, %r7
	xg	%r0, 184(%r4)
	stg	%r0, 416(%r11)
	lgr	%r0, %r7
	xg	%r0, 264(%r4)
	stg	%r0, 344(%r11)
	lgr	%r0, %r7
	xg	%r0, 192(%r4)
	stg	%r0, 424(%r11)
	lgr	%r0, %r7
	xg	%r0, 272(%r4)
	stg	%r0, 352(%r11)
	lgr	%r0, %r7
	xg	%r0, 200(%r4)
	stg	%r0, 432(%r11)
	lgr	%r0, %r7
	xg	%r0, 280(%r4)
	stg	%r0, 360(%r11)
	lgr	%r0, %r7
	xg	%r0, 208(%r4)
	stg	%r0, 440(%r11)
	lgr	%r0, %r7
	xg	%r0, 288(%r4)
	stg	%r0, 368(%r11)
	lgr	%r0, %r7
	xg	%r0, 216(%r4)
	stg	%r0, 448(%r11)
	lgr	%r0, %r7
	xg	%r0, 296(%r4)
	stg	%r0, 376(%r11)
	lgr	%r0, %r7
	xg	%r0, 224(%r4)
	stg	%r0, 456(%r11)
	lgr	%r0, %r7
	xg	%r0, 304(%r4)
	stg	%r0, 384(%r11)
	lgfr	%r0, %r5
	stg	%r2, 464(%r11)                  # 8-byte Spill
	vst	%v1, 224(%r11), 3
	stg	%r7, 248(%r11)
	stg	%r7, 256(%r11)
	stg	%r7, 264(%r11)
	stg	%r7, 272(%r11)
	stg	%r7, 280(%r11)
	stg	%r7, 288(%r11)
	stg	%r7, 296(%r11)
	stg	%r7, 304(%r11)
	stg	%r7, 312(%r11)
	stg	%r4, 600(%r11)                  # 8-byte Spill
	stg	%r0, 472(%r11)                  # 8-byte Spill
	stg	%r7, 856(%r11)                  # 8-byte Spill
	cije	%r6, 0, .LBB6_34
# %bb.1:
	mvc	168(8,%r11), 1024(%r11)
	lghi	%r8, -1
	lghi	%r10, 2
	vrepib	%v1, 60
	vrepib	%v2, 64
	lg	%r0, 472(%r11)                  # 8-byte Reload
	sllg	%r1, %r0, 3
	la	%r2, 384(%r1,%r11)
	stg	%r2, 528(%r11)                  # 8-byte Spill
	la	%r2, 168(%r1,%r11)
	stg	%r2, 520(%r11)                  # 8-byte Spill
	la	%r2, 240(%r1,%r11)
	la	%r1, 312(%r1,%r11)
	stg	%r1, 504(%r11)                  # 8-byte Spill
	llgfr	%r1, %r5
	lay	%r0, -1(%r1)
	stg	%r1, 496(%r11)                  # 8-byte Spill
	lay	%r1, -2(%r1)
	stg	%r1, 160(%r11)                  # 8-byte Spill
	risbgn	%r1, %r5, 33, 190, 0
	stg	%r0, 488(%r11)                  # 8-byte Spill
	risbgn	%r0, %r0, 0, 190, 0
	stg	%r1, 480(%r11)                  # 8-byte Spill
	lcgr	%r1, %r0
	stg	%r2, 512(%r11)                  # 8-byte Spill
	stg	%r1, 784(%r11)                  # 8-byte Spill
	stg	%r5, 592(%r11)                  # 8-byte Spill
	j	.LBB6_4
.LBB6_2:                                #   in Loop: Header=BB6_4 Depth=1
	lg	%r7, 856(%r11)                  # 8-byte Reload
	lg	%r1, 528(%r11)                  # 8-byte Reload
	stg	%r7, 0(%r1)
	lg	%r1, 520(%r11)                  # 8-byte Reload
	stg	%r7, 0(%r1)
	lg	%r1, 512(%r11)                  # 8-byte Reload
	stg	%r7, 0(%r1)
	lg	%r1, 504(%r11)                  # 8-byte Reload
	lg	%r0, 168(%r11)                  # 8-byte Reload
	stg	%r7, 0(%r1)
	cijlh	%r0, 0, .LBB6_34
.LBB6_3:                                #   in Loop: Header=BB6_4 Depth=1
	cije	%r6, 0, .LBB6_34
.LBB6_4:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB6_5 Depth 2
                                        #     Child Loop BB6_7 Depth 2
                                        #     Child Loop BB6_13 Depth 2
                                        #     Child Loop BB6_22 Depth 2
                                        #     Child Loop BB6_29 Depth 2
                                        #     Child Loop BB6_32 Depth 2
	lgr	%r0, %r7
	xg	%r0, 176(%r11)
	lgr	%r2, %r7
	xg	%r2, 392(%r11)
	risbgn	%r1, %r0, 34, 191, 0
	risbgn	%r4, %r2, 34, 191, 0
	stg	%r2, 848(%r11)                  # 8-byte Spill
	risbgn	%r3, %r2, 35, 191, 63
	lgr	%r2, %r1
	oihh	%r2, 8192
	lhi	%r14, 30
.LBB6_5:                                #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	risbgn	%r13, %r2, 63, 191, 0
	srag	%r5, %r8, 63
	#APP
	#NO_APP
	lcgr	%r13, %r13
	#APP
	#NO_APP
	ngrk	%r12, %r13, %r5
	xgr	%r5, %r3
	srag	%r2, %r2, 1
	ngr	%r5, %r13
	sgr	%r2, %r5
	ngrk	%r5, %r2, %r12
	xgr	%r12, %r8
	sgr	%r3, %r5
	aghik	%r8, %r12, -1
	brct	%r14, .LBB6_5
# %bb.6:                                #   in Loop: Header=BB6_4 Depth=1
	lgr	%r5, %r4
	mghi	%r5, 3
	xilf	%r5, 2
	lgr	%r14, %r5
	msgr	%r14, %r4
	sgrk	%r14, %r10, %r14
	msgr	%r14, %r5
	lgr	%r5, %r14
	msgr	%r5, %r4
	sgrk	%r5, %r10, %r5
	msgr	%r5, %r14
	msgr	%r4, %r5
	sllg	%r14, %r3, 31
	agfi	%r3, 536870912
	srag	%r12, %r3, 30
	sllg	%r3, %r2, 30
	agfi	%r2, 1073741824
	sgrk	%r4, %r10, %r4
	srag	%r13, %r2, 31
	stg	%r13, 832(%r11)                 # 8-byte Spill
	lgr	%r2, %r12
	msgr	%r2, %r1
	msgr	%r4, %r5
	msgr	%r1, %r13
	oilh	%r14, 16384
	sgr	%r14, %r2
	sllg	%r2, %r4, 32
	sgr	%r3, %r1
	msgr	%r3, %r2
	msgr	%r14, %r2
	srag	%r4, %r3, 32
	lg	%r3, 848(%r11)                  # 8-byte Reload
	stg	%r4, 824(%r11)                  # 8-byte Spill
	srag	%r14, %r14, 32
	lgr	%r1, %r14
	lgr	%r2, %r12
	msgr	%r1, %r3
	msgr	%r2, %r0
	agr	%r1, %r2
	lgr	%r2, %r4
	msgr	%r2, %r3
	lgr	%r3, %r13
	msgr	%r3, %r0
	agr	%r2, %r3
	risbgn	%r7, %r2, 34, 191, 34
	risbgn	%r4, %r1, 34, 191, 34
	risbgn	%r1, %r1, 35, 191, 33
	lgr	%r9, %r7
	oihh	%r7, 8192
	lhi	%r2, 30
.LBB6_7:                                #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	risbgn	%r5, %r7, 63, 191, 0
	srag	%r3, %r8, 63
	#APP
	#NO_APP
	lcgr	%r5, %r5
	#APP
	#NO_APP
	ngrk	%r13, %r5, %r3
	xgr	%r3, %r1
	srag	%r7, %r7, 1
	ngr	%r3, %r5
	sgr	%r7, %r3
	ngrk	%r3, %r7, %r13
	xgr	%r13, %r8
	sgr	%r1, %r3
	aghik	%r8, %r13, -1
	brct	%r2, .LBB6_7
# %bb.8:                                #   in Loop: Header=BB6_4 Depth=1
	lg	%r5, 592(%r11)                  # 8-byte Reload
	ahi	%r6, -1
	cijle	%r5, 0, .LBB6_2
# %bb.9:                                #   in Loop: Header=BB6_4 Depth=1
	lgr	%r2, %r4
	stg	%r14, 800(%r11)                 # 8-byte Spill
	stg	%r8, 568(%r11)                  # 8-byte Spill
	mghi	%r2, 3
	stg	%r9, 816(%r11)                  # 8-byte Spill
	stg	%r12, 792(%r11)                 # 8-byte Spill
	xilf	%r2, 2
	stg	%r6, 576(%r11)                  # 8-byte Spill
	lgr	%r3, %r2
	msgr	%r3, %r4
	sgrk	%r3, %r10, %r3
	msgr	%r3, %r2
	lgr	%r2, %r3
	msgr	%r2, %r4
	sgrk	%r2, %r10, %r2
	msgr	%r2, %r3
	msgr	%r4, %r2
	lgr	%r5, %r14
	sllg	%r14, %r1, 31
	agfi	%r1, 536870912
	sgrk	%r3, %r10, %r4
	srag	%r4, %r1, 30
	lgr	%r1, %r4
	msgr	%r1, %r9
	msgr	%r3, %r2
	oilh	%r14, 16384
	sgr	%r14, %r1
	sllg	%r1, %r3, 32
	stg	%r1, 808(%r11)                  # 8-byte Spill
	msgr	%r14, %r1
	lg	%r1, 848(%r11)                  # 8-byte Reload
	lgr	%r3, %r4
	msg	%r3, 824(%r11)                  # 8-byte Folded Reload
	srag	%r13, %r14, 32
	lgr	%r2, %r13
	msgr	%r2, %r5
	msg	%r4, 832(%r11)                  # 8-byte Folded Reload
	msgr	%r13, %r12
	lgr	%r9, %r1
	agrk	%r14, %r2, %r3
	stg	%r14, 616(%r11)                 # 8-byte Spill
	lgr	%r2, %r8
	lgr	%r3, %r9
	agrk	%r10, %r13, %r4
	stg	%r10, 624(%r11)                 # 8-byte Spill
	mlgr	%r2, %r14
	lgr	%r5, %r0
	lgr	%r12, %r4
	lgr	%r13, %r5
	mlgr	%r12, %r10
	srag	%r6, %r14, 63
	stg	%r6, 584(%r11)                  # 8-byte Spill
	srag	%r10, %r1, 63
	stg	%r10, 776(%r11)                 # 8-byte Spill
	ngr	%r14, %r10
	lgr	%r10, %r0
	ngrk	%r0, %r1, %r6
	agr	%r0, %r14
	lg	%r14, 816(%r11)                 # 8-byte Reload
	sgrk	%r0, %r2, %r0
	vlvgp	%v3, %r0, %r3
	lg	%r0, 624(%r11)                  # 8-byte Reload
	srag	%r3, %r0, 63
	stg	%r3, 608(%r11)                  # 8-byte Spill
	srag	%r2, %r10, 63
	ngr	%r0, %r2
	ngr	%r3, %r10
	agr	%r0, %r3
	sgrk	%r0, %r12, %r0
	vlvgp	%v7, %r0, %r13
	lg	%r13, 824(%r11)                 # 8-byte Reload
	vaq	%v7, %v3, %v7
	vsrlb	%v7, %v7, %v1
	vsrl	%v7, %v7, %v1
	sllg	%r0, %r7, 30
	agfi	%r7, 1073741824
	srag	%r3, %r7, 31
	msgr	%r14, %r3
	sgr	%r0, %r14
	lg	%r14, 800(%r11)                 # 8-byte Reload
	msg	%r0, 808(%r11)                  # 8-byte Folded Reload
	srag	%r0, %r0, 32
	msgr	%r14, %r0
	msgr	%r13, %r3
	msg	%r0, 792(%r11)                  # 8-byte Folded Reload
	msg	%r3, 832(%r11)                  # 8-byte Folded Reload
	agr	%r14, %r13
	stg	%r14, 560(%r11)                 # 8-byte Spill
	lgr	%r6, %r10
	mlgr	%r8, %r14
	lg	%r10, 776(%r11)                 # 8-byte Reload
	agr	%r3, %r0
	stg	%r3, 552(%r11)                  # 8-byte Spill
	mlgr	%r4, %r3
	srag	%r13, %r14, 63
	vlvgp	%v4, %r13, %r14
	stg	%r13, 536(%r11)                 # 8-byte Spill
	ngr	%r10, %r14
	ngrk	%r7, %r1, %r13
	agr	%r10, %r7
	sgrk	%r1, %r8, %r10
	vlvgp	%v16, %r1, %r9
	lg	%r10, 584(%r11)                 # 8-byte Reload
	srag	%r1, %r3, 63
	stg	%r1, 544(%r11)                  # 8-byte Spill
	vlvgp	%v3, %r1, %r3
	ngr	%r2, %r3
	ngrk	%r0, %r6, %r1
	agr	%r0, %r2
	lg	%r2, 608(%r11)                  # 8-byte Reload
	sgrk	%r0, %r4, %r0
	vlvgp	%v17, %r0, %r5
	lg	%r0, 616(%r11)                  # 8-byte Reload
	vlvgp	%v6, %r10, %r0
	lg	%r0, 624(%r11)                  # 8-byte Reload
	vaq	%v16, %v16, %v17
	vlvgp	%v5, %r2, %r0
	vlgvg	%r2, %v7, 1
	vsrlb	%v7, %v16, %v1
	vsrl	%v7, %v7, %v1
	vlgvg	%r1, %v7, 1
	lg	%r0, 592(%r11)                  # 8-byte Reload
	stg	%r1, 832(%r11)                  # 8-byte Spill
	stg	%r2, 824(%r11)                  # 8-byte Spill
	cijlh	%r0, 1, .LBB6_11
# %bb.10:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r7, 856(%r11)                  # 8-byte Reload
	j	.LBB6_17
.LBB6_11:                               #   in Loop: Header=BB6_4 Depth=1
	cghsi	160(%r11), 0                    # 8-byte Folded Reload
	je	.LBB6_15
# %bb.12:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r7, 856(%r11)                  # 8-byte Reload
	lg	%r0, 832(%r11)                  # 8-byte Reload
	lg	%r3, 824(%r11)                  # 8-byte Reload
	lghi	%r1, 1
	lghi	%r4, 0
.LBB6_13:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	stg	%r3, 824(%r11)                  # 8-byte Spill
	lgr	%r3, %r7
	xg	%r3, 400(%r4,%r11)
	vlgvg	%r9, %v6, 1
	stg	%r0, 832(%r11)                  # 8-byte Spill
	srag	%r0, %r3, 63
	srag	%r8, %r9, 63
	stg	%r0, 760(%r11)                  # 8-byte Spill
	ngrk	%r0, %r3, %r8
	stg	%r0, 800(%r11)                  # 8-byte Spill
	vlgvg	%r0, %v4, 1
	srag	%r13, %r0, 63
	stg	%r4, 848(%r11)                  # 8-byte Spill
	lgr	%r4, %r2
	lgr	%r5, %r3
	mlgr	%r4, %r9
	ngrk	%r14, %r3, %r13
	stg	%r1, 816(%r11)                  # 8-byte Spill
	stg	%r0, 696(%r11)                  # 8-byte Spill
	mlgr	%r2, %r0
	lg	%r0, 856(%r11)                  # 8-byte Reload
	lg	%r1, 848(%r11)                  # 8-byte Reload
	stg	%r2, 744(%r11)                  # 16-byte Spill
	stg	%r3, 752(%r11)                  # 16-byte Spill
	lgr	%r3, %r0
	xg	%r3, 184(%r1,%r11)
	vlgvg	%r10, %v5, 1
	stg	%r4, 712(%r11)                  # 16-byte Spill
	stg	%r5, 720(%r11)                  # 16-byte Spill
	lgr	%r4, %r2
	lgr	%r5, %r3
	srag	%r0, %r3, 63
	mlgr	%r4, %r10
	stg	%r0, 688(%r11)                  # 8-byte Spill
	srag	%r0, %r10, 63
	stg	%r0, 792(%r11)                  # 8-byte Spill
	ngr	%r0, %r3
	stg	%r0, 704(%r11)                  # 8-byte Spill
	vlgvg	%r12, %v3, 1
	stg	%r4, 656(%r11)                  # 16-byte Spill
	stg	%r5, 664(%r11)                  # 16-byte Spill
	lg	%r0, 856(%r11)                  # 8-byte Reload
	lg	%r4, 848(%r11)                  # 8-byte Reload
	srag	%r1, %r12, 63
	lgr	%r7, %r0
	xg	%r7, 408(%r4,%r11)
	stg	%r1, 808(%r11)                  # 8-byte Spill
	ngr	%r1, %r3
	mlgr	%r2, %r12
	stg	%r2, 672(%r11)                  # 16-byte Spill
	stg	%r3, 680(%r11)                  # 16-byte Spill
	lg	%r0, 712(%r11)                  # 16-byte Reload
	ngr	%r13, %r7
	stg	%r13, 640(%r11)                 # 8-byte Spill
	lg	%r13, 760(%r11)                 # 8-byte Reload
	lgr	%r2, %r9
	stg	%r1, 728(%r11)                  # 8-byte Spill
	lg	%r1, 720(%r11)                  # 16-byte Reload
	ngr	%r9, %r13
	ngr	%r8, %r7
	lg	%r3, 688(%r11)                  # 8-byte Reload
	stg	%r8, 648(%r11)                  # 8-byte Spill
	lgr	%r4, %r6
	lgr	%r5, %r7
	mlgr	%r4, %r2
	lg	%r8, 696(%r11)                  # 8-byte Reload
	stg	%r14, 776(%r11)                 # 8-byte Spill
	stg	%r12, 632(%r11)                 # 8-byte Spill
	ag	%r9, 800(%r11)                  # 8-byte Folded Reload
	sgrk	%r9, %r0, %r9
	vlvgp	%v7, %r9, %r1
	lg	%r0, 656(%r11)                  # 16-byte Reload
	lg	%r1, 664(%r11)                  # 16-byte Reload
	ngrk	%r9, %r3, %r10
	ngr	%r13, %r8
	ag	%r9, 704(%r11)                  # 8-byte Folded Reload
	sgrk	%r9, %r0, %r9
	vlvgp	%v16, %r9, %r1
	lg	%r0, 744(%r11)                  # 16-byte Reload
	lg	%r1, 752(%r11)                  # 16-byte Reload
	ag	%r13, 776(%r11)                 # 8-byte Folded Reload
	sgrk	%r13, %r0, %r13
	vlvgp	%v17, %r13, %r1
	lg	%r0, 672(%r11)                  # 16-byte Reload
	lg	%r1, 680(%r11)                  # 16-byte Reload
	lgr	%r9, %r2
	ngr	%r3, %r12
	lg	%r2, 728(%r11)                  # 8-byte Reload
	lg	%r13, 848(%r11)                 # 8-byte Reload
	agr	%r2, %r3
	sgrk	%r2, %r0, %r2
	vlvgp	%v18, %r2, %r1
	lg	%r0, 856(%r11)                  # 8-byte Reload
	lg	%r1, 824(%r11)                  # 8-byte Reload
	lgr	%r3, %r0
	srag	%r14, %r7, 63
	xg	%r3, 192(%r13,%r11)
	ngr	%r9, %r14
	mlgr	%r6, %r8
	ag	%r9, 648(%r11)                  # 8-byte Folded Reload
	lgr	%r12, %r2
	lgr	%r13, %r3
	mlgr	%r12, %r10
	sgrk	%r9, %r4, %r9
	vlvgp	%v19, %r9, %r5
	lg	%r5, 792(%r11)                  # 8-byte Reload
	srag	%r4, %r3, 63
	ngr	%r10, %r4
	ngr	%r5, %r3
	agr	%r5, %r10
	sgrk	%r5, %r12, %r5
	vlvgp	%v20, %r5, %r13
	lg	%r5, 808(%r11)                  # 8-byte Reload
	lg	%r13, 632(%r11)                 # 8-byte Reload
	ngr	%r5, %r3
	mlgr	%r2, %r13
	ngr	%r14, %r8
	ag	%r14, 640(%r11)                 # 8-byte Folded Reload
	ngr	%r4, %r13
	sgrk	%r14, %r6, %r14
	vlvgp	%v21, %r14, %r7
	agr	%r4, %r5
	lgr	%r7, %r0
	sgrk	%r0, %r2, %r4
	vlvgp	%v22, %r0, %r3
	lg	%r4, 848(%r11)                  # 8-byte Reload
	lg	%r2, 816(%r11)                  # 8-byte Reload
	srag	%r0, %r1, 63
	vlvgp	%v23, %r0, %r1
	lg	%r1, 832(%r11)                  # 8-byte Reload
	vaq	%v7, %v7, %v23
	vaq	%v7, %v7, %v16
	srag	%r0, %r1, 63
	vlvgp	%v16, %r0, %r1
	vaq	%v16, %v17, %v16
	vlgvg	%r1, %v7, 1
	vsrlb	%v7, %v7, %v1
	vaq	%v16, %v16, %v18
	vsrl	%v7, %v7, %v1
	vlgvg	%r0, %v16, 1
	vsrlb	%v16, %v16, %v1
	vrepg	%v7, %v7, 1
	vsrab	%v7, %v7, %v2
	vsrl	%v16, %v16, %v1
	vrepg	%v16, %v16, 1
	vaq	%v7, %v19, %v7
	vsrab	%v16, %v16, %v2
	vaq	%v7, %v7, %v20
	vaq	%v16, %v21, %v16
	vaq	%v16, %v16, %v22
	vsrlb	%v17, %v7, %v1
	vsrlb	%v18, %v16, %v1
	vsrl	%v17, %v17, %v1
	vsrl	%v18, %v18, %v1
	vlgvg	%r3, %v17, 1
	nihh	%r1, 4095
	xgr	%r1, %r7
	stg	%r1, 392(%r4,%r11)
	vlgvg	%r1, %v7, 1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 176(%r4,%r11)
	vlgvg	%r0, %v16, 1
	nihh	%r1, 4095
	xgr	%r1, %r7
	stg	%r1, 400(%r4,%r11)
	lg	%r1, 784(%r11)                  # 8-byte Reload
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 184(%r4,%r11)
	la	%r0, 2(%r2,%r1)
	cghi	%r0, 1
	vlgvg	%r0, %v18, 1
	la	%r1, 2(%r2)
	la	%r4, 16(%r4)
	jlh	.LBB6_13
# %bb.14:                               #   in Loop: Header=BB6_4 Depth=1
	stg	%r0, 832(%r11)                  # 8-byte Spill
	lg	%r0, 488(%r11)                  # 8-byte Reload
	lg	%r10, 584(%r11)                 # 8-byte Reload
	tmll	%r0, 1
	stg	%r3, 824(%r11)                  # 8-byte Spill
	jne	.LBB6_16
	j	.LBB6_17
.LBB6_15:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r7, 856(%r11)                  # 8-byte Reload
	lghi	%r1, 1
.LBB6_16:                               #   in Loop: Header=BB6_4 Depth=1
	sllg	%r1, %r1, 3
	lgr	%r5, %r7
	xg	%r5, 392(%r1,%r11)
	vlgvg	%r14, %v6, 1
	lgr	%r8, %r4
	lgr	%r9, %r5
	mlgr	%r8, %r14
	srag	%r0, %r14, 63
	ngrk	%r13, %r5, %r0
	srag	%r0, %r5, 63
	lgr	%r3, %r7
	xg	%r3, 176(%r1,%r11)
	ngrk	%r12, %r0, %r14
	agr	%r13, %r12
	sgrk	%r14, %r8, %r13
	vlgvg	%r13, %v5, 1
	vlvgp	%v7, %r14, %r9
	lgr	%r8, %r2
	lgr	%r9, %r3
	mlgr	%r8, %r13
	srag	%r14, %r13, 63
	ngrk	%r12, %r3, %r14
	srag	%r14, %r3, 63
	ngr	%r13, %r14
	agr	%r13, %r12
	lg	%r12, 824(%r11)                 # 8-byte Reload
	sgrk	%r13, %r8, %r13
	vlvgp	%v16, %r13, %r9
	srag	%r13, %r12, 63
	vlvgp	%v17, %r13, %r12
	vlgvg	%r13, %v4, 1
	vaq	%v7, %v7, %v17
	vaq	%v7, %v7, %v16
	srag	%r12, %r13, 63
	ngr	%r12, %r5
	mlgr	%r4, %r13
	ngr	%r0, %r13
	vlgvg	%r13, %v3, 1
	agr	%r0, %r12
	srag	%r12, %r13, 63
	ngr	%r12, %r3
	ngr	%r14, %r13
	mlgr	%r2, %r13
	sgrk	%r0, %r4, %r0
	vlvgp	%v16, %r0, %r5
	agr	%r14, %r12
	sgrk	%r0, %r2, %r14
	vlvgp	%v17, %r0, %r3
	lg	%r2, 832(%r11)                  # 8-byte Reload
	srag	%r0, %r2, 63
	vlvgp	%v18, %r0, %r2
	vaq	%v16, %v16, %v18
	vaq	%v16, %v16, %v17
	vsrlb	%v17, %v7, %v1
	vsrl	%v17, %v17, %v1
	vlgvg	%r0, %v17, 1
	vsrlb	%v17, %v16, %v1
	vsrl	%v17, %v17, %v1
	stg	%r0, 824(%r11)                  # 8-byte Spill
	vlgvg	%r0, %v17, 1
	stg	%r0, 832(%r11)                  # 8-byte Spill
	vlgvg	%r0, %v16, 1
	vlgvg	%r2, %v7, 1
	nihh	%r2, 4095
	nihh	%r0, 4095
	xgr	%r2, %r7
	stg	%r2, 384(%r1,%r11)
	xgr	%r0, %r7
	stg	%r0, 168(%r1,%r11)
.LBB6_17:                               #   in Loop: Header=BB6_4 Depth=1
	lgr	%r1, %r7
	xg	%r1, 248(%r11)
	lg	%r6, 616(%r11)                  # 8-byte Reload
	lgr	%r4, %r0
	lgr	%r5, %r1
	lgr	%r3, %r7
	mlgr	%r4, %r6
	xg	%r3, 320(%r11)
	lg	%r8, 624(%r11)                  # 8-byte Reload
	lgr	%r12, %r2
	lgr	%r13, %r3
	ngrk	%r14, %r1, %r10
	srag	%r10, %r1, 63
	mlgr	%r12, %r8
	ngrk	%r9, %r10, %r6
	stg	%r1, 848(%r11)                  # 8-byte Spill
	agr	%r14, %r9
	lg	%r9, 536(%r11)                  # 8-byte Reload
	sgrk	%r14, %r4, %r14
	vlvgp	%v7, %r14, %r5
	lg	%r4, 608(%r11)                  # 8-byte Reload
	srag	%r5, %r3, 63
	ngr	%r4, %r3
	ngrk	%r14, %r5, %r8
	agr	%r4, %r14
	sgrk	%r14, %r12, %r4
	lg	%r4, 560(%r11)                  # 8-byte Reload
	vlvgp	%v16, %r14, %r13
	vaq	%v7, %v7, %v16
	ngr	%r9, %r1
	lgr	%r8, %r1
	ngr	%r10, %r4
	mlgr	%r0, %r4
	agr	%r10, %r9
	lgr	%r13, %r6
	lg	%r6, 600(%r11)                  # 8-byte Reload
	sgrk	%r14, %r0, %r10
	lg	%r10, 552(%r11)                 # 8-byte Reload
	vlvgp	%v17, %r14, %r1
	lg	%r1, 72(%r6)
	msgr	%r8, %r13
	lg	%r13, 544(%r11)                 # 8-byte Reload
	lgr	%r0, %r3
	lgr	%r14, %r3
	ngr	%r13, %r3
	mlgr	%r2, %r10
	ngr	%r5, %r10
	agr	%r5, %r13
	lg	%r13, 80(%r6)
	sgrk	%r5, %r2, %r5
	vlvgp	%v18, %r5, %r3
	lg	%r2, 824(%r11)                  # 8-byte Reload
	lg	%r3, 528(%r11)                  # 8-byte Reload
	vaq	%v17, %v17, %v18
	lg	%r5, 592(%r11)                  # 8-byte Reload
	xgr	%r2, %r7
	stg	%r2, 0(%r3)
	lg	%r2, 832(%r11)                  # 8-byte Reload
	lg	%r3, 520(%r11)                  # 8-byte Reload
	msg	%r0, 624(%r11)                  # 8-byte Folded Reload
	xgr	%r2, %r7
	stg	%r2, 0(%r3)
	lg	%r2, 848(%r11)                  # 8-byte Reload
	msgr	%r14, %r10
	msgr	%r2, %r4
	agr	%r0, %r8
	msgr	%r0, %r1
	agrk	%r4, %r14, %r2
	msgr	%r4, %r1
	nihh	%r0, 4095
	lgr	%r8, %r12
	lgr	%r9, %r13
	nihh	%r4, 4095
	mlgr	%r8, %r0
	mlgr	%r12, %r4
	vlvgp	%v19, %r8, %r9
	vaq	%v7, %v7, %v19
	vlvgp	%v16, %r12, %r13
	vsrlb	%v7, %v7, %v1
	vaq	%v16, %v17, %v16
	vsrl	%v7, %v7, %v1
	vlgvg	%r3, %v7, 1
	vsrlb	%v7, %v16, %v1
	vsrl	%v7, %v7, %v1
	vlgvg	%r1, %v7, 1
	cijlh	%r5, 1, .LBB6_20
# %bb.18:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r2, 512(%r11)                  # 8-byte Reload
	xgrk	%r0, %r7, %r3
	stg	%r0, 0(%r2)
	lg	%r2, 504(%r11)                  # 8-byte Reload
	lg	%r0, 168(%r11)                  # 8-byte Reload
	xgr	%r1, %r7
	stg	%r1, 0(%r2)
	cijlh	%r0, 0, .LBB6_27
.LBB6_19:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r6, 576(%r11)                  # 8-byte Reload
	lg	%r8, 568(%r11)                  # 8-byte Reload
	lghi	%r10, 2
	cijlh	%r6, 0, .LBB6_4
	j	.LBB6_34
.LBB6_20:                               #   in Loop: Header=BB6_4 Depth=1
	cghsi	160(%r11), 0                    # 8-byte Folded Reload
	vgbm	%v16, 0
	vgbm	%v7, 0
	vlvgg	%v16, %r0, 1
	vlvgg	%v7, %r4, 1
	je	.LBB6_24
# %bb.21:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r2, 1
	lghi	%r4, 0
.LBB6_22:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lg	%r13, 88(%r4,%r6)
	vlgvg	%r14, %v16, 1
	lg	%r9, 96(%r4,%r6)
	stg	%r12, 832(%r11)                 # 16-byte Spill
	stg	%r13, 840(%r11)                 # 16-byte Spill
	stg	%r8, 760(%r11)                  # 16-byte Spill
	mlgr	%r12, %r14
	stg	%r9, 768(%r11)                  # 16-byte Spill
	stg	%r12, 728(%r11)                 # 16-byte Spill
	stg	%r13, 736(%r11)                 # 16-byte Spill
	mlgr	%r8, %r14
	lgr	%r13, %r7
	xg	%r13, 256(%r4,%r11)
	stg	%r8, 744(%r11)                  # 16-byte Spill
	stg	%r9, 752(%r11)                  # 16-byte Spill
	vlgvg	%r8, %v6, 1
	srag	%r0, %r13, 63
	stg	%r0, 632(%r11)                  # 8-byte Spill
	srag	%r0, %r8, 63
	stg	%r0, 688(%r11)                  # 8-byte Spill
	ngr	%r0, %r13
	stg	%r0, 616(%r11)                  # 8-byte Spill
	vlgvg	%r0, %v4, 1
	stg	%r1, 800(%r11)                  # 8-byte Spill
	stg	%r4, 848(%r11)                  # 8-byte Spill
	srag	%r1, %r0, 63
	stg	%r3, 792(%r11)                  # 8-byte Spill
	stg	%r2, 776(%r11)                  # 8-byte Spill
	stg	%r0, 808(%r11)                  # 8-byte Spill
	stg	%r1, 672(%r11)                  # 8-byte Spill
	ngr	%r1, %r13
	lgr	%r2, %r12
	lgr	%r3, %r13
	lg	%r14, 848(%r11)                 # 8-byte Reload
	vlgvg	%r10, %v5, 1
	mlgr	%r12, %r0
	mlgr	%r2, %r8
	lg	%r0, 856(%r11)                  # 8-byte Reload
	lgr	%r5, %r0
	xg	%r5, 328(%r14,%r11)
	vlgvg	%r14, %v3, 1
	srag	%r0, %r10, 63
	stg	%r0, 656(%r11)                  # 8-byte Spill
	ngr	%r0, %r5
	stg	%r0, 608(%r11)                  # 8-byte Spill
	srag	%r0, %r14, 63
	stg	%r0, 640(%r11)                  # 8-byte Spill
	ngr	%r0, %r5
	stg	%r1, 704(%r11)                  # 8-byte Spill
	srag	%r9, %r5, 63
	stg	%r14, 648(%r11)                 # 8-byte Spill
	lgr	%r1, %r5
	stg	%r0, 696(%r11)                  # 8-byte Spill
	lgr	%r0, %r4
	lg	%r6, 832(%r11)                  # 16-byte Reload
	mlgr	%r4, %r14
	mlgr	%r0, %r10
	vlgvg	%r14, %v7, 1
	lg	%r7, 840(%r11)                  # 16-byte Reload
	stg	%r14, 712(%r11)                 # 8-byte Spill
	mlgr	%r6, %r14
	stg	%r6, 832(%r11)                  # 16-byte Spill
	stg	%r7, 840(%r11)                  # 16-byte Spill
	lg	%r6, 632(%r11)                  # 8-byte Reload
	ngrk	%r7, %r6, %r8
	ag	%r7, 616(%r11)                  # 8-byte Folded Reload
	lg	%r14, 808(%r11)                 # 8-byte Reload
	sgrk	%r7, %r2, %r7
	vlvgp	%v17, %r7, %r3
	ngrk	%r2, %r9, %r10
	stg	%r9, 624(%r11)                  # 8-byte Spill
	stg	%r10, 824(%r11)                 # 8-byte Spill
	ngr	%r6, %r14
	ag	%r2, 608(%r11)                  # 8-byte Folded Reload
	stg	%r6, 608(%r11)                  # 8-byte Spill
	sgrk	%r2, %r0, %r2
	vlvgp	%v18, %r2, %r1
	lg	%r0, 856(%r11)                  # 8-byte Reload
	lgr	%r3, %r0
	lg	%r1, 848(%r11)                  # 8-byte Reload
	xg	%r3, 264(%r1,%r11)
	lgr	%r6, %r2
	lgr	%r7, %r3
	lg	%r0, 688(%r11)                  # 8-byte Reload
	lg	%r10, 648(%r11)                 # 8-byte Reload
	ngr	%r0, %r3
	stg	%r0, 632(%r11)                  # 8-byte Spill
	lg	%r0, 672(%r11)                  # 8-byte Reload
	ngr	%r0, %r3
	stg	%r0, 688(%r11)                  # 8-byte Spill
	srag	%r0, %r3, 63
	mlgr	%r2, %r14
	stg	%r0, 616(%r11)                  # 8-byte Spill
	lg	%r0, 856(%r11)                  # 8-byte Reload
	lgr	%r1, %r0
	lg	%r14, 848(%r11)                 # 8-byte Reload
	xg	%r1, 336(%r14,%r11)
	lgr	%r9, %r1
	lg	%r14, 656(%r11)                 # 8-byte Reload
	ngr	%r14, %r1
	stg	%r14, 656(%r11)                 # 8-byte Spill
	lg	%r14, 640(%r11)                 # 8-byte Reload
	ngr	%r14, %r1
	stg	%r14, 672(%r11)                 # 8-byte Spill
	srag	%r14, %r1, 63
	stg	%r14, 640(%r11)                 # 8-byte Spill
	lg	%r14, 704(%r11)                 # 8-byte Reload
	ag	%r14, 608(%r11)                 # 8-byte Folded Reload
	sgrk	%r14, %r12, %r14
	vlvgp	%v19, %r14, %r13
	lgr	%r13, %r10
	lg	%r14, 624(%r11)                 # 8-byte Reload
	ngr	%r14, %r10
	stg	%r8, 816(%r11)                  # 8-byte Spill
	lgr	%r8, %r0
	ag	%r14, 696(%r11)                 # 8-byte Folded Reload
	mlgr	%r0, %r10
	mlg	%r6, 816(%r11)                  # 8-byte Folded Reload
	mlg	%r8, 824(%r11)                  # 8-byte Folded Reload
	lg	%r10, 824(%r11)                 # 8-byte Reload
	sgrk	%r14, %r4, %r14
	vlvgp	%v20, %r14, %r5
	lg	%r4, 816(%r11)                  # 8-byte Reload
	lg	%r5, 616(%r11)                  # 8-byte Reload
	lg	%r14, 640(%r11)                 # 8-byte Reload
	ngr	%r4, %r5
	ag	%r4, 632(%r11)                  # 8-byte Folded Reload
	ngr	%r10, %r14
	ag	%r10, 656(%r11)                 # 8-byte Folded Reload
	sgrk	%r4, %r6, %r4
	vlvgp	%v21, %r4, %r7
	lg	%r7, 856(%r11)                  # 8-byte Reload
	lg	%r6, 600(%r11)                  # 8-byte Reload
	sgrk	%r4, %r8, %r10
	vlvgp	%v22, %r4, %r9
	lg	%r4, 808(%r11)                  # 8-byte Reload
	ngr	%r4, %r5
	ag	%r4, 688(%r11)                  # 8-byte Folded Reload
	sgrk	%r4, %r2, %r4
	vlvgp	%v23, %r4, %r3
	lg	%r4, 848(%r11)                  # 8-byte Reload
	lg	%r3, 768(%r11)                  # 16-byte Reload
	ngrk	%r2, %r14, %r13
	ag	%r2, 672(%r11)                  # 8-byte Folded Reload
	sgrk	%r2, %r0, %r2
	vlvgp	%v24, %r2, %r1
	lg	%r1, 792(%r11)                  # 8-byte Reload
	lg	%r2, 760(%r11)                  # 16-byte Reload
	srag	%r0, %r1, 63
	mlg	%r2, 712(%r11)                  # 8-byte Folded Reload
	vlvgp	%v25, %r0, %r1
	lg	%r1, 800(%r11)                  # 8-byte Reload
	vaq	%v17, %v17, %v25
	vaq	%v17, %v17, %v18
	srag	%r0, %r1, 63
	vlvgp	%v26, %r0, %r1
	lg	%r0, 728(%r11)                  # 16-byte Reload
	lg	%r1, 736(%r11)                  # 16-byte Reload
	vlvgp	%v27, %r0, %r1
	lg	%r0, 832(%r11)                  # 16-byte Reload
	lg	%r1, 840(%r11)                  # 16-byte Reload
	vlvgp	%v28, %r0, %r1
	vaq	%v17, %v17, %v27
	vaq	%v18, %v19, %v26
	vaq	%v18, %v18, %v20
	vaq	%v18, %v18, %v28
	vlvgp	%v19, %r2, %r3
	lg	%r0, 744(%r11)                  # 16-byte Reload
	lg	%r1, 752(%r11)                  # 16-byte Reload
	vlvgp	%v29, %r0, %r1
	vlgvg	%r0, %v17, 1
	vsrlb	%v17, %v17, %v1
	nihh	%r0, 4095
	xgr	%r0, %r7
	vsrl	%v17, %v17, %v1
	vrepg	%v17, %v17, 1
	vsrab	%v17, %v17, %v2
	vaq	%v17, %v21, %v17
	vaq	%v17, %v17, %v22
	vaq	%v17, %v17, %v29
	vlgvg	%r1, %v17, 1
	nihh	%r1, 4095
	xgr	%r1, %r7
	stg	%r0, 248(%r4,%r11)
	vlgvg	%r0, %v18, 1
	vsrlb	%v18, %v18, %v1
	vsrl	%v18, %v18, %v1
	vrepg	%v18, %v18, 1
	vsrab	%v18, %v18, %v2
	vaq	%v18, %v23, %v18
	vaq	%v18, %v18, %v24
	vaq	%v18, %v18, %v19
	vsrlb	%v19, %v17, %v1
	vsrlb	%v20, %v18, %v1
	lg	%r2, 776(%r11)                  # 8-byte Reload
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 320(%r4,%r11)
	vlgvg	%r0, %v18, 1
	stg	%r1, 256(%r4,%r11)
	vsrl	%v19, %v19, %v1
	vsrl	%v20, %v20, %v1
	nihh	%r0, 4095
	xgr	%r0, %r7
	lg	%r1, 784(%r11)                  # 8-byte Reload
	vlgvg	%r3, %v19, 1
	stg	%r0, 328(%r4,%r11)
	la	%r0, 2(%r2,%r1)
	vlgvg	%r1, %v20, 1
	la	%r2, 2(%r2)
	la	%r4, 16(%r4)
	cgijlh	%r0, 1, .LBB6_22
# %bb.23:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 488(%r11)                  # 8-byte Reload
	tmll	%r0, 1
	jne	.LBB6_25
	j	.LBB6_26
.LBB6_24:                               #   in Loop: Header=BB6_4 Depth=1
	lghi	%r2, 1
.LBB6_25:                               #   in Loop: Header=BB6_4 Depth=1
	stg	%r1, 800(%r11)                  # 8-byte Spill
	sllg	%r1, %r2, 3
	lgr	%r9, %r7
	xg	%r9, 248(%r1,%r11)
	vlgvg	%r0, %v6, 1
	lgr	%r4, %r8
	lgr	%r5, %r9
	srag	%r2, %r0, 63
	stg	%r3, 792(%r11)                  # 8-byte Spill
	mlgr	%r4, %r0
	lgr	%r13, %r7
	xg	%r13, 320(%r1,%r11)
	ngrk	%r3, %r9, %r2
	srag	%r2, %r9, 63
	ngr	%r0, %r2
	agr	%r0, %r3
	vlgvg	%r3, %v5, 1
	sgrk	%r0, %r4, %r0
	vlvgp	%v6, %r0, %r5
	lgr	%r4, %r12
	lgr	%r5, %r13
	srag	%r0, %r3, 63
	mlgr	%r4, %r3
	ngrk	%r14, %r13, %r0
	srag	%r0, %r13, 63
	ngr	%r3, %r0
	agr	%r3, %r14
	vlgvg	%r14, %v4, 1
	srag	%r10, %r14, 63
	sgrk	%r3, %r4, %r3
	vlvgp	%v4, %r3, %r5
	vlgvg	%r3, %v3, 1
	ngr	%r10, %r9
	srag	%r4, %r3, 63
	ngr	%r2, %r14
	mlgr	%r8, %r14
	ngrk	%r14, %r13, %r4
	agr	%r2, %r10
	vlgvg	%r10, %v16, 1
	mlgr	%r12, %r3
	sgrk	%r2, %r8, %r2
	vlvgp	%v3, %r2, %r9
	ngr	%r0, %r3
	lg	%r3, 80(%r1,%r6)
	agr	%r0, %r14
	lg	%r14, 792(%r11)                 # 8-byte Reload
	lgr	%r4, %r2
	lgr	%r5, %r3
	sgrk	%r0, %r12, %r0
	mlgr	%r4, %r10
	vlvgp	%v5, %r0, %r13
	vlvgp	%v17, %r4, %r5
	srag	%r0, %r14, 63
	vlvgp	%v16, %r0, %r14
	vlgvg	%r0, %v7, 1
	lg	%r14, 800(%r11)                 # 8-byte Reload
	mlgr	%r2, %r0
	vaq	%v6, %v6, %v16
	vaq	%v4, %v6, %v4
	vaq	%v4, %v4, %v17
	vlvgp	%v18, %r2, %r3
	srag	%r0, %r14, 63
	vlvgp	%v7, %r0, %r14
	vaq	%v3, %v3, %v7
	vlgvg	%r0, %v4, 1
	vaq	%v3, %v3, %v5
	vaq	%v3, %v3, %v18
	vsrlb	%v5, %v4, %v1
	vsrl	%v5, %v5, %v1
	vlgvg	%r3, %v5, 1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 240(%r1,%r11)
	vlgvg	%r0, %v3, 1
	vsrlb	%v3, %v3, %v1
	vsrl	%v3, %v3, %v1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 312(%r1,%r11)
	vlgvg	%r1, %v3, 1
.LBB6_26:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r2, 512(%r11)                  # 8-byte Reload
	xgrk	%r0, %r7, %r3
	stg	%r0, 0(%r2)
	lg	%r2, 504(%r11)                  # 8-byte Reload
	lg	%r0, 168(%r11)                  # 8-byte Reload
	lg	%r5, 592(%r11)                  # 8-byte Reload
	xgr	%r1, %r7
	stg	%r1, 0(%r2)
	cije	%r0, 0, .LBB6_19
.LBB6_27:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r6, 576(%r11)                  # 8-byte Reload
	lg	%r8, 568(%r11)                  # 8-byte Reload
	lghi	%r2, 0
	lghi	%r0, 0
	lghi	%r10, 2
	cije	%r5, 1, .LBB6_31
# %bb.28:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r0, 480(%r11)                  # 8-byte Reload
	vgbm	%v3, 0
	la	%r1, 176(%r11)
.LBB6_29:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	vl	%v4, 0(%r1), 3
	vx	%v4, %v4, %v0
	vo	%v3, %v4, %v3
	aghi	%r0, -2
	la	%r1, 16(%r1)
	jne	.LBB6_29
# %bb.30:                               #   in Loop: Header=BB6_4 Depth=1
	vrepg	%v4, %v3, 1
	vo	%v3, %v3, %v4
	lg	%r2, 480(%r11)                  # 8-byte Reload
	cg	%r2, 496(%r11)                  # 8-byte Folded Reload
	vlgvg	%r0, %v3, 0
	je	.LBB6_33
.LBB6_31:                               #   in Loop: Header=BB6_4 Depth=1
	lg	%r1, 496(%r11)                  # 8-byte Reload
	sgr	%r1, %r2
	sllg	%r2, %r2, 3
	la	%r2, 176(%r2,%r11)
.LBB6_32:                               #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	lgr	%r3, %r7
	xg	%r3, 0(%r2)
	ogr	%r0, %r3
	la	%r2, 8(%r2)
	brctg	%r1, .LBB6_32
.LBB6_33:                               #   in Loop: Header=BB6_4 Depth=1
	cgijlh	%r0, 0, .LBB6_3
.LBB6_34:
	lg	%r6, 600(%r11)                  # 8-byte Reload
	lgr	%r1, %r7
	xg	%r1, 88(%r6)
	stg	%r1, 328(%r11)
	lgr	%r1, %r7
	xg	%r1, 96(%r6)
	stg	%r1, 336(%r11)
	lgr	%r1, %r7
	xg	%r1, 104(%r6)
	stg	%r1, 344(%r11)
	lgr	%r1, %r7
	xg	%r1, 112(%r6)
	stg	%r1, 352(%r11)
	lgr	%r1, %r7
	xg	%r1, 120(%r6)
	stg	%r1, 360(%r11)
	lgr	%r1, %r7
	xg	%r1, 128(%r6)
	stg	%r1, 368(%r11)
	lgr	%r1, %r7
	xg	%r1, 136(%r6)
	stg	%r1, 376(%r11)
	lgr	%r1, %r7
	xg	%r1, 144(%r6)
	lg	%r0, 392(%r11)
	vrepib	%v1, 64
	vlrepg	%v2, 80(%r6)
	stg	%r1, 384(%r11)
	lgr	%r1, %r7
	cijle	%r5, 0, .LBB6_42
# %bb.35:
	lgr	%r13, %r7
	xgr	%r0, %r7
	risbgn	%r0, %r0, 8, 136, 54
	vsrab	%v2, %v2, %v1
	vlgvg	%r3, %v2, 1
	vrepib	%v4, 59
	xg	%r13, 248(%r11)
	vslb	%v2, %v2, %v4
	vsl	%v2, %v2, %v4
	llihh	%r1, 64
	sgrk	%r0, %r1, %r0
	lgr	%r8, %r13
	msgr	%r8, %r0
	sllg	%r1, %r3, 59
	agr	%r1, %r8
	msg	%r1, 72(%r6)
	srag	%r4, %r0, 63
	srag	%r14, %r13, 63
	ngrk	%r10, %r13, %r4
	lgr	%r9, %r5
	risbgn	%r5, %r1, 4, 137, 0
	mlgr	%r12, %r0
	mlgr	%r2, %r5
	vlvgp	%v4, %r2, %r3
	ngr	%r14, %r0
	agr	%r14, %r10
	sgrk	%r1, %r12, %r14
	vlvgp	%v3, %r1, %r13
	vaq	%v2, %v3, %v2
	vaq	%v2, %v2, %v4
	vrepib	%v3, 60
	vsrlb	%v2, %v2, %v3
	vsrl	%v2, %v2, %v3
	vlgvg	%r1, %v2, 1
	lgr	%r14, %r9
	cije	%r14, 1, .LBB6_41
# %bb.36:
	vlvgp	%v3, %r4, %r0
	vgbm	%v2, 0
	vlvgg	%v2, %r5, 1
	lghi	%r2, 1
	cije	%r14, 2, .LBB6_40
# %bb.37:
	vrepib	%v4, 59
	vrepib	%v5, 60
	vrepib	%v6, 64
	llgfr	%r0, %r14
	aghi	%r0, -1
	stg	%r0, 776(%r11)                  # 8-byte Spill
	risbgn	%r0, %r0, 0, 190, 0
	lcgr	%r2, %r0
	vlgvg	%r0, %v3, 1
	stg	%r0, 800(%r11)                  # 8-byte Spill
	lg	%r4, 800(%r11)                  # 8-byte Reload
	stg	%r2, 808(%r11)                  # 8-byte Spill
	srag	%r0, %r0, 63
	stg	%r0, 792(%r11)                  # 8-byte Spill
	vlgvg	%r0, %v2, 1
	stg	%r0, 784(%r11)                  # 8-byte Spill
	lg	%r10, 784(%r11)                 # 8-byte Reload
	lghi	%r2, 1
	lghi	%r5, 0
.LBB6_38:                               # =>This Inner Loop Header: Depth=1
	lgr	%r9, %r7
	xg	%r9, 256(%r5,%r11)
	lgr	%r13, %r7
	xg	%r13, 328(%r5,%r11)
	srag	%r0, %r9, 63
	stg	%r0, 848(%r11)                  # 8-byte Spill
	lgr	%r0, %r1
	lg	%r1, 792(%r11)                  # 8-byte Reload
	srag	%r12, %r13, 63
	vlvgp	%v7, %r12, %r13
	lg	%r13, 856(%r11)                 # 8-byte Reload
	stg	%r2, 816(%r11)                  # 8-byte Spill
	ngrk	%r2, %r9, %r1
	srag	%r14, %r0, 63
	stg	%r2, 832(%r11)                  # 8-byte Spill
	mlgr	%r8, %r4
	lg	%r3, 88(%r5,%r6)
	lgr	%r7, %r13
	xg	%r7, 264(%r5,%r11)
	mlgr	%r2, %r10
	vlvgp	%v16, %r14, %r0
	lg	%r14, 848(%r11)                 # 8-byte Reload
	ngr	%r14, %r4
	ag	%r14, 832(%r11)                 # 8-byte Folded Reload
	srag	%r13, %r7, 63
	vslb	%v7, %v7, %v4
	ngr	%r1, %r7
	stg	%r1, 824(%r11)                  # 8-byte Spill
	vsl	%v7, %v7, %v4
	mlgr	%r6, %r4
	lg	%r1, 600(%r11)                  # 8-byte Reload
	vlvgp	%v18, %r2, %r3
	lg	%r3, 96(%r5,%r1)
	mlgr	%r2, %r10
	lg	%r12, 816(%r11)                 # 8-byte Reload
	sgrk	%r0, %r8, %r14
	vlvgp	%v17, %r0, %r9
	lg	%r0, 856(%r11)                  # 8-byte Reload
	vaq	%v16, %v17, %v16
	stg	%r0, 320(%r5,%r11)
	ngr	%r13, %r4
	vaq	%v7, %v16, %v7
	vaq	%v7, %v7, %v18
	ag	%r13, 824(%r11)                 # 8-byte Folded Reload
	vlgvg	%r1, %v7, 1
	vsrlb	%v7, %v7, %v5
	sgrk	%r0, %r6, %r13
	vlvgp	%v16, %r0, %r7
	lg	%r7, 856(%r11)                  # 8-byte Reload
	lgr	%r0, %r7
	vsrl	%v7, %v7, %v5
	vrepg	%v7, %v7, 1
	xg	%r0, 336(%r5,%r11)
	vsrab	%v7, %v7, %v6
	vaq	%v7, %v16, %v7
	srag	%r14, %r0, 63
	vlvgp	%v17, %r14, %r0
	vslb	%v17, %v17, %v4
	vsl	%v17, %v17, %v4
	vlvgp	%v18, %r2, %r3
	vaq	%v7, %v7, %v17
	vaq	%v7, %v7, %v18
	vsrlb	%v16, %v7, %v5
	vlgvg	%r0, %v7, 1
	nihh	%r1, 4095
	vsrl	%v16, %v16, %v5
	xgr	%r1, %r7
	lg	%r2, 808(%r11)                  # 8-byte Reload
	lg	%r6, 600(%r11)                  # 8-byte Reload
	stg	%r1, 248(%r5,%r11)
	vlgvg	%r1, %v16, 1
	nihh	%r0, 4095
	xgr	%r0, %r7
	stg	%r0, 256(%r5,%r11)
	stg	%r7, 328(%r5,%r11)
	la	%r0, 2(%r12,%r2)
	la	%r2, 2(%r12)
	la	%r5, 16(%r5)
	cgijlh	%r0, 1, .LBB6_38
# %bb.39:
	lg	%r0, 776(%r11)                  # 8-byte Reload
	tmll	%r0, 1
	je	.LBB6_41
.LBB6_40:
	sllg	%r2, %r2, 3
	lgr	%r5, %r7
	xg	%r5, 248(%r2,%r11)
	vlgvg	%r3, %v3, 1
	srag	%r14, %r3, 63
	ngr	%r14, %r5
	srag	%r13, %r5, 63
	lgr	%r0, %r7
	xg	%r0, 320(%r2,%r11)
	mlgr	%r4, %r3
	ngr	%r13, %r3
	agr	%r14, %r13
	sgrk	%r3, %r4, %r14
	vlvgp	%v3, %r3, %r5
	srag	%r3, %r0, 63
	vlvgp	%v4, %r3, %r0
	lg	%r5, 80(%r2,%r6)
	vlgvg	%r0, %v2, 1
	vrepib	%v2, 59
	mlgr	%r4, %r0
	vslb	%v4, %v4, %v2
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
	stg	%r0, 240(%r2,%r11)
	stg	%r7, 312(%r2,%r11)
.LBB6_41:
	xgr	%r1, %r7
.LBB6_42:
	lg	%r0, 472(%r11)                  # 8-byte Reload
	sllg	%r2, %r0, 3
	stg	%r1, 240(%r2,%r11)
	lgr	%r0, %r7
	xg	%r0, 312(%r11)
	vgbm	%v5, 0
	vleg	%v5, 64(%r6), 1
	vgbm	%v4, 0
	srlg	%r2, %r0, 32
	vlvgg	%v4, %r2, 1
	vsq	%v4, %v4, %v5
	vl	%v5, 264(%r11), 3
	lgr	%r3, %r7
	xg	%r7, 256(%r11)
	vx	%v21, %v5, %v0
	larl	%r4, .LCPI6_6
	vl	%v22, 0(%r4), 3
	vrepg	%v5, %v21, 0
	vlvgg	%v5, %r7, 0
	larl	%r4, .LCPI6_0
	vesrlvg	%v5, %v5, %v22
	vl	%v22, 0(%r4), 3
	xg	%r3, 248(%r11)
	vgbm	%v16, 0
	rosbg	%r3, %r7, 0, 3, 60
	vleg	%v16, 0(%r6), 1
	veslvg	%v22, %v21, %v22
	vo	%v5, %v22, %v5
	vgbm	%v18, 0
	vleg	%v18, 8(%r6), 1
	vgbm	%v22, 0
	vlgvg	%r4, %v5, 0
	vlvgg	%v22, %r3, 1
	vsq	%v16, %v22, %v16
	vgbm	%v22, 0
	sllg	%r1, %r0, 32
	vgbm	%v19, 0
	vleg	%v19, 16(%r6), 1
	vlgvg	%r0, %v16, 1
	vsrab	%v16, %v16, %v1
	vlvgg	%v22, %r4, 1
	vsq	%v18, %v22, %v18
	vlgvg	%r4, %v5, 1
	vgbm	%v22, 0
	vaq	%v16, %v18, %v16
	vlvgg	%v22, %r4, 1
	vlgvg	%r4, %v16, 1
	vsrab	%v18, %v16, %v1
	xgr	%r3, %r0
	vsq	%v19, %v22, %v19
	vaq	%v18, %v19, %v18
	vlgvg	%r5, %v18, 1
	vl	%v19, 280(%r11), 3
	vlvgp	%v16, %r4, %r5
	larl	%r4, .LCPI6_2
	vl	%v22, 0(%r4), 3
	larl	%r4, .LCPI6_7
	vl	%v23, 0(%r4), 3
	vx	%v19, %v19, %v0
	vpdi	%v21, %v21, %v19, 4
	veslvg	%v22, %v19, %v22
	vesrlvg	%v21, %v21, %v23
	vo	%v21, %v22, %v21
	vlgvg	%r4, %v21, 1
	vgbm	%v20, 0
	vleg	%v20, 32(%r6), 1
	vgbm	%v22, 0
	vlvgg	%v22, %r4, 1
	vlgvg	%r4, %v21, 0
	vgbm	%v17, 0
	vleg	%v17, 24(%r6), 1
	vsq	%v20, %v22, %v20
	vgbm	%v22, 0
	vlvgg	%v22, %r4, 1
	vsq	%v17, %v22, %v17
	vgbm	%v3, 0
	vleg	%v3, 40(%r6), 1
	vgbm	%v2, 0
	vgbm	%v7, 0
	vleg	%v7, 48(%r6), 1
	vgbm	%v6, 0
	vleg	%v6, 56(%r6), 1
	vsrab	%v18, %v18, %v1
	vaq	%v17, %v17, %v18
	vlgvg	%r4, %v17, 1
	vsrab	%v18, %v17, %v1
	vaq	%v18, %v20, %v18
	vl	%v20, 296(%r11), 3
	vlgvg	%r5, %v18, 1
	vlvgp	%v17, %r4, %r5
	larl	%r4, .LCPI6_4
	vx	%v0, %v20, %v0
	vl	%v20, 0(%r4), 3
	vlgvg	%r4, %v0, 1
	veslvg	%v20, %v0, %v20
	rosbg	%r1, %r4, 28, 63, 36
	larl	%r4, .LCPI6_8
	vpdi	%v0, %v19, %v0, 4
	vl	%v19, 0(%r4), 3
	vesrlvg	%v0, %v0, %v19
	vo	%v0, %v20, %v0
	vlgvg	%r4, %v0, 1
	vgbm	%v19, 0
	vlvgg	%v19, %r4, 1
	vlgvg	%r4, %v0, 0
	vlvgg	%v2, %r4, 1
	vsq	%v2, %v2, %v3
	vsq	%v7, %v19, %v7
	vgbm	%v19, 0
	vlvgg	%v19, %r1, 1
	vsq	%v6, %v19, %v6
	vsrab	%v18, %v18, %v1
	vaq	%v2, %v2, %v18
	vlgvg	%r4, %v2, 1
	vsrab	%v3, %v2, %v1
	vaq	%v3, %v7, %v3
	vlgvg	%r5, %v3, 1
	vlvgp	%v2, %r4, %r5
	vsrab	%v3, %v3, %v1
	vaq	%v3, %v6, %v3
	vlgvg	%r4, %v3, 1
	vsrab	%v1, %v3, %v1
	vaq	%v1, %v4, %v1
	vlgvg	%r5, %v1, 1
	vlvgp	%v3, %r4, %r5
	vlgvg	%r4, %v1, 0
	#APP
	#NO_APP
	ngr	%r3, %r4
	vlvgp	%v1, %r4, %r4
	xgr	%r0, %r3
	lg	%r3, 464(%r11)                  # 8-byte Reload
	stg	%r0, 0(%r3)
	vsel	%v0, %v0, %v2, %v1
	vst	%v0, 40(%r3), 3
	vlvgp	%v0, %r1, %r2
	vsel	%v4, %v5, %v16, %v1
	vst	%v4, 8(%r3), 3
	vsel	%v4, %v21, %v17, %v1
	vst	%v4, 24(%r3), 3
	vsel	%v0, %v0, %v3, %v1
	vst	%v0, 56(%r3), 3
	lmg	%r6, %r15, 912(%r11)
	br	%r14
.Lfunc_end6:
	.size	fastp_inverse, .Lfunc_end6-fastp_inverse
	.cfi_endproc
                                        # -- End function
	.hidden	fastp_power_of_two              # -- Begin function fastp_power_of_two
	.globl	fastp_power_of_two
	.p2align	4
	.type	fastp_power_of_two,@function
fastp_power_of_two:                     # @fastp_power_of_two
.Lfunc_begin7:
	.cfi_startproc
# %bb.0:
	stmg	%r10, %r15, 80(%r15)
	.cfi_offset %r10, -80
	.cfi_offset %r11, -72
	.cfi_offset %r12, -64
	.cfi_offset %r13, -56
	.cfi_offset %r14, -48
	.cfi_offset %r15, -40
	aghi	%r15, -160
	.cfi_def_cfa_offset 320
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
	xc	8(64,%r2), 8(%r2)
	mvghi	0(%r2), 1
	cijle	%r3, 0, .LBB7_3
# %bb.1:
	lgr	%r13, %r4
	lgr	%r12, %r2
	ahik	%r10, %r3, 1
.LBB7_2:                                # =>This Inner Loop Header: Depth=1
	vl	%v0, 0(%r12), 3
	vl	%v1, 8(%r12), 3
	vesrlg	%v0, %v0, 63
	veslg	%v1, %v1, 1
	vo	%v0, %v1, %v0
	vl	%v1, 16(%r12), 3
	vst	%v0, 8(%r12), 3
	vl	%v0, 24(%r12), 3
	vesrlg	%v1, %v1, 63
	veslg	%v0, %v0, 1
	vo	%v0, %v0, %v1
	vl	%v1, 32(%r12), 3
	vst	%v0, 24(%r12), 3
	vl	%v0, 40(%r12), 3
	vesrlg	%v1, %v1, 63
	veslg	%v0, %v0, 1
	vo	%v0, %v0, %v1
	vl	%v1, 48(%r12), 3
	vst	%v0, 40(%r12), 3
	vl	%v0, 56(%r12), 3
	lg	%r0, 0(%r12)
	vesrlg	%v1, %v1, 63
	veslg	%v0, %v0, 1
	vo	%v0, %v0, %v1
	sllg	%r0, %r0, 1
	lgr	%r2, %r12
	lgr	%r3, %r12
	lgr	%r4, %r13
	stg	%r0, 0(%r12)
	vst	%v0, 56(%r12), 3
	brasl	%r14, fastp_reduce@PLT
	ahi	%r10, -1
	clijh	%r10, 1, .LBB7_2
.LBB7_3:
	lmg	%r10, %r15, 240(%r11)
	br	%r14
.Lfunc_end7:
	.size	fastp_power_of_two, .Lfunc_end7-fastp_power_of_two
	.cfi_endproc
                                        # -- End function
	.section	.rodata.cst16,"aM",@progbits,16
	.p2align	3, 0x0                          # -- Begin function fastp_new_modulus
.LCPI8_0:
.LCPI8_1:
.LCPI8_2:
.LCPI8_3:
.LCPI8_4:
.LCPI8_5:
.LCPI8_6:
	.text
	.hidden	fastp_new_modulus
	.globl	fastp_new_modulus
	.p2align	4
	.type	fastp_new_modulus,@function
fastp_new_modulus:                      # @fastp_new_modulus
.Lfunc_begin8:
	.cfi_startproc
# %bb.0:
	stmg	%r9, %r15, 72(%r15)
	.cfi_offset %r9, -88
	.cfi_offset %r10, -80
	.cfi_offset %r11, -72
	.cfi_offset %r12, -64
	.cfi_offset %r13, -56
	.cfi_offset %r14, -48
	.cfi_offset %r15, -40
	lgr	%r11, %r15
	.cfi_def_cfa_register %r11
	lg	%r0, 0(%r2)
	lgr	%r1, %r0
	msgr	%r1, %r0
	lghi	%r5, 2
	sgrk	%r1, %r5, %r1
	msgr	%r1, %r0
	lgr	%r14, %r1
	msgr	%r14, %r0
	sgrk	%r14, %r5, %r14
	msgr	%r14, %r1
	lgr	%r1, %r14
	msgr	%r1, %r0
	sgrk	%r1, %r5, %r1
	vl	%v0, 8(%r2), 3
	msgr	%r1, %r14
	vgmg	%v2, 4, 63
	lgr	%r14, %r1
	msgr	%r14, %r0
	sgr	%r5, %r14
	msgr	%r5, %r1
	lgr	%r1, %r5
	msgr	%r1, %r0
	aghi	%r1, -2
	msgr	%r1, %r5
	stg	%r1, 72(%r2)
	lg	%r1, 8(%r2)
	sllg	%r1, %r1, 4
	lghi	%r14, 0
	rosbg	%r1, %r0, 60, 63, 4
	vlvgp	%v1, %r0, %r1
	vn	%v1, %v1, %v2
	vst	%v1, 80(%r2), 3
	vl	%v1, 16(%r2), 3
	l	%r0, 56(%r2)
	larl	%r1, .LCPI8_0
	vl	%v3, 0(%r1), 3
	vesrlvg	%v0, %v0, %v3
	larl	%r1, .LCPI8_1
	vl	%v3, 0(%r1), 3
	veslvg	%v1, %v1, %v3
	vo	%v0, %v1, %v0
	vn	%v0, %v0, %v2
	vst	%v0, 96(%r2), 3
	vl	%v0, 24(%r2), 3
	vl	%v1, 32(%r2), 3
	larl	%r1, .LCPI8_2
	vl	%v3, 0(%r1), 3
	vesrlvg	%v0, %v0, %v3
	larl	%r1, .LCPI8_3
	vl	%v3, 0(%r1), 3
	veslvg	%v1, %v1, %v3
	vo	%v0, %v1, %v0
	vn	%v0, %v0, %v2
	vst	%v0, 112(%r2), 3
	vl	%v0, 40(%r2), 3
	vl	%v1, 48(%r2), 3
	larl	%r1, .LCPI8_4
	vl	%v3, 0(%r1), 3
	vesrlvg	%v0, %v0, %v3
	larl	%r1, .LCPI8_5
	vl	%v3, 0(%r1), 3
	veslvg	%v1, %v1, %v3
	lg	%r1, 64(%r2)
	vo	%v0, %v1, %v0
	vn	%v0, %v0, %v2
	vst	%v0, 128(%r2), 3
	sllg	%r1, %r1, 32
	lr	%r1, %r0
	nihh	%r1, 4095
	stg	%r1, 144(%r2)
	la	%r1, 160(%r2)
	lghi	%r0, 0
	mvc	160(72,%r2), 80(%r2)
	cijle	%r4, 0, .LBB8_8
# %bb.1:
	sg	%r14, 0(%r1)
	cije	%r4, 1, .LBB8_8
# %bb.2:
	llgfr	%r13, %r4
	aghi	%r13, -1
	risbgn	%r5, %r13, 62, 191, 0
	ahik	%r12, %r4, -2
	lghi	%r10, 1
	clijl	%r12, 3, .LBB8_6
# %bb.3:
	vrepib	%v0, 60
	vrepib	%v1, 64
	nill	%r13, 65532
	lcgr	%r13, %r13
	lgr	%r12, %r2
.LBB8_4:                                # =>This Inner Loop Header: Depth=1
	vlrepg	%v2, 168(%r12)
	vslb	%v2, %v2, %v0
	srag	%r9, %r14, 63
	vlvgp	%v3, %r9, %r14
	vsl	%v2, %v2, %v0
	vsq	%v2, %v3, %v2
	vsrlb	%v2, %v2, %v0
	vlrepg	%v3, 176(%r12)
	vsrl	%v2, %v2, %v0
	vlgvg	%r9, %v2, 1
	vrepg	%v2, %v2, 1
	vslb	%v3, %v3, %v0
	vsrab	%v2, %v2, %v1
	vsl	%v3, %v3, %v0
	nihh	%r14, 4095
	vsq	%v2, %v2, %v3
	vlrepg	%v3, 184(%r12)
	stg	%r14, 160(%r12)
	vsrlb	%v2, %v2, %v0
	nihh	%r9, 4095
	stg	%r9, 168(%r12)
	vsrl	%v2, %v2, %v0
	vlgvg	%r14, %v2, 1
	nihh	%r14, 4095
	stg	%r14, 176(%r12)
	vrepg	%v2, %v2, 1
	vslb	%v3, %v3, %v0
	vsl	%v3, %v3, %v0
	vsrab	%v2, %v2, %v1
	vsq	%v2, %v2, %v3
	vlrepg	%v3, 192(%r12)
	vsrlb	%v2, %v2, %v0
	vsrl	%v2, %v2, %v0
	vlgvg	%r9, %v2, 1
	nihh	%r9, 4095
	stg	%r9, 184(%r12)
	la	%r9, 4(%r10,%r13)
	la	%r10, 4(%r10)
	la	%r12, 32(%r12)
	vrepg	%v2, %v2, 1
	vslb	%v3, %v3, %v0
	vsl	%v3, %v3, %v0
	vsrab	%v2, %v2, %v1
	vsq	%v2, %v2, %v3
	vsrlb	%v2, %v2, %v0
	vsrl	%v2, %v2, %v0
	vlgvg	%r14, %v2, 1
	cgijlh	%r9, 1, .LBB8_4
# %bb.5:
	cgije	%r5, 0, .LBB8_8
.LBB8_6:
	sllg	%r13, %r10, 3
	vrepib	%v0, 60
	agr	%r13, %r2
	lgr	%r12, %r14
.LBB8_7:                                # =>This Inner Loop Header: Depth=1
	vlrepg	%v1, 160(%r13)
	vslb	%v1, %v1, %v0
	srag	%r14, %r12, 63
	vlvgp	%v2, %r14, %r12
	vsl	%v1, %v1, %v0
	vsq	%v1, %v2, %v1
	vsrlb	%v1, %v1, %v0
	vsrl	%v1, %v1, %v0
	vlgvg	%r14, %v1, 1
	nihh	%r12, 4095
	stg	%r12, 152(%r13)
	la	%r13, 8(%r13)
	lgr	%r12, %r14
	brctg	%r5, .LBB8_7
.LBB8_8:
	lgfr	%r4, %r4
	sllg	%r4, %r4, 3
	stg	%r14, -8(%r4,%r1)
	cijl	%r3, -5, .LBB8_12
# %bb.9:
	vgbm	%v0, 0
	vleg	%v0, 0(%r2), 1
	vgbm	%v1, 0
	vleg	%v1, 8(%r2), 1
	vgbm	%v2, 0
	vleg	%v2, 16(%r2), 1
	vgbm	%v3, 0
	vleg	%v3, 24(%r2), 1
	vgbm	%v4, 0
	vleg	%v4, 32(%r2), 1
	vgbm	%v5, 0
	vleg	%v5, 40(%r2), 1
	vgbm	%v6, 0
	ahi	%r3, 7
	vleg	%v6, 48(%r2), 1
	lghi	%r1, 1
	lghi	%r0, 0
	vgbm	%v7, 0
	lghi	%r5, 0
	lghi	%r4, 0
	vleg	%v7, 56(%r2), 1
	vgbm	%v16, 0
	vleg	%v16, 64(%r2), 1
	vgbm	%v18, 0
	vrepib	%v17, 64
	vgbm	%v21, 0
	vgbm	%v19, 0
	vgbm	%v22, 0
	vgbm	%v20, 0
	vgbm	%v23, 0
.LBB8_10:                               # =>This Inner Loop Header: Depth=1
	vesrlg	%v21, %v21, 63
	veslg	%v18, %v18, 1
	vo	%v18, %v18, %v21
	sllg	%r0, %r0, 1
	vesrlg	%v21, %v22, 63
	veslg	%v19, %v19, 1
	rosbg	%r0, %r5, 63, 63, 1
	vlgvg	%r5, %v18, 0
	vo	%v19, %v19, %v21
	vesrlg	%v21, %v23, 63
	vgbm	%v23, 0
	vlvgg	%v23, %r5, 1
	vlgvg	%r5, %v18, 1
	vgbm	%v24, 0
	vlvgg	%v24, %r5, 1
	vlgvg	%r5, %v19, 0
	veslg	%v20, %v20, 1
	vgbm	%v25, 0
	vo	%v20, %v20, %v21
	vgbm	%v21, 0
	sllg	%r14, %r1, 1
	sllg	%r4, %r4, 1
	vlvgg	%v25, %r5, 1
	rosbg	%r4, %r1, 63, 63, 1
	vlgvg	%r5, %v19, 1
	vlvgg	%v21, %r14, 1
	vsq	%v21, %v21, %v0
	vgbm	%v22, 0
	vgbm	%v26, 0
	vlgvg	%r1, %v21, 1
	vsrab	%v21, %v21, %v17
	vlvgg	%v22, %r4, 1
	vlvgg	%v26, %r5, 1
	vlgvg	%r5, %v20, 0
	vsq	%v22, %v22, %v1
	vgbm	%v27, 0
	vaq	%v21, %v22, %v21
	vlvgg	%v27, %r5, 1
	vlgvg	%r5, %v20, 1
	vsrab	%v22, %v21, %v17
	xgr	%r14, %r1
	ahi	%r3, -1
	vsq	%v23, %v23, %v2
	vgbm	%v28, 0
	vlvgg	%v28, %r5, 1
	vlgvg	%r5, %v21, 1
	xgr	%r4, %r5
	vaq	%v21, %v22, %v23
	vlgvg	%r13, %v21, 1
	vlvgp	%v22, %r5, %r13
	vsq	%v24, %v24, %v3
	vsq	%v25, %v25, %v4
	vsq	%v26, %v26, %v5
	vsq	%v27, %v27, %v6
	vsq	%v28, %v28, %v7
	vgbm	%v29, 0
	vlvgg	%v29, %r0, 1
	vsq	%v29, %v29, %v16
	vsrab	%v21, %v21, %v17
	vaq	%v21, %v21, %v24
	vlgvg	%r12, %v21, 1
	vlvgp	%v23, %r13, %r12
	vx	%v18, %v18, %v23
	vsrab	%v21, %v21, %v17
	vaq	%v21, %v21, %v25
	vlgvg	%r5, %v21, 1
	vsrab	%v24, %v21, %v17
	vaq	%v24, %v24, %v26
	vlgvg	%r13, %v24, 1
	vlvgp	%v25, %r5, %r13
	vsrab	%v21, %v24, %v17
	vaq	%v21, %v21, %v27
	vlgvg	%r5, %v21, 1
	vsrab	%v24, %v21, %v17
	vaq	%v24, %v24, %v28
	vlgvg	%r13, %v24, 1
	vlvgp	%v26, %r5, %r13
	vsrab	%v21, %v24, %v17
	vaq	%v21, %v21, %v29
	vlgvg	%r12, %v21, 0
	#APP
	#NO_APP
	vlvgp	%v24, %r12, %r12
	vlgvg	%r13, %v21, 1
	ngr	%r4, %r12
	xgr	%r0, %r13
	ngr	%r14, %r12
	ngr	%r0, %r12
	xgr	%r1, %r14
	xgr	%r0, %r13
	vn	%v18, %v24, %v18
	vrepg	%v21, %v18, 0
	vlvgg	%v21, %r4, 0
	vx	%v21, %v21, %v22
	vlgvg	%r4, %v21, 0
	vx	%v18, %v18, %v23
	vsel	%v20, %v20, %v26, %v24
	vlgvg	%r5, %v20, 1
	vsel	%v19, %v19, %v25, %v24
	vpdi	%v22, %v18, %v19, 4
	vpdi	%v23, %v19, %v20, 4
	clijh	%r3, 1, .LBB8_10
# %bb.11:
	srlg	%r3, %r5, 32
	sllg	%r0, %r0, 32
	lr	%r0, %r3
	larl	%r3, .LCPI8_4
	vl	%v0, 0(%r3), 3
	larl	%r3, .LCPI8_5
	vl	%v1, 0(%r3), 3
	larl	%r3, .LCPI8_2
	nihh	%r0, 4095
	vesrlvg	%v0, %v23, %v0
	veslvg	%v1, %v20, %v1
	vo	%v3, %v1, %v0
	vl	%v0, 0(%r3), 3
	larl	%r3, .LCPI8_3
	vl	%v1, 0(%r3), 3
	larl	%r3, .LCPI8_0
	vesrlvg	%v0, %v22, %v0
	veslvg	%v1, %v19, %v1
	vo	%v2, %v1, %v0
	vl	%v0, 0(%r3), 3
	larl	%r3, .LCPI8_1
	vl	%v1, 0(%r3), 3
	sllg	%r3, %r4, 4
	vesrlvg	%v0, %v21, %v0
	rosbg	%r3, %r1, 60, 63, 4
	veslvg	%v1, %v18, %v1
	vo	%v1, %v1, %v0
	vlvgp	%v0, %r1, %r3
	vgmg	%v4, 4, 63
	vn	%v0, %v0, %v4
	vn	%v1, %v1, %v4
	vn	%v2, %v2, %v4
	vn	%v3, %v3, %v4
	j	.LBB8_13
.LBB8_12:
	larl	%r1, .LCPI8_6
	vl	%v0, 0(%r1), 3
	vgbm	%v1, 0
	vgbm	%v2, 0
	vgbm	%v3, 0
.LBB8_13:
	vst	%v0, 240(%r2), 3
	vst	%v1, 256(%r2), 3
	vst	%v2, 272(%r2), 3
	vst	%v3, 288(%r2), 3
	stg	%r0, 304(%r2)
	lmg	%r9, %r15, 72(%r11)
	br	%r14
.Lfunc_end8:
	.size	fastp_new_modulus, .Lfunc_end8-fastp_new_modulus
	.cfi_endproc
                                        # -- End function
.Ldebug_loc0:
.Ldebug_loc1:
.Ldebug_loc2:
.Ldebug_loc3:
.Ldebug_loc4:
.Ldebug_loc5:
.Ldebug_loc6:
.Ldebug_loc7:
.Ldebug_loc8:
.Ldebug_loc9:
.Ldebug_loc10:
.Ldebug_loc11:
.Ldebug_loc12:
.Ldebug_loc13:
.Ldebug_loc14:
.Ldebug_loc15:
.Ldebug_loc16:
.Ldebug_loc17:
.Ldebug_loc18:
.Ldebug_loc19:
.Ldebug_loc20:
.Ldebug_loc21:
.Ldebug_loc22:
.Ldebug_loc23:
.Ldebug_loc24:
.Ldebug_loc25:
.Ldebug_loc26:
.Ldebug_loc27:
.Ldebug_loc28:
.Ldebug_loc29:
.Ldebug_loc30:
.Ldebug_loc31:
.Ldebug_loc32:
.Ldebug_loc33:
.Ldebug_loc34:
.Ldebug_loc35:
.Ldebug_loc36:
.Ldebug_loc37:
.Ldebug_loc38:
.Ldebug_loc39:
.Ldebug_loc40:
.Ldebug_loc41:
.Ldebug_loc42:
.Ldebug_loc43:
.Ldebug_loc44:
.Ldebug_loc45:
.Ldebug_loc46:
.Ldebug_loc47:
.Ldebug_loc48:
.Ldebug_loc49:
.Ldebug_loc50:
.Ldebug_loc51:
.Ldebug_loc52:
.Ldebug_loc53:
.Ldebug_loc54:
.Ldebug_loc55:
.Ldebug_loc56:
.Ldebug_loc57:
.Ldebug_loc58:
.Ldebug_loc59:
.Ldebug_loc60:
.Ldebug_loc61:
.Ldebug_loc62:
.Ldebug_loc63:
.Ldebug_loc64:
.Ldebug_loc65:
.Ldebug_loc66:
.Ldebug_loc67:
.Ldebug_loc68:
.Ldebug_loc69:
.Ldebug_loc70:
.Ldebug_loc71:
.Ldebug_loc72:
.Ldebug_loc73:
.Ldebug_loc74:
.Ldebug_loc75:
.Ldebug_loc76:
.Ldebug_loc77:
.Ldebug_loc78:
.Ldebug_loc79:
.Ldebug_loc80:
.Ldebug_loc81:
.Ldebug_loc82:
.Ldebug_loc83:
.Ldebug_loc84:
.Ldebug_loc85:
.Ldebug_loc86:
.Ldebug_loc87:
.Ldebug_loc88:
.Ldebug_loc89:
.Ldebug_loc90:
.Ldebug_loc91:
.Ldebug_loc92:
.Ldebug_loc93:
.Ldebug_loc94:
.Ldebug_loc95:
.Ldebug_loc96:
.Ldebug_loc97:
.Ldebug_loc98:
.Ldebug_loc99:
.Ldebug_loc100:
.Ldebug_loc101:
.Ldebug_loc102:
.Ldebug_loc103:
.Ldebug_loc104:
.Ldebug_loc105:
.Ldebug_loc106:
.Ldebug_loc107:
.Ldebug_loc108:
.Ldebug_loc109:
.Ldebug_loc110:
.Ldebug_loc111:
.Ldebug_loc112:
.Ldebug_loc113:
.Ldebug_loc114:
.Ldebug_loc115:
.Ldebug_loc116:
.Ldebug_loc117:
.Ldebug_loc118:
.Ldebug_loc119:
.Ldebug_loc120:
.Ldebug_loc121:
.Ldebug_loc122:
.Ldebug_loc123:
.Ldebug_loc124:
.Ldebug_loc125:
.Ldebug_loc126:
.Ldebug_loc127:
.Ldebug_loc128:
.Ldebug_loc129:
.Ldebug_loc130:
.Ldebug_loc131:
.Ldebug_loc132:
.Ldebug_loc133:
.Ldebug_loc134:
.Ldebug_loc135:
.Ldebug_loc136:
.Ldebug_loc137:
.Ldebug_loc138:
.Ldebug_loc139:
.Ldebug_loc140:
.Ldebug_loc141:
.Ldebug_loc142:
.Ldebug_loc143:
.Ldebug_loc144:
.Ldebug_loc145:
.Ldebug_loc146:
.Ldebug_loc147:
.Ldebug_loc148:
.Ldebug_loc149:
.Ldebug_loc150:
.Ldebug_loc151:
.Ldebug_loc152:
.Ldebug_loc153:
.Ldebug_loc154:
.Ldebug_loc155:
.Ldebug_loc156:
.Ldebug_loc157:
.Ldebug_loc158:
.Ldebug_loc159:
.Ldebug_loc160:
.Ldebug_loc161:
.Ldebug_loc162:
.Ldebug_loc163:
.Ldebug_loc164:
.Ldebug_loc165:
.Ldebug_loc166:
.Ldebug_loc167:
.Ldebug_loc168:
.Ldebug_loc169:
.Ldebug_loc170:
.Ldebug_loc171:
.Ldebug_loc172:
.Ldebug_loc173:
.Ldebug_loc174:
.Ldebug_loc175:
.Ldebug_loc176:
.Ldebug_loc177:
.Ldebug_loc178:
.Ldebug_loc179:
.Ldebug_loc180:
.Ldebug_loc181:
.Ldebug_loc182:
.Ldebug_loc183:
.Ldebug_loc184:
.Ldebug_loc185:
.Ldebug_loc186:
.Ldebug_loc187:
.Ldebug_loc188:
.Ldebug_loc189:
.Ldebug_loc190:
.Ldebug_loc191:
.Ldebug_loc192:
.Ldebug_loc193:
.Ldebug_loc194:
.Ldebug_loc195:
.Ldebug_loc196:
.Ldebug_loc197:
.Ldebug_loc198:
.Ldebug_loc199:
.Lcu_begin0:
.Ldebug_info_start0:
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_prototyped
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_prototyped
                                        # DW_AT_prototyped
                                        # DW_AT_prototyped
                                        # DW_AT_prototyped
                                        # DW_AT_prototyped
                                        # DW_AT_prototyped
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
                                        # DW_AT_GNU_all_call_sites
                                        # DW_AT_prototyped
                                        # DW_AT_external
.Ldebug_info_end0:
.Ldebug_ranges0:
.Ldebug_ranges1:
.Ldebug_ranges2:
.Ldebug_ranges3:
.Ldebug_ranges4:
.Ldebug_ranges5:
.Ldebug_ranges6:
.Ldebug_ranges7:
.Ldebug_ranges8:
.Ldebug_ranges9:
.Ldebug_ranges10:
.Ldebug_ranges11:
.Ldebug_ranges12:
.Ldebug_ranges13:
.Ldebug_ranges14:
.Ldebug_ranges15:
.Ldebug_ranges16:
.Ldebug_ranges17:
.Ldebug_ranges18:
.Ldebug_ranges19:
.Ldebug_ranges20:
.Ldebug_ranges21:
.Ldebug_ranges22:
.Ldebug_ranges23:
.Ldebug_ranges24:
.Ldebug_ranges25:
.Ldebug_ranges26:
.Ldebug_ranges27:
.Ldebug_ranges28:
.Ldebug_ranges29:
.Ldebug_ranges30:
.Ldebug_ranges31:
.Ldebug_ranges32:
.Ldebug_ranges33:
.Ldebug_ranges34:
.Ldebug_ranges35:
.Ldebug_ranges36:
.Ldebug_ranges37:
.Ldebug_ranges38:
.Ldebug_ranges39:
.Ldebug_ranges40:
.Ldebug_ranges41:
.Ldebug_ranges42:
.Ldebug_ranges43:
.Ldebug_ranges44:
.Ldebug_ranges45:
.Ldebug_ranges46:
.Ldebug_ranges47:
.Ldebug_ranges48:
.Ldebug_ranges49:
.Ldebug_ranges50:
.Ldebug_ranges51:
.Ldebug_ranges52:
.Ldebug_ranges53:
.Ldebug_ranges54:
.Ldebug_ranges55:
.Linfo_string0:
.Linfo_string1:
.Linfo_string2:
.Linfo_string3:
.Linfo_string4:
.Linfo_string5:
.Linfo_string6:
.Linfo_string7:
.Linfo_string8:
.Linfo_string9:
.Linfo_string10:
.Linfo_string11:
.Linfo_string12:
.Linfo_string13:
.Linfo_string14:
.Linfo_string15:
.Linfo_string16:
.Linfo_string17:
.Linfo_string18:
.Linfo_string19:
.Linfo_string20:
.Linfo_string21:
.Linfo_string22:
.Linfo_string23:
.Linfo_string24:
.Linfo_string25:
.Linfo_string26:
.Linfo_string27:
.Linfo_string28:
.Linfo_string29:
.Linfo_string30:
.Linfo_string31:
.Linfo_string32:
.Linfo_string33:
.Linfo_string34:
.Linfo_string35:
.Linfo_string36:
.Linfo_string37:
.Linfo_string38:
.Linfo_string39:
.Linfo_string40:
.Linfo_string41:
.Linfo_string42:
.Linfo_string43:
.Linfo_string44:
.Linfo_string45:
.Linfo_string46:
.Linfo_string47:
.Linfo_string48:
.Linfo_string49:
.Linfo_string50:
.Linfo_string51:
.Linfo_string52:
.Linfo_string53:
.Linfo_string54:
.Linfo_string55:
.Linfo_string56:
.Linfo_string57:
.Linfo_string58:
.Linfo_string59:
.Linfo_string60:
.Linfo_string61:
.Linfo_string62:
.Linfo_string63:
.Linfo_string64:
.Linfo_string65:
.Linfo_string66:
.Linfo_string67:
.Linfo_string68:
.Linfo_string69:
.Linfo_string70:
.Linfo_string71:
.Linfo_string72:
.Linfo_string73:
.Linfo_string74:
.Linfo_string75:
.Linfo_string76:
.Linfo_string77:
.Linfo_string78:
.Linfo_string79:
.Linfo_string80:
.Linfo_string81:
.Linfo_string82:
.Linfo_string83:
.Linfo_string84:
.Linfo_string85:
	.ident	"clang version 22.1.8"
	.section	".note.GNU-stack","",@progbits
	.addrsig
.Lline_table_start0:
