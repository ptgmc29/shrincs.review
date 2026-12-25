.text
.globl snapshot_below
.type snapshot_below,@function
snapshot_below:
    movq %rsi, %rcx
    leaq 8(%rsp), %rax
    subq %rcx, %rax
    movq %rax, %rsi
    rep movsb
    ret
.size snapshot_below, .-snapshot_below

.globl call_and_capture
.type call_and_capture,@function
call_and_capture:
    pushq %rbx
    pushq %rbp
    pushq %r12
    pushq %r13
    pushq %r14
    pushq %r15
    subq $8, %rsp
    movq %rdi, %r12
    movq %rsi, %r13
    movq %rdx, %r14
    movq %rcx, %rdi
    movq %r8, %rsi
    call wrap_set_bytes_mod
    movq %rax, 0(%r12)
    movq %rcx, 8(%r12)
    movq %rdx, 16(%r12)
    movq %rsi, 24(%r12)
    movq %rdi, 32(%r12)
    movq %r8, 40(%r12)
    movq %r9, 48(%r12)
    movq %r10, 56(%r12)
    movq %r11, 64(%r12)
    movq %r13, %rdi
    movq %r14, %rsi
    call snapshot_below
    addq $8, %rsp
    popq %r15
    popq %r14
    popq %r13
    popq %r12
    popq %rbp
    popq %rbx
    ret
.size call_and_capture, .-call_and_capture
.section .note.GNU-stack,"",@progbits
