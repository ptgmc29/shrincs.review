p521_scalar_add:                        # @p521_scalar_add
# %bb.0:
	addi	sp, sp, -96
	sd	ra, 88(sp)                      # 8-byte Folded Spill
	sd	s0, 80(sp)                      # 8-byte Folded Spill
	ld	a3, 0(a1)
	ld	a4, 0(a2)
	slli	a5, a3, 32
	srli	a6, a5, 32
	slli	a5, a4, 32
	srli	a5, a5, 32
	add	a5, a5, a6
	srli	a3, a3, 32
	srli	a4, a4, 32
	add	a3, a3, a4
	srli	a4, a5, 32
	add	a3, a3, a4
	slli	a4, a5, 32
	srli	a4, a4, 32
	slli	a5, a3, 32
	or	a4, a4, a5
	sd	a4, 8(sp)
	ld	a4, 8(a1)
	ld	a5, 8(a2)
	srli	a6, a3, 32
	slli	a3, a4, 32
	srli	a7, a3, 32
	slli	a3, a5, 32
	srli	t0, a3, 32
	add	a3, a7, a6
	add	a3, a3, t0
	srli	a4, a4, 32
	srli	a5, a5, 32
	add	a4, a4, a5
	srli	a5, a3, 32
	add	a4, a4, a5
	slli	a3, a3, 32
	srli	a3, a3, 32
	slli	a5, a4, 32
	or	a3, a3, a5
	sd	a3, 16(sp)
	ld	a3, 16(a1)
	ld	a5, 16(a2)
	srli	a6, a4, 32
	slli	a4, a3, 32
	srli	a7, a4, 32
	slli	a4, a5, 32
	srli	t0, a4, 32
	add	a4, a7, a6
	add	a4, a4, t0
	srli	a3, a3, 32
	srli	a5, a5, 32
	add	a3, a3, a5
	srli	a5, a4, 32
	add	a3, a3, a5
	slli	a4, a4, 32
	srli	a4, a4, 32
	slli	a5, a3, 32
	or	a4, a4, a5
	sd	a4, 24(sp)
	ld	a4, 24(a1)
	ld	a5, 24(a2)
	srli	a6, a3, 32
	slli	a3, a4, 32
	srli	a7, a3, 32
	slli	a3, a5, 32
	srli	t0, a3, 32
	add	a3, a7, a6
	add	a3, a3, t0
	srli	a4, a4, 32
	srli	a5, a5, 32
	add	a4, a4, a5
	srli	a5, a3, 32
	add	a4, a4, a5
	slli	a3, a3, 32
	srli	a3, a3, 32
	slli	a5, a4, 32
	or	a3, a3, a5
	sd	a3, 32(sp)
	ld	a3, 32(a1)
	ld	a5, 32(a2)
	srli	a6, a4, 32
	slli	a4, a3, 32
	srli	a7, a4, 32
	slli	a4, a5, 32
	srli	t0, a4, 32
	add	a4, a7, a6
	add	a4, a4, t0
	srli	a3, a3, 32
	srli	a5, a5, 32
	add	a3, a3, a5
	srli	a5, a4, 32
	add	a5, a5, a3
	slli	a3, a4, 32
	srli	a3, a3, 32
	slli	a4, a5, 32
	or	t2, a4, a3
	sd	t2, 40(sp)
	ld	a4, 40(a1)
	ld	a3, 40(a2)
	srli	a6, a5, 32
	slli	a5, a4, 32
	srli	a7, a5, 32
	slli	a5, a3, 32
	srli	t0, a5, 32
	add	a5, a7, a6
	add	a5, a5, t0
	srli	a4, a4, 32
	srli	a3, a3, 32
	add	a3, a3, a4
	srli	a4, a5, 32
	add	a3, a3, a4
	slli	a4, a5, 32
	srli	a4, a4, 32
	slli	a5, a3, 32
	or	t3, a5, a4
	sd	t3, 48(sp)
	ld	a5, 48(a1)
	ld	a4, 48(a2)
	srli	a6, a3, 32
	slli	a3, a5, 32
	srli	a7, a3, 32
	slli	a3, a4, 32
	srli	t0, a3, 32
	add	a3, a7, a6
	add	a3, a3, t0
	srli	a5, a5, 32
	srli	a4, a4, 32
	add	a4, a4, a5
	srli	a5, a3, 32
	add	a4, a4, a5
	slli	a3, a3, 32
	srli	a6, a3, 32
	slli	a7, a4, 32
	or	a3, a7, a6
	sd	a3, 56(sp)
	ld	a3, 56(a1)
	ld	a5, 56(a2)
	srli	t0, a4, 32
	slli	a4, a3, 32
	srli	t1, a4, 32
	slli	a4, a5, 32
	srli	t4, a4, 32
	add	a4, t1, t0
	add	a4, a4, t4
	srli	a3, a3, 32
	srli	a5, a5, 32
	add	a3, a3, a5
	srli	a5, a4, 32
	add	a3, a3, a5
	slli	a4, a4, 32
	srli	t0, a4, 32
	slli	t4, a3, 32
	or	a4, t4, t0
	sd	a4, 64(sp)
	ld	a4, 64(a1)
	ld	a2, 64(a2)
	srli	a1, a3, 32
	slli	a3, a4, 32
	srli	a3, a3, 32
	slli	a5, a2, 32
	srli	a5, a5, 32
	add	a1, a1, a3
	add	a3, a1, a5
	li	t1, -1
	slli	a1, t1, 32
	addi	a1, a1, 1
	addi	a5, a1, -1
	and	a2, a2, a5
	add	a2, a2, a4
	and	a2, a2, a5
	add	t5, a3, a2
	sd	t5, 72(sp)
	ld	a3, 8(sp)
	slli	a4, a3, 32
	srli	a4, a4, 32
	srli	a3, a3, 32
	lui	a5, 297411
	slli	a5, a5, 1
	addi	a5, a5, 1033
	sltu	a4, a4, a5
	sub	a3, a3, a4
	lui	a4, 1048389
	addiw	a4, a4, -1787
	slli	a4, a4, 12
	ld	a5, 16(sp)
	addi	a4, a4, -1822
	add	a3, a3, a4
	srli	a3, a3, 63
	slli	a4, a5, 32
	srli	a4, a4, 32
	lui	a2, 140913
	slli	a2, a2, 2
	addi	a2, a2, 1966
	or	a2, a2, a3
	srli	a3, a5, 32
	sltu	a2, a4, a2
	sub	a2, a3, a2
	lui	a3, 804003
	ld	a4, 24(sp)
	addiw	a3, a3, 1608
	add	a2, a2, a3
	srli	a2, a2, 63
	slli	a3, a4, 32
	srli	a3, a3, 32
	lui	a5, 505933
	slli	a5, a5, 1
	addi	a5, a5, 1488
	or	a2, a2, a5
	srli	a4, a4, 32
	sltu	a2, a3, a2
	sub	a2, a4, a2
	lui	a3, 525120
	ld	a4, 32(sp)
	addiw	a3, a3, -328
	add	a2, a2, a3
	srli	a2, a2, 63
	slli	a3, a4, 32
	srli	a3, a3, 32
	lui	a5, 191
	addiw	a5, a5, 761
	slli	a5, a5, 12
	addi	a5, a5, 1643
	add	a2, a2, a5
	srli	a4, a4, 32
	sltu	a2, a3, a2
	sub	a2, a4, a2
	lui	a3, 714648
	addiw	a3, a3, -1923
	add	a2, a2, a3
	srli	a2, a2, 63
	slli	a3, t2, 32
	srli	a3, a3, 32
	srli	a4, t1, 32
	add	a2, a2, a4
	addi	a2, a2, -5
	srli	a5, t2, 32
	sltu	a2, a3, a2
	sub	a2, a5, a2
	add	a2, a2, a1
	srli	a2, a2, 63
	slli	a3, t3, 32
	srli	a3, a3, 32
	add	a2, a2, a4
	srli	a5, t3, 32
	sltu	a2, a3, a2
	sub	a2, a5, a2
	add	a2, a2, a1
	srli	a2, a2, 63
	add	a2, a2, a4
	srli	a3, a7, 32
	sltu	a2, a6, a2
	sub	a2, a3, a2
	add	a2, a2, a1
	srli	a2, a2, 63
	add	a2, a2, a4
	srli	a3, t4, 32
	sltu	a2, t0, a2
	sub	a2, a3, a2
	add	a1, a1, a2
	srli	a1, a1, 63
	slli	a2, t5, 32
	srli	a2, a2, 32
	addi	a1, a1, 511
	srli	a3, t5, 32
	sltu	a1, a2, a1
	sub	a1, a3, a1
	not	a1, a1
	srli	a2, a1, 63
	addi	a1, sp, 8
	addi	s0, sp, 8
	call	p521_sc_csub_n
	addi	a0, sp, 8
	li	a2, 72
	li	a1, 0
	call	memset@plt
	#APP
	#NO_APP
	ld	ra, 88(sp)                      # 8-byte Folded Reload
	ld	s0, 80(sp)                      # 8-byte Folded Reload
	addi	sp, sp, 96
	ret
.Lfunc_end71:
