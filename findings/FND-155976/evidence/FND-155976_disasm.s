! Annotated clean -S assembly excerpt (no -g)
! Target: sparc-linux-gnu, Debian clang version 14.0.6
! Repo:   rbitcoin-org/libsecp521r1 @ 5576d1da62415864b2046e0e208ad63f89d95258
! Flags:  -std=c89 -fno-asynchronous-unwind-tables
!         -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD
!         -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_SILENTPAYMENTS

! === SPARC V8 (-Os): secp521r1_keypair_tweak_add ===
! p521/src/modules/extrakeys/main_impl.h:99,103,110 (before declassify at L111)
	add %fp, -248, %i3
	mov	%i3, %o0
	call secp521r1_ec_seckey_tweak_add_helper
	mov	%i2, %o1
	ld [%i5+328], %g2
	mov	%o0, %i4
	cmp %g2, 0                ! is_built(&ctx->ecmult_gen_ctx) (public)
	be	.LBB63_15
	add %fp, -384, %l1
	cmp %i4, 0                ! SECRET-DEPENDENT BRANCH on un-declassified ret
	be	.LBB63_9
	nop
	ba .LBB63_11
	mov	%l0, %l3              ! %l3 = 0 when ret != 0
.LBB63_9:
	mov	1, %l3                ! %l3 = 1 when ret == 0 (!ret)
.LBB63_11:
	st %l3, [%fp+-640]        ! volatile int vflag = !ret in p521_scalar_cmov (L103)
	ld [%fp+-640], %g4
	...
	st %l3, [%fp+-4]          ! volatile int vflag = !ret in secp256k1_memczero (L110)

! === SPARC V8 (-Oz): secp521r1_keypair_tweak_add ===
	call secp521r1_ec_seckey_tweak_add_helper
	mov	%i2, %o1
	ld [%i5+328], %i1
	mov	%o0, %i4
	cmp %i1, 0
	be	.LBB72_12
	add %fp, -384, %i1
	cmp %i4, 0                ! SECRET-DEPENDENT BRANCH on un-declassified ret
	be	.LBB72_9
	nop
	ba .LBB72_11
	mov	%l0, %l1
.LBB72_9:
	mov	1, %l1
.LBB72_11:
	...
	call p521_scalar_cmov     ! %o2 = %l1 (L103)
	mov	%l1, %o2
	...
	call secp256k1_memczero   ! %o2 = %l1 (L110)
	mov	%l1, %o2

! === SPARC V9 control (-mcpu=v9 -Oz): secp521r1_keypair_tweak_add ===
	cmp %i5, 0
	mov	%i3, %l1
	move	%icc, 1, %l1      ! Branchless conditional move
	...
	call p521_scalar_cmov
	mov	%l1, %o2
