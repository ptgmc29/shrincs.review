/* Measurement only: libgcc2.c __muldi3 as in muldi3.c, plus per-call-site tally of .umul short paths. */
typedef unsigned int USItype; typedef int SItype; typedef long long DItype; typedef unsigned long long UDItype;
typedef unsigned int UWtype; typedef int Wtype; typedef long long DWtype; typedef unsigned long long UDWtype; typedef unsigned int UHWtype;
typedef unsigned char UQItype;
#define attribute_hidden
#define W_TYPE_SIZE 32
#define __AND_CLOBBER_CC , "cc"
#include "longlong.h"
struct DWstruct {Wtype high, low;};
typedef union { struct DWstruct s; DWtype ll; } DWunion;
#define __umulsidi3(u, v) __extension__ ({DWunion __w; umul_ppmm (__w.s.high, __w.s.low, u, v); __w.ll; })
extern volatile unsigned umul_short;
unsigned attr_pc[256], attr_n[256];
__attribute__((noinline)) static DWtype core (DWtype u, DWtype v)
{
  const DWunion uu = {.ll = u};
  const DWunion vv = {.ll = v};
  DWunion w = {.ll = __umulsidi3 (uu.s.low, vv.s.low)};
  w.s.high += ((UWtype) uu.s.low * (UWtype) vv.s.high
	       + (UWtype) uu.s.high * (UWtype) vv.s.low);
  return w.ll;
}
DWtype __muldi3 (DWtype u, DWtype v)
{
  unsigned before = umul_short, pc = (unsigned)__builtin_return_address(0), h; DWtype r; __asm__ volatile("":::"memory"); before = umul_short; __asm__ volatile("":::"memory"); r = core(u, v); __asm__ volatile("":::"memory");
  if (umul_short != before) { h = (pc >> 2) & 255; while (attr_pc[h] && attr_pc[h] != pc) h = (h + 1) & 255; attr_pc[h] = pc; attr_n[h] += umul_short - before; }
  return r;
}
