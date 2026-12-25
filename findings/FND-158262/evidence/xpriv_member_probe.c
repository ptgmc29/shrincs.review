/* Probe: read xpriv.data[16..79] using only the pinned public header. */
#include <stdio.h>
#include <string.h>
#include "secp521r1_hd.h"
int main(void) {
    secp521r1_hd_xpriv x;
    unsigned char out[64];
    size_t i;
    memset(&x, 0, sizeof(x));
    for (i = 0; i < 146; i++) x.data[i] = (unsigned char)i;
    for (i = 0; i < 64; i++) out[i] = x.data[16 + i];
    printf("sizeof(xpriv)=%zu first=%u last=%u\n", sizeof(x), (unsigned)out[0], (unsigned)out[63]);
    return 0;
}
