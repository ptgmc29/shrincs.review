# How one appended byte changes which signature the witness carries

Source: `MuxLeaf::satisfy`, `src/descriptor/mux.rs` L389-421, and `MrLeaf::satisfy`,
`src/descriptor/mr.rs` L620-655, at `5365f5e14b8cd98ed564e226441faf93ed03565c`. The two bodies are
the same algorithm. Read, not run.

## The algorithm, in my words

1. Query the satisfier once per key, in key order, giving a vector of `Option<Vec<u8>>`.
2. Build `available`: one pair `(value length, key index)` for each key that answered `Some`.
3. If fewer pairs than the threshold `k`, return `None`.
4. Sort `available`. Rust's tuple ordering compares the length first and the key index second.
5. Drop every pair past the first `k`, setting those keys back to `None`.
6. Reverse the vector and turn each `None` into an empty witness item.

So the kept set is "the `k` shortest values, ties broken by the earlier key", and the length is the
byte count of whatever the satisfier returned, including any sighash type byte it appended.

## Two SHRINCS keys, threshold 1

Descriptor `multi_mux(1, shrincs(A), shrincs(B))`, both keys holding a first stateful signature of
548 bytes (`SHRINCS_MIN_SIGNATURE_SIZE`, mux.rs L59).

| Case | A's value | B's value | `available` after sorting | Kept | Witness (top first) |
|---|---|---|---|---|---|
| Neither appends a byte | 548 | 548 | (548,0), (548,1) | A | A's 548 bytes, then empty |
| A appends `0x00`, B none | 549 | 548 | (548,1), (549,0) | B | empty, then B's 548 bytes |
| Both append `0x00` | 549 | 549 | (549,0), (549,1) | A | A's 549 bytes, then empty |

Row 2 is the point: A signed, A's signature is valid, and A's signature is not in the witness. The
only difference from row 1 is one byte that the first doc comment calls optional.

Row 3 is the other point: both items end in `0x00`, and the node rejects the one it checks with
`SCRIPT_ERR_SCHNORR_SIG_HASHTYPE` (`src/script/interpreter.cpp` L1939 at `d8b78453`).

## Why the crate's own tests do not show this

- `satisfy_orders_and_selects_signatures` (mux.rs from L765) uses a 548-byte SHRINCS value with no
  appended byte and 64-byte taproot signatures, so the SHRINCS value is always the longest and the
  ordering never turns on one byte.
- The P2MR finalizer test (mr.rs L1753-1779) stores 196 and 197 bytes, one ECC signature with an
  explicit sighash type and one without, but its leaf is 2-of-2: both are kept, so a length tie
  cannot change the outcome there either.
- No test stores two values of the same key type that differ only by an appended byte.

## Scope

This file explains a consequence of a documented ordering rule (mux.rs L386-388, mr.rs L621-623).
It is not a claim that the ordering is wrong.
