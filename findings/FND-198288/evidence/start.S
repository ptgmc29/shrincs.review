	.text
	.globl _start
_start:
	addik r1, r0, stack_top
	brlid r15, cmain
	nop
	.globl sys_exit
sys_exit:
	addik r12, r0, 1
	brki r14, 0x8
	.section .bss
	.space 65536
stack_top:
