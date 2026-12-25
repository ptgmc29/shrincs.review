p521_scalar_add:                        # @p521_scalar_add
.Ltmp5238:
.set .Lfunc_begin72, .Ltmp5238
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
.Ltmp5239:
	sd	$4, 8($sp)                      # 8-byte Folded Spill
.Ltmp5240:
	.loc	11 259 47 prologue_end          # /src/p521/src/scalar_impl.h:259:47
	ld	$2, 0($6)
	daddiu	$3, $zero, 1
	dsll	$7, $3, 32
	daddiu	$1, $7, -1
.Ltmp5241:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$8, $2, $1
.Ltmp5242:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$9, 0($5)
.Ltmp5243:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$10, $9, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$8, $10, $8
.Ltmp5244:
	.loc	11 0 61                         # /src/p521/src/scalar_impl.h:0:61
	dsll	$3, $3, 44
	.loc	11 38 22 is_stmt 1              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$9, $9, 32
.Ltmp5245:
	.loc	11 38 34 is_stmt 0              # /src/p521/src/scalar_impl.h:38:34
	dsrl	$2, $2, 32
.Ltmp5246:
	.loc	11 0 34                         # /src/p521/src/scalar_impl.h:0:34
	lui	$10, 65535
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$11, $8, 32
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$2, $2, $9
	ori	$9, $10, 65535
	daddiu	$3, $3, -2999
	daddiu	$10, $zero, 4647
	daddiu	$12, $zero, 8807
	daddiu	$13, $zero, 3059
	daddiu	$14, $zero, 31621
	dsll	$24, $14, 17
	dsll	$25, $13, 20
	dsll	$12, $12, 18
	dsll	$3, $3, 20
	dsll	$10, $10, 19
	lui	$16, 32819
	.loc	11 39 16 is_stmt 1              # /src/p521/src/scalar_impl.h:39:16
	and	$17, $8, $1
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$18, $2, $11
.Ltmp5247:
	.loc	11 0 41 is_stmt 0               # /src/p521/src/scalar_impl.h:0:41
	dsll	$15, $9, 32
.Ltmp5248:
	.loc	11 263 5 is_stmt 1              # /src/p521/src/scalar_impl.h:263:5
	ld	$19, %got_page(p521_sc_csub_n)($gp)
	lui	$2, 44665
	lui	$11, 50250
	daddiu	$14, $10, 25609
	daddiu	$13, $3, 18658
	daddiu	$12, $12, 18350
	daddiu	$8, $25, -27029
.Ltmp5249:
	.loc	11 0 5 is_stmt 0                # /src/p521/src/scalar_impl.h:0:5
	ori	$9, $16, 65208
	daddiu	$10, $24, -23088
	ori	$11, $11, 13896
	ori	$25, $2, 30845
	daddiu	$4, $15, 1
	daddiu	$7, $7, -6
	.loc	11 263 5                        # /src/p521/src/scalar_impl.h:263:5
	daddiu	$2, $19, %got_ofst(p521_sc_csub_n)
	sd	$2, 0($sp)                      # 8-byte Folded Spill
