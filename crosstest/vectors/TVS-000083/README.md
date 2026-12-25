# TVS-000083: tree and leaf index reduction and hypertree layer addressing (R4)

MIT `shrincs-vector/1` set for TASK-045388. Every row was run on three R4 implementations:

| Lane in `observed` | Pin | Role here |
|---|---|---|
| `bip_py` | PIN-R4-bip-impl, `SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `impl/shrincs.py` (blob `414ed01c`) | grinds, signs, builds the negatives, verifies |
| `node_cpp` | PIN-R4-net-node, `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`, `src/crypto/shrincs.cpp` (blob `74d6838f`) | verifies with `shrincs::Verify` (the node has no signer) |
| `wallet_rust` | PIN-R4-net-wallet, `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/shrincs` (`stateless.rs` blob `54200a89`) | keygen, stateless sign (compared byte for byte with `bip_py`), verify |

No upstream file is copied here. The harness reads the pinned files from a separate `upstream/` directory.

## Files

| File | What |
|---|---|
| `vectors.jsonl` | 19 rows, `pos-00-l3-leaf0` to `neg-swap-l0-l1` (the record's `data` file) |
| `vectors-2.jsonl` | 19 rows, `neg-swap-l1-l2` to `neg-replay-both-hi` |
| `results.tsv` | one line per row: expected, the three verdicts, `sig_match`, `pk_match`, status |
| `generate.py` | generator (`gen`) and `bip_py` verdicts (`verify`); run as `gen_vectors.py` |
| `harness_node.cpp` | node driver; run as `node_verify.cpp` |
| `harness_bdk_shrincs.rs`, `Cargo.toml`, `Cargo.lock` | wallet driver; run as `src/main.rs`; the lock is the one the run built with |
| `check_indexes.py` | independent second checker (stdlib only, imports no implementation and no harness module) |
| `merge_results.py` | writes the `observed` columns and `results.tsv` |
| `run.sh` | the job script, unchanged from the run |

Each row holds a full signature in hex (5,777 bytes; 5,073 or 6,481 for the layer-count rows), so a row is
about 12 to 14 kB. The rows are split over several files, in their original order, to stay under the
262,144-byte file limit. Concatenated in the order of the table, the files give the run's single
`vectors.jsonl` byte for byte, once the run's placeholder id prefix is replaced with this set's id.

Negative rows name their base row in `ht.base_id`, which may sit in another file. Check the set as a whole:

```sh
cat vectors.jsonl vectors-2.jsonl > all.jsonl
python3 -I check_indexes.py all.jsonl --tvs-md ../TVS-000083.md
```

## Row fields

Besides the `shrincs-vector/1` fields (`format`, `id`, `class`, `op`, `input`, `expected`, `reason`,
`observed`) each row has an `ht` object:

- positives: `counter` (the grind counter in the message `TASK-045388 hypertree grind #<counter>`), `R`,
  `digest` (the 32-byte `H_msg_sl` output), `fors_digest` (bytes 0..16), `tree_field` (bytes 17..21),
  `tree_discarded` (field bits 39..36), `tree_index` (field mod 2^36), `leaf_field` (bytes 22..23),
  `leaf_discarded` (field bits 15..9), `leaf_index` (field mod 2^9), `layers` (for each of the 5 layers: `layer`,
  `tree` address, `leaf`, `adrs_prefix` = layer byte || 8-byte big-endian tree address, and `sig_offset` of that
  layer's 704-byte XMSS signature), `hits` (every grind target the message meets) and `fills` (the targets it was
  kept for);
- negatives: `base_id` (always the `hi-all` row: one fixed signature), `R` and the same digest fields and
  `layers` as positives, here for the digest a verifier derives from the row's own input (the base's digest,
  except on replay rows), and `mutation`: `kind` `layer-swap` (`layers`, `ranges`), `auth-move` (`from_layer`,
  `to_layer`, `range_from`, `range_to`), `layer-count` (`op` drop or dup, `layer`, `layers_in_sig`) or `replay`
  (the replay `counter`, `same_as_base`, `hits`, `fills`); plus `bytes_changed` and `sig_len` where they apply.

Grind targets: `l<j>-leaf0` / `l<j>-leaf511` (layer j signs at leaf 0 / 511), `l12-leaf0` / `l12-leaf511`
(layers 1 and 2 together), `hi-all` (every discarded bit of both fields set), `tree-f0` / `tree-0f` (first byte
of the tree field), `tree-top13-ones` / `tree-top13-zero` (tree field bits 39..27), `leaf-fe` / `leaf-01` (first
byte of the leaf field). Replay targets: `replay-leaf-hi`, `replay-tree-hi`, `replay-both-hi`.

## Re-running

The job ran in an isolated Linux container (Python 3.14.4, g++ 15.2.0, rustc 1.99.0). The only online step was `cargo fetch` for the wallet driver; the pin check, both builds,
generation and all verdicts ran with the network off. To repeat it, lay the files out under the names `run.sh`
uses and copy the pinned upstream files beside them:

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
cargo fetch --locked                       # online
sh run.sh                                  # offline; exit 0 = no divergence, 3 = divergence, 4 = checker failed
```

`run.sh` writes `out/vectors.jsonl` and `out/results.tsv` with the generator's placeholder id prefix
(`TVS_PLACEHOLDER` in `generate.py`). Replace it with this set's id (or run `merge_results.py out --tvs-id <id>`)
before comparing the output with the files here. The run is deterministic: fixed published seed,
counter-suffixed messages, deterministic stateless signing (`opt_rand` none).

Contributor code: run it only in a container with the network off (protocol F2).
