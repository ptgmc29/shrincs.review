000186d0 <__mspabi_mpyll>:
   186d0:	6a 14       	pushm.a	#7,	r10	;20-bit words
000186d2 <.LCFI0>:
   186d2:	b1 00 16 00 	suba	#22,	r1	;0x00016
000186d6 <.LCFI1>:
   186d6:	81 4a 0e 00 	mov	r10,	14(r1)	; 0x000e
   186da:	81 4b 10 00 	mov	r11,	16(r1)	; 0x0010
   186de:	05 4c       	mov	r12,	r5	;
   186e0:	07 4d       	mov	r13,	r7	;
   186e2:	81 4e 12 00 	mov	r14,	18(r1)	; 0x0012
   186e6:	81 4f 14 00 	mov	r15,	20(r1)	; 0x0014
000186ea <.Loc.1>:
   186ea:	0a 48       	mov	r8,	r10	;
000186ec <.Loc.9>:
   186ec:	0c 48       	mov	r8,	r12	;
000186ee <.LVL2>:
   186ee:	0d 49       	mov	r9,	r13	;
   186f0:	7e 40 10 00 	mov.b	#16,	r14	;#0x0010
   186f4:	b1 13 28 89 	calla	#100648	;0x18928
   186f8:	81 4c 00 00 	mov	r12,	0(r1)	;
   186fc:	81 4d 02 00 	mov	r13,	2(r1)	;
00018700 <.LVL4>:
   18700:	06 45       	mov	r5,	r6	;
   18702:	81 47 08 00 	mov	r7,	8(r1)	;
00018706 <.Loc.13>:
   18706:	0c 45       	mov	r5,	r12	;
   18708:	0d 47       	mov	r7,	r13	;
   1870a:	7e 40 10 00 	mov.b	#16,	r14	;#0x0010
   1870e:	b1 13 28 89 	calla	#100648	;0x18928
   18712:	81 4c 04 00 	mov	r12,	4(r1)	;
   18716:	81 4d 06 00 	mov	r13,	6(r1)	;
0001871a <.LVL6>:
   1871a:	87 01 98 86 	mova	#99992,	r7	;0x18698
   1871e:	0e 45       	mov	r5,	r14	;
   18720:	4f 43       	clr.b	r15		;
   18722:	0c 48       	mov	r8,	r12	;
   18724:	4d 43       	clr.b	r13		;
   18726:	47 13       	calla	r7		;
00018728 <.LVL7>:
   18728:	81 4c 0a 00 	mov	r12,	10(r1)	; 0x000a
   1872c:	05 4d       	mov	r13,	r5	;
   1872e:	81 4c 0c 00 	mov	r12,	12(r1)	; 0x000c
00018732 <.LVL9>:
   18732:	0e 46       	mov	r6,	r14	;
   18734:	4f 43       	clr.b	r15		;
   18736:	2c 41       	mov	@r1,	r12	;
00018738 <.LVL10>:
   18738:	1d 41 02 00 	mov	2(r1),	r13	;
   1873c:	47 13       	calla	r7		;
0001873e <.LVL11>:
   1873e:	04 4c       	mov	r12,	r4	;
   18740:	08 4d       	mov	r13,	r8	;
00018742 <.LVL12>:
   18742:	1e 41 04 00 	mov	4(r1),	r14	;
   18746:	1f 41 06 00 	mov	6(r1),	r15	;
   1874a:	2c 41       	mov	@r1,	r12	;
   1874c:	1d 41 02 00 	mov	2(r1),	r13	;
   18750:	47 13       	calla	r7		;
00018752 <.LVL13>:
   18752:	81 4c 00 00 	mov	r12,	0(r1)	;
00018756 <.LVL14>:
   18756:	81 4d 02 00 	mov	r13,	2(r1)	;
0001875a <.Loc.21>:
   1875a:	1e 41 04 00 	mov	4(r1),	r14	;
   1875e:	1f 41 06 00 	mov	6(r1),	r15	;
   18762:	0c 4a       	mov	r10,	r12	;
   18764:	4d 43       	clr.b	r13		;
   18766:	47 13       	calla	r7		;
00018768 <.LVL16>:
   18768:	0c 54       	add	r4,	r12	;
   1876a:	81 4c 04 00 	mov	r12,	4(r1)	;
0001876e <.LVL17>:
   1876e:	07 4d       	mov	r13,	r7	;
   18770:	07 68       	addc	r8,	r7	;
