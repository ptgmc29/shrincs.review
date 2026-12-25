#!/usr/bin/env python3
"""Ephemeral build-time transform preparing ShrincsExt.{sha256_ext,spec_ext}
from a read-only pinned checkout of SHRINCS/libshrincs (MIT, Copyright (c) 2026
remix7531 <remix7531@mailbox.org>).

Whole upstream files are never committed to shrincs.review. This script contains
minimal regex/literal replacement anchors (covered by the upstream MIT license)
to eliminate the three mathcomp HB/ComNzRing constants carrying prod-in-Prop
instances during Rocq 9.2.1 OCaml extraction:
  1. eq_op (==) on word/Bytes/nat -> word_eqb / bytes_eqb / nat_eqb
  2. GRing.add (+) on u32         -> wadd32
  3. wnot (~.) on u32             -> wnot32
  4. HB.lock Definition sha256    -> hookable sha256_hook_bytes

Additionally prints SHA-256 digests of inputs and outputs (plus the verbatim
sliced `shrincs_sf_consume` definition from `proof/schemes.v`) so build.sh records
exact transform provenance. `equiv_check.v` kernel-checks equivalence of the 6
substituted helper definitions (`eq_word_eqb`, `eq_seq_word_eqb`, `eq_bytes_eqb`,
`eq_nat_eqb`, `eq_wadd32`, `eq_wnot32`) plus 6 finite SHA-256 differential KATs
against unmodified `Shrincs.sha256.sha256_bytes`.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sub_once(text: str, pattern: str, repl: str, label: str) -> str:
    new_text, count = re.subn(pattern, repl, text, count=1, flags=re.MULTILINE)
    if count != 1:
        raise AssertionError(f"{label}: expected 1 match for {pattern!r}, got {count}")
    return new_text


def main() -> int:
    if len(sys.argv) != 3:
        print(f"usage: {sys.argv[0]} <libshrincs/proof> <out_dir>", file=sys.stderr)
        return 2

    src_dir = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    sha_src = src_dir / "sha256.v"
    spec_src = src_dir / "spec.v"

    # 1. Transform sha256.v (only operational rewrites; SS 6.4+ proof/KAT tail omitted)
    sha = sha_src.read_text(encoding="utf-8")
    sha = sub_once(
        sha,
        r"^Local Open Scope Z_scope\.$",
        "Local Open Scope Z_scope.\n"
        "Definition wadd32 (a b : u32) : u32 := wrepr U32 (Z.add (wunsigned a) (wunsigned b)).\n"
        "Definition wnot32 (x : u32) : u32 := wxor x (wrepr U32 (-1)).",
        "sha256.v scope anchor",
    )
    sha = sub_once(
        sha,
        r"\(\(\~\.\s*x\)\s*\.\&\s*z\)",
        "((wnot32 x) .& z)",
        "sha256.v Ch wnot",
    )
    sha = sub_once(
        sha,
        r"rcons W \(sigma1 \(nth w32_0 W \(t - 2\)\)\s*\+\s*nth w32_0 W \(t - 7\)\s*\+\s*sigma0 \(nth w32_0 W \(t - 15\)\)\s*\+\s*nth w32_0 W \(t - 16\)\)%R\.",
        "rcons W (wadd32 (wadd32 (wadd32 (sigma1 (nth w32_0 W (t - 2))) "
        "(nth w32_0 W (t - 7))) (sigma0 (nth w32_0 W (t - 15)))) "
        "(nth w32_0 W (t - 16))).",
        "sha256.v sched_step",
    )
    sha = sub_once(
        sha,
        r"let T1 := \(h \+ Sigma1 e \+ Ch e f g \+ Kt \+ Wt\)%R in\s*"
        r"let T2 := \(Sigma0 a \+ Maj a b c\)%R in\s*"
        r"\(\(T1 \+ T2\)%R, a, b, c, \(d \+ T1\)%R, e, f, g\)\.",
        "let T1 := wadd32 (wadd32 (wadd32 (wadd32 h (Sigma1 e)) (Ch e f g)) Kt) Wt in\n"
        "  let T2 := wadd32 (Sigma0 a) (Maj a b c) in\n"
        "  (wadd32 T1 T2, a, b, c, wadd32 d T1, e, f, g).",
        "sha256.v round",
    )
    sha = sub_once(
        sha,
        r"\[seq \(x\.1 \+ x\.2\)%R \| x <- zip \(list_of_state \(rounds H M\)\) H\]\.",
        "[seq wadd32 x.1 x.2 | x <- zip (list_of_state (rounds H M)) H].",
        "sha256.v compress_words",
    )
    cut = sha.find("(** ** SS 6.4")
    if cut != -1:
        sha = sha[:cut]
        sha_cut_applied = True
    else:
        sha_cut_applied = False
    sha_out = out_dir / "sha256_ext.v"
    sha_out.write_text(sha, encoding="utf-8")

    # 2. Transform spec.v
    spec = spec_src.read_text(encoding="utf-8")
    spec = sub_once(
        spec,
        r"^Abbreviation Bytes n := \(n\.-tuple \(word U8\)\) \(only parsing\)\.$",
        "Abbreviation Bytes n := (n.-tuple (word U8)) (only parsing).\n\n"
        "Definition word_eqb {ws : wsize} (a b : word ws) : bool :=\n"
        "  Z.eqb (wunsigned a) (wunsigned b).\n"
        "Fixpoint seq_word_eqb {ws : wsize} (a b : seq (word ws)) : bool :=\n"
        "  match a, b with\n"
        "  | nil, nil => true\n"
        "  | x :: xs, y :: ys => andb (word_eqb x y) (seq_word_eqb xs ys)\n"
        "  | _, _ => false\n"
        "  end.\n"
        "Definition bytes_eqb {n : nat} (a b : Bytes n) : bool :=\n"
        "  seq_word_eqb (tval a) (tval b).\n"
        "Definition nat_eqb (a b : nat) : bool := Nat.eqb a b.\n",
        "spec.v Bytes anchor",
    )
    spec = sub_once(
        spec,
        r"HB\.lock Definition sha256 \(message : seq UInt8\) : Bytes 32 :=\s*"
        r"int_to_bytes \(Shrincs\.sha256\.sha256 \[seq wunsigned b \| b <- message\]\) 32\.",
        "Parameter sha256_hook_bytes : seq Z -> seq Z.\n"
        "Definition sha256 (message : seq UInt8) : Bytes 32 :=\n"
        "  slice [seq wrepr U8 b | b <- sha256_hook_bytes [seq wunsigned x | x <- message]] 0 32.",
        "spec.v HB.lock sha256",
    )

    # Replace computational == operators (exact match counts asserted)
    eq_repls = [
        (r"sumn indexes == WOTS_C_CONSTANT_SUM", "nat_eqb (sumn indexes) WOTS_C_CONSTANT_SUM", 2),
        (r"height == 0", "nat_eqb height 0", 2),
        (r"message == sl_root\.", "bytes_eqb message sl_root.", 1),
        (r"node_depth == Z\.to_nat \(wunsigned tree_depth\)", "nat_eqb node_depth (Z.to_nat (wunsigned tree_depth))", 1),
        (r"node_index == uint U64 1", "word_eqb node_index (uint U64 1)", 1),
        (r"node_index == uint U64 0", "word_eqb node_index (uint U64 0)", 1),
        (r"leaf_depth == Z\.to_nat \(wunsigned tree_depth\)", "nat_eqb leaf_depth (Z.to_nat (wunsigned tree_depth))", 2),
        (r"leaf_index == uint U64 1", "word_eqb leaf_index (uint U64 1)", 1),
        (r"size signature == 2 \+ WOTS_C_CHAINS_SIZE \+ leaf_depth \* 16", "nat_eqb (size signature) (2 + WOTS_C_CHAINS_SIZE + leaf_depth * 16)", 1),
        (r"\(tree_index %/ 2 \^ j\) %% 2 == 1", "nat_eqb ((tree_index %/ 2 ^ j) %% 2) 1", 1),
        (r"size signature == SPHX_SIGNATURE_SIZE", "nat_eqb (size signature) SPHX_SIGNATURE_SIZE", 1),
        (r"tree_shape == FXMSS_SHAPE_UNBALANCED", "word_eqb tree_shape FXMSS_SHAPE_UNBALANCED", 3),
        (r"tree_shape == FXMSS_SHAPE_BALANCED", "word_eqb tree_shape FXMSS_SHAPE_BALANCED", 5),
        (r"tree_depth == 0", "nat_eqb tree_depth 0", 1),
        (r"nth \(uint U8 0\) sf_structure 0 == FXMSS_SHAPE_BALANCED", "word_eqb (nth (uint U8 0) sf_structure 0) FXMSS_SHAPE_BALANCED", 2),
        (r"indicator == uint U8 FXMSS_HEIGHT", "word_eqb indicator (uint U8 FXMSS_HEIGHT)", 2),
        (r"size signature == shrincs_sf_signature_size leaf_height", "nat_eqb (size signature) (shrincs_sf_signature_size leaf_height)", 1),
        (r"root == sf_root", "bytes_eqb root sf_root", 2),
    ]
    repl_counts = {}
    for pat, rep, expected_count in eq_repls:
        spec, n = re.subn(pat, rep, spec)
        if n != expected_count:
            raise AssertionError(
                f"eq replacement count mismatch for {pat!r}: expected {expected_count}, got {n}"
            )
        repl_counts[pat] = n

    body_after_concat = spec[spec.index("Definition concat ") :]
    leftover = [
        line for line in body_after_concat.splitlines() if "==" in line.split("(*")[0]
    ]
    if leftover:
        raise AssertionError(f"Unreplaced == operators in spec_ext.v: {leftover}")

    spec_out = out_dir / "spec_ext.v"
    spec_out.write_text(spec, encoding="utf-8")

    # 3. Mechanically slice shrincs_sf_consume verbatim from proof/schemes.v (H05)
    schemes_src = src_dir / "schemes.v"
    schemes_text = schemes_src.read_text(encoding="utf-8")
    m = re.search(
        r"(Definition shrincs_sf_consume\b.*?\n\s*else \(None, None\)\.)",
        schemes_text,
        flags=re.DOTALL,
    )
    if not m:
        raise AssertionError("failed to slice Definition shrincs_sf_consume from proof/schemes.v")
    consume_body = m.group(1)
    consume_v = (
        "From Stdlib Require Import BinInt.\n"
        "From mathcomp Require Import boot algebra.\n"
        "From SSProve.Crypt Require Import jasmin_word jasmin_wsize.\n"
        "From ShrincsExt Require Import spec_ext.\n\n"
        "(* Verbatim slice from pinned proof/schemes.v (H05) *)\n"
        + consume_body
        + "\n"
    )
    consume_out = out_dir / "consume_ext.v"
    consume_out.write_text(consume_v, encoding="utf-8")

    report = {
        "sha256_src_sha256": sha256_file(sha_src),
        "spec_src_sha256": sha256_file(spec_src),
        "schemes_src_sha256": sha256_file(schemes_src),
        "sha256_ext_sha256": sha256_file(sha_out),
        "spec_ext_sha256": sha256_file(spec_out),
        "consume_ext_sha256": sha256_file(consume_out),
        "consume_slice_sha256": hashlib.sha256(consume_body.encode("utf-8")).hexdigest(),
        "sha256_ss64_tail_omitted": sha_cut_applied,
        "eq_replacements": len(repl_counts),
        "total_eq_sites_replaced": sum(repl_counts.values()),
    }
    (out_dir / "transform_manifest.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
