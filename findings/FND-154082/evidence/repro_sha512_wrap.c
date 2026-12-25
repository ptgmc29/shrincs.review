#include <stdio.h>
#include <stdint.h>
#include <string.h>

/* Verbatim line 94-110 arithmetic of p521_sha512_write (p521/src/sha512_impl.h)
 * modeled with 32-bit size_t (ILP32 targets). */
static void check_wrap(uint32_t bufsize_init, uint32_t len_in) {
    uint32_t bufsize = bufsize_init & 127U;
    uint32_t len = len_in;
    int flushed_buf = 0;
    uint32_t sum = (uint32_t)(bufsize + len);

    printf("bufsize=%u len=0x%08x (SIZE_MAX-%u): (bufsize+len) mod 2^32 = %u (< 128? %s)\n",
           bufsize, len, UINT32_MAX - len, sum, sum < 128U ? "YES - SKIPPED!" : "no");

    if (bufsize > 0 && (uint32_t)(bufsize + len) >= 128U) {
        uint32_t fill = 128U - bufsize;
        flushed_buf = 1;
        len -= fill;
        bufsize = 0;
    }
    {
        uint32_t full_blocks = len / 128U;
        len = len % 128U;
        printf("  flushed_buf=%d, direct_blocks=%u, trailing_len=%u, final write=[buf+%u .. buf+%u) (buf size=128 -> OOB=%d bytes)\n",
               flushed_buf, full_blocks, len, bufsize, bufsize + len,
               (int)(bufsize + len) - 128);
    }
}

int main(void) {
    check_wrap(100, UINT32_MAX - 69); /* 30-byte OOB */
    check_wrap(127, UINT32_MAX);      /* 126-byte OOB (maximum) */
    check_wrap(1,   UINT32_MAX);      /* 0-byte OOB, buffered byte hashed out of order */
    return 0;
}
