p521_scalar_add:                        # @p521_scalar_add
.Ltmp4961:
.set .Lfunc_begin71, .Ltmp4961
	.loc	11 252 0                        # /src/p521/src/scalar_impl.h:252:0
	.cfi_startproc
	.frame	$sp,160,$ra
	.mask 	0x00000000,0
	.fmask	0x00000000,0
	.set	noreorder
	.set	nomacro
	.set	noat
# %bb.0:
	daddiu	$sp, $sp, -160
	.cfi_def_cfa_offset 160
	sd	$ra, 152($sp)                   # 8-byte Folded Spill
	sd	$gp, 144($sp)                   # 8-byte Folded Spill
	sd	$22, 136($sp)                   # 8-byte Folded Spill
	sd	$21, 128($sp)                   # 8-byte Folded Spill
	sd	$20, 120($sp)                   # 8-byte Folded Spill
	sd	$19, 112($sp)                   # 8-byte Folded Spill
	sd	$18, 104($sp)                   # 8-byte Folded Spill
	sd	$17, 96($sp)                    # 8-byte Folded Spill
	sd	$16, 88($sp)                    # 8-byte Folded Spill
	.cfi_offset 31, -8
	.cfi_offset 28, -16
	.cfi_offset 22, -24
	.cfi_offset 21, -32
	.cfi_offset 20, -40
	.cfi_offset 19, -48
	.cfi_offset 18, -56
	.cfi_offset 17, -64
	.cfi_offset 16, -72
	lui	$1, %hi(%neg(%gp_rel(p521_scalar_add)))
	daddu	$9, $1, $25
.Ltmp4962:
	.loc	11 259 47 prologue_end          # /src/p521/src/scalar_impl.h:259:47
	ld	$1, 0($6)
.Ltmp4963:
	.loc	11 259 38 is_stmt 0             # /src/p521/src/scalar_impl.h:259:38
	ld	$2, 0($5)
.Ltmp4964:
	.loc	11 33 52 is_stmt 1              # /src/p521/src/scalar_impl.h:33:52
	daddu	$1, $2, $1
.Ltmp4965:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	lui	$3, 4090
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	sltu	$2, $1, $2
	daddiu	$3, $3, -32727
	lui	$7, 1911
	lui	$8, 549
	daddiu	$8, $8, -32185
	daddiu	$7, $7, -18121
	dsll	$3, $3, 18
	lui	$10, 1499
	dsll	$2, $2, 32
	daddiu	$3, $3, 31621
	dsll	$7, $7, 17
	daddiu	$10, $10, 32185
	lui	$11, 163
	daddiu	$11, $11, 3343
	dsll	$11, $11, 19
	daddiu	$12, $11, 15347
	dsll	$8, $8, 18
	dsll	$10, $10, 18
	daddiu	$7, $7, 8807
	.loc	11 34 10 is_stmt 1              # /src/p521/src/scalar_impl.h:34:10
	sd	$1, 8($sp)
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	dsrl	$2, $2, 32
.Ltmp4966:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	dsll	$15, $7, 18
	dsll	$13, $3, 17
	daddiu	$1, $10, -11737
.Ltmp4967:
	daddiu	$14, $8, 11737
	dsll	$1, $1, 19
.Ltmp4968:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$3, 8($5)
.Ltmp4969:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$3, $2, $3
.Ltmp4970:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$7, 8($6)
	daddiu	$24, $15, 18351
	daddiu	$1, $1, 25609
.Ltmp4971:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$7, $3, $7
.Ltmp4972:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$7, 16($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$2, $3, $2
.Ltmp4973:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$3, $7, $3
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddu	$2, $2, $3
.Ltmp4974:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$3, 16($5)
.Ltmp4975:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$3, $2, $3
.Ltmp4976:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$7, 16($6)
.Ltmp4977:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$8, $3, $7
.Ltmp4978:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$8, 24($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$2, $3, $2
.Ltmp4979:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$3, $8, $3
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddu	$2, $2, $3
.Ltmp4980:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$3, 24($5)
.Ltmp4981:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$3, $2, $3
.Ltmp4982:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$7, 24($6)
.Ltmp4983:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$11, $3, $7
.Ltmp4984:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$11, 32($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$2, $3, $2
.Ltmp4985:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$3, $11, $3
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddu	$2, $2, $3
.Ltmp4986:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$3, 32($5)
.Ltmp4987:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$3, $2, $3
.Ltmp4988:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$7, 32($6)
.Ltmp4989:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$10, $3, $7
.Ltmp4990:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$10, 40($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$2, $3, $2
.Ltmp4991:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$3, $10, $3
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddu	$2, $2, $3
.Ltmp4992:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$3, 40($5)
.Ltmp4993:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$3, $2, $3
.Ltmp4994:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$7, 40($6)
.Ltmp4995:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$7, $3, $7
.Ltmp4996:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$7, 48($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$2, $3, $2
.Ltmp4997:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$3, $7, $3
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddu	$2, $2, $3
.Ltmp4998:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$3, 48($5)
.Ltmp4999:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$25, $2, $3
.Ltmp5000:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$3, 48($6)
.Ltmp5001:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$3, $25, $3
.Ltmp5002:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$3, 56($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$2, $25, $2
.Ltmp5003:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$25, $3, $25
	dsll	$25, $25, 32
	dsrl	$25, $25, 32
	daddu	$2, $2, $25
.Ltmp5004:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$25, 56($5)
.Ltmp5005:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$25, $2, $25
.Ltmp5006:
	sltu	$16, $25, $2
.Ltmp5007:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$2, 56($6)
.Ltmp5008:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$2, $25, $2
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$2, 64($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	dsll	$16, $16, 32
	dsrl	$16, $16, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$25, $2, $25
	dsll	$25, $25, 32
	dsrl	$25, $25, 32
	daddu	$25, $16, $25
.Ltmp5009:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$5, 64($5)
.Ltmp5010:
	.loc	11 34 12                        # /src/p521/src/scalar_impl.h:34:12
	daddu	$5, $5, $25
.Ltmp5011:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$6, 64($6)
.Ltmp5012:
	.loc	11 34 12                        # /src/p521/src/scalar_impl.h:34:12
	daddu	$5, $5, $6
.Ltmp5013:
	.loc	11 34 10 is_stmt 0              # /src/p521/src/scalar_impl.h:34:10
	sd	$5, 72($sp)
.Ltmp5014:
	.loc	11 78 40 is_stmt 1              # /src/p521/src/scalar_impl.h:78:40
	ld	$6, 8($sp)
.Ltmp5015:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $6, $1
.Ltmp5016:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB71_2
	nop
.Ltmp5017:
# %bb.1:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$24, $15, 18350
.Ltmp5018:
.LBB71_2:
	dsll	$15, $12, 20
	dsll	$14, $14, 19
.Ltmp5019:
	.loc	11 78 40 is_stmt 1              # /src/p521/src/scalar_impl.h:78:40
	ld	$12, 16($sp)
.Ltmp5020:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $12, $24
.Ltmp5021:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB71_4
	daddiu	$25, $13, -23087
.Ltmp5022:
# %bb.3:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$25, $13, -23088
.Ltmp5023:
.LBB71_4:
	daddiu	$13, $14, -25609
.Ltmp5024:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $8, $25
.Ltmp5025:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB71_6
	daddiu	$24, $15, -27028
.Ltmp5026:
# %bb.5:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$24, $15, -27029
.Ltmp5027:
.LBB71_6:
	lui	$15, 6281
	daddiu	$14, $zero, -5
.Ltmp5028:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$13, $6, $13
.Ltmp5029:
	sltu	$1, $13, $6
	dsll	$25, $1, 32
.Ltmp5030:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$1, $11, $24
.Ltmp5031:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$1, .LBB71_8
	nop
.Ltmp5032:
# %bb.7:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$14, $zero, -6
.Ltmp5033:
.LBB71_8:
	daddiu	$15, $15, 18121
.Ltmp5034:
	dsrl	$25, $25, 32
.Ltmp5035:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$14, $10, $14
.Ltmp5036:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$14, .LBB71_10
	daddiu	$16, $zero, 0
.Ltmp5037:
# %bb.9:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$16, $zero, -1
.Ltmp5038:
.LBB71_10:
	dsll	$24, $15, 17
.Ltmp5039:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	xori	$1, $14, 1
	beqz	$1, .LBB71_12
	daddiu	$15, $25, -1
.Ltmp5040:
# %bb.11:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	sltu	$14, $7, $16
.Ltmp5041:
.LBB71_12:
	daddiu	$24, $24, -8807
	daddu	$25, $12, $15
.Ltmp5042:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	bnez	$14, .LBB71_14
	daddiu	$16, $zero, 0
.Ltmp5043:
# %bb.13:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$16, $zero, -1
.Ltmp5044:
.LBB71_14:
	lui	$17, 349
	lui	$18, 4102
	dsll	$19, $24, 18
	daddiu	$24, $zero, 1
	sltu	$21, $25, $12
.Ltmp5045:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$14, .LBB71_16
	daddiu	$20, $zero, 1
.Ltmp5046:
# %bb.15:
	.loc	11 0 52                         # /src/p521/src/scalar_impl.h:0:52
	daddiu	$20, $zero, 0
.Ltmp5047:
.LBB71_16:
	daddiu	$14, $17, -3343
.Ltmp5048:
	daddiu	$17, $18, 32727
	daddiu	$18, $19, -18350
.Ltmp5049:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltiu	$1, $20, 1
.Ltmp5050:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsll	$19, $21, 32
.Ltmp5051:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	bnez	$1, .LBB71_18
	nop
.Ltmp5052:
# %bb.17:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	b	.LBB71_19
	sltu	$16, $zero, $20
.Ltmp5053:
.LBB71_18:
	sltu	$16, $3, $16
.Ltmp5054:
.LBB71_19:
	dsll	$20, $14, 19
	dsll	$21, $17, 18
	daddu	$14, $25, $18
.Ltmp5055:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	dsrl	$22, $19, 32
.Ltmp5056:
	.loc	11 61 52 is_stmt 0              # /src/p521/src/scalar_impl.h:61:52
	bnez	$16, .LBB71_21
	daddiu	$17, $zero, 0
.Ltmp5057:
# %bb.20:
	.loc	11 0 52                         # /src/p521/src/scalar_impl.h:0:52
	daddiu	$17, $zero, -1
.Ltmp5058:
.LBB71_21:
	daddiu	$18, $20, -15347
	daddiu	$19, $21, -31621
.Ltmp5059:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$15, $15, $22
	sltu	$1, $14, $25
	dsll	$1, $1, 32
.Ltmp5060:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	bnez	$16, .LBB71_23
	dsrl	$20, $1, 32
.Ltmp5061:
# %bb.22:
	.loc	11 0 52                         # /src/p521/src/scalar_impl.h:0:52
	daddiu	$24, $zero, 0
.Ltmp5062:
.LBB71_23:
	dsll	$25, $18, 20
	dsll	$16, $19, 17
.Ltmp5063:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltiu	$1, $24, 1
	bnez	$1, .LBB71_25
	daddu	$15, $15, $20
.Ltmp5064:
# %bb.24:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	b	.LBB71_26
	sltu	$17, $zero, $24
.Ltmp5065:
.LBB71_25:
	sltu	$17, $2, $17
.Ltmp5066:
.LBB71_26:
	daddiu	$gp, $9, %lo(%neg(%gp_rel(p521_scalar_add)))
	daddiu	$24, $16, 23088
	daddiu	$9, $25, 27029
	daddiu	$25, $zero, 512
	daddiu	$16, $sp, 8
.Ltmp5067:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	bnez	$17, .LBB71_28
	daddiu	$15, $15, -1
.Ltmp5068:
# %bb.27:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	daddiu	$25, $zero, 511
.Ltmp5069:
.LBB71_28:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	dsra	$1, $15, 63
.Ltmp5070:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$15, $8, $1
.Ltmp5071:
	daddu	$24, $15, $24
.Ltmp5072:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$25, $5, $25
.Ltmp5073:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	sltu	$17, $24, $15
.Ltmp5074:
	dsll	$17, $17, 32
	dsrl	$17, $17, 32
	sltu	$15, $15, $8
	dsll	$15, $15, 32
	dsrl	$15, $15, 32
	daddu	$1, $1, $15
.Ltmp5075:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	xori	$15, $25, 1
.Ltmp5076:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$1, $1, $17
	daddiu	$1, $1, -1
.Ltmp5077:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$1, $1, 63
.Ltmp5078:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$25, $11, $1
	daddu	$9, $25, $9
.Ltmp5079:
	sltu	$17, $9, $25
	dsll	$17, $17, 32
.Ltmp5080:
	.loc	11 91 18                        # /src/p521/src/scalar_impl.h:91:18
	sw	$15, 84($sp)
.Ltmp5081:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsrl	$15, $17, 32
.Ltmp5082:
	sltu	$25, $25, $11
	dsll	$25, $25, 32
	dsrl	$25, $25, 32
	daddu	$1, $1, $25
	daddu	$1, $1, $15
	daddiu	$1, $1, -1
.Ltmp5083:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$15, $1, 63
.Ltmp5084:
	.loc	11 92 32                        # /src/p521/src/scalar_impl.h:92:32
	lw	$1, 84($sp)
.Ltmp5085:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$25, $10, $15
.Ltmp5086:
	.loc	11 92 22                        # /src/p521/src/scalar_impl.h:92:22
	sll	$17, $1, 0
.Ltmp5087:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddiu	$18, $25, 6
.Ltmp5088:
	.loc	11 92 21                        # /src/p521/src/scalar_impl.h:92:21
	dnegu	$1, $17
.Ltmp5089:
	.loc	11 0 21 is_stmt 0               # /src/p521/src/scalar_impl.h:0:21
	daddiu	$17, $17, -1
.Ltmp5090:
	.loc	11 100 37 is_stmt 1             # /src/p521/src/scalar_impl.h:100:37
	and	$9, $9, $1
.Ltmp5091:
	.loc	11 100 20 is_stmt 0             # /src/p521/src/scalar_impl.h:100:20
	and	$11, $17, $11
.Ltmp5092:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$24, $1, $24
.Ltmp5093:
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$8, $17, $8
.Ltmp5094:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$14, $1, $14
.Ltmp5095:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	sltu	$19, $18, $25
.Ltmp5096:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$18, $18, $1
.Ltmp5097:
	.loc	11 100 20 is_stmt 0             # /src/p521/src/scalar_impl.h:100:20
	and	$20, $17, $10
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$9, $11, $9
.Ltmp5098:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$11, $1, $13
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$13, $8, $24
.Ltmp5099:
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$8, $17, $12
	and	$6, $17, $6
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$6, $6, $11
	or	$11, $8, $14
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$12, $17, $7
	and	$14, $17, $3
	and	$8, $17, $2
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$24, $18, $20
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$9, 24($4)
	sd	$13, 16($4)
	sd	$11, 8($4)
	sd	$6, 0($4)
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$6, $17, $5
.Ltmp5100:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	dsll	$9, $19, 32
	dsrl	$9, $9, 32
	sltu	$10, $25, $10
.Ltmp5101:
	dsll	$10, $10, 32
	dsrl	$10, $10, 32
	daddu	$10, $15, $10
	daddu	$9, $10, $9
	daddiu	$9, $9, -1
.Ltmp5102:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$9, $9, 63
.Ltmp5103:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$10, $7, $9
	daddiu	$11, $10, 1
.Ltmp5104:
	sltu	$13, $11, $10
.Ltmp5105:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$11, $11, $1
.Ltmp5106:
	.loc	11 100 14 is_stmt 0             # /src/p521/src/scalar_impl.h:100:14
	sd	$24, 32($4)
.Ltmp5107:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	dsll	$13, $13, 32
	dsrl	$13, $13, 32
	sltu	$7, $10, $7
.Ltmp5108:
	dsll	$7, $7, 32
	dsrl	$7, $7, 32
	daddu	$7, $9, $7
	daddu	$7, $7, $13
	daddiu	$7, $7, -1
.Ltmp5109:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$7, $7, 63
.Ltmp5110:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$9, $3, $7
	daddiu	$10, $9, 1
.Ltmp5111:
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$11, $11, $12
.Ltmp5112:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	sltu	$12, $10, $9
.Ltmp5113:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$10, $10, $1
.Ltmp5114:
	.loc	11 100 14 is_stmt 0             # /src/p521/src/scalar_impl.h:100:14
	sd	$11, 40($4)
.Ltmp5115:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	dsll	$11, $12, 32
	dsrl	$11, $11, 32
	sltu	$3, $9, $3
.Ltmp5116:
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddu	$3, $7, $3
	daddu	$3, $3, $11
	daddiu	$3, $3, -1
.Ltmp5117:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$3, $3, 63
.Ltmp5118:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$7, $2, $3
	daddiu	$9, $7, 1
.Ltmp5119:
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$10, $10, $14
.Ltmp5120:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	sltu	$11, $9, $7
.Ltmp5121:
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$10, 48($4)
.Ltmp5122:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsll	$10, $11, 32
	dsrl	$10, $10, 32
	sltu	$2, $7, $2
.Ltmp5123:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	daddu	$2, $3, $2
	daddu	$2, $2, $10
.Ltmp5124:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$3, $9, $1
	.loc	11 100 29 is_stmt 0             # /src/p521/src/scalar_impl.h:100:29
	or	$3, $3, $8
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$3, 56($4)
.Ltmp5125:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	daddiu	$2, $2, -1
.Ltmp5126:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$2, $2, 63
.Ltmp5127:
	.loc	11 62 13                        # /src/p521/src/scalar_impl.h:62:13
	daddu	$2, $5, $2
	daddiu	$2, $2, -511
.Ltmp5128:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$1, $2, $1
.Ltmp5129:
	.loc	11 100 29 is_stmt 0             # /src/p521/src/scalar_impl.h:100:29
	or	$1, $1, $6
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$1, 64($4)
.Ltmp5130:
	.loc	7 254 5 is_stmt 1               # /src/src/util.h:254:5
	ld	$25, %call16(memset)($gp)
	move	$4, $16
.Ltmp5131:
	daddiu	$5, $zero, 0
.Ltmp5132:
	.reloc .Ltmp5133, R_MIPS_JALR, memset
.Ltmp5133:
	jalr	$25
	daddiu	$6, $zero, 72
.Ltmp5134:
	.loc	7 255 5                         # /src/src/util.h:255:5
	#APP
	#NO_APP
.Ltmp5135:
	.loc	11 266 5                        # /src/p521/src/scalar_impl.h:266:5
	ld	$16, 88($sp)                    # 8-byte Folded Reload
	ld	$17, 96($sp)                    # 8-byte Folded Reload
	ld	$18, 104($sp)                   # 8-byte Folded Reload
	ld	$19, 112($sp)                   # 8-byte Folded Reload
	ld	$20, 120($sp)                   # 8-byte Folded Reload
	ld	$21, 128($sp)                   # 8-byte Folded Reload
	ld	$22, 136($sp)                   # 8-byte Folded Reload
	ld	$gp, 144($sp)                   # 8-byte Folded Reload
	ld	$ra, 152($sp)                   # 8-byte Folded Reload
	jr	$ra
	daddiu	$sp, $sp, 160
.Ltmp5136:
	.set	at
	.set	macro
	.set	reorder

	.end	p521_scalar_add