00018772 <.Loc.23>:
   18772:	1c 41 0a 00 	mov	10(r1),	r12	;0x0000a
   18776:	0d 45       	mov	r5,	r13	;
   18778:	7e 40 10 00 	mov.b	#16,	r14	;#0x0010
   1877c:	b1 13 28 89 	calla	#100648	;0x18928
00018780 <.Loc.25>:
   18780:	15 41 04 00 	mov	4(r1),	r5	;
00018784 <.LVL19>:
   18784:	05 5c       	add	r12,	r5	;
   18786:	07 6d       	addc	r13,	r7	;
00018788 <.LVL20>:
   18788:	07 98       	cmp	r8,	r7	;
   1878a:	04 28       	jnc	$+10     	;abs 0x18794
   1878c:	08 97       	cmp	r7,	r8	;
   1878e:	06 20       	jnz	$+14     	;abs 0x1879c
   18790:	05 94       	cmp	r4,	r5	;
   18792:	04 2c       	jc	$+10     	;abs 0x1879c
00018794 <.L4>:
   18794:	81 53 00 00 	add	#0,	0(r1)	;r3 As==00
   18798:	91 63 02 00 	addc	#1,	2(r1)	;r3 As==01
0001879c <.L2>:
   1879c:	0c 45       	mov	r5,	r12	;
   1879e:	4d 43       	clr.b	r13		;
   187a0:	7e 40 10 00 	mov.b	#16,	r14	;#0x0010
   187a4:	b1 13 d2 88 	calla	#100562	;0x188d2
000187a8 <.Loc.33>:
   187a8:	48 43       	clr.b	r8		;
000187aa <.LVL23>:
   187aa:	1e 41 0c 00 	mov	12(r1),	r14	;0x0000c
000187ae <.Loc.34>:
   187ae:	0c 5e       	add	r14,	r12	;
   187b0:	81 4c 04 00 	mov	r12,	4(r1)	;
   187b4:	08 6d       	addc	r13,	r8	;
000187b6 <.Loc.35>:
   187b6:	84 01 98 86 	mova	#99992,	r4	;0x18698
   187ba:	1e 41 12 00 	mov	18(r1),	r14	;0x00012
   187be:	1f 41 14 00 	mov	20(r1),	r15	;0x00014
   187c2:	0c 4a       	mov	r10,	r12	;
   187c4:	0d 49       	mov	r9,	r13	;
   187c6:	44 13       	calla	r4		;
000187c8 <.LVL24>:
   187c8:	0a 4c       	mov	r12,	r10	;
   187ca:	09 4d       	mov	r13,	r9	;
000187cc <.Loc.37>:
   187cc:	1e 41 0e 00 	mov	14(r1),	r14	;0x0000e
   187d0:	1f 41 10 00 	mov	16(r1),	r15	;0x00010
   187d4:	0c 46       	mov	r6,	r12	;
   187d6:	1d 41 08 00 	mov	8(r1),	r13	;
   187da:	44 13       	calla	r4		;
000187dc <.LVL26>:
   187dc:	0a 5c       	add	r12,	r10	;
   187de:	09 6d       	addc	r13,	r9	;
000187e0 <.Loc.39>:
   187e0:	0c 45       	mov	r5,	r12	;
   187e2:	0d 47       	mov	r7,	r13	;
   187e4:	7e 40 10 00 	mov.b	#16,	r14	;#0x0010
   187e8:	b1 13 28 89 	calla	#100648	;0x18928
000187ec <.Loc.40>:
   187ec:	0a 5c       	add	r12,	r10	;
   187ee:	0f 49       	mov	r9,	r15	;
   187f0:	0f 6d       	addc	r13,	r15	;
   187f2:	0e 4a       	mov	r10,	r14	;
   187f4:	2e 51       	add	@r1,	r14	;
   187f6:	1f 61 02 00 	addc	2(r1),	r15	;
000187fa <.Loc.41>:
   187fa:	1c 41 04 00 	mov	4(r1),	r12	;
   187fe:	0d 48       	mov	r8,	r13	;
   18800:	a1 00 16 00 	adda	#22,	r1	;0x00016
00018804 <.LCFI2>:
   18804:	64 16       	popm.a	#7,	r10	;20-bit words
00018806 <.LCFI3>:
   18806:	10 01       	reta			;
00018808 <__mspabi_mpysll>:
   18808:	5a 14       	pushm.a	#6,	r10	;20-bit words
0001880a <.LCFI4>:
   1880a:	08 4c       	mov	r12,	r8	;
   1880c:	09 4d       	mov	r13,	r9	;
   1880e:	07 4e       	mov	r14,	r7	;
   18810:	05 4f       	mov	r15,	r5	;
00018812 <.Loc.44>:
   18812:	7e 40 1f 00 	mov.b	#31,	r14	;#0x001f
00018816 <.LVL30>:
   18816:	b1 13 fc 88 	calla	#100604	;0x188fc
0001881a <.LVL31>:
   1881a:	0a 4c       	mov	r12,	r10	;
0001881c <.Loc.46>:
   1881c:	06 45       	mov	r5,	r6	;
   1881e:	0c 47       	mov	r7,	r12	;
   18820:	0d 45       	mov	r5,	r13	;
   18822:	7e 40 1f 00 	mov.b	#31,	r14	;#0x001f
   18826:	b1 13 fc 88 	calla	#100604	;0x188fc
   1882a:	0e 4c       	mov	r12,	r14	;
0001882c <.Loc.47>:
   1882c:	0c 47       	mov	r7,	r12	;
   1882e:	0d 45       	mov	r5,	r13	;
   18830:	0f 4e       	mov	r14,	r15	;
   18832:	0b 4a       	mov	r10,	r11	;
   18834:	b1 13 d0 86 	calla	#100048	;0x186d0
00018838 <.LVL33>:
   18838:	55 16       	popm.a	#6,	r10	;20-bit words
0001883a <.LCFI5>:
   1883a:	10 01       	reta			;
0001883c <__mspabi_mpyull>:
   1883c:	2a 14       	pushm.a	#3,	r10	;20-bit words
0001883e <.LCFI6>:
   1883e:	08 4c       	mov	r12,	r8	;
   18840:	09 4d       	mov	r13,	r9	;
   18842:	0c 4e       	mov	r14,	r12	;
00018844 <.LVL35>:
   18844:	0d 4f       	mov	r15,	r13	;
00018846 <.Loc.50>:
   18846:	4e 43       	clr.b	r14		;
00018848 <.LVL36>:
   18848:	4f 43       	clr.b	r15		;
   1884a:	4a 43       	clr.b	r10		;
   1884c:	4b 43       	clr.b	r11		;
   1884e:	b1 13 d0 86 	calla	#100048	;0x186d0
00018852 <.LVL37>:
   18852:	28 16       	popm.a	#3,	r10	;20-bit words
00018854 <.LCFI7>:
   18854:	10 01       	reta			;
00018856 <udivmodhi4>:
   18856:	7f 40 11 00 	mov.b	#17,	r15	;#0x0011
0001885a <.Loc.5>:
   1885a:	5b 43       	mov.b	#1,	r11	;r3 As==01
0001885c <.L2>:
   1885c:	0d 9c       	cmp	r12,	r13	;
   1885e:	0f 2c       	jc	$+32     	;abs 0x1887e
00018860 <.Loc.7>:
   18860:	3f 53       	add	#-1,	r15	;r3 As==11
   18862:	0f 93       	cmp	#0,	r15	;r3 As==00
   18864:	0a 20       	jnz	$+22     	;abs 0x1887a
00018866 <.L5>:
   18866:	0b 93       	cmp	#0,	r11	;r3 As==00
   18868:	0d 20       	jnz	$+28     	;abs 0x18884
0001886a <.LVL4>:
   1886a:	0e 93       	cmp	#0,	r14	;r3 As==00
   1886c:	01 20       	jnz	$+4      	;abs 0x18870
0001886e <.Loc.11>:
   1886e:	0c 4f       	mov	r15,	r12	;
00018870 <.L1>:
   18870:	10 01       	reta			;
00018872 <.L6>:
   18872:	5d 02       	rlam	#1,	r13	;
00018874 <.LVL7>:
   18874:	5b 02       	rlam	#1,	r11	;
00018876 <.LVL8>:
   18876:	80 01 5c 88 	mova	#100444,r0	;0x1885c
0001887a <.L4>:
   1887a:	0d 93       	cmp	#0,	r13	;r3 As==00
   1887c:	fa 37       	jge	$-10     	;abs 0x18872
0001887e <.L11>:
   1887e:	4f 43       	clr.b	r15		;
   18880:	80 01 66 88 	mova	#100454,r0	;0x18866
00018884 <.L8>:
   18884:	0c 9d       	cmp	r13,	r12	;
   18886:	02 28       	jnc	$+6      	;abs 0x1888c