.Ltmp5250:
	.loc	11 39 39 is_stmt 1              # /src/p521/src/scalar_impl.h:39:39
	dsll	$24, $18, 32
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$24, $24, $17
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$24, 16($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$24, $18, 32
.Ltmp5251:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$16, 8($5)
.Ltmp5252:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$17, $16, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$24, $17, $24
.Ltmp5253:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$17, 8($6)
.Ltmp5254:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$18, $17, $1
.Ltmp5255:
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$24, $24, $18
.Ltmp5256:
	.loc	11 39 16 is_stmt 1              # /src/p521/src/scalar_impl.h:39:16
	and	$18, $24, $1
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$24, $24, 32
.Ltmp5257:
	.loc	11 38 22 is_stmt 0              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$16, $16, 32
.Ltmp5258:
	.loc	11 38 34                        # /src/p521/src/scalar_impl.h:38:34
	dsrl	$17, $17, 32
.Ltmp5259:
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$16, $17, $16
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$24, $16, $24
.Ltmp5260:
	.loc	11 39 39 is_stmt 1              # /src/p521/src/scalar_impl.h:39:39
	dsll	$16, $24, 32
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$16, $16, $18
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$16, 24($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$24, $24, 32
.Ltmp5261:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$16, 16($5)
.Ltmp5262:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$17, $16, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$24, $17, $24
.Ltmp5263:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$17, 16($6)
.Ltmp5264:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$18, $17, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$24, $24, $18
.Ltmp5265:
	.loc	11 39 16 is_stmt 1              # /src/p521/src/scalar_impl.h:39:16
	and	$18, $24, $1
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$24, $24, 32
.Ltmp5266:
	.loc	11 38 22 is_stmt 0              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$16, $16, 32
.Ltmp5267:
	.loc	11 38 34                        # /src/p521/src/scalar_impl.h:38:34
	dsrl	$17, $17, 32
.Ltmp5268:
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$16, $17, $16
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$24, $16, $24
.Ltmp5269:
	.loc	11 39 39 is_stmt 1              # /src/p521/src/scalar_impl.h:39:39
	dsll	$16, $24, 32
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$16, $16, $18
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$16, 32($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$24, $24, 32
.Ltmp5270:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$16, 24($5)
.Ltmp5271:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$17, $16, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$24, $17, $24
.Ltmp5272:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$17, 24($6)
.Ltmp5273:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$18, $17, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$24, $24, $18
.Ltmp5274:
	.loc	11 39 16 is_stmt 1              # /src/p521/src/scalar_impl.h:39:16
	and	$18, $24, $1
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$24, $24, 32
.Ltmp5275:
	.loc	11 38 22 is_stmt 0              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$16, $16, 32
.Ltmp5276:
	.loc	11 38 34                        # /src/p521/src/scalar_impl.h:38:34
	dsrl	$17, $17, 32
.Ltmp5277:
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$16, $17, $16
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$24, $16, $24
.Ltmp5278:
	.loc	11 39 39 is_stmt 1              # /src/p521/src/scalar_impl.h:39:39
	dsll	$16, $24, 32
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$16, $16, $18
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$16, 40($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$24, $24, 32
.Ltmp5279:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$16, 32($5)
.Ltmp5280:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$17, $16, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$24, $17, $24
.Ltmp5281:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$17, 32($6)
.Ltmp5282:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$18, $17, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$24, $24, $18
.Ltmp5283:
	.loc	11 39 16 is_stmt 1              # /src/p521/src/scalar_impl.h:39:16
	and	$18, $24, $1
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$24, $24, 32
.Ltmp5284:
	.loc	11 38 22 is_stmt 0              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$16, $16, 32
.Ltmp5285:
	.loc	11 38 34                        # /src/p521/src/scalar_impl.h:38:34
	dsrl	$17, $17, 32
.Ltmp5286:
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$16, $17, $16
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$24, $16, $24
.Ltmp5287:
	.loc	11 39 39 is_stmt 1              # /src/p521/src/scalar_impl.h:39:39
	dsll	$16, $24, 32
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$16, $16, $18
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$16, 48($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$24, $24, 32
.Ltmp5288:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$17, 40($5)
.Ltmp5289:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$18, $17, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$24, $18, $24
.Ltmp5290:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$18, 40($6)
.Ltmp5291:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$19, $18, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$24, $24, $19
.Ltmp5292:
	.loc	11 39 16 is_stmt 1              # /src/p521/src/scalar_impl.h:39:16
	and	$19, $24, $1
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$24, $24, 32
.Ltmp5293:
	.loc	11 38 22 is_stmt 0              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$17, $17, 32
.Ltmp5294:
	.loc	11 38 34                        # /src/p521/src/scalar_impl.h:38:34
	dsrl	$18, $18, 32
.Ltmp5295:
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$17, $18, $17
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$17, $17, $24
.Ltmp5296:
	.loc	11 66 22 is_stmt 1              # /src/p521/src/scalar_impl.h:66:22
	dsrl	$24, $16, 32
.Ltmp5297:
	.loc	11 65 22                        # /src/p521/src/scalar_impl.h:65:22
	and	$18, $16, $1
.Ltmp5298:
	.loc	11 39 39                        # /src/p521/src/scalar_impl.h:39:39
	dsll	$16, $17, 32
.Ltmp5299:
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$16, $16, $19
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$16, 56($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$17, $17, 32
.Ltmp5300:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$19, 48($5)
.Ltmp5301:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$20, $19, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$17, $20, $17
.Ltmp5302:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$20, 48($6)
.Ltmp5303:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$21, $20, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$21, $17, $21
.Ltmp5304:
	.loc	11 39 16 is_stmt 1              # /src/p521/src/scalar_impl.h:39:16
	and	$17, $21, $1
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$21, $21, 32
.Ltmp5305:
	.loc	11 38 22 is_stmt 0              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$19, $19, 32
.Ltmp5306:
	.loc	11 38 34                        # /src/p521/src/scalar_impl.h:38:34
	dsrl	$20, $20, 32
.Ltmp5307:
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$19, $20, $19
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$20, $19, $21
.Ltmp5308:
	.loc	11 66 22 is_stmt 1              # /src/p521/src/scalar_impl.h:66:22
	dsrl	$19, $16, 32
.Ltmp5309:
	.loc	11 65 22                        # /src/p521/src/scalar_impl.h:65:22
	and	$21, $16, $1
.Ltmp5310:
	.loc	11 39 39                        # /src/p521/src/scalar_impl.h:39:39
	dsll	$16, $20, 32
.Ltmp5311:
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$16, $16, $17
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$16, 64($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$16, $20, 32
.Ltmp5312:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$23, 56($5)
.Ltmp5313:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$22, $23, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$16, $22, $16
.Ltmp5314:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$fp, 56($6)
.Ltmp5315:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$22, $fp, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$16, $16, $22
.Ltmp5316:
	.loc	11 66 22 is_stmt 1              # /src/p521/src/scalar_impl.h:66:22
	and	$22, $20, $1
.Ltmp5317:
	.loc	11 39 16                        # /src/p521/src/scalar_impl.h:39:16
	and	$20, $16, $1
.Ltmp5318:
	.loc	11 38 47                        # /src/p521/src/scalar_impl.h:38:47
	dsrl	$16, $16, 32
.Ltmp5319:
	.loc	11 38 22 is_stmt 0              # /src/p521/src/scalar_impl.h:38:22
	dsrl	$23, $23, 32
.Ltmp5320:
	.loc	11 38 34                        # /src/p521/src/scalar_impl.h:38:34
	dsrl	$fp, $fp, 32
.Ltmp5321:
	.loc	11 38 29                        # /src/p521/src/scalar_impl.h:38:29
	daddu	$23, $fp, $23
	.loc	11 38 41                        # /src/p521/src/scalar_impl.h:38:41
	daddu	$16, $23, $16
.Ltmp5322:
	.loc	11 39 39 is_stmt 1              # /src/p521/src/scalar_impl.h:39:39
	dsll	$23, $16, 32
	.loc	11 39 33 is_stmt 0              # /src/p521/src/scalar_impl.h:39:33
	or	$23, $23, $20
	.loc	11 39 10                        # /src/p521/src/scalar_impl.h:39:10
	sd	$23, 72($sp)
	.loc	11 40 16 is_stmt 1              # /src/p521/src/scalar_impl.h:40:16
	dsrl	$23, $16, 32
.Ltmp5323:
	.loc	11 259 38                       # /src/p521/src/scalar_impl.h:259:38
	ld	$5, 64($5)
.Ltmp5324:
	.loc	11 37 22                        # /src/p521/src/scalar_impl.h:37:22
	and	$fp, $5, $1
	.loc	11 37 39 is_stmt 0              # /src/p521/src/scalar_impl.h:37:39
	daddu	$23, $fp, $23
.Ltmp5325:
	.loc	11 259 47 is_stmt 1             # /src/p521/src/scalar_impl.h:259:47
	ld	$6, 64($6)
.Ltmp5326:
	.loc	11 37 44                        # /src/p521/src/scalar_impl.h:37:44
	and	$fp, $6, $1
	.loc	11 37 61 is_stmt 0              # /src/p521/src/scalar_impl.h:37:61
	daddu	$23, $23, $fp
.Ltmp5327:
	.loc	11 39 39 is_stmt 1              # /src/p521/src/scalar_impl.h:39:39
	and	$6, $6, $15
.Ltmp5328:
	daddu	$5, $5, $6
.Ltmp5329:
	and	$6, $5, $15
.Ltmp5330:
	.loc	11 66 22                        # /src/p521/src/scalar_impl.h:66:22
	and	$5, $16, $1
.Ltmp5331:
	.loc	11 39 39                        # /src/p521/src/scalar_impl.h:39:39
	daddu	$15, $23, $6
	.loc	11 39 10 is_stmt 0              # /src/p521/src/scalar_impl.h:39:10
	sd	$15, 80($sp)
.Ltmp5332:
	.loc	11 78 40 is_stmt 1              # /src/p521/src/scalar_impl.h:78:40
	ld	$6, 16($sp)
.Ltmp5333:
	.loc	11 65 22                        # /src/p521/src/scalar_impl.h:65:22
	and	$16, $6, $1
.Ltmp5334:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$14, $16, $14
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$14, $14, 32
	dsrl	$14, $14, 32
	.loc	11 66 22                        # /src/p521/src/scalar_impl.h:66:22
	dsrl	$6, $6, 32
.Ltmp5335:
	.loc	11 66 29                        # /src/p521/src/scalar_impl.h:66:29
	dsubu	$6, $6, $14
.Ltmp5336:
	.loc	11 78 40 is_stmt 1              # /src/p521/src/scalar_impl.h:78:40
	ld	$14, 40($sp)
.Ltmp5337:
	ld	$16, 32($sp)
.Ltmp5338:
	ld	$23, 24($sp)
.Ltmp5339:
	.loc	11 65 22                        # /src/p521/src/scalar_impl.h:65:22
	and	$fp, $23, $1
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$13, $6, $13
.Ltmp5340:
	.loc	11 65 22                        # /src/p521/src/scalar_impl.h:65:22
	and	$ra, $16, $1
	.loc	11 66 22                        # /src/p521/src/scalar_impl.h:66:22
	dsrl	$23, $23, 32
.Ltmp5341:
	.loc	11 65 22                        # /src/p521/src/scalar_impl.h:65:22
	and	$2, $14, $1
	.loc	11 66 22                        # /src/p521/src/scalar_impl.h:66:22
	dsrl	$6, $16, 32
	dsrl	$3, $14, 32
	dsrl	$14, $15, 32
.Ltmp5342:
	.loc	11 65 22                        # /src/p521/src/scalar_impl.h:65:22
	and	$15, $15, $1
.Ltmp5343:
	.loc	11 68 16                        # /src/p521/src/scalar_impl.h:68:16
	dsrl	$13, $13, 63
.Ltmp5344:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	or	$12, $13, $12
.Ltmp5345:
	.loc	11 0 61 is_stmt 0               # /src/p521/src/scalar_impl.h:0:61
	daddiu	$16, $sp, 16
.Ltmp5346:
	.loc	11 66 47 is_stmt 1              # /src/p521/src/scalar_impl.h:66:47
	sltu	$12, $fp, $12
.Ltmp5347:
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$12, $12, 32
	dsrl	$12, $12, 32
	dsubu	$12, $23, $12
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$11, $12, $11
.Ltmp5348:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$11, $11, 63
.Ltmp5349:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	or	$10, $11, $10
.Ltmp5350:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$10, $ra, $10
.Ltmp5351:
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$10, $10, 32
	dsrl	$10, $10, 32
	dsubu	$6, $6, $10
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$6, $6, $9
.Ltmp5352:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$6, $6, 63
.Ltmp5353:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	daddu	$6, $6, $8
.Ltmp5354:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$2, $2, $6
.Ltmp5355:
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	dsubu	$2, $3, $2
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$2, $2, $25
.Ltmp5356:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$2, $2, 63
.Ltmp5357:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	or	$2, $2, $7
.Ltmp5358:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$2, $18, $2
.Ltmp5359:
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	dsubu	$2, $24, $2
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$2, $2, $4
.Ltmp5360:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$2, $2, 63
.Ltmp5361:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	daddu	$2, $2, $1
.Ltmp5362:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$2, $21, $2
.Ltmp5363:
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	dsubu	$2, $19, $2
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$2, $2, $4
.Ltmp5364:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$2, $2, 63
.Ltmp5365:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	daddu	$2, $2, $1
.Ltmp5366:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$2, $17, $2
.Ltmp5367:
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$2, $2, 32
	dsrl	$2, $2, 32
	dsubu	$2, $22, $2
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$2, $2, $4
.Ltmp5368:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$2, $2, 63
.Ltmp5369:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	daddu	$1, $2, $1
.Ltmp5370:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$1, $20, $1
.Ltmp5371:
	.loc	11 66 29 is_stmt 0              # /src/p521/src/scalar_impl.h:66:29
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	dsubu	$1, $5, $1
	.loc	11 66 41                        # /src/p521/src/scalar_impl.h:66:41
	daddu	$1, $1, $4
.Ltmp5372:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$1, $1, 63
.Ltmp5373:
	.loc	11 65 61                        # /src/p521/src/scalar_impl.h:65:61
	daddiu	$1, $1, 511
.Ltmp5374:
	.loc	11 66 47                        # /src/p521/src/scalar_impl.h:66:47
	sltu	$1, $15, $1
.Ltmp5375:
	.loc	11 66 41 is_stmt 0              # /src/p521/src/scalar_impl.h:66:41
	dsll	$1, $1, 32
	dsrl	$1, $1, 32
	dsubu	$1, $14, $1
.Ltmp5376:
	.loc	11 68 16 is_stmt 1              # /src/p521/src/scalar_impl.h:68:16
	dsrl	$1, $1, 63
.Ltmp5377:
	.loc	11 80 12                        # /src/p521/src/scalar_impl.h:80:12
	sll	$1, $1, 0
.Ltmp5378:
	xori	$6, $1, 1
.Ltmp5379:
	.loc	11 263 5                        # /src/p521/src/scalar_impl.h:263:5
	ld	$4, 8($sp)                      # 8-byte Folded Reload
.Ltmp5380:
	ld	$25, 0($sp)                     # 8-byte Folded Reload
	.reloc .Ltmp5381, R_MIPS_JALR, p521_sc_csub_n
.Ltmp5381:
	jalr	$25
	move	$5, $16
.Ltmp5382:
	.loc	7 254 5                         # /src/src/util.h:254:5
	ld	$25, %call16(memset)($gp)
	move	$4, $16
	daddiu	$5, $zero, 0
	.reloc .Ltmp5383, R_MIPS_JALR, memset
.Ltmp5383:
	jalr	$25
	daddiu	$6, $zero, 72
.Ltmp5384:
	.loc	7 255 5                         # /src/src/util.h:255:5
	#APP
	#NO_APP
.Ltmp5385:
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
.Ltmp5386:
	.set	at
	.set	macro
	.set	reorder

	.end	p521_scalar_add
