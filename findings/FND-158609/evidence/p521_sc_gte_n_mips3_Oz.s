p521_sc_gte_n:                          # @p521_sc_gte_n
.Ltmp5845:
.set .Lfunc_begin163, .Ltmp5845
	.loc	11 73 0                         # /src/p521/src/scalar_impl.h:73:0
	.cfi_startproc
	.frame	$sp,0,$ra
	.mask 	0x00000000,0
	.fmask	0x00000000,0
	.set	noreorder
	.set	nomacro
	.set	noat
# %bb.0:
	lui	$1, %hi(%neg(%gp_rel(p521_sc_gte_n)))
	daddu	$1, $1, $25
	daddiu	$1, $1, %lo(%neg(%gp_rel(p521_sc_gte_n)))
.Ltmp5846:
	daddiu	$2, $zero, 0
.Ltmp5847:
	daddiu	$3, $zero, 72
	ld	$1, %got_page(p521_sc_n)($1)
	daddiu	$5, $1, %got_ofst(p521_sc_n)
.Ltmp5848:
	.loc	11 76 5 prologue_end            # /src/p521/src/scalar_impl.h:76:5
	beq	$2, $3, .LBB163_4
	daddiu	$6, $zero, 0
.Ltmp5849:
.LBB163_1:                              # =>This Inner Loop Header: Depth=1
	.loc	11 78 46                        # /src/p521/src/scalar_impl.h:78:46
	daddu	$1, $5, $2
	ld	$1, 0($1)
.Ltmp5850:
	.loc	11 61 52                        # /src/p521/src/scalar_impl.h:61:52
	daddu	$7, $1, $6
.Ltmp5851:
	sltu	$6, $7, $1
.Ltmp5852:
	.loc	11 63 26                        # /src/p521/src/scalar_impl.h:63:26
	xori	$1, $6, 1
	beqz	$1, .LBB163_3
	nop
.Ltmp5853:
# %bb.2:                                #   in Loop: Header=BB163_1 Depth=1
	.loc	11 0 26 is_stmt 0               # /src/p521/src/scalar_impl.h:0:26
	daddu	$1, $4, $2
	ld	$1, 0($1)
	sltu	$6, $1, $7
.Ltmp5854:
.LBB163_3:                              #   in Loop: Header=BB163_1 Depth=1
	.loc	11 76 5 is_stmt 1               # /src/p521/src/scalar_impl.h:76:5
	daddiu	$2, $2, 8
.Ltmp5855:
	.loc	11 63 13                        # /src/p521/src/scalar_impl.h:63:13
	dsll	$1, $6, 32
.Ltmp5856:
	.loc	11 76 5                         # /src/p521/src/scalar_impl.h:76:5
	bne	$2, $3, .LBB163_1
	dsrl	$6, $1, 32
.Ltmp5857:
.LBB163_4:
	.loc	11 80 12                        # /src/p521/src/scalar_impl.h:80:12
	sll	$1, $6, 0
	xori	$1, $1, 1
	.loc	11 80 5 is_stmt 0               # /src/p521/src/scalar_impl.h:80:5
	jr	$ra
	sll	$2, $1, 0
.Ltmp5858:
	.set	at
	.set	macro
	.set	reorder

	.end	p521_sc_gte_n
