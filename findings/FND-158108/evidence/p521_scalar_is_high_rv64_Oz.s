p521_scalar_is_high:                    # @p521_scalar_is_high
# %bb.0:
	li	a2, 0
	li	a1, 0
	li	a3, 72
.LBB35_6:                               # Label of block must be emitted
	auipc	a4, %pcrel_hi(p521_sc_half_n)
	addi	a4, a4, %pcrel_lo(.LBB35_6)
	beq	a2, a3, .LBB35_5
.LBB35_1:                               # =>This Inner Loop Header: Depth=1
	add	a5, a0, a2
	ld	a5, 0(a5)
	add	a1, a1, a5
	bgeu	a1, a5, .LBB35_3
# %bb.2:                                #   in Loop: Header=BB35_1 Depth=1
	sltu	a1, a1, a5
	j	.LBB35_4
.LBB35_3:                               #   in Loop: Header=BB35_1 Depth=1
	add	a5, a4, a2
	ld	a5, 0(a5)
	sltu	a1, a5, a1
.LBB35_4:                               #   in Loop: Header=BB35_1 Depth=1
	addi	a2, a2, 8
	bne	a2, a3, .LBB35_1
.LBB35_5:
	mv	a0, a1
	ret
.Lfunc_end35:
