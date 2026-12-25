p521_scalar_set_b66:                    # @p521_scalar_set_b66
# %bb.0:
	addi	sp, sp, -96
	sd	ra, 88(sp)                      # 8-byte Folded Spill
	sd	s0, 80(sp)                      # 8-byte Folded Spill
	li	a3, 58
	addi	t2, sp, 8
	li	a6, -6
.LBB26_1:                               # =>This Inner Loop Header: Depth=1
	add	a5, a1, a3
	lb	a7, 0(a5)
	lbu	t0, 1(a5)
	slli	a7, a7, 56
	lbu	t1, 2(a5)
	slli	a4, t0, 48
	or	t0, a4, a7
	lbu	a7, 3(a5)
	slli	a4, t1, 40
	or	t1, t0, a4
	lbu	t0, 4(a5)
	slli	a4, a7, 32
	or	t1, t1, a4
	lbu	a7, 5(a5)
	slli	a4, t0, 24
	or	t0, t1, a4
	lbu	t1, 6(a5)
	slli	a4, a7, 16
	lbu	a7, 7(a5)
	or	a4, t0, a4
	slli	a5, t1, 8
	or	a4, a4, a5
	or	a4, a4, a7
	sd	a4, 0(t2)
	addi	a3, a3, -8
	addi	t2, t2, 8
	bne	a3, a6, .LBB26_1
# %bb.2:
	lbu	a6, 0(a1)
	lbu	a3, 1(a1)
	slli	a4, a6, 8
	or	a7, a4, a3
	sd	a7, 72(sp)
	beqz	a2, .LBB26_16
# %bb.3:
	ld	a3, 8(sp)
.LBB26_17:                              # Label of block must be emitted
	auipc	a5, %pcrel_hi(.LCPI26_0)
	addi	a5, a5, %pcrel_lo(.LBB26_17)
	ld	a5, 0(a5)
.LBB26_18:                              # Label of block must be emitted
	auipc	a4, %pcrel_hi(.LCPI26_1)
	addi	a4, a4, %pcrel_lo(.LBB26_18)
	ld	a4, 0(a4)
	sltu	a3, a3, a5
	or	t0, a3, a4
	ld	t1, 16(sp)
.LBB26_19:                              # Label of block must be emitted
	auipc	a5, %pcrel_hi(.LCPI26_2)
	addi	a5, a5, %pcrel_lo(.LBB26_19)
	ld	t2, 0(a5)
	ld	a3, 24(sp)
.LBB26_20:                              # Label of block must be emitted
	auipc	a4, %pcrel_hi(.LCPI26_3)
	addi	a4, a4, %pcrel_lo(.LBB26_20)
	ld	a4, 0(a4)
	sltu	a5, t1, t0
	or	a5, a5, t2
	sltu	a5, a3, a5
	add	a3, a5, a4
	bgeu	a3, a5, .LBB26_5
# %bb.4:
	sltu	a5, a3, a5
	j	.LBB26_6
.LBB26_5:
	ld	a4, 32(sp)
	sltu	a5, a4, a3
.LBB26_6:
	ld	a3, 40(sp)
	ori	a4, a5, -6
	sltu	a3, a3, a4
	addi	a5, a3, -1
	bgeu	a5, a3, .LBB26_11
# %bb.7:
	sltu	a5, a5, a3
	addi	a3, a5, -1
	bltu	a3, a5, .LBB26_12
.LBB26_8:
	ld	a4, 56(sp)
	sltu	a5, a4, a3
	addi	a3, a5, -1
	bltu	a3, a5, .LBB26_13
.LBB26_9:
	ld	a4, 64(sp)
	sltu	a5, a4, a3
	addi	a3, a5, 511
	bltu	a3, a5, .LBB26_14
.LBB26_10:
	sltu	a3, a7, a3
	j	.LBB26_15
.LBB26_11:
	ld	a3, 48(sp)
	sltu	a5, a3, a5
	addi	a3, a5, -1
	bgeu	a3, a5, .LBB26_8
.LBB26_12:
	sltu	a5, a3, a5
	addi	a3, a5, -1
	bgeu	a3, a5, .LBB26_9
.LBB26_13:
	sltu	a5, a3, a5
	addi	a3, a5, 511
	bgeu	a3, a5, .LBB26_10
.LBB26_14:
	sltu	a3, a3, a5
.LBB26_15:
	xori	a4, a3, 1
	li	a3, 1
	sltu	a3, a3, a6
	or	a3, a3, a4
	sw	a3, 0(a2)
.LBB26_16:
	call	p521_scalar_set_b66_wide
	addi	a0, sp, 8
	li	a2, 72
	addi	s0, sp, 8
	li	a1, 0
	call	memset@plt
	#APP
	#NO_APP
	ld	ra, 88(sp)                      # 8-byte Folded Reload
	ld	s0, 80(sp)                      # 8-byte Folded Reload
	addi	sp, sp, 96
	ret
.Lfunc_end26:
