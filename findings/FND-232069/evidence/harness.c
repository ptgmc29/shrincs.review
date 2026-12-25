#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <schnorr.h>

extern volatile uint64_t g_calls, g_signed_steps, g_unsigned_steps;
extern volatile int g_counting;
static volatile uint8_t g_sink = 0;

__attribute__((noinline)) static void call_order_mul_add(uint8_t *out, const uint8_t *r, const uint8_t *c, const uint8_t *a) {
    __asm__ volatile("" : : "r"(r), "r"(c), "r"(a) : "memory");
    order_multiply_add(out, r, c, a);
    __asm__ volatile("" : : "r"(out) : "memory");
}

static uint64_t xorshift64(uint64_t *st) {
    uint64_t x = *st;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    return *st = x;
}

static void fill_bytes(uint64_t *st, uint8_t *buf, size_t n) {
    for (size_t i = 0; i < n; i++) buf[i] = (uint8_t)xorshift64(st);
}

static void report_stats(const char *label, int N, uint64_t *calls, uint64_t *ssteps, uint64_t *usteps) {
    uint64_t cmin = calls[0], cmax = calls[0];
    uint64_t smin = ssteps[0], smax = ssteps[0];
    uint64_t umin = usteps[0], umax = usteps[0];
    double ssum = 0, usum = 0;
    for (int i = 0; i < N; i++) {
        if (calls[i] < cmin) cmin = calls[i];
        if (calls[i] > cmax) cmax = calls[i];
        if (ssteps[i] < smin) smin = ssteps[i];
        if (ssteps[i] > smax) smax = ssteps[i];
        if (usteps[i] < umin) umin = usteps[i];
        if (usteps[i] > umax) umax = usteps[i];
        ssum += (double)ssteps[i];
        usum += (double)usteps[i];
    }
    double smean = ssum / N, umean = usum / N;
    double svar = 0, uvar = 0;
    for (int i = 0; i < N; i++) {
        double ds = (double)ssteps[i] - smean;
        double du = (double)usteps[i] - umean;
        svar += ds * ds; uvar += du * du;
    }
    printf("%-28s N=%d calls=%llu..%llu signed_steps=%llu..%llu (spread=%llu sd=%.1f) unsigned_steps=%llu..%llu (spread=%llu sd=%.1f)\n",
           label, N,
           (unsigned long long)cmin, (unsigned long long)cmax,
           (unsigned long long)smin, (unsigned long long)smax, (unsigned long long)(smax - smin), sqrt(svar / N),
           (unsigned long long)umin, (unsigned long long)umax, (unsigned long long)(umax - umin), sqrt(uvar / N));
}

