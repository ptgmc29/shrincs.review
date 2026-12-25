/* libgcc2.c __muldi3 (gcc 14.2, libgcc/libgcc2.c L527-538) with libgcc2.h's __umulsidi3 and include/longlong.h umul_ppmm (sparc v7 mulscc version). */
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
DWtype __muldi3 (DWtype u, DWtype v)
{
  const DWunion uu = {.ll = u};
  const DWunion vv = {.ll = v};
  DWunion w = {.ll = __umulsidi3 (uu.s.low, vv.s.low)};
  w.s.high += ((UWtype) uu.s.low * (UWtype) vv.s.high
	       + (UWtype) uu.s.high * (UWtype) vv.s.low);
  return w.ll;
}
