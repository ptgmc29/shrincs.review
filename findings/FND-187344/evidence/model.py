#!/usr/bin/env python3
"""Byte-layout model for FND-187344 (libsecp521r1 keyagg_cache offset 332).

Models the 398-byte secp521r1_musig_keyagg_cache from p521_musig_keyagg_cache_save
(keyagg_impl.h L20-27), applies the later secp521r1_pubkey_save write of 132
bytes at cache->data+332 (keyagg_impl.h L156-161), and re-reads the tweak field
as p521_musig_keyagg_cache_load does (L52-54). No upstream C is compiled or run.
"""
P = (1 << 521) - 1
N = int("01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF"
        "FA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409", 16)
GX = int("00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3d"
         "baa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66", 16)
GY = int("011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e66"
         "2c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650", 16)
MAGIC = bytes.fromhex("f4adbb52")


def be66(x):
    return x.to_bytes(66, "big")


def save_cache(pk, second_pk, pks_hash, tweak):
    out = bytearray()
    out += MAGIC
    out += be66(pk[0]) + be66(pk[1])
    out += be66(second_pk[0]) + be66(second_pk[1])
    out += pks_hash
    out += be66(tweak)
    assert len(out) == 398
    return out


def load_cache(buf):
    assert bytes(buf[0:4]) == MAGIC, "magic mismatch"
    pk = (int.from_bytes(buf[4:70], "big"), int.from_bytes(buf[70:136], "big"))
    second = (int.from_bytes(buf[136:202], "big"), int.from_bytes(buf[202:268], "big"))
    pks_hash = bytes(buf[268:332])
    tweak_bytes = bytes(buf[332:398])
    tweak = int.from_bytes(tweak_bytes, "big")
    overflow = tweak >= N
    return {"pk": pk, "second_pk": second, "pks_hash": pks_hash,
            "tweak_bytes": tweak_bytes, "tweak": tweak, "overflow": overflow}


def main():
    second = (GX ^ 1, GY)
    pks_hash = bytes(range(64))
    cache = save_cache((GX, GY), second, pks_hash, 0)
    control = load_cache(cache)
    print("disjoint control: magic ok, tweak =", control["tweak"],
          "overflow =", control["overflow"])

    buf = bytearray(cache) + bytearray(66)  # enclosing 464-byte allocation
    agg_pk_off = 332
    pub = be66(GX) + be66(GY)
    assert len(pub) == 132
    buf[agg_pk_off:agg_pk_off + 132] = pub
    r = load_cache(buf)
    print("offset 332: magic ok, pk unchanged =", r["pk"] == (GX, GY),
          "second_pk unchanged =", r["second_pk"] == second,
          "pks_hash unchanged =", r["pks_hash"] == pks_hash)
    print("offset 332: tweak bytes == BE66(G.x)?", r["tweak_bytes"] == be66(GX))
    print("offset 332: tweak == G.x?", r["tweak"] == GX,
          "tweak != 0?", r["tweak"] != 0,
          "overflow?", r["overflow"])
    print("bytes written past 398-byte cache:", agg_pk_off + 132 - 398)
    print("G.x < N:", GX < N, "leading byte of BE66(G.x):", be66(GX)[0])

if __name__ == "__main__":
    main()
