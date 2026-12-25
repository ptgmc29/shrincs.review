/* Helpers only reached on public paths (modinv32_var, schnorr verify); not inside any timing window measured here. */
int __ctzsi2(unsigned int x){int n=0; if(!x) return 32; while(!(x&1)){x>>=1;n++;} return n;}
unsigned long long __udivdi3(unsigned long long n, unsigned long long d){unsigned long long q=0,r=0;int i;for(i=63;i>=0;i--){r=(r<<1)|((n>>i)&1);if(r>=d){r-=d;q|=1ULL<<i;}}return q;}
