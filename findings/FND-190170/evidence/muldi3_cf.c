/* libgcc __muldi3 as GCC 13.3 builds it for ColdFire: types from libgcc/libgcc2.h (32-bit words, big-endian),
   umul_ppmm from include/longlong.h (the __mcoldfire__ branch, lines 674-707), body copied from libgcc/libgcc2.c:526-538. */
typedef int SItype __attribute__ ((mode (SI)));
typedef unsigned int USItype __attribute__ ((mode (SI)));
typedef int DItype __attribute__ ((mode (DI)));
typedef unsigned int UDItype __attribute__ ((mode (DI)));
typedef unsigned int UHItype __attribute__ ((mode (HI)));
typedef unsigned int UQItype __attribute__ ((mode (QI)));
#define attribute_hidden
#define W_TYPE_SIZE 32
#define Wtype SItype
#define UWtype USItype
#define HWtype SItype
#define UHWtype UHItype
#define DWtype DItype
#define UDWtype UDItype
struct DWstruct {Wtype high, low;};
typedef union { struct DWstruct s; DWtype ll; } DWunion;
#include "../gccsrc/longlong.h"
DWtype
__muldi3 (DWtype u, DWtype v)
{
  const DWunion uu = {.ll = u};
  const DWunion vv = {.ll = v};
  DWunion w = {.ll = __umulsidi3 (uu.s.low, vv.s.low)};

  w.s.high += ((UWtype) uu.s.low * (UWtype) vv.s.high
	       + (UWtype) uu.s.high * (UWtype) vv.s.low);

  return w.ll;
}
