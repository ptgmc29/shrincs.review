; Debian Clang 14.0.6, --target=sparc-linux-gnu -O2 -S -std=c89 (no -g)
; rbitcoin-org/libsecp521r1 @ 5576d1da62415864b2046e0e208ad63f89d95258

; === secp521r1_ec_pubkey_create (p521/src/p521_impl.h:624) ===
secp521r1_ec_pubkey_create:
	save %sp, -344, %sp
	cmp %i1, 0
.Ltmp87:
	call .Ltmp88
.Ltmp89:
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp89-.Ltmp87)), %i3
.Ltmp88:
	or %i3, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp88-.Ltmp87)), %i3
	add %i3, %o7, %i3
	be	.LBB39_1
	nop
	mov	%g0, %i5
	mov	132, %o2
	mov	%i1, %o0
	call memset
	mov	%i5, %o1
	ld [%i0+328], %i4
	cmp %i4, 0
	be	.LBB39_4
	nop
	cmp %i2, 0
	be	.LBB39_6
	nop
	add %fp, -248, %i4
	add %fp, -176, %i3
	mov	%i0, %o0
	mov	%i4, %o1
	mov	%i3, %o2
	call secp521r1_ec_pubkey_create_helper
	mov	%i2, %o3
	mov	%o0, %i0
	mov	%i1, %o0
	call p521_ge_to_bytes
	mov	%i3, %o1
	cmp %i0, 0
	be	.LBB39_8
	nop
	ba .LBB39_10
	mov	%i5, %i2
.LBB39_8:
	mov	1, %i2
.LBB39_10:
	st %i2, [%fp+-4]
	ld [%fp+-4], %i2
	add %i2, -1, %i2
.LBB39_11:
	ldub [%i1+%i5], %g2
	and %g2, %i2, %g2
	stb %g2, [%i1+%i5]
	add %i5, 1, %i5
	cmp %i5, 132
	bne	.LBB39_11
	nop
	mov	%g0, %i1
	mov	72, %o2
	mov	%i4, %o0
	call memset
	mov	%i1, %o1
	!APP

; === secp521r1_keypair_create (p521/src/modules/extrakeys/main_impl.h:56) ===
secp521r1_keypair_create:
	save %sp, -480, %sp
	cmp %i1, 0
.Ltmp153:
	call .Ltmp154
.Ltmp155:
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp155-.Ltmp153)), %i3
.Ltmp154:
	or %i3, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp154-.Ltmp153)), %i3
	add %i3, %o7, %i3
	be	.LBB68_1
	nop
	mov	%g0, %l0
	mov	198, %o2
	mov	%i1, %o0
	call memset
	mov	%l0, %o1
	ld [%i0+328], %i4
	cmp %i4, 0
	be	.LBB68_4
	nop
	cmp %i2, 0
	be	.LBB68_6
	nop
	add %fp, -248, %i5
	add %fp, -176, %i3
	mov	%i0, %o0
	mov	%i5, %o1
	mov	%i3, %o2
	call secp521r1_ec_pubkey_create_helper
	mov	%i2, %o3
	mov	%o0, %i0
	add %fp, -384, %i4
	mov	%i4, %o0
	call p521_ge_to_bytes
	mov	%i3, %o1
	mov	66, %o2
	mov	%i1, %o0
	call memcpy
	mov	%i2, %o1
	add %i1, 66, %o0
	mov	132, %o2
	call memcpy
	mov	%i4, %o1
	cmp %i0, 0
	be	.LBB68_8
	nop
	ba .LBB68_10
	mov	%l0, %i2
.LBB68_8:
	mov	1, %i2
.LBB68_10:
	st %i2, [%fp+-4]
	ld [%fp+-4], %i2
	add %i2, -1, %i2
.LBB68_11:
	ldub [%i1+%l0], %g2
	and %g2, %i2, %g2
	stb %g2, [%i1+%l0]
	add %l0, 1, %l0
	cmp %l0, 198
	bne	.LBB68_11
	nop
	mov	%g0, %i1
	mov	72, %o2
	mov	%i5, %o0
	call memset
	mov	%i1, %o1
	!APP
	!NO_APP
