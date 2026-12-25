/* shake_residue.c - which 64-bit lanes of a SHAKE256 state stay in unused stack memory
 * after libsecp521r1 functions return.  Written for this record; it includes the pinned
 * library source file and calls it, nothing else.
 *
 * Method: (1) recompute every sponge state the call will pass through and keep its 25 lanes
 * as search values in static memory; (2) fill 192 KiB of unused stack with 0xAA; (3) make
 * the call; (4) copy the same 192 KiB and search it for each lane value.
 * A control stores known words on the stack on purpose and must be found.
 *
 * Build: see run.sh. */
#include "secp521r1.c"
#include <stdio.h>

#define REGION (192 * 1024)
#define MAXS 8
static uint64_t want[MAXS][25];      /* states to look for */
static const char *want_name[MAXS];
static int n_want;
static unsigned char snap[REGION];
static volatile unsigned char *volatile sink;

static void __attribute__((noinline)) poison(void) {
    volatile unsigned char buf[REGION]; size_t i;
    for (i = 0; i < REGION; i++) buf[i] = 0xAA;
    sink = buf;
}
static void __attribute__((noinline)) capture(void) {
    volatile unsigned char buf[REGION]; size_t i;
    sink = buf;
    for (i = 0; i < REGION; i++) snap[i] = buf[i];
}
static void __attribute__((noinline)) control_leak(const uint64_t *w) {
    volatile uint64_t keep[4]; int i;
    for (i = 0; i < 4; i++) keep[i] = w[i];
    sink = (volatile unsigned char *)keep;
}
static int find64(uint64_t v) {
    size_t i;
    for (i = 0; i + 8 <= REGION; i++) if (memcmp(snap + i, &v, 8) == 0) return 1;
    return 0;
}
/* Report, per remembered state, which lanes are present. Returns the number found. */
static int report(const char *label) {
    int s, l, total = 0; size_t i, touched = 0;
    for (i = 0; i < REGION; i++) touched += snap[i] != 0xAA;
    printf("%s  (stack bytes written by the call: %lu)\n", label, (unsigned long)touched);
    for (s = 0; s < n_want; s++) {
        int n = 0; char list[128]; int p = 0;
        for (l = 0; l < 25; l++) if (find64(want[s][l])) { n++; p += sprintf(list + p, "%d ", l); }
        list[p] = 0;
        printf("    %-34s lanes left: %2d of 25%s%s\n", want_name[s], n, n ? "  -> " : "", n ? list : "");
        total += n;
    }
    return total;
}
static void remember(const p521_shake256 *st, const char *name) {
    if (n_want < MAXS) { memcpy(want[n_want], st->s, sizeof(st->s)); want_name[n_want] = name; n_want++; }
}
/* Absorb, remembering the state after each permutation that happens on the way. */
static void absorb(p521_shake256 *st, const unsigned char *d, size_t len) {
    size_t i;
    for (i = 0; i < len; i++) {
        p521_shake256_write(st, d + i, 1);
        if (st->pos == 0) remember(st, "state after a full input block");
    }
}
static void frame(p521_shake256 *st, const unsigned char *d, size_t len) {
    unsigned char lb[8]; secp256k1_write_be64(lb, (uint64_t)len); absorb(st, lb, 8); absorb(st, d, len);
}
/* The states of D(outlen, tag, in1, ...) as documented in shake256.h lines 24-28:
 * states_begin, then frame() once per input, then states_end. */
