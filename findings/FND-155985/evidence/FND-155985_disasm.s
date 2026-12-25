! Annotated clean -S assembly excerpt (no -g)
! Target: sparc-linux-gnu, Debian clang version 14.0.6
! Repo:   rbitcoin-org/libsecp521r1 @ 5576d1da62415864b2046e0e208ad63f89d95258
! Flags:  -std=c89 -fno-asynchronous-unwind-tables
!         -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD
!         -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_SILENTPAYMENTS

! === SPARC V8 (-Os): secp521r1_ec_seckey_negate ===
! p521/src/p521_impl.h:636-637
	add %fp, -80, %i2
	mov	%i2, %o0
	call p521_scalar_set_b66_seckey
	mov	%i1, %o1
	mov	%o0, %i0
	cmp %o0, 0                ! SECRET-DEPENDENT BRANCH on un-declassified ret
	be	.LBB40_3
	mov	%g0, %i3
	ba .LBB40_5
	mov	%i3, %i5              ! %i5 = 0 when ret != 0
.LBB40_3:
	mov	1, %i5                ! %i5 = 1 when ret == 0 (!ret)
.LBB40_5:
	st %i5, [%fp+-4]          ! volatile int vflag = !ret in p521_scalar_cmov (L637)

! === SPARC V8 (-Oz): secp521r1_ec_seckey_negate ===
	add %fp, -72, %i2
	mov	%i2, %o0
	call p521_scalar_set_b66_seckey
	mov	%i1, %o1
	mov	%o0, %i0
	cmp %o0, 0                ! SECRET-DEPENDENT BRANCH on un-declassified ret
	be	.LBB45_3
	mov	%g0, %i3
	ba .LBB45_5
	mov	%i3, %o2
.LBB45_3:
	mov	1, %o2
.LBB45_5:
	sethi %hi(p521_scalar_zero), %i5
	add %i5, %lo(p521_scalar_zero), %i5
	ld [%i4+%i5], %o1
	call p521_scalar_cmov     ! %o2 = !ret (L637)
	mov	%i2, %o0

! === SPARC V9 control (-mcpu=v9 -Os): secp521r1_ec_seckey_negate ===
	call p521_scalar_set_b66_seckey
	mov	%i1, %o1
	mov	%o0, %i0
	mov	%g0, %i3
	cmp %o0, 0
	mov	%i3, %i4
	move	%icc, 1, %i4      ! Branchless conditional move
	st %i4, [%fp+-4]

; === Merged second site: secp521r1_ec_pubkey_create_helper (p521_impl.h:604) ===
! Annotated clean -S assembly excerpt (no -g)
! Target: sparc-linux-gnu, Debian clang version 14.0.6
! Repo:   rbitcoin-org/libsecp521r1 @ 5576d1da62415864b2046e0e208ad63f89d95258
! Flags:  -std=c89 -fno-asynchronous-unwind-tables
!         -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD
!         -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_SILENTPAYMENTS

! === SPARC V8 (-Os): secp521r1_ec_pubkey_create_helper ===
! p521/src/p521_impl.h:603-604
	call p521_scalar_set_b66_seckey
	mov	%i1, %o0
	mov	%o0, %i0
	cmp %o0, 0                ! SECRET-DEPENDENT BRANCH on un-declassified ret
	be	.LBB39_1
	mov	%g0, %i4
	ba .LBB39_3
	mov	%i4, %i5              ! %i5 = 0 when ret != 0
.LBB39_1:
	mov	1, %i5                ! %i5 = 1 when ret == 0 (!ret)
.LBB39_3:
	st %i5, [%fp+-256]        ! volatile int vflag = !ret in p521_scalar_cmov (L604)

! === SPARC V8 (-Oz): secp521r1_ec_pubkey_create_helper ===
	call p521_scalar_set_b66_seckey
	mov	%i1, %o0
	mov	%o0, %i0
	cmp %o0, 0                ! SECRET-DEPENDENT BRANCH on un-declassified ret
	be	.LBB43_1
	mov	%g0, %i1
	ba .LBB43_3
	mov	%i1, %o2
.LBB43_1:
	mov	1, %o2
.LBB43_3:
	sethi %hi(p521_scalar_one), %g2
	add %g2, %lo(p521_scalar_one), %g2
	ld [%i5+%g2], %o1
	call p521_scalar_cmov     ! %o2 = !ret (L604)
	mov	%i3, %o0

! === SPARC V9 control (-mcpu=v9 -Os): secp521r1_ec_pubkey_create_helper ===
	call p521_scalar_set_b66_seckey
	mov	%i1, %o0
	mov	%o0, %i0
	mov	%g0, %i4
	cmp %o0, 0
	mov	%i4, %i5
	move	%icc, 1, %i5      ! Branchless conditional move
	st %i5, [%fp+-256]
