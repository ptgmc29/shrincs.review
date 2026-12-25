"""TASK-127693 driver (own code). Plants faults outside checks.py's table and runs the same four checks.

Imports the pinned wallet.py and checks.py unmodified (importing checks.py first re-runs its own table).
"""
import contextlib, io, sys
sys.path[:0] = ["/work/pin/scripts/backup"]
with contextlib.redirect_stdout(io.StringIO()):
    import checks
import wallet
from wallet import SHRINCS, TEST_CONTEXT, Descriptor, Device, position

SEED, TEST_SEED = b"the owner's seed", bytes([1]) * 32


class LittleEndianAccount(Device):
    """Fault A: the account number is encoded little-endian; everything else is the pinned code."""
    def __init__(self, seed, account=0, shrincs=SHRINCS):
        real = account.to_bytes
        Device.__init__(self, seed, _Int(account, "little"), shrincs)


class TwoByteAccount(Device):
    """Contrast to fault A: the account number is 2 bytes wide."""
    def __init__(self, seed, account=0, shrincs=SHRINCS):
        Device.__init__(self, seed, _Int(account, "big", 2), shrincs)


class _Int(int):
    """An int whose to_bytes() uses a given byte order and width (only Device.__init__ calls it)."""
    def __new__(cls, value, order, width=4):
        self = int.__new__(cls, value); self.order, self.width = order, width; return self
    def to_bytes(self, length=4, byteorder="big", **kw):
        return int(self).to_bytes(self.width, self.order)


def four_checks(cls, account, at):
    """checks.py's four columns for a 1-of-1 wallet at position `at`, built from device cls."""
    device = cls(SEED, account)
    w = Descriptor(1, [device.export])
    ecc, leaf = w.ecc_hash(at), w.backup_leaf(at)
    output = w.output(at)
    held = {wallet.ec_public(device.ec_secret_at(w, at))}
    ecc_ok = wallet.merkle_root(ecc, leaf.hash()) == output and len(held & set(w.ec_keys(at))) == 1
    sighash = wallet.tagged("stand-in sighash", output + leaf.hash())
    sig = device.sign(sighash)
    backup_ok = wallet.merkle_root(leaf.hash(), ecc) == output and SHRINCS.shrincs_verify(sighash, sig, b"", leaf.keys[0])
    rebuild_ok = cls(SEED, account).rebuilds(w, at, output)
    t, r = cls(TEST_SEED, 0), Device(TEST_SEED, 0)
    vector_ok = (t.export, t.sign(b"", TEST_CONTEXT)) == (r.export, r.sign(b"", TEST_CONTEXT))
    restored = Descriptor(1, [Device(SEED, account).export]).output(at)  # correct software, seed + account
    harm = "none" if restored == output else "the seed does not restore the output"
    return (ecc_ok, backup_ok, rebuild_ok, vector_ok), harm


def show(name, result):
    passed, harm = result
    print(f"{name:58}" + "".join(f"{'passes' if ok else 'FINDS IT':10}" for ok in passed) + harm)
    return result


print(f"{'Fault':58}{'ECC':10}{'Backup':10}{'Rebuild':10}{'Vector':10}Harm (restore on correct code)")
A0 = show("A. LE account number, account 0", four_checks(LittleEndianAccount, 0, position(0)))
A1 = show("A. LE account number, account 1", four_checks(LittleEndianAccount, 1, position(0)))
A7 = show("A. LE account number, account 7", four_checks(LittleEndianAccount, 7, position(0)))
C1 = show("control: correct device, account 1", four_checks(Device, 1, position(0)))
W0 = show("contrast: 2-byte account number, account 0", four_checks(TwoByteAccount, 0, position(0)))
assert A0 == ((True,) * 4, "none") and C1 == ((True,) * 4, "none")
assert A1 == ((True,) * 4, "the seed does not restore the output") == A7
assert W0[0][3] is False  # a width fault already changes the account-0 vector

# Would a vector at account 1 catch fault A? (the mutation of the vector set that closes the gap)
print("vector at account 1 differs for LE device:",
      LittleEndianAccount(TEST_SEED, 1).export != Device(TEST_SEED, 1).export)
assert LittleEndianAccount(TEST_SEED, 1).export != Device(TEST_SEED, 1).export
# Every printed device vector in wallet.out is account 0 (wallet.py L168-170), so all of them still match:
for i in (1, 2, 3):
    assert LittleEndianAccount(bytes([i]) * 32).export == Device(bytes([i]) * 32).export
print("all three wallet.out device exports are reproduced by the LE device: True")

# Fault B: position index encoded little-endian, shared by device and watch-only wallet.
def le_position(index, change=False):
    return bytes([change]) + index.to_bytes(4, "little")
for idx in (0, 1):
    same = le_position(idx) == position(idx)
    print(f"B. LE position index {idx}: encoding equal to pinned = {same}")
assert le_position(0) == position(0) and le_position(1) != position(1)
print("   checks.py uses only AT = position(0) (checks.py L15), so its four checks cannot see B;")
print("   wallet.out prints position 0000000001 (wallet.py L185), which B changes.")
exports = [Device(bytes([i]) * 32).export for i in (1, 2, 3)]
for k, n in ((1, 1), (2, 3)):
    w = Descriptor(k, exports[:n])
    assert w.output(le_position(0)) == w.output(position(0)) and w.output(le_position(1)) != w.output(position(1))
print("   B leaves the position-0 outputs of wallet.out equal and changes both position-1 outputs: True")

# Fault C: the host lowers the threshold of a 2-of-3 descriptor to 1-of-3.
devices = [Device(b"cosigner %d" % i) for i in range(3)]
right = Descriptor(2, [d.export for d in devices])
low = Descriptor(1, [d.export for d in devices])
AT = position(0)
print("C. 1-of-3 shown instead of 2-of-3: every device accepts:", all(d.accepts(low) for d in devices),
      "| every device rebuilds its outputs:", all(d.rebuilds(low, AT, low.output(AT)) for d in devices))
print("   one device alone spends through each leaf:",
      checks.ecc_spend(low.output(AT), low, [low.backup_leaf(AT).hash()], devices[:1]),
      checks.backup_spend(low.output(AT), low.backup_leaf(AT), [low.ecc_hash(AT)], devices[:1]))
print("   first address differs from the 2-of-3 one:", low.output(AT) != right.output(AT))
assert all(d.accepts(low) and d.rebuilds(low, AT, low.output(AT)) for d in devices)
assert checks.ecc_spend(low.output(AT), low, [low.backup_leaf(AT).hash()], devices[:1])
assert low.output(AT) != right.output(AT)
print("ALL ASSERTIONS PASSED")
