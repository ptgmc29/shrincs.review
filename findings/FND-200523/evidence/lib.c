/* L6: time pinned libsecp521r1 field mul, field inverse and scalar inverse on the openE902 RTL (rv32emc). */
#include <stddef.h>
#include <string.h>
#include "assumptions.h"
#include "util.h"
#include "field_impl.h"
#include "scalar_impl.h"
#define OUT (*(volatile unsigned int *)0x6000fff8)
static void putc_(char c){ OUT = (unsigned char)c; }
static void puthex(unsigned int v){ int i; for(i=28;i>=0;i-=4) putc_("0123456789abcdef"[(v>>i)&15]); }
static unsigned int rd_cyc(void){ unsigned int c; __asm__ volatile("csrr %0, mcycle":"=r"(c)); return c; }
void *memset(void *d, int c, size_t n){ unsigned char *p=d; while(n--) *p++=(unsigned char)c; return d; }
void *memcpy(void *d, const void *s, size_t n){ unsigned char *p=d; const unsigned char *q=s; while(n--) *p++=*q++; return d; }
int memcmp(const void *a, const void *b, size_t n){ const unsigned char *p=a,*q=b; for(;n;n--,p++,q++) if(*p!=*q) return *p-*q; return 0; }
static unsigned int rs = 0x12345678u;
static unsigned int rnd(void){ rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
static void rnd66(unsigned char *b, int mode){ int i; for(i=0;i<66;i++) b[i]=(unsigned char)rnd(); b[0]&=1;
  if(mode==1){ for(i=0;i<66;i++) b[i] &= 0x11; }        /* sparse limbs: short multiplier operands */
  if(mode==2){ for(i=1;i<66;i++) b[i] |= 0xee; b[0]=1; } /* dense limbs */
}
int main(void){
#ifndef PART
#define PART 1
#endif
  int k; unsigned int c0, c1; p521_fe a, b, r; p521_scalar s, si; unsigned char buf[66]; int of;
  rnd66(buf,0); p521_fe_set_bytes_mod(&b, buf);
#if PART==1
  for (k = 0; k < 9; k++) {
    rnd66(buf, k % 3); p521_fe_set_bytes_mod(&a, buf);
    c0 = rd_cyc(); p521_fe_mul(&r, &b, &a); c1 = rd_cyc();
    putc_('M'); puthex((unsigned)k); putc_(' '); puthex(c1 - c0); putc_(' '); puthex(r.n[0]); putc_(' ');
    c0 = rd_cyc(); p521_fe_sqr(&r, &a); c1 = rd_cyc();
    puthex(c1 - c0); putc_(' '); puthex(r.n[0]); putc_('\n');
  }
#endif
#if PART==2
  for (k = 0; k < 3; k++) {
    rnd66(buf, k % 3); p521_fe_set_bytes_mod(&a, buf);
    c0 = rd_cyc(); p521_fe_inv(&r, &a); c1 = rd_cyc();
    putc_('I'); puthex((unsigned)k); putc_(' '); puthex(c1 - c0); putc_(' '); puthex(r.n[0]); putc_('\n');
  }
#endif
#if PART==3
  for (k = 0; k < 3; k++) {
    rnd66(buf, k % 3); p521_scalar_set_b66(&s, buf, &of);
    c0 = rd_cyc(); p521_scalar_inverse(&si, &s); c1 = rd_cyc();
    putc_('S'); puthex((unsigned)k); putc_(' '); puthex(c1 - c0); putc_(' '); puthex((unsigned)si.d[0]); putc_('\n');
  }
#endif
  return 0;
}
