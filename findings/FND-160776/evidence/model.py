"""Static byte-layout model for TASK-934023 (FND-160776):
secp521r1_ellsq_create memsets its 132-byte ell132 before framing an aliased
auxrnd32, returning 1 with an encoding derived from zeroed randomness.

Models p521/src/modules/ellsq/main_impl.h:318-354 (memset(ell132, 0, 132)
at :326, auxrnd32 frame at :341, encode at :346, return ret at :353), with
auxrnd32 = ell132.  Independent Python; no upstream C is compiled or run.
"""
ELL_LEN = 132
AUX_LEN = 32
AUX_OFF = 0

ell = bytearray(ELL_LEN)
caller_aux = bytes([0xaa]) * AUX_LEN
ell[AUX_OFF:AUX_OFF + AUX_LEN] = caller_aux
print('ell132 length:', ELL_LEN, 'auxrnd32 offset:', AUX_OFF)
print('caller auxrnd32 bytes before call:', bytes(ell[AUX_OFF:AUX_OFF + AUX_LEN]).hex())
# main_impl.h:326 memset(ell132, 0, 132)
before = bytes(ell[AUX_OFF:AUX_OFF + AUX_LEN])
ell[:] = bytes(ELL_LEN)
after = bytes(ell[AUX_OFF:AUX_OFF + AUX_LEN])
print('auxrnd32 after memset is all zero:', after == bytes(AUX_LEN))
print('aliased auxrnd32 was zeroed:', before == caller_aux and after != before)

# A disjoint valid seckey66 is unaffected; main_impl.h:331 returns ret = 1.
print('seckey66 is a separate buffer and is not cleared by this memset')
print('main_impl.h:341 frames auxrnd32 as 0x00^32 instead of', caller_aux.hex())
print('framing differs:', after != caller_aux)
print('main_impl.h:338-343: SHAKE256 v4 domain "ellsq/create" frames seckey66 and auxrnd32')
print('main_impl.h:346: encode_ge_var uses the finalized state from those frames')
print('main_impl.h:348: memczero(..., !ret) is a no-op when ret == 1')
print('main_impl.h:353: returns 1 with an encoding computed from zeroed auxrnd32')
print('header L112-116 distinguishes NULL aux from a 32-byte aux value')
