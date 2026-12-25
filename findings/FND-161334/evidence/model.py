#!/usr/bin/env python3
"""Independent range model for the musig_nonce_process aliasing check.

Uses only Python's standard library. No pinned or contributor code is
imported or executed. The two sizes come from the public header declaration of
the opaque structs, and the clear range is the C memset in
secp521r1_musig_nonce_process read statically.
"""

SESSION_BYTES = 398  # secp521r1_musig_session.data
KEYAGG_BYTES = 398   # secp521r1_musig_keyagg_cache.data


def cleared(start, length, buf_len):
    return set(range(start, min(start + length, buf_len)))


def main():
    # Case 1: msg points at the start of the session buffer, msglen 32.
    session_len = SESSION_BYTES
    msg_start, msglen = 0, 32
    msg_bytes = set(range(msg_start, msg_start + msglen))
    zeroed = cleared(0, SESSION_BYTES, session_len)
    print("session bytes:", session_len)
    print("clear range: [0, %d)" % (SESSION_BYTES - 1))
    print("msg range [%d, %d) fully zeroed: %s" %
          (msg_start, msg_start + msglen - 1, msg_bytes <= zeroed))
    print("remaining nonzero msg bytes:", len(msg_bytes - zeroed))
    # Case 2: msg starts at offset 366, 32 bytes inside the 398-byte session.
    msg_start2 = 366
    msg_bytes2 = set(range(msg_start2, msg_start2 + msglen))
    print("shifted msg range [%d, %d) fully zeroed: %s" %
          (msg_start2, msg_start2 + msglen - 1, msg_bytes2 <= zeroed))
    # Case 3: a msg longer than the session cannot be fully contained.
    print("any msg fully inside session and msglen <= 398 is cleared:",
          all(set(range(k, min(k + n, SESSION_BYTES))) <= zeroed
              for k in range(SESSION_BYTES)
              for n in (0, 1, 16, 32, SESSION_BYTES - k)))
    print("keyagg_cache bytes:", KEYAGG_BYTES)


if __name__ == "__main__":
    main()
