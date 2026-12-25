# TVS-000076: stateless FORS index boundaries and per-tree mutations (R4)

MIT `shrincs-vector/1` set for TASK-045387. Every row was run on three R4 implementations:

| Lane in `observed` | Pin | Role here |
|---|---|---|
| `bip_py` | PIN-R4-bip-impl, `SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `impl/shrincs.py` (blob `414ed01c`) | grinds, signs, builds the negatives, verifies |
| `node_cpp` | PIN-R4-net-node, `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`, `src/crypto/shrincs.cpp` (blob `74d6838f`) | verifies with `shrincs::Verify` (the node has no signer) |
| `wallet_rust` | PIN-R4-net-wallet, `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/shrincs` (`stateless.rs` blob `54200a89`) | keygen, stateless sign (compared byte for byte with `bip_py`), verify |

No upstream file is copied here. The harness reads the pinned files from a separate `upstream/` directory.

## Files

| File | Rows | What |
|---|---|---|
| `vectors.jsonl` | 13 | positives `pos-00` to `pos-12` (the record's `data` file) |
| `vectors-pos-2.jsonl` | 13 | positives `pos-13` to `pos-25` |
| `vectors-neg-boundary-1.jsonl`, `-2`, `-3` | 20 each | `neg-boundary` (60 rows) |
| `vectors-neg-fixed-1.jsonl`, `-2` | 15 each | `neg-fixed` (30 rows) |
| `vectors-neg-swap.jsonl` | 2 | `neg-swap` |
| `results.tsv` | 118 | one line per row: expected, the three verdicts, `sig_match`, `pk_match`, status |
| `generate.py` | | generator (`gen`) and `bip_py` verdicts (`verify`); run as `gen_vectors.py` |
| `harness_node.cpp` | | node driver; run as `node_verify.cpp` |
| `harness_bdk_shrincs.rs`, `Cargo.toml`, `Cargo.lock` | | wallet driver; run as `src/main.rs`; the lock is the one the run resolved |
| `check_indexes.py` | | independent second checker (stdlib only, imports no implementation) |
| `merge_results.py` | | writes the `observed` columns and `results.tsv` |
| `run.sh` | | the job script, unchanged from the run |

Each row is about 12.8 kB because it holds the full 5,777-byte signature in hex. The rows are split over eight
files, in their original order, to stay under the 262,144-byte file limit. Concatenated in the order of the table,
the eight files give the run's single `vectors.jsonl` byte for byte, once the run's placeholder id prefix is
replaced with this set's id.

Negative rows name their base row in `fors.base_id`, which is often in another file. Check the set as a whole:

```sh
cat vectors.jsonl vectors-pos-2.jsonl vectors-neg-boundary-1.jsonl vectors-neg-boundary-2.jsonl \
    vectors-neg-boundary-3.jsonl vectors-neg-fixed-1.jsonl vectors-neg-fixed-2.jsonl vectors-neg-swap.jsonl > all.jsonl
python3 -I check_indexes.py all.jsonl --tvs-md ../TVS-000076.md
```

## Row fields

Besides the `shrincs-vector/1` fields (`format`, `id`, `class`, `op`, `input`, `expected`, `reason`,
`observed`) each row has a `fors` object:

- positives: `counter` (the grind counter in the message `TASK-045387 FORS grind #<counter>`), `R`,
  `fors_digest` (17 bytes), `indexes` (the ten 13-bit FORS indexes), `ht_tree`, `ht_leaf`, `hits` (every tree whose
  index is 0 or 8191), `fills` (the targets this message was kept for) and `straddles`;
- negatives: `base_id`, `indexes` of the base, and `mutation` (`tree`, `field` `sk` or `auth`, `height`,
  `sig_offset`, `xor`, `bytes_changed`; for swaps `swap_trees` and `ranges`).

## Re-running

The job ran in an isolated Linux container (Python 3.14.4, g++ 15.2.0, rustc 1.99.0). The only online step was
`cargo fetch` for the wallet driver; the pin check, both builds, generation and all verdicts ran with the network
off. To repeat it, lay the files out under the names `run.sh` uses and copy the pinned upstream files beside them:

```sh
mkdir job && cd job
cp ../generate.py gen_vectors.py && cp ../harness_node.cpp node_verify.cpp
mkdir src && cp ../harness_bdk_shrincs.rs src/main.rs
cp ../Cargo.toml ../Cargo.lock ../check_indexes.py ../merge_results.py ../run.sh .
# upstream/bip/impl/shrincs.py             <- SHRINCS/shrincs-bip aba7b302 impl/shrincs.py
# upstream/node/src/crypto/{shrincs,sha256}.{cpp,h}, crypto/common.h, compat/{endian,byteswap}.h
#                                          <- shrincsnet/bitcoin-dev d8b78453 src/...
# upstream/wallet/shrincs/{Cargo.toml,README.md,src/*.rs}
#                                          <- shrincsnet/bdk-dev 88a2202a crates/shrincs/...
# pins.txt: one line per copied file, "<git blob id> <path> <repo@commit:path>"; run.sh refuses a mismatch.
cargo fetch                                # online
sh run.sh                                  # offline; exit 0 = no divergence, 3 = divergence, 4 = checker failed
```

`run.sh` writes `out/vectors.jsonl` and `out/results.tsv` with the generator's placeholder id prefix
(`TVS_PLACEHOLDER` in `generate.py`). Replace it with this set's id (or run `merge_results.py out --tvs-id <id>`)
before comparing the output with the files here. The run is deterministic: fixed
published seed, counter-suffixed messages, deterministic stateless signing (`opt_rand` none).

Contributor code: run it only in a container with the network off (protocol F2).
