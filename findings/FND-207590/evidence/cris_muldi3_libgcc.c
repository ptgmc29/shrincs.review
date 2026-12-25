/* libgcc2.c L_muldi3 (GCC 13.3.0 libgcc/libgcc2.c:526-538) with the libgcc2.h types and include/longlong.h,
   compiled with the cris-elf cc1: for __CRIS_arch_version < 10 longlong.h:327-329 makes __umulsidi3 the
   external asm routine (libgcc/config/cris/umulsidi3.S, added by t-elfmulti LIB2ADD_ST). */
typedef unsigned int UQItype __attribute__ ((mode (QI)));
#define attribute_hidden
typedef int SItype __attribute__ ((mode (SI)));
typedef unsigned int USItype __attribute__ ((mode (SI)));
typedef int DItype __attribute__ ((mode (DI)));
typedef unsigned int UDItype __attribute__ ((mode (DI)));
#define W_TYPE_SIZE 32
#define UWtype USItype
#define UHWtype USItype
#define UDWtype UDItype
#include "longlong.h"
typedef SItype Wtype; typedef DItype DWtype;
struct DWstruct { Wtype low, high; };   /* CRIS is little-endian */
typedef union { struct DWstruct s; DWtype ll; } DWunion;
DWtype __muldi3 (DWtype u, DWtype v)
{
  const DWunion uu = {.ll = u};
  const DWunion vv = {.ll = v};
  DWunion w = {.ll = __umulsidi3 (uu.s.low, vv.s.low)};
  w.s.high += ((UWtype) uu.s.low * (UWtype) vv.s.high
	       + (UWtype) uu.s.high * (UWtype) vv.s.low);
  return w.ll;
}
