# ADP-000001: Offline Crosstest Adapter for `PIN-R4-libshrincs-full` (`proof/spec.v`)

Reusable offline crosstest adapter wrapping the full-SHRINCS Rocq specification in
`PIN-R4-libshrincs-full` (`SHRINCS/libshrincs`, branch `ssprove/shrincs-rom`, commit
`8d3798fe60f03e12ad71669e55e1e993d7737029`, BIP window
`4fe68e3a68fd58be6b0e19436ff6fb7a3357a291`) via OCaml extraction from ephemeral
`ShrincsExt` derivatives; `equiv_check.v` kernel-checks equivalence of the 6 substituted helper
definitions plus 6 finite SHA-256 differential KATs against unmodified
`Shrincs.sha256.sha256_bytes`.

`shrincs_sf_consume` (defined in `proof/schemes.v:303-315`, blob
`aace82b5f5212531a8e1a7fa1ea01a98eb7cc055`) is mechanically sliced verbatim by
`prepare_extract.py` into ephemeral `consume_ext.v` because `proof/schemes.v` imports
SSProve's `games.v`.

No upstream source files, compiled binaries, or vector corpora are copied into this
repository. Upstream excerpts/notices follow the MIT License
(`Copyright (c) 2026 remix7531 <remix7531@mailbox.org>`).

## Files

- `ADP-000001.md`: adapter record and trust-boundary documentation
- `prepare_extract.py`: regex-anchored ephemeral build-time transform generating
  `ShrincsExt.{sha256_ext,spec_ext}` from unmodified `proof/sha256.v` and
  `proof/spec.v`, emitting a SHA-256 transform manifest
- `equiv_check.v`: Rocq kernel-checked equivalence lemmas (`eq_word_eqb`,
  `eq_seq_word_eqb`, `eq_bytes_eqb`, `eq_nat_eqb`, `eq_wadd32`, `eq_wnot32`) plus
  `sha256_ext` vs unmodified `Shrincs.sha256` boundary KATs
- `extract_all.v`: Rocq extraction driver exporting `ShrincsExt.spec_ext` entry points,
  all 12 `Address` constructors, `shrincs_sf_consume_impl`, and pure Rocq-extracted
  `ext_sha256_rocq` (`ExtrOcamlNatInt` bounded-`nat` precondition documented in-file)
- `sha_hook.ml`: pure-OCaml `Int32` FIPS 180-4 SHA-256 hook (default `"native"`
  backend) with selectable `--sha256-backend=extracted` backed by `ext_sha256_rocq`
  and cross-checked on 7 boundary messages in `--self-test`
- `adapter.ml`: two-phase OCaml CLI (`compute_vector` strictly separated from
  `adjudicate_vector`) supporting one-shot `shrincs-vector/1` (`run_tvs.py`),
  unified `one_shot_ops` (62 ops: 45 direct + 17 aliases/corpus ops) vs accurate
  `raw_ndjson_ops` (45 direct ops), operation-aware `keys` map lookup & validation,
  `--ndjson`, `--capabilities`, `--self-test`, `--slow`, `--allow-unbounded-depth`,
  and `--sha256-backend=native|extracted`
- `build.sh`: offline (`--pull=never --network none`) build recipe pinned to immutable
  digest `shrincs-rocq@sha256:705c292f6593c204d14d2469cb2c1104b56f96f49ac0b5928a3fa4874a11918e`;
  verifies commit and `proof/{spec,sha256,schemes}.v` blob SHAs, runs `equiv_check.v`,
  compiles with `ocamlopt -O3`, runs `--self-test`, and writes `build_provenance.json`
- `manifest.json`: SHA-256 integrity manifest for all 10 R4 corpus JSONL files, exact
  sweep shard counts (`513`, `512`, `256`), and per-row expected
  `(status, category, detail)` for all 390 primary rows (fast + `--slow`)
- `replay.py`: deterministic replay and adversarial validation harness enforcing
  `manifest.json`, monotonic per-vector deadlines with non-blocking pipes/stderr drain,
  `--capabilities` + callable op smoke checks, 20 negative/keys tests, input-independence
  verification, `out_of_domain_bool_shape` / `out_of_range` ordering, and 20-row
  raw-bytes determinism
- `vm_spotcheck.py`: offline 20-lemma Rocq kernel `vm_compute` spot-check verifying
  pin commit/blobs, `--capabilities`, host-asserted `shrincs_sf_leaf_select` boundaries
  (`0000`, `0208`, `0001`, `0101`), `shrincs_sf_consume` transitions (incl. `u64_max`),
  4 of 12 Address constructors, `F`, `H_grind`, `sha256`, `base_2b`,
  `wots_c_map_digest`, stateless `slh_dsa_verify`, and `shrincs_verify`

## Build (offline, `--pull=never --network none`)

```bash
./build.sh /path/to/libshrincs /path/to/out-dir
```

## Run

```bash
# Capabilities declaration
./out-dir/shrincs-libshrincs-full-adapter --capabilities

# Self-test (native SHA-256 vs ext_sha256_rocq + leaf-select & consume boundaries)
./out-dir/shrincs-libshrincs-full-adapter --self-test

# Direct run_tvs.py one-shot mode
python3 crosstest/harness/run_tvs.py --bin-dir ./out-dir crosstest/vectors/TVS-000049

# Deterministic replay across all 7 R4 corpora (390 primary + 1,281 sweeps = 1,671 rows)
python3 replay.py --adapter ./out-dir/shrincs-libshrincs-full-adapter --include-sweeps --check-determinism

# Rocq kernel vm_compute spot-check (20 lemmas)
python3 vm_spotcheck.py --libshrincs /path/to/libshrincs --adapter ./out-dir/shrincs-libshrincs-full-adapter
```
