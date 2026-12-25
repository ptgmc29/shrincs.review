p521_sc_gte_n:                          # @p521_sc_gte_n
# %bb.0:
	li	a1, 0
	li	a4, 0
	li	a2, 72
.LBB163_6:                              # Label of block must be emitted
	auipc	a3, %pcrel_hi(p521_sc_n)
	addi	a3, a3, %pcrel_lo(.LBB163_6)
	beq	a1, a2, .LBB163_5
.LBB163_1:                              # =>This Inner Loop Header: Depth=1
	add	a5, a3, a1
	ld	a5, 0(a5)
	add	a4, a4, a5
	bgeu	a4, a5, .LBB163_3
# %bb.2:                                #   in Loop: Header=BB163_1 Depth=1
	sltu	a4, a4, a5
	j	.LBB163_4
.LBB163_3:                              #   in Loop: Header=BB163_1 Depth=1
	add	a5, a0, a1
	ld	a5, 0(a5)
	sltu	a4, a5, a4
.LBB163_4:                              #   in Loop: Header=BB163_1 Depth=1
	addi	a1, a1, 8
	bne	a1, a2, .LBB163_1
.LBB163_5:
	xori	a0, a4, 1
	ret
.Lfunc_end163:
