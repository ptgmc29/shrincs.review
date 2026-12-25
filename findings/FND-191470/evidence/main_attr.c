extern unsigned char g_in1[66], g_in2[66], g_out[66];
extern unsigned umul_calls, umul_short; extern unsigned attr_pc[256], attr_n[256];
void run_fe_inv(void); void run_fe_mul(void); void run_scalar_mul(void); void run_scalar_inv(void); void run_ecmult_gen(void);
static long sys3(long n,long a,long b,long c){register long g1 __asm__("g1")=n; register long o0 __asm__("o0")=a; register long o1 __asm__("o1")=b; register long o2 __asm__("o2")=c;
 __asm__ volatile("ta 0x10":"+r"(o0):"r"(g1),"r"(o1),"r"(o2):"memory","cc"); return o0;}
static int hv(char c){return c<='9'?c-'0':(c|32)-'a'+10;}
static void hex(unsigned char*o,const char*s){int i;for(i=0;i<66;i++)o[i]=(unsigned char)(hv(s[2*i])*16+hv(s[2*i+1]));}
static char buf[400]; static int bl;
static void pc(char c){buf[bl++]=c;} static void pu(unsigned v){char t[12];int n=0;do{t[n++]=(char)('0'+v%10);v/=10;}while(v);while(n)pc(t[--n]);}
static void ps(const char*s){while(*s)pc(*s++);}
int cmain(int argc, char **argv){
  int i; char f; if(argc<4) return 2; hex(g_in1,argv[1]); hex(g_in2,argv[2]); f=argv[3][0];
  umul_calls=0; umul_short=0;
  if(f=='i') run_fe_inv(); else if(f=='m') run_fe_mul(); else if(f=='s') run_scalar_mul(); else if(f=='g') run_ecmult_gen(); else run_scalar_inv();
  ps("umul_calls="); pu(umul_calls); ps(" umul_short="); pu(umul_short); ps(" out=");
  for(i=0;i<66;i++){pc("0123456789abcdef"[g_out[i]>>4]);pc("0123456789abcdef"[g_out[i]&15]);} {int j; for(j=0;j<256;j++) if(attr_n[j]){ps(" @");pu(attr_pc[j]);pc(':');pu(attr_n[j]);}} pc('\n');
  sys3(4,1,(long)buf,bl); return 0;}
