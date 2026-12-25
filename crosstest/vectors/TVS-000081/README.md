# TVS-000081: R4 BIP Generated Constants and SHA-256 Compression Counts

Original MIT `shrincs-vector/1` vector set for `TASK-045418`, covering every one of the 78 `CONST START` / `CONST END` markers in R4 `bip-XXXX.md` (`PIN-R4-bip`, commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, blob `1269d9fabe800d835f1cec0a09066c6c3a4cb763`).

## Files

- `vectors.jsonl` — 78 `shrincs-vector/1` JSONL rows (one per marker, in line order: 54 in Performance / Parameters / Derived Constants L101-179 and L395-462, plus 24 repeated/derived occurrences on L41, L87-88, L185-189, L283-296, L351-353, L382-385, L1620, L1702).
- `generate.py` — Deterministic MIT generator combining independent DP/integer arithmetic, pinned `impl.meta` (`PIN-R4-bip-impl` @ `aba7b302`), instrumented `impl/shrincs.py` SHA-256 compression runs (32-byte message, empty `ctx`, BXMSS capped at depth <= 12), and compiled C/C++/Rust constant probe outputs.
- `recheck.py` — Completely independent second-checker verifier using inclusion-exclusion (`math.comb`) and exact `Fraction` arithmetic (no `impl.meta` import).
- `probe_libshrincs.c` — C11 probe extracting all compiled constants from `PIN-R4-libshrincs` (`e33b4a62`, `src/params.h` & `include/shrincs.h`).
- `probe_node.cpp` — C++20 probe extracting all compiled constants from `PIN-R4-net-node` (`d8b78453`, `src/crypto/shrincs.h` & `src/crypto/shrincs.cpp`).
- `probe_wallet.rs` — Rust probe extracting public constants from `PIN-R4-net-wallet` (`88a2202a`, `crates/shrincs`).

## Verification commands

```bash
python3 crosstest/vectors/TVS-000081/recheck.py crosstest/vectors/TVS-000081/vectors.jsonl
python3 crosstest/harness/run_tvs.py --dry-run crosstest/vectors/TVS-000081
```
