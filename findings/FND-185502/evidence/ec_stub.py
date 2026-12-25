"""Offline stand-in (written for TASK-127693) for the one cryptography call wallet.py makes:
ec.derive_private_key(secret, SECP521R1()).public_key().public_numbers().{x,y}.
The point multiplication uses the pinned schnorr.py curve arithmetic (P521.mul)."""
import schnorr


class SECP521R1:
    pass


class _Numbers:
    def __init__(self, point):
        self.x, self.y = point


class _Public:
    def __init__(self, point):
        self._point = point

    def public_numbers(self):
        return _Numbers(self._point)


class _Private:
    def __init__(self, secret):
        assert 0 < secret < schnorr.N
        self._point = schnorr.P521.mul(secret, schnorr.G)

    def public_key(self):
        return _Public(self._point)


def derive_private_key(secret, curve):
    assert isinstance(curve, SECP521R1)
    return _Private(secret)
