#include <stddef.h>
void *memcpy(void *d, const void *s, size_t n){unsigned char*a=d;const unsigned char*b=s;while(n--)*a++=*b++;return d;}
void *memset(void *d, int c, size_t n){unsigned char*a=d;while(n--)*a++=(unsigned char)c;return d;}
extern int schnorr448_sign(), schnorr448_verify(), schnorr448_bip32_master_from_seed(), schnorr448_bip32_xpub_from_xprv(),
 schnorr448_bip32_derive_xprv(), schnorr448_bip32_derive_xpub(), schnorr448_bip32_derive_xpub_tweak(), schnorr448_musig2_key_sort(),
 schnorr448_musig2_key_agg(), schnorr448_musig2_apply_tweak(), schnorr448_musig2_nonce_gen(), schnorr448_musig2_counter_nonce_gen(),
 schnorr448_musig2_nonce_agg(), schnorr448_musig2_session_init(), schnorr448_musig2_partial_sign(), schnorr448_musig2_partial_verify(),
 schnorr448_musig2_partial_sig_agg(), schnorr448_musig2_deterministic_sign();
void *volatile keep[] = {schnorr448_sign, schnorr448_verify, schnorr448_bip32_master_from_seed, schnorr448_bip32_xpub_from_xprv,
 schnorr448_bip32_derive_xprv, schnorr448_bip32_derive_xpub, schnorr448_bip32_derive_xpub_tweak, schnorr448_musig2_key_sort,
 schnorr448_musig2_key_agg, schnorr448_musig2_apply_tweak, schnorr448_musig2_nonce_gen, schnorr448_musig2_counter_nonce_gen,
 schnorr448_musig2_nonce_agg, schnorr448_musig2_session_init, schnorr448_musig2_partial_sign, schnorr448_musig2_partial_verify,
 schnorr448_musig2_partial_sig_agg, schnorr448_musig2_deterministic_sign};
void _start(void){ unsigned s=0; for(int i=0;i<18;i++) s+=(unsigned)(size_t)keep[i]; ((volatile unsigned*)0x20000000)[0]=s; ((int(*)(void))keep[0])(); for(;;){} }
