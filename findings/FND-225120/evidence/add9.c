/* Minimal file: the loop of fastp_add (code/small/c/modulus.c lines 13-17 at the pinned commit), alone. */
typedef unsigned __int128 u128;
unsigned long add9(unsigned long *w, const unsigned long *x, const unsigned long *y) {
  u128 c = 0;
#pragma GCC unroll 16
  for (int i = 0; i < 9; i++, c >>= 64) w[i] = (unsigned long)(c += (u128)x[i] + y[i]);
  return (unsigned long)c;
}
