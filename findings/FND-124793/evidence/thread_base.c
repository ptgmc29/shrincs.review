/* thread_base.c - what an "empty thread job" baseline measures. Written for this record; no library code.
 * A thread runs on a painted stack this program allocated. The job records the address of its own frame.
 * After the join the lowest changed byte is found. If thread start-up or exit code runs deeper than the frame
 * the job starts in, subtracting the empty-job depth from a real job's depth takes off too much. */
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#define STACK_BYTES (512 * 1024)
static unsigned char *stk; static volatile size_t entry_depth;
static void *job_empty(void *a) { (void)a; entry_depth = (size_t)((stk + STACK_BYTES) - (unsigned char *)__builtin_frame_address(0)); return NULL; }
int main(void) {
    pthread_attr_t at; pthread_t th; size_t i;
    if (posix_memalign((void **)&stk, 4096, STACK_BYTES) != 0) return 1;
    for (i = 0; i < STACK_BYTES; i++) stk[i] = (unsigned char)(0xA5 ^ (i * 7));
    pthread_attr_init(&at); if (pthread_attr_setstack(&at, stk, STACK_BYTES) != 0) return 1;
    if (pthread_create(&th, &at, job_empty, NULL) != 0) return 1;
    pthread_join(th, NULL);
    for (i = 0; i < STACK_BYTES; i++) if (stk[i] != (unsigned char)(0xA5 ^ (i * 7))) break;
    printf("pointer size %u: frame of the empty job starts %lu bytes below the top of the thread stack; deepest byte changed by the whole thread: %lu; difference %lu\n",
           (unsigned)sizeof(void *), (unsigned long)entry_depth, (unsigned long)(STACK_BYTES - i), (unsigned long)(STACK_BYTES - i - entry_depth));
    return 0;
}
