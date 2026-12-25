	.text
	.globl _start
_start:
	brlid	r15, cmain
	nop
	.globl sys_exit
sys_exit:
	addik	r12, r0, 1      /* __NR_exit */
	brki	r14, 0x8
	nop
