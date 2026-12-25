/* Model of the runtime multiply helpers a 32-bit GCC target without a hardware multiplier links in.
 * Sources transcribed (tag releases/gcc-14.2.0 of gcc-mirror/gcc):
 *   __muldi3            libgcc/libgcc2.c L528-538, with the plain-C umul_ppmm of include/longlong.h L1661-1683
 *   kind 0  __mulsi3    libgcc/config/microblaze/mulsi3.S L44-74   (count = executed instructions)
 *   kind 1  __mulsi3    libgcc/config/lm32/_mulsi3.c L29-48        (count = loop iterations)
 *   kind 2  __mulsi3    libgcc/config/nios2/lib2-mul.c L27-42      (count = loop iterations)
 * order 0: the first C operand of each 32-bit product is the helper's first argument; order 1: swapped. */
#ifndef A1_MODEL_H
#define A1_MODEL_H
#include <stdint.h>
#define NSITE 5
#define NKIND 3
extern unsigned long long g_cnt[NKIND][2][NSITE], g_muldi3[NSITE], g_mulsi3[NSITE], g_carry[NSITE], g_w[4][NSITE], g_l[4][NSITE];
uint64_t model_muldi3(int site, uint64_t u, uint64_t v);
uint32_t model_mulsi3(int site, uint32_t a, uint32_t b);
#define M_U(site, x, y) model_muldi3((site), (uint64_t)(uint32_t)(x), (uint64_t)(uint32_t)(y))
#define M_S(site, x, y) ((int64_t)model_muldi3((site), (uint64_t)(int64_t)(int32_t)(x), (uint64_t)(int64_t)(int32_t)(y)))
#define M_32(site, x, y) model_mulsi3((site), (uint32_t)(x), (uint32_t)(y))
#endif