int main(void) {
    enum { N = 64 };
    static schnorr s;
    static fastp_work w;
    static fastp_curve c384;
    if (schnorr_init(&s, &w, 0) != 0) return 1;
    if (fastp_init(&c384, &w, 384, 0) != 0) return 1;

    uint64_t rng = 0x20261224a9d52cd5ULL;
    uint64_t calls[N], ssteps[N], usteps[N];
    schnorr_key keys[N];
    uint8_t sigs[N][133];
    int verified = 0;

    /* 1. P-521 schnorr_keygen (64 random seeds) */
    for (int i = 0; i < N; i++) {
        uint8_t seed[66];
        fill_bytes(&rng, seed, 66);
        g_calls = g_signed_steps = g_unsigned_steps = 0;
        g_counting = 1; __asm__ volatile("" ::: "memory");
        int rc = schnorr_keygen(&s, &w, &keys[i], seed);
        __asm__ volatile("" ::: "memory"); g_counting = 0;
        if (rc != 0) return 2;
        calls[i] = g_calls; ssteps[i] = g_signed_steps; usteps[i] = g_unsigned_steps;
        if (i == 0) {
            schnorr_key k2;
            g_calls = g_signed_steps = g_unsigned_steps = 0;
            g_counting = 1; __asm__ volatile("" ::: "memory");
            schnorr_keygen(&s, &w, &k2, seed);
            __asm__ volatile("" ::: "memory"); g_counting = 0;
            printf("REPEAT_KEYGEN_DELTA calls=%lld signed=%lld unsigned=%lld pk_match=%d\n",
                   (long long)(g_calls - calls[0]), (long long)(g_signed_steps - ssteps[0]),
                   (long long)(g_unsigned_steps - usteps[0]), memcmp(keys[0].pk, k2.pk, 67) == 0);
            printf("KEY0_PK=");
            for (int b = 0; b < 67; b++) printf("%02x", keys[0].pk[b]);
            printf("\n");
        }
    }
    report_stats("p521_schnorr_keygen", N, calls, ssteps, usteps);

    /* 2. P-521 schnorr_sign (fixed ctx & msg, 64 secret keys) */
    const uint8_t msg[32] = "sparc64-ultrasparc-mulx-testmsg";
    for (int i = 0; i < N; i++) {
        g_calls = g_signed_steps = g_unsigned_steps = 0;
        g_counting = 1; __asm__ volatile("" ::: "memory");
        int rc = schnorr_sign(&s, &w, sigs[i], &keys[i], (const uint8_t *)"ctx", 3, msg, 31);
        __asm__ volatile("" ::: "memory"); g_counting = 0;
        if (rc != 0) return 3;
        calls[i] = g_calls; ssteps[i] = g_signed_steps; usteps[i] = g_unsigned_steps;
        if (schnorr_verify(&s, &w, sigs[i], keys[i].pk, (const uint8_t *)"ctx", 3, msg, 31) == 0) verified++;
        if (i == 0) {
            uint8_t sig2[133];
            g_calls = g_signed_steps = g_unsigned_steps = 0;
            g_counting = 1; __asm__ volatile("" ::: "memory");
            schnorr_sign(&s, &w, sig2, &keys[0], (const uint8_t *)"ctx", 3, msg, 31);
            __asm__ volatile("" ::: "memory"); g_counting = 0;
            printf("REPEAT_SIGN_DELTA calls=%lld signed=%lld unsigned=%lld sig_match=%d\n",
                   (long long)(g_calls - calls[0]), (long long)(g_signed_steps - ssteps[0]),
                   (long long)(g_unsigned_steps - usteps[0]), memcmp(sigs[0], sig2, 133) == 0);
            printf("SIG0=");
            for (int b = 0; b < 133; b++) printf("%02x", sigs[0][b]);
            printf("\n");
        }
    }
    report_stats("p521_schnorr_sign", N, calls, ssteps, usteps);
    printf("SCHNORR_VERIFIED=%d/%d\n", verified, N);

    /* 3a. order_multiply_add with FIXED public c AND FIXED r, varying ONLY secret key a */
    uint8_t fixed_c[66], fixed_r[66];
    fill_bytes(&rng, fixed_c, 66); fixed_c[0] &= 1;
    fill_bytes(&rng, fixed_r, 66); fixed_r[0] &= 1;
    for (int i = 0; i < N; i++) {
        uint8_t a[66], out[66];
        fill_bytes(&rng, a, 66); a[0] &= 1;
        g_calls = g_signed_steps = g_unsigned_steps = 0;
        g_counting = 1; __asm__ volatile("" ::: "memory");
        call_order_mul_add(out, fixed_r, fixed_c, a);
        __asm__ volatile("" ::: "memory"); g_counting = 0;
        g_sink ^= out[0] ^ out[65];
        calls[i] = g_calls; ssteps[i] = g_signed_steps; usteps[i] = g_unsigned_steps;
    }
    report_stats("order_mul_add_fixed_cr", N, calls, ssteps, usteps);

    /* 3b. order_multiply_add with FIXED public c, varying secret (r, a) */
    for (int i = 0; i < N; i++) {
        uint8_t r[66], a[66], out[66];
        fill_bytes(&rng, r, 66); r[0] &= 1;
        fill_bytes(&rng, a, 66); a[0] &= 1;
        g_calls = g_signed_steps = g_unsigned_steps = 0;
        g_counting = 1; __asm__ volatile("" ::: "memory");
        call_order_mul_add(out, r, fixed_c, a);
        __asm__ volatile("" ::: "memory"); g_counting = 0;
        g_sink ^= out[0] ^ out[65];
        calls[i] = g_calls; ssteps[i] = g_signed_steps; usteps[i] = g_unsigned_steps;
    }
    report_stats("order_mul_add_fixed_c", N, calls, ssteps, usteps);

    /* 4. P-384 fastp_public_key (p384.c + modulus.c) */
    for (int i = 0; i < N; i++) {
        uint8_t sk[48], xy[96];
        fill_bytes(&rng, sk, 48);
        sk[0] &= 0x7f; sk[47] |= 1;
        g_calls = g_signed_steps = g_unsigned_steps = 0;
        g_counting = 1; __asm__ volatile("" ::: "memory");
        int rc = fastp_public_key(&c384, &w, xy, sk);
        __asm__ volatile("" ::: "memory"); g_counting = 0;
        if (rc != 0) return 4;
        calls[i] = g_calls; ssteps[i] = g_signed_steps; usteps[i] = g_unsigned_steps;
    }
    report_stats("p384_fastp_pubkey", N, calls, ssteps, usteps);
    printf("SINK=%u\n", (unsigned)g_sink);
    return 0;
}
