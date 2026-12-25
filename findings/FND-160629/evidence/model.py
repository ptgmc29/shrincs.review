"""Static byte-layout and scalar model for TASK-931850 (FND-160629):
secp521r1_musig_partial_sig_agg memsets an aliased sig132 inside session,
zeroes tweak_term before session_load, and returns 1 with a wrong aggregate
signature.

Models p521/src/modules/musig/session_impl.h:719-748 (memset at :726,
session_load at :731, s = tweak_term + sum terms at :735-742, output at
:745-746) and the 398-byte session layout at :179-212, with
sig132 = session->data + 202.  Independent Python; no upstream C is compiled
or run.
"""
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
SESSION_MAGIC = bytes([0x9d, 0xed, 0xe9, 0x53])


def be66(v):
    return int(v).to_bytes(66, 'big')


def canonical(bin66):
    return int.from_bytes(bin66, 'big') < N


# 398-byte session layout (session_impl.h:179-189).
OFF = {'magic': 0, 'fin_nonce': 4, 'noncecoef': 136, 'challenge': 202,
       'tweak_term': 268, 'pre_ctx_hash': 334, 'bound_ctx_hash': 366}
print('session layout:', OFF, 'end =', 366 + 32)

fin_nonce = bytes(range(132))  # stand-in valid 132-byte x||y (unchanged by the alias)
noncecoef, challenge = 3, 9
tweak_term, term = 5, 1
pre_hash, bound_hash = bytes(range(32)), bytes(range(32, 64))
session = bytearray(398)
session[0:4] = SESSION_MAGIC
session[4:136] = fin_nonce
session[136:202] = be66(noncecoef)
session[202:268] = be66(challenge)
session[268:334] = be66(tweak_term)
session[334:366] = pre_hash
session[366:398] = bound_hash
print('session length:', len(session), 'magic ok:', bytes(session[:4]) == SESSION_MAGIC)

expected_s = (tweak_term + term) % N
print('disjoint call would compute s = tweak_term + term =', expected_s)

# Caller passes sig132 = session->data + 202 in the same 398-byte allocation.
off = 202
sig132 = memoryview(session)[off:off + 132]
print('sig132 starts at offset', off, 'ends at', off + 131, 'inside 398-byte session:',
      off + 132 <= 398)
print('sig132 before clear covers challenge+tweak_term:',
      bytes(sig132[:66]) == be66(challenge) and bytes(sig132[66:132]) == be66(tweak_term))
# session_impl.h:726 memset(sig132, 0, 132)
session[off:off + 132] = bytes(132)
print('after memset: magic intact:', bytes(session[:4]) == SESSION_MAGIC)
print('after memset: fin_nonce untouched:', bytes(session[4:136]) == fin_nonce)
ch = bytes(session[202:268]); tw = bytes(session[268:334])
print('after memset: challenge now 0:', ch == bytes(66))
print('after memset: tweak_term now 0:', tw == bytes(66))
print('session_load scalar checks pass (both 0 canonical):',
      canonical(ch) and canonical(tw))
print('session_load hash copies still inside struct:',
      bytes(session[334:366]) == pre_hash and bytes(session[366:398]) == bound_hash)

# L735 s = si.tweak_term (now 0); L736-743 adds the loaded partial-sig terms.
loaded_tweak = int.from_bytes(tw, 'big') % N
aliased_s = (loaded_tweak + term) % N
print('aliased call computes s = loaded_tweak_term(0) + term =', aliased_s)
print('aliased s differs from expected s:', aliased_s != expected_s)

# Output L745-746 writes packed66(fin_nonce) || BE66(s) into sig132.
out = fin_nonce[:66] + be66(aliased_s)
expected_out = fin_nonce[:66] + be66(expected_s)
print('return value is 1; output 132 bytes differ from expected:', out != expected_out)
print('output s bytes:', out[66:].hex()[-16:], 'expected s bytes:', expected_out[66:].hex()[-16:])
# Simulate the L745-746 output stores into sig132 = session->data + 202.
session[off:off + 132] = out
print('caller session challenge and tweak_term overwritten with output bytes:',
      bytes(session[202:268]) == out[:66] and bytes(session[268:334]) == out[66:])
print('session bytes 202..333 now equal sig132 output:', bytes(session[off:off + 132]) == out)
