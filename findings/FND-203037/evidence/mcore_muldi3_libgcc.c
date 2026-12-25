/* libgcc2.c L_muldi3 for mcore (32-bit word), with the generic umul_ppmm from GCC 13.3 include/longlong.h
   (longlong.h has no __mcore__ section; libgcc/config/mcore/t-mcore LIB1ASMFUNCS = _divsi3 _udivsi3 _modsi3 _umodsi3 only). */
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
#define UHWtype USItype
#define DWtype DItype
#define UDWtype UDItype
struct DWstruct {Wtype high, low;};
typedef union { struct DWstruct s; DWtype ll; } DWunion;
#include "longlong.h"
DWtype __muldi3 (DWtype u, DWtype v)
{
  const DWunion uu = {.ll = u};
  const DWunion vv = {.ll = v};
  DWunion w = {.ll = __umulsidi3 (uu.s.low, vv.s.low)};
  w.s.high += ((UWtype) uu.s.low * (UWtype) vv.s.high
	       + (UWtype) uu.s.high * (UWtype) vv.s.low);
  return w.ll;
}
