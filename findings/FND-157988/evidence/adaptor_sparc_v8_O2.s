/* Debian clang 14.0.6 --target=sparc-linux-gnu -mcpu=v8 -O2 */
secp521r1_adaptor_adapt:
.Lfunc_begin92:
	save %sp, -352, %sp
	call .Ltmp9484
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp9485-.Ltmp9483)), %i4
	or %i4, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp9484-.Ltmp9483)), %i4
	add %i4, %o7, %i4
	cmp %i1, 0
	be	.LBB92_1
	st %g0, [%fp+-228]
	cmp %i2, 0
	be	.LBB92_4
	nop
	cmp %i3, 0
	be	.LBB92_6
	nop
	st %i2, [%fp+-240]
	add %i2, 66, %o1
	add %fp, -80, %o0
	add %fp, -228, %o2
	call p521_scalar_set_b66
	st %o0, [%fp+-232]
	ld [%fp+-228], %i0
	st %i0, [%fp+-244]
	st %g0, [%fp+-4]
	add %fp, -152, %o0
	add %fp, -4, %o2
	st %o0, [%fp+-236]
	call p521_scalar_set_b66
	mov	%i3, %o1
	ldd [%fp+-152], %l0
	ldd [%fp+-144], %i4
	ld [%fp+-4], %i0
	ldd [%fp+-136], %o4
	or %i4, %l0, %i3
	or %i5, %l1, %g2
	ldd [%fp+-128], %o2
	or %g2, %o5, %g2
	or %i3, %o4, %i3
	ldd [%fp+-120], %o0
	or %i3, %o2, %i3
	or %g2, %o3, %g2
	ldd [%fp+-112], %l6
	or %g2, %o1, %g2
	or %i3, %o0, %i3
	ldd [%fp+-104], %l4
	or %i3, %l6, %i3
	or %g2, %l7, %g2
	ldd [%fp+-96], %l2
	or %g2, %l5, %g4
	ldd [%fp+-88], %g2
	or %i3, %l4, %i3
	or %i3, %l2, %i3
	or %g4, %l3, %g4
	or %g4, %g3, %g4
	std %g2, [%fp+-256]
	or %i3, %g2, %i3
	or %i3, %g4, %i3
	mov	1, %o7
	cmp %i3, 0
	mov	%g0, %i3
	be	.LBB92_9
	mov	%o7, %g4
	mov	%i3, %g4
.LBB92_9:
	or %i0, %g4, %i2
	cmp %i2, 0
	bne	.LBB92_11
	nop
	mov	%i3, %o7
.LBB92_11:
	st %o7, [%fp+-224]
	ld [%fp+-224], %i0
	sra %i0, 31, %g4
	addcc %i0, -1, %o7
	addxcc %g4, -1, %i0
	and %o7, %l1, %g3
	and %i0, %l0, %g2
	std %g2, [%fp+-152]
	and %o7, %i5, %g3
	and %i0, %i4, %g2
	std %g2, [%fp+-144]
	and %o7, %o5, %i5
	and %i0, %o4, %i4
	std %i4, [%fp+-136]
	and %o7, %o3, %i5
	and %i0, %o2, %i4
	std %i4, [%fp+-128]
	and %o7, %o1, %i5
	and %i0, %o0, %i4
	std %i4, [%fp+-120]
	and %o7, %l7, %i5
	and %i0, %l6, %i4
	std %i4, [%fp+-112]
	and %o7, %l5, %i5
	and %i0, %l4, %i4
	std %i4, [%fp+-104]
	and %o7, %l3, %i5
	and %i0, %l2, %i4
	std %i4, [%fp+-96]
	ldd [%fp+-256], %g2
	and %o7, %g3, %i5
	and %i0, %g2, %i4
	std %i4, [%fp+-88]
	ld [%fp+-244], %i0
	or %i2, %i0, %i5
	add %fp, -224, %i4
	mov	%i4, %o0
	ld [%fp+-232], %l0
	mov	%l0, %o1
	ld [%fp+-236], %l1
	call p521_scalar_add
	mov	%l1, %o2
	mov	66, %o2
	mov	%i1, %o0
	call memmove
	ld [%fp+-240], %o1
	ld [%fp+-156], %i0
	srl %i0, 8, %i2
	stb %i2, [%i1+66]
	stb %i0, [%i1+67]
	add %i1, 131, %i0
.LBB92_12:
	ldd [%i4+%i3], %g2
	stb %g3, [%i0]
	srl %g3, 8, %i2
	stb %i2, [%i0+-1]
	srl %g3, 16, %i2
	stb %i2, [%i0+-2]
	srl %g3, 24, %i2
	stb %i2, [%i0+-3]
	stb %g2, [%i0+-4]
	srl %g2, 8, %i2
	stb %i2, [%i0+-5]
	srl %g2, 16, %i2
	stb %i2, [%i0+-6]
	srl %g2, 24, %i2
	stb %i2, [%i0+-7]
	add %i3, 8, %i3
	cmp %i3, 64
	bne	.LBB92_12
	add %i0, -8, %i0
	mov	1, %i3
	cmp %i5, 0
	mov	%g0, %i2
	be	.LBB92_15
	mov	%i3, %i0
	mov	%i2, %i0
.LBB92_15:
	cmp %i5, 0
	bne	.LBB92_17
	nop
	mov	%i2, %i3
.LBB92_17:
	st %i3, [%fp+-4]
	ld [%fp+-4], %i3
	add %i3, -1, %i3
.LBB92_18:
	ldub [%i1+%i2], %i5
	and %i5, %i3, %i5
	stb %i5, [%i1+%i2]
	add %i2, 1, %i2
	cmp %i2, 132
	bne	.LBB92_18
	nop
	mov	%g0, %i1
	mov	72, %i2
	mov	%l0, %o0
	mov	%i1, %o1
	call memset
	mov	%i2, %o2
	!APP
	!NO_APP
	mov	%l1, %o0
	mov	%i1, %o1
	call memset
	mov	%i2, %o2
	!APP
	!NO_APP
	mov	%i4, %o0
	mov	%i1, %o1
	call memset
	mov	%i2, %o2
	!APP
	!NO_APP
	ret
	restore
.LBB92_1:
	ld [%i0+336], %i1
	ld [%i0+340], %o1
	sethi %hi(.L.str.45), %i0
	ba .LBB92_2
	add %i0, %lo(.L.str.45), %i0
.LBB92_4:
	ld [%i0+336], %i1
	ld [%i0+340], %o1
	sethi %hi(.L.str.47), %i0
	ba .LBB92_2
	add %i0, %lo(.L.str.47), %i0
.LBB92_6:
	ld [%i0+336], %i1
	ld [%i0+340], %o1
	sethi %hi(.L.str.50), %i0
	add %i0, %lo(.L.str.50), %i0
.LBB92_2:
	call %i1
	ld [%i4+%i0], %o0
	ret
	restore %g0, %g0, %o0
.Lfunc_end92:

secp521r1_adaptor_extract:
.Lfunc_begin93:
	save %sp, -1136, %sp
	mov	%i0, %l0
	call .Ltmp9576
	sethi %hi(_GLOBAL_OFFSET_TABLE_+(.Ltmp9577-.Ltmp9575)), %i5
	or %i5, %lo(_GLOBAL_OFFSET_TABLE_+(.Ltmp9576-.Ltmp9575)), %i5
	add %i5, %o7, %i5
	st %g0, [%fp+-484]
	cmp %i1, 0
	be	.LBB93_60
	st %g0, [%fp+-488]
	mov	%g0, %i0
	mov	66, %o2
	mov	%i1, %o0
	call memset
	mov	%i0, %o1
	cmp %i2, 0
	be	.LBB93_61
	nop
	cmp %i3, 0
	be	.LBB93_62
	nop
	cmp %i4, 0
	be	.LBB93_6
	nop
	ld [%l0+328], %g2
	cmp %g2, 0
	be	.LBB93_63
	nop
	add %fp, -480, %o1
	mov	%l0, %o0
	call secp521r1_pubkey_load
	mov	%i4, %o2
	cmp %o0, 0
	be	.LBB93_59
	nop
.LBB93_6:
	mov	%g0, %i0
	mov	%i0, %i5
.LBB93_7:
	ldub [%i2+%i0], %g2
	ldub [%i3+%i0], %g3
	xor %g3, %g2, %g2
	add %i0, 1, %i0
	cmp %i0, 66
	bne	.LBB93_7
	or %i5, %g2, %i5
	cmp %i5, 0
	be	.LBB93_10
	nop
.LBB93_9:
	ret
	restore %g0, %g0, %o0
.LBB93_10:
	add %i2, 66, %o1
	add %fp, -160, %l5
	add %fp, -484, %o2
	call p521_scalar_set_b66
	mov	%l5, %o0
	add %i3, 66, %o1
	add %fp, -232, %l6
	add %fp, -488, %o2
	call p521_scalar_set_b66
	mov	%l6, %o0
	mov	%l6, %o0
	call p521_scalar_negate
	mov	%l6, %o1
	add %fp, -304, %l4
	mov	%l4, %o0
	mov	%l5, %o1
	call p521_scalar_add
	mov	%l6, %o2
	ldd [%fp+-304], %o0
	ldd [%fp+-296], %i2
	ld [%fp+-484], %i0
	ld [%fp+-488], %i5
	ldd [%fp+-288], %g2
	or %i2, %o0, %g4
	or %i3, %o1, %i2
	ldd [%fp+-280], %l2
	or %i2, %g3, %i2
	or %g4, %g2, %i3
	ldd [%fp+-272], %g2
	or %i3, %l2, %i3
	or %i2, %l3, %i2
	ldd [%fp+-264], %l2
	or %i2, %g3, %i2
	or %i3, %g2, %i3
	ldd [%fp+-256], %g2
	or %i3, %l2, %i3
	or %i2, %l3, %i2
	ldd [%fp+-248], %l2
	or %i2, %g3, %i2
	or %i3, %g2, %i3
	ldd [%fp+-240], %o2
	or %i3, %l2, %i3
	or %i2, %l3, %g2
	or %i5, %i0, %i2
	or %g2, %o3, %i0
	or %i3, %o2, %i3
	or %i3, %i0, %i3
	mov	1, %i0
	cmp %i3, 0
	mov	%g0, %i3
	be	.LBB93_12
	mov	%i0, %i5
	mov	%i3, %i5
.LBB93_12:
	or %i2, %i5, %i2
	cmp %i2, 0
	be	.LBB93_14
	nop
	mov	%i3, %i0
.LBB93_14:
	cmp %i4, 0
	be	.LBB93_51
	nop
	cmp %i2, 0
	mov	%g0, %i5
	std %o0, [%fp+-1016]
	bne	.LBB93_17
	std %o2, [%fp+-1024]
	ba .LBB93_18
	mov	%i5, %i2
.LBB93_17:
	mov	1, %i2
.LBB93_18:
	add %fp, -992, %l1
	add %fp, -304, %o1
	mov	72, %o2
	call memcpy
	mov	%l1, %o0
	st %i2, [%fp+-920]
	ld [%fp+-920], %i4
	ldd [%fp+-992], %g2
	sra %i4, 31, %i2
	addcc %i4, -1, %i3
	addxcc %i2, -1, %i2
	and %i2, %g2, %l2
	and %i3, %g3, %g2
	and %i4, 1, %i4
	or %g2, %i4, %l3
	std %l2, [%fp+-992]
	ldd [%fp+-984], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-984]
	ldd [%fp+-976], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-976]
	ldd [%fp+-968], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-968]
	ldd [%fp+-960], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-960]
	ldd [%fp+-952], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-952]
	ldd [%fp+-944], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-944]
	ldd [%fp+-936], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-936]
	ldd [%fp+-928], %g2
	and %g3, %i3, %l3
	and %g2, %i2, %l2
	std %l2, [%fp+-928]
	add %fp, -920, %i2
	mov	%l0, %o0
	mov	%i2, %o1
	st %l1, [%fp+-1028]
	call p521_ecmult_gen
	mov	%l1, %o2
	add %fp, -664, %l0
	mov	%l0, %o0
	st %i2, [%fp+-1036]
	call p521_ge_set_gej
	mov	%i2, %o1
	add %fp, -84, %i4
	mov	84, %o2
	mov	%i4, %o0
	call memcpy
	mov	%l0, %o1
	ld [%fp+-4], %i2
	sethi 4192256, %i3
	st %i3, [%fp+-1040]
	andn %i2, %i3, %i3
	st %i3, [%fp+-4]
	ld [%fp+-84], %i3
	srl %i2, 21, %i2
	add %i3, %i2, %i3
	st %i3, [%fp+-84]
	sethi 32767, %l7
	or %l7, 1023, %i2
	sethi 4161536, %l2
.LBB93_19:
	add %i4, %i5, %g2
	ld [%g2+4], %g3
	srl %i3, 25, %g4
	andn %i3, %l2, %i3
	add %g3, %g4, %g3
	st %g3, [%g2+4]
	st %i3, [%i4+%i5]
	add %i5, 4, %i5
	cmp %i5, 80
	and %i2, %i3, %i2
	bne	.LBB93_19
	mov	%g3, %i3
	ld [%fp+-4], %g4
	sethi 2047, %i3
	or %i3, 1023, %l1
	mov	1, %g2
	cmp %g4, %l1
	mov	%g0, %i3
	be	.LBB93_22
	mov	%g2, %g3
	mov	%i3, %g3
.LBB93_22:
	or %l7, 1023, %i5
	cmp %i2, %i5
	be	.LBB93_24
	srl %g4, 21, %i2
	mov	%i3, %g2
.LBB93_24:
	st %l6, [%fp+-1008]
	st %l5, [%fp+-1004]
	ld [%fp+-84], %g4
	and %g2, %g3, %g2
	or %i2, %g2, %i2
	add %i2, %g4, %i2
	st %i2, [%fp+-84]
.LBB93_25:
	add %i4, %i3, %g2
	ld [%g2+4], %g3
	srl %i2, 25, %g4
	andn %i2, %l2, %i2
	add %g3, %g4, %g3
	st %g3, [%g2+4]
	st %i2, [%i4+%i3]
	add %i3, 4, %i3
	cmp %i3, 80
	bne	.LBB93_25
	mov	%g3, %i2
	ld [%fp+-4], %i2
	and %i2, %l1, %i2
	st %i2, [%fp+-4]
	mov	84, %l6
	mov	%l0, %o0
	mov	%i4, %o1
	call memcpy
	mov	%l6, %o2
	mov	%g0, %l3
	mov	%i4, %o0
	mov	%l3, %o1
	call memset
	mov	%l6, %o2
	!APP
	!NO_APP
	add %l0, 84, %o1
	add %fp, -84, %l5
	mov	%l5, %o0
	st %o1, [%fp+-1000]
	call memcpy
	mov	%l6, %o2
	ld [%fp+-4], %i2
	and %i2, %l1, %i3
	st %i3, [%fp+-4]
	ld [%fp+-84], %i3
	srl %i2, 21, %i2
	add %i3, %i2, %i2
	st %i2, [%fp+-84]
.LBB93_27:
	add %i4, %l3, %i3
	ld [%i3+4], %g2
	srl %i2, 25, %g3
	andn %i2, %l2, %i2
	add %g2, %g3, %g2
	st %g2, [%i3+4]
	st %i2, [%i4+%l3]
	add %l3, 4, %l3
	cmp %l3, 80
	and %i5, %i2, %i5
	bne	.LBB93_27
	mov	%g2, %i2
	st %l0, [%fp+-1032]
	ld [%fp+-4], %g2
	mov	1, %i3
	cmp %g2, %l1
	mov	%g0, %i2
	be	.LBB93_30
	mov	%i3, %i4
	mov	%i2, %i4
.LBB93_30:
	or %l7, 1023, %l0
	cmp %i5, %l0
	be	.LBB93_32
	srl %g2, 21, %i5
	mov	%i2, %i3
.LBB93_32:
	st %l7, [%fp+-996]
	ld [%fp+-84], %g2
	and %i3, %i4, %i3
	or %i5, %i3, %i3
	add %i3, %g2, %i3
	st %i3, [%fp+-84]
.LBB93_33:
	add %l5, %i2, %i4
	ld [%i4+4], %i5
	srl %i3, 25, %g2
	andn %i3, %l2, %i3
	add %i5, %g2, %i5
	st %i5, [%i4+4]
	st %i3, [%l5+%i2]
	add %i2, 4, %i2
	cmp %i2, 80
	bne	.LBB93_33
	mov	%i5, %i3
	ld [%fp+-4], %i2
	and %i2, %l1, %i2
	st %i2, [%fp+-4]
	mov	84, %l7
	ld [%fp+-1000], %o0
	mov	%l5, %o1
	call memcpy
	mov	%l7, %o2
	mov	%g0, %l6
	mov	%l5, %o0
	mov	%l6, %o1
	call memset
	mov	%l7, %o2
	!APP
	!NO_APP
	add %fp, -84, %i4
	add %fp, -480, %l3
	mov	%i4, %o0
	mov	%l3, %o1
	call memcpy
	mov	%l7, %o2
	ld [%fp+-4], %i2
	and %i2, %l1, %i3
	st %i3, [%fp+-4]
	ld [%fp+-84], %i3
	srl %i2, 21, %i2
	add %i3, %i2, %i2
	st %i2, [%fp+-84]
.LBB93_35:
	add %l5, %l6, %i3
	ld [%i3+4], %i5
	srl %i2, 25, %g2
	andn %i2, %l2, %i2
	add %i5, %g2, %i5
	st %i5, [%i3+4]
	st %i2, [%l5+%l6]
	add %l6, 4, %l6
	cmp %l6, 80
	and %l0, %i2, %l0
	bne	.LBB93_35
	mov	%i5, %i2
	ld [%fp+-4], %g3
	mov	1, %i5
	cmp %g3, %l1
	mov	%g0, %i3
	mov	%i5, %g2
	be	.LBB93_38
	ld [%fp+-996], %i2
	mov	%i3, %g2
.LBB93_38:
	or %i2, 1023, %i2
	cmp %l0, %i2
	be	.LBB93_40
	srl %g3, 21, %g3
	mov	%i3, %i5
.LBB93_40:
	ld [%fp+-84], %g4
	and %i5, %g2, %i5
	or %g3, %i5, %i5
	add %i5, %g4, %i5
	st %i5, [%fp+-84]
	ld [%fp+-1032], %l0
.LBB93_41:
	add %i4, %i3, %g2
	ld [%g2+4], %g3
	srl %i5, 25, %g4
	andn %i5, %l2, %i5
	add %g3, %g4, %g3
	st %g3, [%g2+4]
	st %i5, [%i4+%i3]
	add %i3, 4, %i3
	cmp %i3, 80
	bne	.LBB93_41
	mov	%g3, %i5
	ld [%fp+-4], %i3
	and %i3, %l1, %i3
	st %i3, [%fp+-4]
	mov	84, %i5
	mov	%l3, %o0
	mov	%i4, %o1
	call memcpy
	mov	%i5, %o2
	mov	%g0, %l7
	mov	%i4, %o0
	mov	%l7, %o1
	call memset
	mov	%i5, %o2
	!APP
	!NO_APP
	add %l3, 84, %l5
	add %fp, -84, %l6
	mov	%l6, %o0
	mov	%l5, %o1
	call memcpy
	mov	%i5, %o2
	ld [%fp+-4], %i3
	and %i3, %l1, %i5
	st %i5, [%fp+-4]
	ld [%fp+-84], %i5
	srl %i3, 21, %i3
	add %i5, %i3, %i3
	st %i3, [%fp+-84]
.LBB93_43:
	add %i4, %l7, %i5
	ld [%i5+4], %g2
	srl %i3, 25, %g3
	andn %i3, %l2, %i3
	add %g2, %g3, %g2
	st %g2, [%i5+4]
	st %i3, [%i4+%l7]
	add %l7, 4, %l7
	cmp %l7, 80
	and %i2, %i3, %i2
	bne	.LBB93_43
	mov	%g2, %i3
	ld [%fp+-4], %g2
	mov	1, %i4
	cmp %g2, %l1
	mov	%g0, %i3
	be	.LBB93_46
	mov	%i4, %i5
	mov	%i3, %i5
.LBB93_46:
	ld [%fp+-996], %g3
	or %g3, 1023, %g3
	cmp %i2, %g3
	be	.LBB93_48
	srl %g2, 21, %i2
	mov	%i3, %i4
.LBB93_48:
	ld [%fp+-84], %g2
	and %i4, %i5, %i4
	or %i2, %i4, %i2
	add %i2, %g2, %i2
	st %i2, [%fp+-84]
.LBB93_49:
	add %l6, %i3, %i4
	ld [%i4+4], %i5
	srl %i2, 25, %g2
	andn %i2, %l2, %i2
	add %i5, %g2, %i5
	st %i5, [%i4+4]
	st %i2, [%l6+%i3]
	add %i3, 4, %i3
	cmp %i3, 80
	bne	.LBB93_49
	mov	%i5, %i2
	ld [%fp+-4], %i2
	ld [%fp+-1040], %i3
	andn %i2, %i3, %i2
	st %i2, [%fp+-4]
	mov	84, %i4
	mov	%l5, %o0
	mov	%l6, %o1
	call memcpy
	mov	%i4, %o2
	mov	%g0, %i5
	mov	%l6, %o0
	mov	%i5, %o1
	call memset
	mov	%i4, %o2
	!APP
	!NO_APP
	mov	%l0, %o0
	call p521_fe_equal
	mov	%l3, %o1
	mov	%o0, %i4
	ld [%fp+-1000], %o0
	call p521_fe_equal
	mov	%l5, %o1
	and %i4, %i0, %i0
	and %i0, %o0, %i0
	mov	72, %o2
	ld [%fp+-1028], %i2
	mov	%i2, %o0
	call memset
	mov	%i5, %o1
	!APP
	!NO_APP
	mov	256, %o2
	ld [%fp+-1036], %i2
	mov	%i2, %o0
	call memset
	mov	%i5, %o1
	!APP
	!NO_APP
	mov	172, %i4
	mov	%l0, %o0
	mov	%i5, %o1
	call memset
	mov	%i4, %o2
	!APP
	!NO_APP
	mov	%l3, %o0
	mov	%i5, %o1
	call memset
	mov	%i4, %o2
	!APP
	!NO_APP
	ld [%fp+-1004], %l5
	ld [%fp+-1008], %l6
	ldd [%fp+-1016], %o0
	ldd [%fp+-1024], %o2
.LBB93_51:
	srl %o3, 8, %i2
	stb %i2, [%i1]
	stb %o3, [%i1+1]
	srl %o0, 8, %i2
	srl %o1, 8, %i3
	srl %o0, 16, %i4
	srl %o1, 16, %i5
	srl %o0, 24, %g2
	srl %o1, 24, %g3
	stb %o1, [%i1+65]
	stb %i3, [%i1+64]
	stb %i5, [%i1+63]
	stb %g3, [%i1+62]
	stb %o0, [%i1+61]
	stb %i2, [%i1+60]
	stb %i4, [%i1+59]
	stb %g2, [%i1+58]
	add %i1, 57, %i2
	mov	8, %i3
.LBB93_52:
	ldd [%l4+%i3], %i4
	srl %i5, 8, %g2
	srl %i5, 16, %g3
	srl %i5, 24, %g4
	srl %i4, 8, %l0
	srl %i4, 16, %l1
	srl %i4, 24, %l2
	stb %i5, [%i2]
	stb %g2, [%i2+-1]
	stb %g3, [%i2+-2]
	stb %g4, [%i2+-3]
	stb %i4, [%i2+-4]
	stb %l0, [%i2+-5]
	stb %l1, [%i2+-6]
	stb %l2, [%i2+-7]
	add %i3, 8, %i3
	cmp %i3, 64
	bne	.LBB93_52
	add %i2, -8, %i2
	cmp %i0, 0
	be	.LBB93_55
	mov	%g0, %i2
	ba .LBB93_56
	mov	%i2, %i3
.LBB93_55:
	mov	1, %i3
.LBB93_56:
	st %i3, [%fp+-920]
	ld [%fp+-920], %i3
	add %i3, -1, %i3
.LBB93_57:
	ldub [%i1+%i2], %i4
	and %i4, %i3, %i4
	stb %i4, [%i1+%i2]
	add %i2, 1, %i2
	cmp %i2, 66
	bne	.LBB93_57
	nop
	mov	%g0, %i1
	mov	72, %i4
	mov	%l5, %o0
	mov	%i1, %o1
	call memset
	mov	%i4, %o2
	!APP
	!NO_APP
	mov	%l6, %o0
	mov	%i1, %o1
	call memset
	mov	%i4, %o2
	!APP
	!NO_APP
	mov	%l4, %o0
	mov	%i1, %o1
	call memset
	mov	%i4, %o2
	!APP
	!NO_APP
.LBB93_59:
	ret
	restore
.LBB93_60:
	ld [%l0+336], %i0
	ld [%l0+340], %o1
	sethi %hi(.L.str.50), %i1
	add %i1, %lo(.L.str.50), %i1
	call %i0
	ld [%i5+%i1], %o0
	ba .LBB93_9
	nop
.LBB93_61:
	ld [%l0+336], %i1
	ld [%l0+340], %o1
	sethi %hi(.L.str.45), %i2
	ba .LBB93_64
	add %i2, %lo(.L.str.45), %i2
.LBB93_62:
	ld [%l0+336], %i1
	ld [%l0+340], %o1
	sethi %hi(.L.str.47), %i2
	ba .LBB93_64
	add %i2, %lo(.L.str.47), %i2
.LBB93_63:
	ld [%l0+336], %i1
	ld [%l0+340], %o1
	sethi %hi(.L.str.21), %i2
	add %i2, %lo(.L.str.21), %i2
.LBB93_64:
	call %i1
	ld [%i5+%i2], %o0
	ret
	restore
.Lfunc_end93:
