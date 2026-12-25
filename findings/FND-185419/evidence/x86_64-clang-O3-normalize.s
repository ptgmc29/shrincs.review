# clang 23.1.8 --target=x86_64-linux-gnu -O3 -S, wrap_normalize (p521_fe_impl_normalize, 21x25), pinned source, hosted mode
wrap_normalize:                         # @wrap_normalize
# %bb.0:
	pushq	%rbp
	pushq	%r15
	pushq	%r14
	pushq	%r13
	pushq	%r12
	pushq	%rbx
	pushq	%rax
	movq	%rdi, (%rsp)                    # 8-byte Spill
	movups	(%rdi), %xmm0
	movups	16(%rdi), %xmm1
	movups	32(%rdi), %xmm2
	movups	48(%rdi), %xmm3
	movaps	%xmm0, -96(%rsp)
	movaps	%xmm1, -80(%rsp)
	movaps	%xmm2, -64(%rsp)
	movaps	%xmm3, -48(%rsp)
	movups	64(%rdi), %xmm0
	movaps	%xmm0, -32(%rsp)
	movl	80(%rdi), %esi
	movl	%esi, -16(%rsp)
	movl	%esi, %eax
	shrl	$21, %eax
	andl	$2097151, %esi                  # imm = 0x1FFFFF
	addl	-96(%rsp), %eax
	movl	%eax, %r13d
	movl	%eax, %edx
	shrl	$25, %r13d
	addl	-92(%rsp), %r13d
	movl	%r13d, %eax
	shrl	$25, %eax
	addl	-88(%rsp), %eax
	movl	%eax, -104(%rsp)                # 4-byte Spill
	shrl	$25, %eax
	addl	-84(%rsp), %eax
	movl	%eax, -108(%rsp)                # 4-byte Spill
	shrl	$25, %eax
	addl	-80(%rsp), %eax
	movl	%eax, -112(%rsp)                # 4-byte Spill
	shrl	$25, %eax
	addl	-76(%rsp), %eax
	movl	%eax, -116(%rsp)                # 4-byte Spill
	shrl	$25, %eax
	addl	-72(%rsp), %eax
	movl	%eax, -120(%rsp)                # 4-byte Spill
	shrl	$25, %eax
	addl	-68(%rsp), %eax
	movl	%eax, -124(%rsp)                # 4-byte Spill
	shrl	$25, %eax
	addl	-64(%rsp), %eax
	movl	%eax, -128(%rsp)                # 4-byte Spill
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	-60(%rsp), %ecx
	movl	%ecx, %edi
	shrl	$25, %edi
	addl	-56(%rsp), %edi
	movl	%edi, %r8d
	shrl	$25, %r8d
	addl	-52(%rsp), %r8d
	movl	%r8d, %r9d
	shrl	$25, %r9d
	addl	-48(%rsp), %r9d
	movl	%r9d, %r10d
	shrl	$25, %r10d
	addl	-44(%rsp), %r10d
	movl	%r10d, %r11d
	shrl	$25, %r11d
	addl	-40(%rsp), %r11d
	movl	%r11d, %ebx
	shrl	$25, %ebx
	addl	-36(%rsp), %ebx
	movl	%ebx, %ebp
	shrl	$25, %ebp
	addl	-32(%rsp), %ebp
	movl	%ebp, %r14d
	shrl	$25, %r14d
	addl	-28(%rsp), %r14d
	movl	%r14d, %r15d
	shrl	$25, %r15d
	addl	-24(%rsp), %r15d
	movl	%r15d, %r12d
	shrl	$25, %r12d
	addl	-20(%rsp), %r12d
	movl	%r12d, %eax
	shrl	$25, %eax
	addl	%esi, %eax
	movl	%eax, -100(%rsp)                # 4-byte Spill
	andl	$33554431, %edx                 # imm = 0x1FFFFFF
	movl	%edx, -8(%rsp)                  # 4-byte Spill
	movl	%r13d, %esi
	andl	$33554431, %esi                 # imm = 0x1FFFFFF
	andl	%edx, %r13d
	movl	-104(%rsp), %eax                # 4-byte Reload
	andl	%eax, %r13d
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -104(%rsp)                # 4-byte Spill
	movl	-108(%rsp), %eax                # 4-byte Reload
	andl	%eax, %r13d
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -108(%rsp)                # 4-byte Spill
	movl	-112(%rsp), %eax                # 4-byte Reload
	andl	%eax, %r13d
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -112(%rsp)                # 4-byte Spill
	movl	-116(%rsp), %eax                # 4-byte Reload
	andl	%eax, %r13d
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -116(%rsp)                # 4-byte Spill
	movl	-120(%rsp), %eax                # 4-byte Reload
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -120(%rsp)                # 4-byte Spill
	andl	%eax, %r13d
	movl	-124(%rsp), %eax                # 4-byte Reload
	andl	%eax, %r13d
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -124(%rsp)                # 4-byte Spill
	movl	-128(%rsp), %eax                # 4-byte Reload
	andl	%eax, %r13d
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -128(%rsp)                # 4-byte Spill
	andl	%ecx, %r13d
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -4(%rsp)                  # 4-byte Spill
	andl	%edi, %r13d
	andl	$33554431, %edi                 # imm = 0x1FFFFFF
	andl	$33554431, %r8d                 # imm = 0x1FFFFFF
	andl	%r8d, %r13d
	andl	%r9d, %r13d
	andl	$33554431, %r9d                 # imm = 0x1FFFFFF
	andl	%r10d, %r13d
	andl	$33554431, %r10d                # imm = 0x1FFFFFF
	andl	%r11d, %r13d
	andl	$33554431, %r11d                # imm = 0x1FFFFFF
	andl	%ebx, %r13d
	andl	$33554431, %ebx                 # imm = 0x1FFFFFF
	andl	$33554431, %ebp                 # imm = 0x1FFFFFF
	andl	%ebp, %r13d
	andl	%r14d, %r13d
	andl	$33554431, %r14d                # imm = 0x1FFFFFF
	andl	%r15d, %r13d
	andl	$33554431, %r15d                # imm = 0x1FFFFFF
	andl	%r12d, %r13d
	andl	$33554431, %r12d                # imm = 0x1FFFFFF
	movl	-100(%rsp), %ecx                # 4-byte Reload
	movl	%ecx, %edx
	shrl	$21, %edx
	xorl	$2097151, %ecx                  # imm = 0x1FFFFF
	xorl	$33554431, %r13d                # imm = 0x1FFFFFF
	xorl	%eax, %eax
	orl	%ecx, %r13d
	sete	%al
	orl	%edx, %eax
	addl	-8(%rsp), %eax                  # 4-byte Folded Reload
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	%esi, %ecx
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -96(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	-104(%rsp), %eax                # 4-byte Folded Reload
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -92(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	-108(%rsp), %ecx                # 4-byte Folded Reload
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -88(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	-112(%rsp), %eax                # 4-byte Folded Reload
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -84(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	-116(%rsp), %ecx                # 4-byte Folded Reload
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -80(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	-120(%rsp), %eax                # 4-byte Folded Reload
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -76(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	-124(%rsp), %ecx                # 4-byte Folded Reload
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -72(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	-128(%rsp), %eax                # 4-byte Folded Reload
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -68(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	-4(%rsp), %ecx                  # 4-byte Folded Reload
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -64(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	%edi, %eax
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -60(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	%r8d, %ecx
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -56(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	%r9d, %eax
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -52(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	%r10d, %ecx
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -48(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	%r11d, %eax
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -44(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	%ebx, %ecx
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -40(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	%ebp, %eax
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -36(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	%r14d, %ecx
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -32(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	%r15d, %eax
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -28(%rsp)
	movl	%eax, %ecx
	shrl	$25, %ecx
	addl	%r12d, %ecx
	andl	$33554431, %eax                 # imm = 0x1FFFFFF
	movl	%eax, -24(%rsp)
	movl	%ecx, %eax
	shrl	$25, %eax
	addl	-100(%rsp), %eax                # 4-byte Folded Reload
	andl	$33554431, %ecx                 # imm = 0x1FFFFFF
	movl	%ecx, -20(%rsp)
	andl	$2097151, %eax                  # imm = 0x1FFFFF
	movl	%eax, -16(%rsp)
	movq	(%rsp), %rcx                    # 8-byte Reload
	movl	%eax, 80(%rcx)
	movl	-32(%rsp), %eax
	movl	%eax, 64(%rcx)
	movl	-28(%rsp), %eax
	movl	%eax, 68(%rcx)
	movl	-24(%rsp), %eax
	movl	%eax, 72(%rcx)
	movl	-20(%rsp), %eax
	movl	%eax, 76(%rcx)
	movaps	-48(%rsp), %xmm0
	movups	%xmm0, 48(%rcx)
	movaps	-64(%rsp), %xmm0
	movups	%xmm0, 32(%rcx)
	movaps	-80(%rsp), %xmm0
	movups	%xmm0, 16(%rcx)
	movaps	-96(%rsp), %xmm0
	movups	%xmm0, (%rcx)
	xorps	%xmm0, %xmm0
	movaps	%xmm0, -32(%rsp)
	movaps	%xmm0, -48(%rsp)
	movaps	%xmm0, -64(%rsp)
	movaps	%xmm0, -80(%rsp)
	movaps	%xmm0, -96(%rsp)
	movl	$0, -16(%rsp)
	leaq	-96(%rsp), %rax
	#APP
	#NO_APP
	addq	$8, %rsp
	popq	%rbx
	popq	%r12
	popq	%r13
	popq	%r14
	popq	%r15
	popq	%rbp
	retq
.Lfunc_end0:
