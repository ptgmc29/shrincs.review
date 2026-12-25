p521_scalar_add:                        # @p521_scalar_add
# %bb.0:
	addi	sp, sp, -96
	sd	ra, 88(sp)                      # 8-byte Folded Spill
	sd	s0, 80(sp)                      # 8-byte Folded Spill
	ld	a3, 0(a1)
	ld	a4, 0(a2)
	add	a4, a4, a3
	sd	a4, 0(sp)
	ld	a5, 8(a1)
	ld	a6, 8(a2)
	sltu	a3, a4, a3
	add	a4, a3, a5
	sltu	a7, a4, a3
	add	a5, a4, a6
	sd	a5, 8(sp)
	ld	a3, 16(a1)
	sltu	a4, a5, a4
	ld	a5, 16(a2)
	add	a4, a4, a7
	add	a3, a3, a4
	sltu	a6, a3, a4
	add	t4, a3, a5
	sd	t4, 16(sp)
	ld	a5, 24(a1)
	sltu	a3, t4, a3
	ld	a4, 24(a2)
	add	a3, a3, a6
	add	a5, a5, a3
	sltu	a6, a5, a3
	add	t2, a5, a4
	sd	t2, 24(sp)
	ld	a4, 32(a1)
	sltu	a5, t2, a5
	ld	a3, 32(a2)
	add	a5, a5, a6
	add	a4, a4, a5
	sltu	a6, a4, a5
	add	t3, a4, a3
	sd	t3, 32(sp)
	ld	a3, 40(a1)
	sltu	a4, t3, a4
	ld	a5, 40(a2)
	add	a4, a4, a6
	add	a3, a3, a4
	sltu	a6, a3, a4
	add	t0, a3, a5
	sd	t0, 40(sp)
	ld	a5, 48(a1)
	sltu	a3, t0, a3
	ld	a4, 48(a2)
	add	a3, a3, a6
	add	a5, a5, a3
	sltu	a6, a5, a3
	add	a7, a5, a4
	sd	a7, 48(sp)
	ld	a4, 56(a1)
	sltu	a5, a7, a5
	ld	a3, 56(a2)
	add	a5, a5, a6
	add	a4, a4, a5
	sltu	a5, a4, a5
	add	a6, a4, a3
	sd	a6, 56(sp)
	ld	a1, 64(a1)
	ld	a2, 64(a2)
	sltu	a3, a6, a4
	add	a3, a3, a5
	add	a1, a1, a3
	add	t1, a1, a2
	sd	t1, 64(sp)
	ld	a3, 0(sp)
.LBB70_13:                              # Label of block must be emitted
	auipc	a1, %pcrel_hi(.LCPI70_0)
	addi	a1, a1, %pcrel_lo(.LBB70_13)
	ld	a1, 0(a1)
.LBB70_14:                              # Label of block must be emitted
	auipc	a2, %pcrel_hi(.LCPI70_1)
	addi	a2, a2, %pcrel_lo(.LBB70_14)
	ld	a2, 0(a2)
	sltu	a1, a3, a1
	ld	t5, 8(sp)
	or	a1, a1, a2
.LBB70_15:                              # Label of block must be emitted
	auipc	a2, %pcrel_hi(.LCPI70_2)
	addi	a2, a2, %pcrel_lo(.LBB70_15)
	ld	a2, 0(a2)
.LBB70_16:                              # Label of block must be emitted
	auipc	a5, %pcrel_hi(.LCPI70_3)
	addi	a5, a5, %pcrel_lo(.LBB70_16)
	ld	a5, 0(a5)
	sltu	a1, t5, a1
	or	a1, a1, a2
	sltu	a2, t4, a1
	add	a1, a2, a5
	bgeu	a1, a2, .LBB70_2
# %bb.1:
	sltu	a1, a1, a2
	j	.LBB70_3
.LBB70_2:
	sltu	a1, t2, a1
.LBB70_3:
	ori	a1, a1, -6
	sltu	a2, t3, a1
	addi	a1, a2, -1
	bgeu	a1, a2, .LBB70_8
# %bb.4:
	sltu	a1, a1, a2
	addi	a2, a1, -1
	bltu	a2, a1, .LBB70_9
.LBB70_5:
	sltu	a1, a7, a2
	addi	a2, a1, -1
	bltu	a2, a1, .LBB70_10
.LBB70_6:
	sltu	a1, a6, a2
	addi	a2, a1, 511
	bltu	a2, a1, .LBB70_11
.LBB70_7:
	sltu	a1, t1, a2
	j	.LBB70_12
.LBB70_8:
	sltu	a1, t0, a1
	addi	a2, a1, -1
	bgeu	a2, a1, .LBB70_5
.LBB70_9:
	sltu	a1, a2, a1
	addi	a2, a1, -1
	bgeu	a2, a1, .LBB70_6
.LBB70_10:
	sltu	a1, a2, a1
	addi	a2, a1, 511
	bgeu	a2, a1, .LBB70_7
.LBB70_11:
	sltu	a1, a2, a1
.LBB70_12:
	xori	a1, a1, 1
	sw	a1, 76(sp)
	lw	a1, 76(sp)
.LBB70_17:                              # Label of block must be emitted
	auipc	a2, %pcrel_hi(.LCPI70_4)
	addi	a2, a2, %pcrel_lo(.LBB70_17)
	ld	a5, 0(a2)
	neg	a2, a1
	addi	a1, a1, -1
	add	a5, a5, a3
	sltu	a4, a5, a3
	addi	a4, a4, -1
	and	a3, a3, a1
	and	a5, a5, a2
	or	a3, a3, a5
	sd	a3, 0(a0)
.LBB70_18:                              # Label of block must be emitted
	auipc	a3, %pcrel_hi(.LCPI70_5)
	addi	a3, a3, %pcrel_lo(.LBB70_18)
	ld	t6, 0(a3)
	add	a5, t5, a4
	sltu	a3, a5, t5
	add	a3, a3, a4
	add	a4, a5, t6
	sltu	a5, a4, a5
	add	a3, a3, a5
	addi	a3, a3, -1
	srai	a3, a3, 63
	and	a5, a1, t5
	and	a4, a4, a2
	or	a4, a4, a5
	sd	a4, 8(a0)
.LBB70_19:                              # Label of block must be emitted
	auipc	a4, %pcrel_hi(.LCPI70_6)
	addi	a4, a4, %pcrel_lo(.LBB70_19)
	ld	t5, 0(a4)
	add	a5, t4, a3
	sltu	a4, a5, t4
	add	a3, a3, a4
	add	a4, a5, t5
	sltu	a5, a4, a5
	add	a3, a3, a5
	addi	a3, a3, -1
	srai	a3, a3, 63
	and	a5, a1, t4
	and	a4, a4, a2
	or	a4, a4, a5
	sd	a4, 16(a0)
.LBB70_20:                              # Label of block must be emitted
	auipc	a4, %pcrel_hi(.LCPI70_7)
	addi	a4, a4, %pcrel_lo(.LBB70_20)
	ld	t4, 0(a4)
	add	a5, t2, a3
	sltu	a4, a5, t2
	add	a3, a3, a4
	add	a4, a5, t4
	sltu	a5, a4, a5
	add	a3, a3, a5
	addi	a3, a3, -1
	srai	a3, a3, 63
	and	a5, a1, t2
	and	a4, a4, a2
	or	a4, a4, a5
	sd	a4, 24(a0)
	add	a4, t3, a3
	sltu	a5, a4, t3
	add	a3, a3, a5
	addi	a5, a4, 6
	sltu	a4, a5, a4
	add	a3, a3, a4
	addi	a3, a3, -1
	srai	a3, a3, 63
	and	a4, a1, t3
	and	a5, a5, a2
	or	a4, a4, a5
	sd	a4, 32(a0)
	add	a4, t0, a3
	sltu	a5, a4, t0
	add	a3, a3, a5
	addi	a5, a4, 1
	sltu	a4, a5, a4
	add	a3, a3, a4
	addi	a3, a3, -1
	srai	a3, a3, 63
	and	a4, a1, t0
	and	a5, a5, a2
	or	a4, a4, a5
	sd	a4, 40(a0)
	add	a4, a7, a3
	sltu	a5, a4, a7
	add	a3, a3, a5
	addi	a5, a4, 1
	sltu	a4, a5, a4
	add	a3, a3, a4
	addi	a3, a3, -1
	srai	a3, a3, 63
	and	a4, a1, a7
	and	a5, a5, a2
	or	a4, a4, a5
	sd	a4, 48(a0)
	add	a4, a6, a3
	sltu	a5, a4, a6
	add	a3, a3, a5
	addi	a5, a4, 1
	sltu	a4, a5, a4
	add	a3, a3, a4
	addi	a3, a3, -1
	srai	a3, a3, 63
	and	a4, a1, a6
	and	a5, a5, a2
	or	a4, a4, a5
	sd	a4, 56(a0)
	add	a3, a3, t1
	addi	a3, a3, -511
	and	a1, a1, t1
	and	a2, a2, a3
	or	a1, a1, a2
	sd	a1, 64(a0)
	mv	a0, sp
	li	a2, 72
	mv	s0, sp
	li	a1, 0
	call	memset@plt
	#APP
	#NO_APP
	ld	ra, 88(sp)                      # 8-byte Folded Reload
	ld	s0, 80(sp)                      # 8-byte Folded Reload
	addi	sp, sp, 96
	ret
.Lfunc_end70:
