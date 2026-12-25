/* Musashi (kstenerud/Musashi v4.60) host: runs h.bin on an MC68000 model with the manual's MULU/MULS timing
   (38+2n, n = ones in the 16-bit source; MULS: 38+2n, n = 01/10 transitions). Reports cycles inside the window
   the harness marks (DONE=1..2), and how many of those are the operand-dependent multiply cycles. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "m68k.h"
extern unsigned long long m68k_mul_var, m68k_mul_count; extern int m68k_mul_flat;
static unsigned char mem[1<<24];
static unsigned long long acc, w0, w1, v0, v1, c0, c1; static int done;
static unsigned long long now(void){ return acc + m68k_cycles_run(); }
unsigned int m68k_read_memory_8(unsigned int a){ return mem[a&0xffffff]; }
unsigned int m68k_read_memory_16(unsigned int a){ a&=0xffffff; return (mem[a]<<8)|mem[a+1]; }
unsigned int m68k_read_memory_32(unsigned int a){ return (m68k_read_memory_16(a)<<16)|m68k_read_memory_16(a+2); }
unsigned int m68k_read_disassembler_16(unsigned int a){ return m68k_read_memory_16(a); }
unsigned int m68k_read_disassembler_32(unsigned int a){ return m68k_read_memory_32(a); }
static void ctl(unsigned int a, unsigned int v){ if((a&0xffffff)==0xEFFF00){ if(v==1){w0=now();v0=m68k_mul_var;c0=m68k_mul_count;} else if(v==2){w1=now();v1=m68k_mul_var;c1=m68k_mul_count;} else {done=v; m68k_end_timeslice();} } }
void m68k_write_memory_8(unsigned int a, unsigned int v){ mem[a&0xffffff]=v; }
void m68k_write_memory_16(unsigned int a, unsigned int v){ a&=0xffffff; mem[a]=v>>8; mem[a+1]=v; }
void m68k_write_memory_32(unsigned int a, unsigned int v){ if((a&0xffffff)==0xEFFF00){ctl(a,v);return;} m68k_write_memory_16(a,v>>16); m68k_write_memory_16(a+2,v); }
static int hx(int c){ return c<='9'?c-'0':(c|32)-'a'+10; }
int main(int argc, char **argv){
  /* usage: run68k h.bin flat(0|1)  ; stdin lines: op hexa hexb */
  FILE *f=fopen(argv[1],"rb"); size_t n=fread(mem,1,sizeof mem,f); fclose(f); (void)n;
  static unsigned char img[1<<24]; memcpy(img,mem,sizeof mem);
  m68k_mul_flat = argc>2 ? atoi(argv[2]) : 0;
  char line[1024];
  m68k_init(); m68k_set_cpu_type(M68K_CPU_TYPE_68000);
  while(fgets(line,sizeof line,stdin)){
    char op; char A[200]={0},B[200]={0}; if(sscanf(line," %c %199s %199s",&op,A,B)<2) continue; if(!B[0]) strcpy(B,A);
    memcpy(mem,img,sizeof mem); acc=0; done=0; w0=w1=v0=v1=c0=c1=0;
    mem[0xE00000]=op; for(int i=0;i<66;i++){ mem[0xE00001+i]=hx(A[2*i])*16+hx(A[2*i+1]); mem[0xE00001+66+i]=hx(B[2*i])*16+hx(B[2*i+1]); }
    m68k_pulse_reset();
    while(!done){ acc += m68k_execute(1000000); if(acc>200000000000ULL){ done=99; } }
    printf("%c a=%.16s.. cycles=%llu mul_var=%llu muls=%llu rest=%llu status=%d out=", op, A, w1-w0, v1-v0, c1-c0, (w1-w0)-(v1-v0), done);
    for(int i=0;i<(op=='g'?133:66);i++) printf("%02x", mem[0xE00400+i]); printf("\n"); fflush(stdout);
  }
  return 0;
}
