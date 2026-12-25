#!/usr/bin/env python3
"""Verify exact message-length domain cutoffs in SHRINCS/libshrincs (8d3798fe)."""

M = 1 << 61
SHA256_MAX_BYTES = ((1 << 64) - 1) // 8
assert SHA256_MAX_BYTES == M - 1

# proof/spec.v hmac_sha256: ipad (64B) || message <= 2^61 - 1 => len(message) <= 2^61 - 65
HMAC_CAP = M - 65
assert 64 + HMAC_CAP == SHA256_MAX_BYTES

# PRF_msg_sl: opt_rand (16B) || framed <= 2^61 - 65 => len(framed) <= 2^61 - 81
# Matches shrincs_slh_spec_prf_message_domain (slh/bridge/slh.v:24-33) and slh_message_valid (slh/games.v:40-42).
SLH_SIGN_FRAMED_CAP = HMAC_CAP - 16
assert SLH_SIGN_FRAMED_CAP == M - 81

# H_msg_sl: R (16B) || pk_seed (16B) || sl_root (16B) || framed <= 2^61 - 1 => len(framed) <= 2^61 - 49
# Matches slh_dsa_verify (spec.v:706), slh_model_verify (slh/bridge/verify.v:132), slh_fors_parse (slh/fors/parse.v:34).
SLH_VERIFY_FRAMED_CAP = SHA256_MAX_BYTES - 48
assert SLH_VERIFY_FRAMED_CAP == M - 49

# Verifier-accepted / signer-refused / EU-CMA-excluded band: 32 distinct framed lengths
SLH_GAP = SLH_VERIFY_FRAMED_CAP - SLH_SIGN_FRAMED_CAP
assert SLH_GAP == 32

# Stateful PRF_msg_sf: pk_seed (16B) || leaf_height (1B) || leaf_index (8B) || bound_msg <= 2^61 - 65
PRF_SF_BOUND_CAP = HMAC_CAP - (16 + 1 + 8)
assert PRF_SF_BOUND_CAP == M - 90

# fxmss_sf_hash_valid (fxmss/bridge/model.v:329-336): len(bound_msg) <= 2^61 - 111
FXMSS_HASH_CAP = M - 111
assert PRF_SF_BOUND_CAP - FXMSS_HASH_CAP == 21

# shrincs_sf_message_domain (spec.v:781-782) & shrincs_full_stateless_total (slh/model/correct.v:39-57):
# len(message) <= 2^61 - 384 and len(ctx) <= 255
# Embedded message (partner_root 16B || message): len <= 2^61 - 368 (fxmss/bridge/model.v:253-264)
assert (M - 384) + 16 == M - 368

# Worst-case ctx (len(ctx) = 255): framed bound_message = 2 + 255 + 16 + (2^61 - 384) = 2^61 - 111
assert 2 + 255 + 16 + (M - 384) == FXMSS_HASH_CAP

# Empty ctx (len(ctx) = 0): framed bound_message = 2 + 0 + 16 + (2^61 - 384) = 2^61 - 366
EMPTY_CTX_BOUND_CAP = 2 + 0 + 16 + (M - 384)
assert EMPTY_CTX_BOUND_CAP == M - 366
assert FXMSS_HASH_CAP - EMPTY_CTX_BOUND_CAP == 255
assert SLH_SIGN_FRAMED_CAP - EMPTY_CTX_BOUND_CAP == 285
assert SLH_VERIFY_FRAMED_CAP - EMPTY_CTX_BOUND_CAP == 317

# Concrete witness in the 32-length SLH verify-vs-sign gap:
ctx_len = 0
for framed_len in (M - 80, M - 49):
    msg_len = framed_len - (2 + ctx_len)
    sign_ok = (16 + framed_len) <= HMAC_CAP
    eucma_ok = framed_len <= SLH_SIGN_FRAMED_CAP
    verify_ok = framed_len <= SLH_VERIFY_FRAMED_CAP
    assert not sign_ok and not eucma_ok and verify_ok, (framed_len, sign_ok, eucma_ok, verify_ok)

print("OK: Verified 32-byte SLH verify/sign/EU-CMA cutoff gap [2^61-80, 2^61-49] and 4-way domain ladder (2^61-384 / 2^61-111 / 2^61-81 / 2^61-49).")