00018888 <.Loc.20>:
   18888:	0c 8d       	sub	r13,	r12	;
0001888a <.Loc.22>:
   1888a:	0f db       	bis	r11,	r15	;
0001888c <.L7>:
   1888c:	5b 03       	rrum	#1,	r11	;
0001888e <.LVL13>:
   1888e:	5d 03       	rrum	#1,	r13	;
00018890 <.LVL14>:
   18890:	80 01 66 88 	mova	#100454,r0	;0x18866
00018894 <__mspabi_remi>:
   18894:	0a 14       	pushm.a	#1,	r10	;20-bit words
00018896 <.LCFI2>:
   18896:	4a 43       	clr.b	r10		;
00018898 <.Loc.57>:
   18898:	0c 93       	cmp	#0,	r12	;r3 As==00
   1889a:	04 34       	jge	$+10     	;abs 0x188a4
0001889c <.Loc.58>:
   1889c:	4e 43       	clr.b	r14		;
   1889e:	0e 8c       	sub	r12,	r14	;
   188a0:	0c 4e       	mov	r14,	r12	;
000188a2 <.LVL26>:
   188a2:	5a 43       	mov.b	#1,	r10	;r3 As==01
000188a4 <.L21>:
   188a4:	0f 4d       	mov	r13,	r15	;
   188a6:	4e 18 0f 11 	rpt #15 { rrax.w	r15		;
   188aa:	0d ef       	xor	r15,	r13	;
000188ac <.LVL28>:
   188ac:	5e 43       	mov.b	#1,	r14	;r3 As==01
   188ae:	0d 8f       	sub	r15,	r13	;
   188b0:	b1 13 56 88 	calla	#100438	;0x18856
000188b4 <.LVL29>:
   188b4:	0a 93       	cmp	#0,	r10	;r3 As==00
   188b6:	03 24       	jz	$+8      	;abs 0x188be
000188b8 <.LVL30>:
   188b8:	4d 43       	clr.b	r13		;
   188ba:	0d 8c       	sub	r12,	r13	;
   188bc:	0c 4d       	mov	r13,	r12	;
000188be <.L20>:
   188be:	0a 16       	popm.a	#1,	r10	;20-bit words
000188c0 <.LCFI3>:
   188c0:	10 01       	reta			;
000188c2 <L0^A>:
   188c2:	3d 53       	add	#-1,	r13	;r3 As==11
   188c4:	0c 5c       	rla	r12		;
000188c6 <__mspabi_slli>:
   188c6:	0d 93       	cmp	#0,	r13	;r3 As==00
   188c8:	fc 23       	jnz	$-6      	;abs 0x188c2
   188ca:	10 01       	reta			;
000188cc <.L1^B3>:
   188cc:	3e 53       	add	#-1,	r14	;r3 As==11
   188ce:	0c 5c       	rla	r12		;
   188d0:	0d 6d       	rlc	r13		;
000188d2 <__mspabi_slll>:
   188d2:	0e 93       	cmp	#0,	r14	;r3 As==00
   188d4:	fb 23       	jnz	$-8      	;abs 0x188cc
   188d6:	10 01       	reta			;
000188d8 <__mspabi_sllll>:
   188d8:	0f 4b       	mov	r11,	r15	;
   188da:	0b 4c       	mov	r12,	r11	;
   188dc:	0e 4a       	mov	r10,	r14	;
   188de:	0d 49       	mov	r9,	r13	;
   188e0:	0c 48       	mov	r8,	r12	;
   188e2:	0b 93       	cmp	#0,	r11	;r3 As==00
   188e4:	01 20       	jnz	$+4      	;abs 0x188e8
   188e6:	10 01       	reta			;
000188e8 <.L1^B4>:
   188e8:	0c 5c       	rla	r12		;
   188ea:	0d 6d       	rlc	r13		;
   188ec:	0e 6e       	rlc	r14		;
   188ee:	0f 6f       	rlc	r15		;
   188f0:	3b 53       	add	#-1,	r11	;r3 As==11
   188f2:	fa 23       	jnz	$-10     	;abs 0x188e8
   188f4:	10 01       	reta			;
000188f6 <.L1^B3>:
   188f6:	3e 53       	add	#-1,	r14	;r3 As==11
   188f8:	0d 11       	rra	r13		;
   188fa:	0c 10       	rrc	r12		;
000188fc <__mspabi_sral>:
