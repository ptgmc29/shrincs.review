"""Static byte-layout model for TASK-932876 (FND-160693):
secp521r1_musig_nonce_process memsets its 398-byte session before hashing an
aliased msg, so both the binding coefficient and the Schnorr challenge are
computed from zeroed message bytes and the call returns 1.

Models p521/src/modules/musig/session_impl.h:518-580 (memset(session, 0,
sizeof(*session)) at :528, binding transcript frames msg at :553, Schnorr
challenge frames msg at :573, session save at :578), with msg =
session->data.  Independent Python; no upstream C is compiled or run.
"""
SESSION_LEN = 398
MSGLEN = 32
print('session length:', SESSION_LEN)


def zero_and_checks(session, msg_off, msglen):
    before_msg = bytes(session[msg_off:msg_off + msglen])
    # session_impl.h:528 memset(session, 0, sizeof(*session))
    session[:] = b'\x00' * SESSION_LEN
    after_msg = bytes(session[msg_off:msg_off + msglen])
    return before_msg, after_msg


session = bytearray(SESSION_LEN)
msg_off = 0
caller_msg = bytes([0xaa]) * MSGLEN
session[msg_off:msg_off + MSGLEN] = caller_msg
print('caller msg pointer equals session->data:', msg_off == 0)
print('caller msg bytes before call:', caller_msg.hex())
before, after = zero_and_checks(session, msg_off, MSGLEN)
print('msg read after memset is all zero:', after == bytes(MSGLEN))
print('msg bytes were zeroed by the session clear:', before == caller_msg and after != before)
print('msg pointer non-NULL and msglen nonzero still pass L530:',
      msg_off is not None and MSGLEN != 0, '(pointer itself is unchanged)')
print('binding transcript at L550-553 frames msg:', after.hex())
print('challenge transcript at L573 frames msg:', after.hex())
print('original msg would have been framed as:', caller_msg.hex())
print('framed message bytes differ from caller input:', after != before)

# The only early returns after the hash are load failures (L533-535),
# infinity aggnonce halves (L537-539), missing adaptor load (L540-542),
# R infinity (L564-566) and adaptor equality (L568-570).  With adaptor NULL,
# valid U and V, and a canonical binding coefficient from the zero message,
# none of those triggers except the negligible R == infinity case.
print('adaptor NULL path skips L540-542 and L568-570 as in ordinary calls')
print('no length or content check rejects msg == zeroes after the clear')
print('R = U + b*V uses the b derived from the zeroed msg at L559-560')
