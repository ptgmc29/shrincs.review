/* Control for the finding: fastp_store_bypass as in code/small/c/cpu.c L71, plus a read-back of the thread's state,
 * so that the call fails unless the kernel offers per-thread control (bit 1) and now reports the requested state
 * (2 | 1 = 3 allowed, 4 | 1 = 5 disabled). Linked in place of the pinned cpu.c. */
#include <sys/prctl.h>
int fastp_store_bypass(int allowed) {
  if (prctl(53, 0ul, allowed ? 2ul : 4ul, 0ul, 0ul) != 0) return 1;
  long s = prctl(52, 0ul, 0ul, 0ul, 0ul);
  return s != (allowed ? 3 : 5);
}
