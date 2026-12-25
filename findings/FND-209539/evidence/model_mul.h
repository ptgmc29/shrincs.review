/* Exact model of the branch in libgcc's generic __muldi3 (lib2mul.c MUL_16 copy of libgcc2.c), which libmul_16.a
   reaches for every 32x32->64 product: __mspabi_mpysll_hw / __mspabi_mpyull_hw are fake_func jumps
   (lib2hw_mul.S MUL_16) into C __mspabi_mpysll/_mpyull, which call __mspabi_mpyll = generic __muldi3.
   Predicate: "if (__x1 < __x2) __x3 += 1<<16" on the low words of the two operands. */
#ifndef L10_MODEL_MUL_H
#define L10_MODEL_MUL_H
#include <stdint.h>
static unsigned long l10_calls, l10_carry;
static uint64_t l10_pred(uint32_t ul, uint32_t vl){ uint32_t x0=(ul&0xffffu)*(vl&0xffffu), x1=(ul&0xffffu)*(vl>>16), x2=(ul>>16)*(vl&0xffffu);
  x1 += x0>>16; x1 += x2; l10_calls++; if (x1 < x2) l10_carry++; return 0; }
static int64_t L10MULS(int32_t a, int32_t b){ l10_pred((uint32_t)a,(uint32_t)b); return (int64_t)a*b; }
static uint64_t L10MULU(uint32_t a, uint32_t b){ l10_pred(a,b); return (uint64_t)a*b; }
#endif
