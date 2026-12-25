/* libgcc2.c __muldi3 (GCC 13 libgcc/libgcc2.c:526-538) built with GCC's own include/longlong.h for an MC68000
   (non-68020, non-ColdFire umul_ppmm, longlong.h:708-745). m68k-*-elf uses t-floatlib (no _muldi3 in LIB1ASMFUNCS),
   so this generic C routine is what an m68000 multilib links. */
typedef int SItype __attribute__((mode(SI)));
typedef unsigned int USItype __attribute__((mode(SI)));
typedef int DItype __attribute__((mode(DI)));
typedef unsigned int UDItype __attribute__((mode(DI)));
typedef unsigned int UHItype __attribute__((mode(HI)));
typedef unsigned int UQItype __attribute__((mode(QI)));
#define attribute_hidden
#define W_TYPE_SIZE 32
#define Wtype SItype
#define UWtype USItype
#define HWtype SItype
#define UHWtype USItype
#define DWtype DItype
#define UDWtype UDItype
#include "longlong.h"
struct DWstruct { Wtype high, low; };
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
