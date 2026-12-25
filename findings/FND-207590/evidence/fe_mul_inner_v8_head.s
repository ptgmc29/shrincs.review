_p521_fe_mul_inner:
	subq 4,$sp
	move $srp,[$sp]
	subu.b 168,$sp
	movem $r8,[$sp]
	move.d $r10,[$sp+80]
	move.d $r11,[$sp+76]
	move.d $r12,$r6
	movu.b 84,$r9
	addi $sp.b,$r9
	move.d $r9,[$sp+52]
	addq 4,$r11
	move.d $r11,[$sp+60]
	move.d $r12,$r5
	move.d $r9,[$sp+72]
	clear.d [$sp+56]
	clear.d [$sp+56]
	clear.d $r0
	clear.d $r1
	move.d ___muldi3,$r4
.L6:
	move.d [$sp+76],$r7
	move.d $r5,$r8
.L7:
	move.d [$r7+],$r12
	clear.d $r13
	move.d [$r8],$r10
	clear.d $r11
	Jsr $r4
