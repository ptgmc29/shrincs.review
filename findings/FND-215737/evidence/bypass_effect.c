/* Does a successful fastp_store_bypass(0) (code/small/c/cpu.c L71) change what the kernel reports for this thread?
 * Prints PR_GET_SPECULATION_CTRL(PR_SPEC_STORE_BYPASS) before and after each call, and the kernel's own view. */
#include "../pin/code/small/c/fastp.h"
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
static long get(void) { return prctl(52, 0ul, 0ul, 0ul, 0ul); }
static void status(void) {
  FILE *f = fopen("/proc/self/status", "r"); char line[256];
  while (f && fgets(line, sizeof line, f)) if (!strncmp(line, "Speculation_Store_Bypass", 24)) fputs(line, stdout);
  if (f) fclose(f);
}
int main(void) {
  printf("before: get = %ld\n", get()); status();
  int r = fastp_store_bypass(0);
  printf("fastp_store_bypass(0) returned %d (0 = success); after: get = %ld\n", r, get()); status();
  r = fastp_store_bypass(1);
  printf("fastp_store_bypass(1) returned %d; after: get = %ld\n", r, get()); status();
  return 0;
}
