/* openE902 multiplier latency microbenchmark: cycles of one mul/mulhu vs rs2 value */
#define OUT (*(volatile unsigned int *)0x6000fff8)
static void putc_(char c){ OUT = (unsigned char)c; }
static void puthex(unsigned int v){ int i; for(i=28;i>=0;i-=4) putc_("0123456789abcdef"[(v>>i)&15]); }
static unsigned int rd_cyc(void){ unsigned int c; __asm__ volatile("csrr %0, mcycle":"=r"(c)); return c; }
static const unsigned int vals[] = {0u,1u,2u,3u,0xfu,0x10u,0xffu,0x100u,0xffffu,0x10000u,0x1ffffffu,0x2000000u,0x7fffffffu,0x80000000u,0xffffffffu,0x12345678u, 0x00000400u, 0x01000000u, 0xfffffffeu, 0xffff0000u, 0xc0000000u};
int main(void){
  unsigned int i, a = A_VAL, r, c0, c1, c2, base;
  /* empty timing baseline */
  c0 = rd_cyc(); c1 = rd_cyc(); base = c1 - c0;
  putc_('B'); puthex(base); putc_('\n');
  for (i = 0; i < sizeof(vals)/sizeof(vals[0]); i++) {
    unsigned int b = vals[i];
    __asm__ volatile("csrr %0, mcycle\n\tmul %1, %3, %4\n\tcsrr %2, mcycle" : "=&r"(c0), "=&r"(r), "=&r"(c1) : "r"(a), "r"(b));
    putc_('L'); puthex(b); putc_(' '); puthex(c1 - c0); putc_(' ');
    __asm__ volatile("csrr %0, mcycle\n\tmulhu %1, %3, %4\n\tcsrr %2, mcycle" : "=&r"(c0), "=&r"(r), "=&r"(c1) : "r"(a), "r"(b));
    puthex(c1 - c0); putc_(' ');
    /* swapped operand: rs1 = b, rs2 = a */
    __asm__ volatile("csrr %0, mcycle\n\tmul %1, %4, %3\n\tcsrr %2, mcycle" : "=&r"(c0), "=&r"(r), "=&r"(c1) : "r"(a), "r"(b));
    puthex(c1 - c0); putc_(' ');
    __asm__ volatile("csrr %0, mcycle\n\tmulh %1, %3, %4\n\tcsrr %2, mcycle" : "=&r"(c0), "=&r"(r), "=&r"(c2) : "r"(a), "r"(b));
    puthex(c2 - c0); putc_('\n');
  }
  return 0;
}
