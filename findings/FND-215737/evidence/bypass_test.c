/* Port of the pinned Rust test `bypass` (code/small/rust/src/tests.rs L496-512) to the pinned C call
 * fastp_store_bypass (code/small/c/cpu.c L71). prctl 52 gets the state, 53 sets it; bits: 1 by thread, 2 on, 4 off,
 * 8 off for good. Prints each step and exits non-zero on a failed assertion. */
#include "../pin/code/small/c/fastp.h"
#include <stdio.h>
#include <sys/prctl.h>
static long get(void) { return prctl(52, 0ul, 0ul, 0ul, 0ul); }
int main(void) {
  long s = get();
  printf("initial PR_GET_SPECULATION_CTRL(store bypass) = %ld\n", s);
  if (s < 0 || (s & 1) == 0) {
    int r = fastp_store_bypass(0);
    printf("kernel leaves no per-thread choice: fastp_store_bypass(0) = %d (want 1, an error)\n", r);
    return r == 1 ? 0 : 1;
  }
  int r0 = fastp_store_bypass(0); long s0 = get();
  printf("fastp_store_bypass(0) = %d, state %ld (want 0, 5)\n", r0, s0);
  int r1 = fastp_store_bypass(1); long s1 = get();
  printf("fastp_store_bypass(1) = %d, state %ld (want 0, 3)\n", r1, s1);
  long f = prctl(53, 0ul, 8ul, 0ul, 0ul); int r2 = fastp_store_bypass(1);
  printf("force-disable = %ld, then fastp_store_bypass(1) = %d (want 0, 1)\n", f, r2);
  return !(r0 == 0 && s0 == 5 && r1 == 0 && s1 == 3 && f == 0 && r2 == 1);
}