static p521_shake256 cur;
static void states_begin(const char *tag, size_t outlen) {
    unsigned char ob[8];
    n_want = 0;
    p521_shake256_initialize(&cur);
    frame(&cur, (const unsigned char *)"libp521/v4", 10);
    frame(&cur, (const unsigned char *)"SHAKE256", 8);
    frame(&cur, (const unsigned char *)tag, strlen(tag));
    secp256k1_write_be64(ob, (uint64_t)outlen); absorb(&cur, ob, 8);
}
static void states_end(void) {
    p521_shake256_finalize(&cur);
    remember(&cur, "final state (output is lanes 0..)");
}
static void states_of_tagged(const char *tag, const unsigned char *msg, size_t msglen, size_t outlen) {
    states_begin(tag, outlen); frame(&cur, msg, msglen); states_end();
}
/* How many of the output bytes sit on the stack, at any offset. */
static int out_bytes_left(const unsigned char *out, size_t len) {
    size_t i, j, covered = 0; static unsigned char mark[256];
    memset(mark, 0, sizeof(mark));
    for (i = 0; i + 8 <= len; i++) {
        for (j = 0; j + 8 <= REGION; j++) if (memcmp(snap + j, out + i, 8) == 0) { memset(mark + i, 1, 8); break; }
    }
    for (i = 0; i < len; i++) covered += mark[i];
    return (int)covered;
}

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char msg[200], out[66], key[66], key2[66], shared[32], seed[64], ser[146];
    secp521r1_pubkey pk2; secp521r1_hd_xpriv m, child;
    static const size_t lens[3] = { 66, 130, 200 };
    int i, r, n, grand = 0;

    for (i = 0; i < 200; i++) msg[i] = (unsigned char)(0x9d + i * 31);
    for (i = 0; i < 66; i++) { key[i] = (unsigned char)(0x3b + i * 29); key2[i] = (unsigned char)(0x51 + i * 17); }
    key[0] = 0; key2[0] = 1;
    for (i = 0; i < 64; i++) seed[i] = (unsigned char)(0x21 + i * 7);
    CHECK(secp521r1_ec_pubkey_create(ctx, &pk2, key2));

    /* control */
    states_of_tagged("control", msg, 66, 66);
    poison(); control_leak(want[n_want - 1]); capture();
    n = report("control: four known words stored on purpose (lanes 0-3 must be found)");
    CHECK(n == 4);

    printf("\n== secp521r1_tagged_shake256, 66-byte output, message treated as secret ==\n");
    for (i = 0; i < 3; i++) {
        char label[80];
        states_of_tagged("kdf", msg, lens[i], 66);
        poison(); r = secp521r1_tagged_shake256(ctx, out, 66, (const unsigned char *)"kdf", 3, msg, lens[i]); capture(); CHECK(r == 1);
        sprintf(label, "message length %lu", (unsigned long)lens[i]);
        grand += report(label);
        printf("    output bytes also on the stack: %d of 66\n", out_bytes_left(out, 66));
    }

    printf("\n== secp521r1_ecdh with the default hash (32-byte shared secret) ==\n");
    n_want = 0;
    poison(); r = secp521r1_ecdh(ctx, shared, &pk2, key, NULL, NULL); capture(); CHECK(r == 1);
    report("call");
    n = out_bytes_left(shared, 32); grand += n;
    printf("    shared-secret bytes also on the stack: %d of 32\n", n);

    printf("\n== secp521r1_hd_master (64-byte seed; 130 squeezed bytes = 66 key bytes, then the 64-byte chaincode) ==\n");
    states_of_tagged("hd/master", seed, 64, 130);
    poison(); r = secp521r1_hd_master(ctx, &m, seed, 64); capture(); CHECK(r == 1);
    grand += report("call");
    CHECK(secp521r1_hd_xpriv_serialize(ctx, ser, &m));
    n = out_bytes_left(ser + 16, 64); grand += n;
    printf("    chaincode bytes also on the stack: %d of 64\n", n);

    printf("\n== secp521r1_hd_derive_priv, hardened child ==\n");
    n_want = 0;
    poison(); r = secp521r1_hd_derive_priv(ctx, &child, &m, 0x80000001u); capture(); CHECK(r == 1);
    report("call");
    CHECK(secp521r1_hd_xpriv_serialize(ctx, ser, &child));
    n = out_bytes_left(ser + 16, 64); grand += n;
    printf("    child chaincode bytes also on the stack: %d of 64\n", n);

    printf("\n== secp521r1_schnorrsig_sign: states of the hash that gives the signing nonce ==\n");
    {
        secp521r1_keypair kp; p521_scalar sk; p521_ge pk; unsigned char pk_enc[66], masked[66], sig[132], aux[32];
        for (i = 0; i < 32; i++) aux[i] = (unsigned char)(0xc3 ^ (i * 5));
        CHECK(secp521r1_keypair_create(ctx, &kp, key));
        CHECK(secp521r1_keypair_load(ctx, &sk, &pk, &kp));
        p521_eckey_pubkey_serialize_packed(&pk, pk_enc);
        p521_schnorr_mask_secret(masked, &sk, aux);
        states_begin("schnorr/nonce", 66); frame(&cur, masked, 66); frame(&cur, pk_enc, 66); frame(&cur, msg, 32); states_end();
        poison(); r = secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, aux); capture(); CHECK(r == 1);
        grand += report("call");
    }

    printf("\n== secp521r1_context_randomize: states of the hash that gives the generator blinding ==\n");
    {
        /* p521_ecmult_gen_blind absorbs tag(16) || scalar_offset(66) || seed32(32) unframed (ecmult_gen_impl.h L140-147). */
        static const unsigned char tag[16] = { 'p','5','2','1','/','g','e','n','_','b','l','i','n','d','/','1' };
        unsigned char keydata[66], seed32[32];
        for (i = 0; i < 32; i++) seed32[i] = (unsigned char)(0x6e ^ (i * 9));
        p521_scalar_get_b66(keydata, &ctx->ecmult_gen_ctx.scalar_offset);
        n_want = 0;
        p521_shake256_initialize(&cur);
        absorb(&cur, tag, 16); absorb(&cur, keydata, 66); absorb(&cur, seed32, 32);
        states_end();
        poison(); r = secp521r1_context_randomize(ctx, seed32); capture(); CHECK(r == 1);
        grand += report("call");
    }

    printf("\ntotal (lanes + output bytes) = %d\n", grand);
    return 0;
}
