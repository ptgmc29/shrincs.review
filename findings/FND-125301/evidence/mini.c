/* mini.c - just enough runtime to run the path harness as a static Linux program without a C library.
 * With MINI_USE_COMPILER_RUNTIME defined, the 64-bit arithmetic routines come from the compiler's own runtime
 * library (libgcc), which is the point of the Cortex-M0 experiments; otherwise simple replacements below are used.
 * Of this file only memcpy and memset run between the trace markers. */
#include <stddef.h>
#include <stdint.h>
#include <stdarg.h>
typedef struct mini_file { int fd; } FILE;
static FILE f_out = {1}, f_err = {2};
FILE *stdout = &f_out, *stderr = &f_err;
long mini_syscall3(long n, long a, long b, long c);
#if defined(__riscv)
__asm__(".globl _start\n_start:\n mv a0, sp\n andi sp, sp, -16\n call mini_cstart\n"
        ".globl mini_syscall3\nmini_syscall3:\n mv a7, a0\n mv a0, a1\n mv a1, a2\n mv a2, a3\n ecall\n ret\n");
#define SYS_write 64
#define SYS_exit 93
#elif defined(__arm__)
__asm__(".syntax unified\n.thumb\n.thumb_func\n.globl _start\n_start:\n mov r0, sp\n bl mini_cstart\n"
        ".thumb_func\n.globl mini_syscall3\nmini_syscall3:\n push {r7, lr}\n mov r7, r0\n mov r0, r1\n mov r1, r2\n mov r2, r3\n svc 0\n pop {r7, pc}\n");
#define SYS_write 4
#define SYS_exit 1
#endif
void *memcpy(void *d, const void *s, size_t n) { unsigned char *a = d; const unsigned char *b = s; while (n--) *a++ = *b++; return d; }
void *memmove(void *d, const void *s, size_t n) { unsigned char *a = d; const unsigned char *b = s;
    if (a < b) { while (n--) *a++ = *b++; } else { while (n--) a[n] = b[n]; } return d; }
void *memset(void *d, int c, size_t n) { unsigned char *a = d; while (n--) *a++ = (unsigned char)c; return d; }
int memcmp(const void *x, const void *y, size_t n) { const unsigned char *a = x, *b = y; size_t i;
    for (i = 0; i < n; i++) if (a[i] != b[i]) return a[i] < b[i] ? -1 : 1; return 0; }
size_t strlen(const char *s) { size_t n = 0; while (s[n]) n++; return n; }
int strcmp(const char *a, const char *b) { while (*a && *a == *b) { a++; b++; } return (unsigned char)*a - (unsigned char)*b; }
void exit(int c) { mini_syscall3(SYS_exit, c, 0, 0); for (;;) {} }
void abort(void) { exit(134); }
static unsigned char heap[1 << 20]; static size_t heap_used;
void *malloc(size_t n) { void *p = heap + heap_used; heap_used += (n + 15) & ~(size_t)15; return heap_used <= sizeof(heap) ? p : NULL; }
void free(void *p) { (void)p; }
unsigned long long strtoull(const char *s, char **e, int base) { unsigned long long v = 0; (void)e;
    if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) { s += 2; base = 16; } else if (base == 0) base = 10;
    for (;; s++) { int d; if (*s >= '0' && *s <= '9') d = *s - '0'; else if (*s >= 'a' && *s <= 'f') d = *s - 'a' + 10; else break;
        if (d >= base) break; v = v * (unsigned)base + (unsigned)d; } return v; }
int atoi(const char *s) { return (int)strtoull(s, NULL, 10); }
static int vout(int fd, const char *fmt, va_list ap) { char buf[256]; size_t n = 0;
    for (; *fmt && n < sizeof(buf) - 24; fmt++) {
        if (*fmt != '%') { buf[n++] = *fmt; continue; }
        fmt++;
        if (*fmt == 's') { const char *s = va_arg(ap, const char *); while (*s && n < sizeof(buf) - 24) buf[n++] = *s++; }
        else if (*fmt == 'd') { int v = va_arg(ap, int); char t[12]; int k = 0; unsigned u = v < 0 ? 0u - (unsigned)v : (unsigned)v;
            if (v < 0) buf[n++] = '-'; do { t[k++] = (char)('0' + u % 10); u /= 10; } while (u); while (k) buf[n++] = t[--k]; }
        else buf[n++] = '?';
    }
    mini_syscall3(SYS_write, fd, (long)buf, (long)n); return (int)n; }
int printf(const char *fmt, ...) { va_list ap; int r; va_start(ap, fmt); r = vout(1, fmt, ap); va_end(ap); return r; }
int fprintf(FILE *f, const char *fmt, ...) { va_list ap; int r; va_start(ap, fmt); r = vout(f->fd, fmt, ap); va_end(ap); return r; }
int main(int argc, char **argv);
void mini_cstart(long *sp) { exit(main((int)sp[0], (char **)(sp + 1))); }
#if defined(__arm__)
/* memory helpers that clang calls on ARM (normally supplied by the C library) */
void __aeabi_memcpy(void *d, const void *s, size_t n) { memcpy(d, s, n); }
void __aeabi_memcpy4(void *d, const void *s, size_t n) { memcpy(d, s, n); }
void __aeabi_memcpy8(void *d, const void *s, size_t n) { memcpy(d, s, n); }
void __aeabi_memmove(void *d, const void *s, size_t n) { memmove(d, s, n); }
void __aeabi_memmove4(void *d, const void *s, size_t n) { memmove(d, s, n); }
void __aeabi_memmove8(void *d, const void *s, size_t n) { memmove(d, s, n); }
void __aeabi_memset(void *d, size_t n, int c) { memset(d, c, n); }
void __aeabi_memset4(void *d, size_t n, int c) { memset(d, c, n); }
void __aeabi_memset8(void *d, size_t n, int c) { memset(d, c, n); }
void __aeabi_memclr(void *d, size_t n) { memset(d, 0, n); }
void __aeabi_memclr4(void *d, size_t n) { memset(d, 0, n); }
void __aeabi_memclr8(void *d, size_t n) { memset(d, 0, n); }
#endif
#ifndef MINI_USE_COMPILER_RUNTIME
/* 64-bit helpers for 32-bit targets (simple, not tuned; replace the compiler's runtime library) */
typedef union { uint64_t v; struct { uint32_t lo, hi; } w; } du;
uint64_t __lshrdi3(uint64_t a, int b) { du x; x.v = a; if (b == 0) return a; if (b >= 32) { x.w.lo = x.w.hi >> (b - 32); x.w.hi = 0; } else { x.w.lo = (x.w.lo >> b) | (x.w.hi << (32 - b)); x.w.hi >>= b; } return x.v; }
uint64_t __ashldi3(uint64_t a, int b) { du x; x.v = a; if (b == 0) return a; if (b >= 32) { x.w.hi = x.w.lo << (b - 32); x.w.lo = 0; } else { x.w.hi = (x.w.hi << b) | (x.w.lo >> (32 - b)); x.w.lo <<= b; } return x.v; }
int64_t __ashrdi3(int64_t a, int b) { du x; x.v = (uint64_t)a; if (b == 0) return a; if (b >= 32) { x.w.lo = (uint32_t)((int32_t)x.w.hi >> (b - 32)); x.w.hi = (uint32_t)((int32_t)x.w.hi >> 31); } else { x.w.lo = (x.w.lo >> b) | (x.w.hi << (32 - b)); x.w.hi = (uint32_t)((int32_t)x.w.hi >> b); } return (int64_t)x.v; }
uint64_t __udivmoddi4(uint64_t n, uint64_t d, uint64_t *rem) { uint64_t q = 0, r = 0; int i;
    for (i = 63; i >= 0; i--) { r = (r << 1) | ((n >> i) & 1); if (r >= d) { r -= d; q |= (uint64_t)1 << i; } }
    if (rem) *rem = r; return q; }
uint64_t __udivdi3(uint64_t n, uint64_t d) { return __udivmoddi4(n, d, NULL); }
uint64_t __umoddi3(uint64_t n, uint64_t d) { uint64_t r; __udivmoddi4(n, d, &r); return r; }
int64_t __divdi3(int64_t n, int64_t d) { int neg = (n < 0) ^ (d < 0); uint64_t q = __udivmoddi4(n < 0 ? 0 - (uint64_t)n : (uint64_t)n, d < 0 ? 0 - (uint64_t)d : (uint64_t)d, NULL); return neg ? -(int64_t)q : (int64_t)q; }
int64_t __moddi3(int64_t n, int64_t d) { uint64_t r; __udivmoddi4(n < 0 ? 0 - (uint64_t)n : (uint64_t)n, d < 0 ? 0 - (uint64_t)d : (uint64_t)d, &r); return n < 0 ? -(int64_t)r : (int64_t)r; }
int __clzsi2(uint32_t a) { int n = 0; if (!a) return 32; while (!(a & 0x80000000u)) { a <<= 1; n++; } return n; }
int __ctzsi2(uint32_t a) { int n = 0; if (!a) return 32; while (!(a & 1)) { a >>= 1; n++; } return n; }
int __clzdi2(uint64_t a) { return (a >> 32) ? __clzsi2((uint32_t)(a >> 32)) : 32 + __clzsi2((uint32_t)a); }
int __ctzdi2(uint64_t a) { return (uint32_t)a ? __ctzsi2((uint32_t)a) : 32 + __ctzsi2((uint32_t)(a >> 32)); }
uint32_t __bswapsi2(uint32_t a) { return (a >> 24) | ((a >> 8) & 0xff00) | ((a << 8) & 0xff0000) | (a << 24); }
uint64_t __bswapdi2(uint64_t a) { return ((uint64_t)__bswapsi2((uint32_t)a) << 32) | __bswapsi2((uint32_t)(a >> 32)); }
#endif
