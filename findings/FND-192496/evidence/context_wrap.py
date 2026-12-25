# Own model of the inner-hash preimages of shrincs::Verify (src/crypto/shrincs.cpp,
# blob 50daa127, lines 255-260, 270-274, 376-381) with the ctx.size() > 255 check of
# line 346 removed. Standard library only; it hashes nothing and verifies nothing.
import os


def write_context(ctx):
    # WriteContext: 0x00 || (len(ctx) cast to one byte) || ctx
    return bytes([0, len(ctx) & 0xFF]) + ctx


def stateless_tail(sf_root, ctx, msg):
    # lines 272-274 after R || pk_seed || sl_root: WriteContext(ctx) || sf_root || message
    return write_context(ctx) + sf_root + msg


def stateful_tail(sl_root, ctx, msg):
    # lines 379-381 after R || pk_seed || sf_root || leaf: WriteContext(ctx) || sl_root || message
    return write_context(ctx) + sl_root + msg


def pair(root, short_ctx, msg, pad):
    # long context of len(short_ctx) + 256 bytes, same length byte as short_ctx
    long_ctx = short_ctx + root + pad
    assert len(long_ctx) == len(short_ctx) + 256 and len(pad) == 240
    long_msg_for_short_ctx = pad + root + msg
    return long_ctx, long_msg_for_short_ctx


if __name__ == "__main__":
    for k in (0, 17, 255):
        sl_root, sf_root = os.urandom(16), os.urandom(16)
        short_ctx, msg, pad = os.urandom(k), os.urandom(32), os.urandom(240)
        c, m = pair(sf_root, short_ctx, msg, pad)
        assert stateless_tail(sf_root, c, msg) == stateless_tail(sf_root, short_ctx, m)
        c, m = pair(sl_root, short_ctx, msg, pad)
        assert stateful_tail(sl_root, c, msg) == stateful_tail(sl_root, short_ctx, m)
        # With the check in place the long context is refused before hashing.
        assert len(c) > 255
    print("ok: (long ctx, msg) and (short ctx, longer msg) give the same inner-hash input in both modes")
