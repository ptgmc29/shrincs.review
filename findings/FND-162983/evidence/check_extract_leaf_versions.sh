#!/bin/sh
# Run notes for check_extract_leaf_versions (the test source is check_extract_leaf_versions.rs).
#
# Host side, download and export only (nothing is built on the host):
#   git archive pin/ext-bdk-hashcover-miniscript | tar -x -C work/pin     # SatoshiPortal/bdk-hashcover, 6db34cb1
#   in the copy only: set [workspace] members = [] in work/pin/Cargo.toml (drops the bench and fuzz members)
#   copy the .rs to work/pin/tests/q05_extract_leaf_versions.rs
#   (cd work/pin && cargo generate-lockfile && cargo vendor ../vendor)   # download only
#
# Container run (no network, read-only root, dropped capabilities), with work/ as the mounted folder:
#   docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
#     --tmpfs /work:exec,size=4g,mode=1777 --tmpfs /tmp:exec,size=1g,mode=1777 \
#     -e CARGO_HOME=/work/cargo-home -e CARGO_TARGET_DIR=/work/target -e HOME=/work/home \
#     -v "$PWD/work":/src:ro rust:1-bookworm sh /src/container-run.sh
#
# container-run.sh copies /src to /work, points the crate at the vendored sources, and runs:
#   cargo test --offline --test q05_extract_leaf_versions -- --nocapture
#
# Output: check_extract_leaf_versions.log (rustc 1.100.1).
