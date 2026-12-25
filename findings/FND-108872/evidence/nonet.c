/* nonet: run a command with all socket-creating syscalls denied (seccomp-bpf, EPERM).
 * Written for this review as a stand-in for a "--network none" container. */
#define _GNU_SOURCE
#include <errno.h>
#include <linux/audit.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <stddef.h>
#include <stdio.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <unistd.h>

int main(int argc, char **argv) {
    struct sock_filter f[] = {
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, arch)),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, AUDIT_ARCH_X86_64, 2, 0),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, AUDIT_ARCH_I386, 6, 0),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS),
        /* x86-64 */
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr)),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, 41 /* socket */, 9, 0),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, 53 /* socketpair */, 8, 0),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, 42 /* connect */, 7, 0),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW),
        /* i386 (for -m32 test programs) */
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr)),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, 102 /* socketcall */, 4, 0),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, 359 /* socket */, 3, 0),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, 360 /* socketpair */, 2, 0),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, 362 /* connect */, 1, 0),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ERRNO | (EPERM & SECCOMP_RET_DATA)),
    };
    struct sock_fprog p;
    p.len = (unsigned short)(sizeof(f) / sizeof(f[0]));
    p.filter = f;
    if (argc < 2) { fprintf(stderr, "usage: nonet cmd [args]\n"); return 2; }
    if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0) { perror("no_new_privs"); return 2; }
    if (prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &p) != 0) { perror("seccomp"); return 2; }
    execvp(argv[1], argv + 1);
    perror("execvp");
    return 2;
}
