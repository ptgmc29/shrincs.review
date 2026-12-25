#!/bin/sh
# Run notes for check_filestatestore_restore (the harness is check_filestatestore_restore.rs).
#
# Host side, download and export only (nothing is built on the host):
#   git archive 30a15c69 | tar -x -C work/pin           # SatoshiPortal/bdk-hashcover, pin/ext-bdk-hashcover
#   git archive 6db34cb1 | tar -x -C work/miniscript    # same repo, pin/ext-bdk-hashcover-miniscript
#   mkdir -p work/harness/src; copy the .rs to work/harness/src/main.rs and the .Cargo.toml to work/harness/Cargo.toml
#   copy the .Cargo.lock to work/harness/Cargo.lock (generated with cargo generate-lockfile)
#   (cd work/harness && cargo vendor ../vendor)          # download only
#
# Container run (no network, read-only root, dropped capabilities), with work/ as the mounted folder:
#   docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
#     --tmpfs /work:exec,size=6g,mode=1777 --tmpfs /tmp:exec,size=1g,mode=1777 \
#     -e CARGO_HOME=/work/cargo-home -e CARGO_TARGET_DIR=/work/target -e HOME=/work/home \
#     -v "$PWD/work":/src:ro rust:1-bookworm sh /src/container-run.sh
#
# container-run.sh (inside the container) copies /src to /work, points the harness at the vendored crates,
# and runs the check:
#   cp -r /src/. /work/; cd /work/harness; mkdir -p .cargo
#   printf '[source.crates-io]\nreplace-with = "vendored-sources"\n\n[source.vendored-sources]\ndirectory = "../vendor"\n' > .cargo/config.toml
#   rustc --version; cargo --version; cargo run --offline --release
#
# Output: check_filestatestore_restore.log. The toolchain in the image is rustc 1.100.1.
