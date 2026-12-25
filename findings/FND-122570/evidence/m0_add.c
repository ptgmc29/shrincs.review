/* m0_add.c - own bare-metal harness for a Cortex-M0 (qemu-system-arm -M microbit). Calls
 * p521_scalar_add(d, offset, k) NCALLS times; k comes from the same generator as subb_paths.c and offset is
 * the scalar offset of a context that was never randomised (the constant printed by subb_paths.c). Each
 * call is bracketed by mark()/mark_end(). No output; the program ends with a semihosting exit. */
#include "secp521r1.c"
#ifndef NCALLS
#define NCALLS 200
#endif
static volatile int mark_sink;
__attribute__((noinline)) void mark(int n) { mark_sink = n; }
__attribute__((noinline)) void mark_end(void) { mark_sink = -1; }
__attribute__((noinline)) static void one_add(p521_scalar *d, const p521_scalar *off, const p521_scalar *k) {
    mark(1); p521_scalar_add(d, off, k); mark_end();
}
static const unsigned char OFFSET[66] = { 0x01,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x01,0x68,0xc7,0x21,0x62,0xd2,0x13,0xb2,0x30,0x55,0xcc,0xe5,0xae,0x66,0xb9,0x1b,0x5e,0xd9,0x30,0x68,0x76,0xb9,0xdd,0xbc,0x38,0x28,0x81,0xca,0x13,0xea,0xfa,0x83,0x2f,0xc3 };
static void sh_exit(void) {
    static const unsigned int blk[2] = { 0x20026u, 0u };   /* ADP_Stopped_ApplicationExit, status 0 */
    register unsigned int r0 __asm__("r0") = 0x18u;        /* SYS_EXIT */
    register const unsigned int *r1 __asm__("r1") = blk;
    __asm__ volatile ("bkpt 0xab" : : "r"(r0), "r"(r1));
    for (;;) { }
}
int main(void) {
    p521_scalar off, k, d;
    unsigned char b[66];
    uint64_t lcg = 0x243f6a8885a308d3ULL;
    int ov, i, j;
    p521_scalar_set_b66(&off, OFFSET, &ov);
    for (i = 0; i < NCALLS; i++) {
        for (j = 0; j < 66; j++) { lcg = lcg * 6364136223846793005ULL + 1442695040888963407ULL; b[j] = (unsigned char)(lcg >> 56); }
        b[0] &= 1;
        p521_scalar_set_b66(&k, b, &ov);
        one_add(&d, &off, &k);
    }
    sh_exit();
    return 0;
}
/* ---- minimal start-up for the micro:bit memory map (flash at 0, 16 KiB RAM at 0x20000000) ---- */
extern unsigned int _sidata, _sdata, _edata, _sbss, _ebss, _estack;
void Reset_Handler(void) {
    unsigned int *s = &_sidata, *d = &_sdata;
    while (d < &_edata) *d++ = *s++;
    for (d = &_sbss; d < &_ebss; ) *d++ = 0;
    main();
    for (;;) { }
}
void Default_Handler(void) { for (;;) { } }
__attribute__((section(".isr_vector"), used)) static void (*const vectors[16])(void) = {
    (void (*)(void))&_estack, Reset_Handler, Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler };
