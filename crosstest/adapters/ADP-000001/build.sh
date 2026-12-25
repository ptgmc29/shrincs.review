#!/usr/bin/env bash
# Offline build recipe for ADP-000001 (PIN-R4-libshrincs-full, proof/spec.v).
#
# Usage:
#   ./build.sh <path-to-SHRINCS/libshrincs-checkout> <output-dir> [docker-image-ref]
#
# Uses --pull=never and --network none against an immutable image digest by
# default, verifies pinned commit and blob SHAs, compiles unmodified
# Shrincs.sha256 and Shrincs.spec, generates ephemeral ShrincsExt copies,
# runs kernel-checked equiv_check.v, extracts shrincs_spec.ml, compiles with
# ocamlopt -O3, runs --self-test, and writes build_provenance.json.
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "usage: $0 <libshrincs-checkout> <output-dir> [docker-image-ref]" >&2
  exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$1" && pwd)"
OUT_DIR="$(mkdir -p "$2" && cd "$2" && pwd)"
DEFAULT_IMAGE="shrincs-rocq@sha256:705c292f6593c204d14d2469cb2c1104b56f96f49ac0b5928a3fa4874a11918e"
IMAGE="${3:-$DEFAULT_IMAGE}"

PIN_COMMIT="8d3798fe60f03e12ad71669e55e1e993d7737029"
SPEC_BLOB="720ac3c13c19e078a6d648536f3113fff2d744ad"
SHA256_BLOB="654e128a215a208d4bc5fd3b50efd512f1f217ec"
SCHEMES_BLOB="aace82b5f5212531a8e1a7fa1ea01a98eb7cc055"

ACTUAL_COMMIT="$(git -C "$REPO_DIR" rev-parse HEAD)"
if [[ "$ACTUAL_COMMIT" != "$PIN_COMMIT" ]]; then
  echo "error: expected commit $PIN_COMMIT, got $ACTUAL_COMMIT" >&2
  exit 1
fi
ACTUAL_SPEC_BLOB="$(git -C "$REPO_DIR" hash-object proof/spec.v)"
ACTUAL_SHA256_BLOB="$(git -C "$REPO_DIR" hash-object proof/sha256.v)"
ACTUAL_SCHEMES_BLOB="$(git -C "$REPO_DIR" hash-object proof/schemes.v)"
if [[ "$ACTUAL_SPEC_BLOB" != "$SPEC_BLOB" ]]; then
  echo "error: proof/spec.v blob mismatch: expected $SPEC_BLOB, got $ACTUAL_SPEC_BLOB" >&2
  exit 1
fi
if [[ "$ACTUAL_SHA256_BLOB" != "$SHA256_BLOB" ]]; then
  echo "error: proof/sha256.v blob mismatch: expected $SHA256_BLOB, got $ACTUAL_SHA256_BLOB" >&2
  exit 1
fi
if [[ "$ACTUAL_SCHEMES_BLOB" != "$SCHEMES_BLOB" ]]; then
  echo "error: proof/schemes.v blob mismatch: expected $SCHEMES_BLOB, got $ACTUAL_SCHEMES_BLOB" >&2
  exit 1
fi

IMAGE_ID="$(docker image inspect "$IMAGE" --format '{{.Id}}')"
echo "Verified PIN-R4-libshrincs-full ($PIN_COMMIT), building offline via $IMAGE ($IMAGE_ID)..."

docker run --rm --pull=never --network none \
  -v "$REPO_DIR/proof:/src/proof:ro" \
  -v "$SCRIPT_DIR:/adapter:ro" \
  -v "$OUT_DIR:/out" \
  -e "PIN_COMMIT=$PIN_COMMIT" \
  -e "IMAGE_REF=$IMAGE" \
  -e "IMAGE_ID=$IMAGE_ID" \
  "$IMAGE" bash -lc '
set -euo pipefail
WORK="$(mktemp -d)"
trap "rm -rf \"$WORK\"" EXIT

mkdir -p "$WORK/Shrincs" "$WORK/ShrincsExt" "$WORK/extracted"
cp /src/proof/sha256.v /src/proof/spec.v "$WORK/Shrincs/"
FLAGS="-w -deprecated-from-Coq,-notation-overridden,-ambiguous-paths,-notation-incompatible-format -Q $WORK/Shrincs Shrincs -Q $WORK/ShrincsExt ShrincsExt"

echo "[1/6] Compiling unmodified Shrincs.sha256 and Shrincs.spec..."
rocq c $FLAGS "$WORK/Shrincs/sha256.v"
rocq c $FLAGS "$WORK/Shrincs/spec.v"

echo "[2/6] Generating ephemeral ShrincsExt copies..."
python3 /adapter/prepare_extract.py /src/proof "$WORK/ShrincsExt" > "$WORK/transform_manifest.json"
rocq c $FLAGS "$WORK/ShrincsExt/sha256_ext.v"
rocq c $FLAGS "$WORK/ShrincsExt/spec_ext.v"
rocq c $FLAGS "$WORK/ShrincsExt/consume_ext.v"

echo "[3/6] Running kernel-checked equiv_check.v..."
cp /adapter/equiv_check.v "$WORK/equiv_check.v"
rocq c $FLAGS "$WORK/equiv_check.v" > "$WORK/equiv_check.log"

echo "[4/6] Extracting ShrincsExt.{sha256_ext,spec_ext} to OCaml..."
cp /adapter/extract_all.v "$WORK/extracted/extract_all.v"
(cd "$WORK/extracted" && rocq c $FLAGS extract_all.v)

echo "[5/6] Compiling native adapter binary with ocamlopt -O3..."
cp /adapter/sha_hook.ml /adapter/adapter.ml "$WORK/extracted/"
(cd "$WORK/extracted" && \
  ocamlfind ocamlopt -O3 -linkpkg -package zarith,yojson \
    -o /out/shrincs-libshrincs-full-adapter \
    shrincs_spec.mli sha_hook.ml shrincs_spec.ml adapter.ml)

echo "[6/6] Running --self-test and recording build_provenance.json..."
/out/shrincs-libshrincs-full-adapter --self-test > "$WORK/selftest.json"
cat "$WORK/selftest.json"
ROCQ_VER="$(rocq -v | head -n 1)"
OCAML_VER="$(ocaml -version)"
BIN_SHA="$(sha256sum /out/shrincs-libshrincs-full-adapter | awk "{print \$1}")"
python3 - <<PY
import json
from pathlib import Path
prov = {
    "schema": "shrincs-adapter-build/1",
    "adapter": "ADP-000001",
    "pin": "PIN-R4-libshrincs-full",
    "commit": "${PIN_COMMIT}",
    "image_ref": "${IMAGE_REF}",
    "image_id": "${IMAGE_ID}",
    "rocq_version": """${ROCQ_VER}""",
    "ocaml_version": """${OCAML_VER}""",
    "binary_sha256": "${BIN_SHA}",
    "extracted_module": "ShrincsExt.{sha256_ext,spec_ext}",
    "transform": json.loads(Path("$WORK/transform_manifest.json").read_text()),
    "selftest": json.loads(Path("$WORK/selftest.json").read_text()),
}
Path("/out/build_provenance.json").write_text(json.dumps(prov, indent=2, sort_keys=True) + "\n")
PY
ls -lh /out/shrincs-libshrincs-full-adapter /out/build_provenance.json
'
