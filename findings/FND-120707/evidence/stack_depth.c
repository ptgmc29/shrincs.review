/* stack_depth.c - deepest stack use of public libsecp521r1 calls.
 * Each call runs in its own thread on a stack this program allocated and filled with a marker
 * byte pattern; afterwards the lowest changed byte gives the depth. The depth of an empty job
 * (thread start-up only) is measured the same way and subtracted. Written for this record;
 * includes the pinned library source file. Build with -pthread. */
#include "secp521r1.c"
#include <stdio.h>
#include <pthread.h>

#define STACK_BYTES (512 * 1024)
static unsigned char *stk;
static secp521r1_context *ctx;
static unsigned char key[66], key2[66], aux[32], msg[32], sig[132], presig[132], adapted[132], out[66], tweak[66];
static secp521r1_keypair kp, kp2; static secp521r1_pubkey pk, T, pk3;
static int ret;

static void *job_empty(void *a) { (void)a; ret = 1; return NULL; }
static void *job_verify(void *a) { (void)a; ret = secp521r1_schnorrsig_verify(ctx, sig, msg, 32, &pk); return NULL; }
static void *job_sign(void *a) { (void)a; ret = secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, aux); return NULL; }
static void *job_preverify(void *a) { (void)a; ret = secp521r1_adaptor_preverify(ctx, presig, msg, 32, &pk, &T); return NULL; }
static void *job_presign(void *a) { (void)a; ret = secp521r1_adaptor_presign(ctx, presig, msg, 32, &kp, &T, aux); return NULL; }
static void *job_extract(void *a) { (void)a; ret = secp521r1_adaptor_extract(ctx, out, adapted, presig, &T); return NULL; }
static void *job_keypair(void *a) { (void)a; ret = secp521r1_keypair_create(ctx, &kp2, key); return NULL; }
static void *job_kptweak(void *a) { (void)a; kp2 = kp; ret = secp521r1_keypair_tweak_add(ctx, &kp2, tweak); return NULL; }
static void *job_pubcreate(void *a) { (void)a; ret = secp521r1_ec_pubkey_create(ctx, &pk3, key); return NULL; }
static void *job_pubtweakadd(void *a) { (void)a; pk3 = pk; ret = secp521r1_ec_pubkey_tweak_add(ctx, &pk3, tweak); return NULL; }
static void *job_pubtweakmul(void *a) { (void)a; pk3 = pk; ret = secp521r1_ec_pubkey_tweak_mul(ctx, &pk3, tweak); return NULL; }
static void *job_randomize(void *a) { (void)a; ret = secp521r1_context_randomize(ctx, aux); return NULL; }

static size_t depth_of(void *(*fn)(void *)) {
    pthread_attr_t at; pthread_t th; size_t i;
    for (i = 0; i < STACK_BYTES; i++) stk[i] = (unsigned char)(0xA5 ^ (i * 7));
    pthread_attr_init(&at); CHECK(pthread_attr_setstack(&at, stk, STACK_BYTES) == 0);
    CHECK(pthread_create(&th, &at, fn, NULL) == 0); pthread_join(th, NULL); pthread_attr_destroy(&at);
    for (i = 0; i < STACK_BYTES; i++) if (stk[i] != (unsigned char)(0xA5 ^ (i * 7))) break;
    return STACK_BYTES - i;
}
int main(void) {
    static const struct { const char *name; void *(*fn)(void *); } jobs[] = {
        { "secp521r1_schnorrsig_verify", job_verify }, { "secp521r1_schnorrsig_sign", job_sign },
        { "secp521r1_adaptor_preverify", job_preverify }, { "secp521r1_adaptor_presign", job_presign },
        { "secp521r1_adaptor_extract (point given)", job_extract }, { "secp521r1_keypair_create", job_keypair },
        { "secp521r1_keypair_tweak_add", job_kptweak }, { "secp521r1_ec_pubkey_create", job_pubcreate },
        { "secp521r1_ec_pubkey_tweak_add", job_pubtweakadd }, { "secp521r1_ec_pubkey_tweak_mul", job_pubtweakmul },
        { "secp521r1_context_randomize", job_randomize } };
    size_t base, d; unsigned j; int i, r;
    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    CHECK(posix_memalign((void **)&stk, 4096, STACK_BYTES) == 0);
    for (i = 0; i < 66; i++) { key[i] = (unsigned char)(0x3b + i * 29); key2[i] = (unsigned char)(0x51 + i * 17); tweak[i] = (unsigned char)(0x77 + i * 11); }
    key[0] = 0; key2[0] = 1; tweak[0] = 0;
    for (i = 0; i < 32; i++) { aux[i] = (unsigned char)(0xc3 ^ (i * 5)); msg[i] = (unsigned char)(i + 1); }
    r = secp521r1_keypair_create(ctx, &kp, key); CHECK(r);
    r = secp521r1_keypair_pub(ctx, &pk, &kp); CHECK(r);
    r = secp521r1_ec_pubkey_create(ctx, &T, key2); CHECK(r);
    r = secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, aux); CHECK(r);
    r = secp521r1_adaptor_presign(ctx, presig, msg, 32, &kp, &T, aux); CHECK(r);
    r = secp521r1_adaptor_adapt(ctx, adapted, presig, key2); CHECK(r);
    base = depth_of(job_empty);
    printf("pointer size %u, field %s, P521_WINDOW_A %d, ECMULT_WINDOW_SIZE %d, empty job %lu bytes (subtracted below)\n", (unsigned)sizeof(void *),
#ifdef SECP256K1_WIDEMUL_INT128
           "9x58",
#else
           "21x25",
#endif
           WINDOW_A, WINDOW_G, (unsigned long)base);
    for (j = 0; j < sizeof(jobs) / sizeof(jobs[0]); j++) {
        d = depth_of(jobs[j].fn);
        printf("  %-42s %6lu bytes (ret %d)\n", jobs[j].name, (unsigned long)(d - base), ret);
    }
    return 0;
}
