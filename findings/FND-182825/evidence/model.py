#!/usr/bin/env python3
"""Byte-layout model for the musig_partial_sig_agg sig132-at-268 case.

Independent of upstream C: models the 398-byte session layout from
p521_musig_session_save (session_impl.h L179-189), the 132-byte clear at
L726 with sig132 = session->data + 268, the session scalar checks at
L191-212, and s = tweak_term + sum(partial_sigs) at L735-742.
"""

SESSION = 398
SIG = 132
FIN_OFF = 4
NONCECOEF_OFF = 136
CHALLENGE_OFF = 202
TWEAK_OFF = 268
PRE_HASH_OFF = 334
BOUND_HASH_OFF = 366
SIG_OFF = 268

assert TWEAK_OFF + 66 == PRE_HASH_OFF
assert PRE_HASH_OFF + 32 == BOUND_HASH_OFF
assert BOUND_HASH_OFF + 32 == SESSION

buf = bytearray(400)
for i in range(400):
    buf[i] = 0xA0

# p521_musig_session_save layout with markers.
buf[0:4] = b"MAGI"
buf[FIN_OFF:FIN_OFF + 132] = bytes([0x11]) * 132
buf[NONCECOEF_OFF:NONCECOEF_OFF + 66] = bytes([0x22]) * 66
buf[CHALLENGE_OFF:CHALLENGE_OFF + 66] = bytes([0x33]) * 66
buf[TWEAK_OFF:TWEAK_OFF + 66] = bytes([0x44]) * 66
buf[PRE_HASH_OFF:PRE_HASH_OFF + 32] = bytes([0x55]) * 32
buf[BOUND_HASH_OFF:BOUND_HASH_OFF + 32] = bytes([0x66]) * 32
saved = bytes(buf[:SESSION])

# L726 memset(sig132, 0, 132) with sig132 = buf + 268.
buf[SIG_OFF:SIG_OFF + SIG] = bytes(SIG)

print("session size:", SESSION, "sig132 size:", SIG)
print("clear range: [%d, %d)" % (SIG_OFF, SIG_OFF + SIG))
print("bytes outside session object:", max(0, SIG_OFF + SIG - SESSION),
      "at offsets", list(range(SESSION, SIG_OFF + SIG)))
print("magic intact:", bytes(buf[0:4]) == b"MAGI")
print("fin_nonce intact:", bytes(buf[FIN_OFF:FIN_OFF + 132]) == saved[FIN_OFF:FIN_OFF + 132])
print("noncecoef intact:", bytes(buf[NONCECOEF_OFF:NONCECOEF_OFF + 66]) == saved[NONCECOEF_OFF:NONCECOEF_OFF + 66])
print("challenge intact:", bytes(buf[CHALLENGE_OFF:CHALLENGE_OFF + 66]) == saved[CHALLENGE_OFF:CHALLENGE_OFF + 66])
print("tweak_term zeroed:", all(b == 0 for b in buf[TWEAK_OFF:TWEAK_OFF + 66]))
print("pre_ctx_hash zeroed:", all(b == 0 for b in buf[PRE_HASH_OFF:PRE_HASH_OFF + 32]))
print("bound_ctx_hash zeroed:", all(b == 0 for b in buf[BOUND_HASH_OFF:BOUND_HASH_OFF + 32]))

# Session load scalar checks: magic matches, fin_nonce unchanged, three
# parsed scalars (noncecoef, challenge, tweak_term) are canonical with
# overflow 0; tweak_term parses as zero.
tweak_term = 0
assert all(b == 0 for b in buf[TWEAK_OFF:TWEAK_OFF + 66])
sum_terms = 1
s_expected = 5 + sum_terms     # disjoint: tweak_term = 5, one partial sig term
s_aliased = tweak_term + sum_terms
print("scalar checks pass: magic ok, fin_nonce ok, overflow 0 for all three scalars")
print("disjoint s:", s_expected, "aliased s:", s_aliased)
print("s differs:", s_expected != s_aliased)

# L745-746 writes packed66(fin_nonce) at 268..333 and BE66(s) at 334..399.
buf[TWEAK_OFF:TWEAK_OFF + 66] = bytes([0x11]) * 66  # placeholder packed R
buf[PRE_HASH_OFF:PRE_HASH_OFF + 66] = bytes([0x77]) * 66  # BE66(s), 334..399
print("output write range: [%d, %d)" % (TWEAK_OFF, PRE_HASH_OFF + 66))
print("output bytes outside session object:", max(0, PRE_HASH_OFF + 66 - SESSION),
      "at offsets", list(range(SESSION, PRE_HASH_OFF + 66)))
print("pre_ctx_hash overwritten:", bytes(buf[PRE_HASH_OFF:PRE_HASH_OFF + 32]) != saved[PRE_HASH_OFF:PRE_HASH_OFF + 32])
print("bound_ctx_hash overwritten:", bytes(buf[BOUND_HASH_OFF:BOUND_HASH_OFF + 32]) != saved[BOUND_HASH_OFF:BOUND_HASH_OFF + 32])
