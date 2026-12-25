/* Freestanding MicroBlaze/Nios II harness for qemu-user: runs ONE fe_mul_inner
   on input set N (argv-free: N baked in at compile time via -DSET=N), then exits.
   Instruction count comes from qemu -one-insn-per-tb -d nochain,exec. */
#include <stdint.h>
void fe_mul_ext(uint32_t *r, const uint32_t *a, const uint32_t *b);
void fe_sqr_ext(uint32_t *r, const uint32_t *a);
#include "inputs.h"
volatile uint32_t sink;
void sys_exit(int c);
void cmain(void) {
    uint32_t r[21]; int i;
#ifdef SQR
    fe_sqr_ext(r, IN_A[SET]);
#else
    fe_mul_ext(r, IN_A[SET], IN_B[SET]);
#endif
    for (i = 0; i < 21; i++) sink ^= r[i];
    { uint32_t s = sink; s ^= s >> 16; s ^= s >> 8; sys_exit(s & 0x7f); }
}
