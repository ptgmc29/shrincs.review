p521_scalar_set_b66:                    # @p521_scalar_set_b66
.Ltmp731:
.set .Lfunc_begin27, .Ltmp731
	.loc	11 209 0                        # /src/p521/src/scalar_impl.h:209:0
	.cfi_startproc
	.frame	$sp,96,$ra
	.mask 	0x00000000,0
	.fmask	0x00000000,0
	.set	noreorder
	.set	nomacro
	.set	noat
# %bb.0:
	daddiu	$sp, $sp, -96
	.cfi_def_cfa_offset 96
	sd	$ra, 88($sp)                    # 8-byte Folded Spill
	sd	$gp, 80($sp)                    # 8-byte Folded Spill
	sd	$16, 72($sp)                    # 8-byte Folded Spill
	.cfi_offset 31, -8
	.cfi_offset 28, -16
	.cfi_offset 16, -24
	lui	$1, %hi(%neg(%gp_rel(p521_scalar_set_b66)))
	daddu	$1, $1, $25
	daddiu	$gp, $1, %lo(%neg(%gp_rel(p521_scalar_set_b66)))
.Ltmp732:
	daddiu	$2, $zero, 58
	daddiu	$3, $sp, 0
.Ltmp733:
	daddiu	$7, $zero, -6
.Ltmp734:
.LBB27_1:                               # =>This Inner Loop Header: Depth=1
	.loc	7 429 22 prologue_end           # /src/src/util.h:429:22
	daddu	$1, $5, $2
	.loc	7 435 33                        # /src/src/util.h:435:33
	ldl	$8, 0($1)
	ldr	$8, 7($1)
.Ltmp735:
	.loc	11 214 14                       # /src/p521/src/scalar_impl.h:214:14
	sd	$8, 0($3)
.Ltmp736:
	.loc	11 213 19                       # /src/p521/src/scalar_impl.h:213:19
	daddiu	$2, $2, -8
.Ltmp737:
	.loc	11 213 5 is_stmt 0              # /src/p521/src/scalar_impl.h:213:5
	bne	$2, $7, .LBB27_1
	daddiu	$3, $3, 8
.Ltmp738:
# %bb.2:
	.loc	11 216 23 is_stmt 1             # /src/p521/src/scalar_impl.h:216:23
	lbu	$3, 0($5)
	.loc	11 216 13 is_stmt 0             # /src/p521/src/scalar_impl.h:216:13
	andi	$1, $3, 255
.Ltmp739:
	.loc	11 216 30                       # /src/p521/src/scalar_impl.h:216:30
	dsll	$1, $1, 8
.Ltmp740:
	.loc	11 216 48                       # /src/p521/src/scalar_impl.h:216:48
	lbu	$2, 1($5)
	.loc	11 216 36                       # /src/p521/src/scalar_impl.h:216:36
	or	$2, $1, $2
.Ltmp741:
	.loc	11 219 9 is_stmt 1              # /src/p521/src/scalar_impl.h:219:9
	beqz	$6, .LBB27_33
	sd	$2, 64($sp)
.Ltmp742:
# %bb.3:
	.loc	11 0 9 is_stmt 0                # /src/p521/src/scalar_impl.h:0:9
	lui	$1, 1911
	daddiu	$1, $1, -18121
	dsll	$1, $1, 17
	lui	$7, 1499
	daddiu	$7, $7, 32185
	dsll	$7, $7, 18
	daddiu	$9, $7, -11737
	daddiu	$1, $1, 8807
	lui	$7, 163
	daddiu	$7, $7, 3343
	dsll	$7, $7, 19
	dsll	$8, $1, 18
	dsll	$1, $9, 19
	daddiu	$1, $1, 25609
	lui	$9, 4090
.Ltmp743:
	.loc	11 78 40 is_stmt 1              # /src/p521/src/scalar_impl.h:78:40
	ld	$10, 0($sp)
.Ltmp744:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $10, $1
.Ltmp745:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	daddiu	$9, $9, -32727
.Ltmp746:
	.loc	11 78 40 is_stmt 1              # /src/p521/src/scalar_impl.h:78:40
	ld	$10, 8($sp)
.Ltmp747:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB27_5
	daddiu	$11, $8, 18351
.Ltmp748:
# %bb.4:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$11, $8, 18350
.Ltmp749:
.LBB27_5:
	daddiu	$7, $7, 15347
.Ltmp750:
	ld	$8, 16($sp)
.Ltmp751:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $10, $11
.Ltmp752:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	dsll	$9, $9, 18
	daddiu	$9, $9, 31621
	dsll	$9, $9, 17
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB27_7
	daddiu	$10, $9, -23087
.Ltmp753:
# %bb.6:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$10, $9, -23088
.Ltmp754:
.LBB27_7:
	ld	$9, 24($sp)
.Ltmp755:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $8, $10
.Ltmp756:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	dsll	$7, $7, 20
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB27_9
	daddiu	$10, $7, -27028
.Ltmp757:
# %bb.8:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$10, $7, -27029
.Ltmp758:
.LBB27_9:
	ld	$7, 32($sp)
.Ltmp759:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $9, $10
.Ltmp760:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB27_11
	daddiu	$8, $zero, -5
.Ltmp761:
# %bb.10:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$8, $zero, -6
.Ltmp762:
.LBB27_11:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$8, $7, $8
.Ltmp763:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	beqz	$8, .LBB27_20
	daddiu	$7, $zero, 0
.Ltmp764:
# %bb.12:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	xori	$1, $8, 1
	bnez	$1, .LBB27_21
	nop
.Ltmp765:
.LBB27_13:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$8, .LBB27_15
	daddiu	$9, $zero, 0
.Ltmp766:
.LBB27_14:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$9, $zero, -1
.Ltmp767:
.LBB27_15:
	daddiu	$7, $zero, 1
.Ltmp768:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$8, .LBB27_17
	daddiu	$10, $zero, 1
.Ltmp769:
# %bb.16:
	.loc	11 0 52                         # /src/p521/src/scalar_impl.h:0:52
	daddiu	$10, $zero, 0
.Ltmp770:
.LBB27_17:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltiu	$1, $10, 1
	bnez	$1, .LBB27_23
	nop
.Ltmp771:
# %bb.18:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	sltu	$9, $zero, $10
.Ltmp772:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	bnez	$9, .LBB27_25
	daddiu	$8, $zero, 0
.Ltmp773:
# %bb.19:
	b	.LBB27_24
	nop
.Ltmp774:
.LBB27_20:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	xori	$1, $8, 1
	beqz	$1, .LBB27_13
	daddiu	$7, $zero, -1
.Ltmp775:
.LBB27_21:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	ld	$1, 40($sp)
	sltu	$8, $1, $7
.Ltmp776:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	bnez	$8, .LBB27_15
	daddiu	$9, $zero, 0
.Ltmp777:
# %bb.22:
	b	.LBB27_14
	nop
.Ltmp778:
.LBB27_23:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	ld	$1, 48($sp)
	sltu	$9, $1, $9
.Ltmp779:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$9, .LBB27_25
	daddiu	$8, $zero, 0
.Ltmp780:
.LBB27_24:
	.loc	11 0 52                         # /src/p521/src/scalar_impl.h:0:52
	daddiu	$8, $zero, -1
.Ltmp781:
.LBB27_25:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$9, .LBB27_27
	nop
.Ltmp782:
# %bb.26:
	.loc	11 0 52                         # /src/p521/src/scalar_impl.h:0:52
	daddiu	$7, $zero, 0
.Ltmp783:
.LBB27_27:
	andi	$3, $3, 255
.Ltmp784:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltiu	$1, $7, 1
	bnez	$1, .LBB27_29
	addiu	$9, $zero, 1
.Ltmp785:
# %bb.28:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	b	.LBB27_30
	sltu	$7, $zero, $7
.Ltmp786:
.LBB27_29:
	ld	$1, 56($sp)
	sltu	$7, $1, $8
.Ltmp787:
.LBB27_30:
	sltu	$3, $9, $3
.Ltmp788:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	bnez	$7, .LBB27_32
	daddiu	$8, $zero, 512
.Ltmp789:
# %bb.31:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$8, $zero, 511
.Ltmp790:
.LBB27_32:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $2, $8
	xori	$1, $1, 1
.Ltmp791:
	.loc	11 218 25                       # /src/p521/src/scalar_impl.h:218:25
	or	$1, $3, $1
.Ltmp792:
	.loc	11 220 19                       # /src/p521/src/scalar_impl.h:220:19
	sw	$1, 0($6)
.Ltmp793:
.LBB27_33:
	.loc	11 222 5                        # /src/p521/src/scalar_impl.h:222:5
	ld	$1, %got_page(p521_scalar_set_b66_wide)($gp)
	daddiu	$25, $1, %got_ofst(p521_scalar_set_b66_wide)
	.reloc .Ltmp794, R_MIPS_JALR, p521_scalar_set_b66_wide
.Ltmp794:
	jalr	$25
	nop
.Ltmp795:
	.loc	11 0 5 is_stmt 0                # /src/p521/src/scalar_impl.h:0:5
	daddiu	$16, $sp, 0
.Ltmp796:
	.loc	7 254 5 is_stmt 1               # /src/src/util.h:254:5
	ld	$25, %call16(memset)($gp)
	move	$4, $16
	daddiu	$5, $zero, 0
	.reloc .Ltmp797, R_MIPS_JALR, memset
.Ltmp797:
	jalr	$25
	daddiu	$6, $zero, 72
.Ltmp798:
	.loc	7 255 5                         # /src/src/util.h:255:5
	#APP
	#NO_APP
.Ltmp799:
	.loc	11 224 1                        # /src/p521/src/scalar_impl.h:224:1
	ld	$16, 72($sp)                    # 8-byte Folded Reload
	ld	$gp, 80($sp)                    # 8-byte Folded Reload
	ld	$ra, 88($sp)                    # 8-byte Folded Reload
	jr	$ra
	daddiu	$sp, $sp, 96
.Ltmp800:
	.set	at
	.set	macro
	.set	reorder

	.end	p521_scalar_set_b66
