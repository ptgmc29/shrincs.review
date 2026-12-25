p521_scalar_add:                        # @p521_scalar_add
.Ltmp4935:
.set .Lfunc_begin71, .Ltmp4935
	.loc	11 252 0                        # /src/p521/src/scalar_impl.h:252:0
	.cfi_startproc
	.frame	$sp,176,$ra
	.mask 	0x00000000,0
	.fmask	0x00000000,0
	.set	noreorder
	.set	nomacro
	.set	noat
# %bb.0:
	daddiu	$sp, $sp, -176
	.cfi_def_cfa_offset 176
	sd	$ra, 168($sp)                   # 8-byte Folded Spill
	sd	$fp, 160($sp)                   # 8-byte Folded Spill
	sd	$gp, 152($sp)                   # 8-byte Folded Spill
	sd	$23, 144($sp)                   # 8-byte Folded Spill
	sd	$22, 136($sp)                   # 8-byte Folded Spill
	sd	$21, 128($sp)                   # 8-byte Folded Spill
	sd	$20, 120($sp)                   # 8-byte Folded Spill
	sd	$19, 112($sp)                   # 8-byte Folded Spill
	sd	$18, 104($sp)                   # 8-byte Folded Spill
	sd	$17, 96($sp)                    # 8-byte Folded Spill
	sd	$16, 88($sp)                    # 8-byte Folded Spill
	.cfi_offset 31, -8
	.cfi_offset 30, -16
	.cfi_offset 28, -24
	.cfi_offset 23, -32
	.cfi_offset 22, -40
	.cfi_offset 21, -48
	.cfi_offset 20, -56
	.cfi_offset 19, -64
	.cfi_offset 18, -72
	.cfi_offset 17, -80
	.cfi_offset 16, -88
	lui	$1, %hi(%neg(%gp_rel(p521_scalar_add)))
	daddu	$1, $1, $25
	daddiu	$gp, $1, %lo(%neg(%gp_rel(p521_scalar_add)))
.Ltmp4936:
	.loc	11 259 47 prologue_end          # /src/p521/src/scalar_impl.h:259:47
	ld	$1, 0($6)
.Ltmp4937:
	.loc	11 259 38 is_stmt 0             # /src/p521/src/scalar_impl.h:259:38
	ld	$2, 0($5)
.Ltmp4938:
	.loc	11 33 52 is_stmt 1              # /src/p521/src/scalar_impl.h:33:52
	daddu	$1, $2, $1
.Ltmp4939:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	lui	$3, 4090
	daddiu	$3, $3, -32727
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	sltu	$2, $1, $2
	lui	$7, 1499
	lui	$8, 349
	lui	$9, 6281
	dsll	$3, $3, 18
	daddiu	$9, $9, 18121
	daddiu	$8, $8, -3343
	daddiu	$7, $7, 32185
	lui	$10, 549
	daddiu	$10, $10, -32185
	lui	$11, 1911
	lui	$12, 4102
	dsll	$2, $2, 32
	dsll	$10, $10, 18
	dsll	$7, $7, 18
	daddiu	$12, $12, 32727
	dsll	$8, $8, 19
	dsll	$9, $9, 17
	daddiu	$3, $3, 31621
	daddiu	$11, $11, -18121
	dsll	$11, $11, 17
	daddiu	$11, $11, 8807
	.loc	11 34 10 is_stmt 1              # /src/p521/src/scalar_impl.h:34:10
	sd	$1, 8($sp)
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	dsrl	$1, $2, 32
.Ltmp4940:
	.loc	11 0 52 is_stmt 0               # /src/p521/src/scalar_impl.h:0:52
	dsll	$2, $11, 18
	dsll	$3, $3, 17
	daddiu	$9, $9, -8807
	daddiu	$8, $8, -15347
	dsll	$11, $12, 18
	daddiu	$7, $7, -11737
	daddiu	$10, $10, 11737
	lui	$12, 163
	daddiu	$12, $12, 3343
	dsll	$12, $12, 19
	daddiu	$12, $12, 15347
	dsll	$12, $12, 20
	dsll	$10, $10, 19
	dsll	$7, $7, 19
	daddiu	$11, $11, -31621
.Ltmp4941:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$13, 8($5)
.Ltmp4942:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$fp, $1, $13
.Ltmp4943:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$ra, 8($6)
	dsll	$8, $8, 20
	dsll	$11, $11, 17
	dsll	$9, $9, 18
	daddiu	$17, $3, -23088
	daddiu	$21, $2, 18350
	daddiu	$22, $2, 18351
	daddiu	$16, $7, 25609
	daddiu	$19, $10, -25609
	daddiu	$18, $12, -27029
	daddiu	$20, $12, -27028
	daddiu	$23, $3, -23087
	daddiu	$24, $zero, -6
	daddiu	$13, $zero, 1
	daddiu	$14, $zero, -1
	daddiu	$25, $zero, -5
	daddiu	$15, $9, -18350
	daddiu	$12, $11, 23088
	daddiu	$10, $8, 27029
.Ltmp4944:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$2, $fp, $ra
.Ltmp4945:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$2, 16($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$1, $fp, $1
.Ltmp4946:
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$2, $2, $fp
.Ltmp4947:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	daddu	$1, $1, $2
.Ltmp4948:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$2, 16($5)
.Ltmp4949:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$2, $1, $2
.Ltmp4950:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$3, 16($6)
.Ltmp4951:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$8, $2, $3
.Ltmp4952:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$8, 24($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$1, $2, $1
.Ltmp4953:
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$2, $8, $2
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	daddu	$1, $1, $2
.Ltmp4954:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$2, 24($5)
.Ltmp4955:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$2, $1, $2
.Ltmp4956:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$3, 24($6)
.Ltmp4957:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$11, $2, $3
.Ltmp4958:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$11, 32($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$1, $2, $1
.Ltmp4959:
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$2, $11, $2
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	daddu	$1, $1, $2
.Ltmp4960:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$2, 32($5)
.Ltmp4961:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$2, $1, $2
.Ltmp4962:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$3, 32($6)
.Ltmp4963:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$9, $2, $3
.Ltmp4964:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$9, 40($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$1, $2, $1
.Ltmp4965:
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$2, $9, $2
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	daddu	$1, $1, $2
.Ltmp4966:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$2, 40($5)
.Ltmp4967:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$2, $1, $2
.Ltmp4968:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$3, 40($6)
.Ltmp4969:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$7, $2, $3
.Ltmp4970:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$7, 48($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$1, $2, $1
.Ltmp4971:
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$2, $7, $2
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	daddu	$1, $1, $2
.Ltmp4972:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$2, 48($5)
.Ltmp4973:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$3, $1, $2
.Ltmp4974:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$2, 48($6)
.Ltmp4975:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$2, $3, $2
.Ltmp4976:
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$2, 56($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	sltu	$1, $3, $1
.Ltmp4977:
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$3, $2, $3
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddu	$1, $1, $3
.Ltmp4978:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$3, 56($5)
.Ltmp4979:
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	daddu	$3, $1, $3
.Ltmp4980:
	sltu	$fp, $3, $1
.Ltmp4981:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$1, 56($6)
.Ltmp4982:
	.loc	11 33 52                        # /src/p521/src/scalar_impl.h:33:52
	daddu	$1, $3, $1
	.loc	11 34 10                        # /src/p521/src/scalar_impl.h:34:10
	sd	$1, 64($sp)
	.loc	11 33 48                        # /src/p521/src/scalar_impl.h:33:48
	dsll	$fp, $fp, 32
	dsrl	$ra, $fp, 32
	.loc	11 33 52 is_stmt 0              # /src/p521/src/scalar_impl.h:33:52
	sltu	$3, $1, $3
	dsll	$3, $3, 32
	dsrl	$3, $3, 32
	daddiu	$fp, $zero, 511
	daddu	$3, $ra, $3
.Ltmp4983:
	.loc	11 259 38 is_stmt 1             # /src/p521/src/scalar_impl.h:259:38
	ld	$5, 64($5)
.Ltmp4984:
	.loc	11 0 38 is_stmt 0               # /src/p521/src/scalar_impl.h:0:38
	daddiu	$ra, $zero, 512
.Ltmp4985:
	.loc	11 34 12 is_stmt 1              # /src/p521/src/scalar_impl.h:34:12
	daddu	$3, $5, $3
.Ltmp4986:
	.loc	11 259 47                       # /src/p521/src/scalar_impl.h:259:47
	ld	$5, 64($6)
.Ltmp4987:
	.loc	11 34 12                        # /src/p521/src/scalar_impl.h:34:12
	daddu	$3, $3, $5
.Ltmp4988:
	.loc	11 34 10 is_stmt 0              # /src/p521/src/scalar_impl.h:34:10
	sd	$3, 72($sp)
.Ltmp4989:
	.loc	11 78 40 is_stmt 1              # /src/p521/src/scalar_impl.h:78:40
	ld	$5, 8($sp)
.Ltmp4990:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$6, $5, $16
.Ltmp4991:
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	daddiu	$16, $sp, 8
.Ltmp4992:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	movn	$21, $22, $6
.Ltmp4993:
	.loc	11 78 40                        # /src/p521/src/scalar_impl.h:78:40
	ld	$6, 16($sp)
.Ltmp4994:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$21, $6, $21
.Ltmp4995:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	movn	$17, $23, $21
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$17, $8, $17
.Ltmp4996:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	movn	$18, $20, $17
.Ltmp4997:
	.loc	11 61 52 is_stmt 0              # /src/p521/src/scalar_impl.h:61:52
	daddu	$17, $5, $19
.Ltmp4998:
	sltu	$19, $17, $5
.Ltmp4999:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$18, $11, $18
.Ltmp5000:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsll	$19, $19, 32
	dsrl	$19, $19, 32
	daddiu	$19, $19, -1
.Ltmp5001:
	daddu	$20, $6, $19
	sltu	$21, $20, $6
.Ltmp5002:
	.loc	11 61 52 is_stmt 0              # /src/p521/src/scalar_impl.h:61:52
	movn	$24, $25, $18
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$24, $9, $24
.Ltmp5003:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddiu	$25, $zero, -1
	movn	$25, $zero, $24
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$25, $7, $25
	movz	$24, $25, $24
.Ltmp5004:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddiu	$25, $zero, -1
	movn	$25, $zero, $24
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$25, $2, $25
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddiu	$18, $zero, 0
	movn	$18, $13, $24
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$24, $zero, $18
.Ltmp5005:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsll	$21, $21, 32
.Ltmp5006:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	movz	$24, $25, $18
.Ltmp5007:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsrl	$25, $21, 32
.Ltmp5008:
	.loc	11 61 52 is_stmt 0              # /src/p521/src/scalar_impl.h:61:52
	movn	$14, $zero, $24
.Ltmp5009:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$25, $19, $25
.Ltmp5010:
	daddu	$15, $20, $15
.Ltmp5011:
	sltu	$18, $15, $20
	dsll	$18, $18, 32
	dsrl	$18, $18, 32
.Ltmp5012:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	sltu	$14, $1, $14
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddiu	$19, $zero, 0
.Ltmp5013:
	movn	$19, $13, $24
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$13, $zero, $19
.Ltmp5014:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$24, $25, $18
.Ltmp5015:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	movz	$13, $14, $19
.Ltmp5016:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddiu	$14, $24, -1
.Ltmp5017:
	.loc	11 61 52 is_stmt 0              # /src/p521/src/scalar_impl.h:61:52
	movn	$fp, $ra, $13
.Ltmp5018:
	.loc	11 63 26 is_stmt 1              # /src/p521/src/scalar_impl.h:63:26
	dsra	$13, $14, 63
.Ltmp5019:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$14, $8, $13
.Ltmp5020:
	daddu	$12, $14, $12
.Ltmp5021:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	sltu	$24, $3, $fp
.Ltmp5022:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	sltu	$25, $12, $14
.Ltmp5023:
	dsll	$25, $25, 32
	dsrl	$25, $25, 32
	sltu	$14, $14, $8
	dsll	$14, $14, 32
	dsrl	$14, $14, 32
	daddu	$13, $13, $14
.Ltmp5024:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	xori	$14, $24, 1
.Ltmp5025:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$13, $13, $25
	daddiu	$13, $13, -1
.Ltmp5026:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$13, $13, 63
.Ltmp5027:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$24, $11, $13
	daddu	$25, $24, $10
.Ltmp5028:
	sltu	$10, $25, $24
	dsll	$10, $10, 32
.Ltmp5029:
	.loc	11 91 18                        # /src/p521/src/scalar_impl.h:91:18
	sw	$14, 84($sp)
.Ltmp5030:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsrl	$10, $10, 32
	sltu	$14, $24, $11
.Ltmp5031:
	dsll	$14, $14, 32
	dsrl	$14, $14, 32
	daddu	$13, $13, $14
	daddu	$10, $13, $10
	daddiu	$10, $10, -1
.Ltmp5032:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$13, $10, 63
.Ltmp5033:
	.loc	11 92 32                        # /src/p521/src/scalar_impl.h:92:32
	lw	$10, 84($sp)
.Ltmp5034:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$14, $9, $13
.Ltmp5035:
	.loc	11 92 22                        # /src/p521/src/scalar_impl.h:92:22
	sll	$24, $10, 0
.Ltmp5036:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddiu	$18, $14, 6
.Ltmp5037:
	.loc	11 92 21                        # /src/p521/src/scalar_impl.h:92:21
	dnegu	$10, $24
.Ltmp5038:
	.loc	11 0 21 is_stmt 0               # /src/p521/src/scalar_impl.h:0:21
	daddiu	$24, $24, -1
.Ltmp5039:
	.loc	11 100 37 is_stmt 1             # /src/p521/src/scalar_impl.h:100:37
	and	$25, $25, $10
.Ltmp5040:
	.loc	11 100 20 is_stmt 0             # /src/p521/src/scalar_impl.h:100:20
	and	$11, $24, $11
.Ltmp5041:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$12, $10, $12
.Ltmp5042:
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$8, $24, $8
.Ltmp5043:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$15, $10, $15
.Ltmp5044:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	sltu	$19, $18, $14
.Ltmp5045:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$18, $18, $10
.Ltmp5046:
	.loc	11 100 20 is_stmt 0             # /src/p521/src/scalar_impl.h:100:20
	and	$20, $24, $9
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$11, $11, $25
.Ltmp5047:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$25, $10, $17
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$8, $8, $12
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$6, $24, $6
	and	$5, $24, $5
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$5, $5, $25
	or	$12, $6, $15
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$15, $24, $7
	and	$25, $24, $2
	and	$6, $24, $1
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$17, $18, $20
.Ltmp5048:
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$11, 24($4)
	sd	$8, 16($4)
	sd	$12, 8($4)
	sd	$5, 0($4)
	.loc	11 100 20                       # /src/p521/src/scalar_impl.h:100:20
	and	$5, $24, $3
.Ltmp5049:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	dsll	$8, $19, 32
	dsrl	$8, $8, 32
	sltu	$9, $14, $9
.Ltmp5050:
	dsll	$9, $9, 32
	dsrl	$9, $9, 32
	daddu	$9, $13, $9
	daddu	$8, $9, $8
	daddiu	$8, $8, -1
.Ltmp5051:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$8, $8, 63
.Ltmp5052:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$9, $7, $8
	daddiu	$11, $9, 1
.Ltmp5053:
	sltu	$12, $11, $9
.Ltmp5054:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$11, $11, $10
.Ltmp5055:
	.loc	11 100 14 is_stmt 0             # /src/p521/src/scalar_impl.h:100:14
	sd	$17, 32($4)
.Ltmp5056:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	dsll	$12, $12, 32
	dsrl	$12, $12, 32
	sltu	$7, $9, $7
.Ltmp5057:
	dsll	$7, $7, 32
	dsrl	$7, $7, 32
	daddu	$7, $8, $7
	daddu	$7, $7, $12
	daddiu	$7, $7, -1
.Ltmp5058:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$7, $7, 63
.Ltmp5059:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$8, $2, $7
	daddiu	$9, $8, 1
.Ltmp5060:
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$11, $11, $15
.Ltmp5061:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	sltu	$12, $9, $8
.Ltmp5062:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$9, $9, $10
.Ltmp5063:
	.loc	11 100 14 is_stmt 0             # /src/p521/src/scalar_impl.h:100:14
	sd	$11, 40($4)
.Ltmp5064:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	dsll	$11, $12, 32
	dsrl	$11, $11, 32
	sltu	$2, $8, $2
.Ltmp5065:
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	daddu	$2, $7, $2
	daddu	$2, $2, $11
	daddiu	$2, $2, -1
.Ltmp5066:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$2, $2, 63
.Ltmp5067:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$7, $1, $2
	daddiu	$8, $7, 1
.Ltmp5068:
	.loc	11 100 29                       # /src/p521/src/scalar_impl.h:100:29
	or	$9, $9, $25
.Ltmp5069:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	sltu	$11, $8, $7
.Ltmp5070:
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$9, 48($4)
.Ltmp5071:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	dsll	$9, $11, 32
	dsrl	$9, $9, 32
	sltu	$1, $7, $1
.Ltmp5072:
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	daddu	$1, $2, $1
	daddu	$1, $1, $9
.Ltmp5073:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$2, $8, $10
	.loc	11 100 29 is_stmt 0             # /src/p521/src/scalar_impl.h:100:29
	or	$2, $2, $6
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$2, 56($4)
.Ltmp5074:
	.loc	11 61 52 is_stmt 1              # /src/p521/src/scalar_impl.h:61:52
	daddiu	$1, $1, -1
.Ltmp5075:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	dsra	$1, $1, 63
.Ltmp5076:
	.loc	11 62 13                        # /src/p521/src/scalar_impl.h:62:13
	daddu	$1, $3, $1
	daddiu	$1, $1, -511
.Ltmp5077:
	.loc	11 100 37                       # /src/p521/src/scalar_impl.h:100:37
	and	$1, $1, $10
.Ltmp5078:
	.loc	11 100 29 is_stmt 0             # /src/p521/src/scalar_impl.h:100:29
	or	$1, $1, $5
	.loc	11 100 14                       # /src/p521/src/scalar_impl.h:100:14
	sd	$1, 64($4)
.Ltmp5079:
	.loc	7 254 5 is_stmt 1               # /src/src/util.h:254:5
	ld	$25, %call16(memset)($gp)
	move	$4, $16
.Ltmp5080:
	daddiu	$5, $zero, 0
.Ltmp5081:
	.reloc .Ltmp5082, R_MIPS_JALR, memset
.Ltmp5082:
	jalr	$25
	daddiu	$6, $zero, 72
.Ltmp5083:
	.loc	7 255 5                         # /src/src/util.h:255:5
	#APP
	#NO_APP
.Ltmp5084:
	.loc	11 266 5                        # /src/p521/src/scalar_impl.h:266:5
	ld	$16, 88($sp)                    # 8-byte Folded Reload
	ld	$17, 96($sp)                    # 8-byte Folded Reload
	ld	$18, 104($sp)                   # 8-byte Folded Reload
	ld	$19, 112($sp)                   # 8-byte Folded Reload
	ld	$20, 120($sp)                   # 8-byte Folded Reload
	ld	$21, 128($sp)                   # 8-byte Folded Reload
	ld	$22, 136($sp)                   # 8-byte Folded Reload
	ld	$23, 144($sp)                   # 8-byte Folded Reload
	ld	$gp, 152($sp)                   # 8-byte Folded Reload
	ld	$fp, 160($sp)                   # 8-byte Folded Reload
	ld	$ra, 168($sp)                   # 8-byte Folded Reload
	jr	$ra
	daddiu	$sp, $sp, 176
.Ltmp5085:
	.set	at
	.set	macro
	.set	reorder

	.end	p521_scalar_add
