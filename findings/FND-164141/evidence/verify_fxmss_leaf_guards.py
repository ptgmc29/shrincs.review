#!/usr/bin/env python3
"""Standalone read-only verification of FXMSS leaf Gate 7 guard omissions.

Runs against a local checkout of SHRINCS/libshrincs at commit
8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full).
"""

from pathlib import Path
import re
import subprocess
import sys

EXPECTED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"

CITED_FILES = [
    "proof/audit/guards.v",
    "proof/audit/guard_inventory.v.in",
    "proof/audit/check.sh",
    "proof/internal/ssprove/fxmss/leaf/fixed_batch.v",
    "proof/internal/ssprove/fxmss/leaf/batch.v",
    "proof/internal/ssprove/fxmss/leaf/known_message_game.v",
    "proof/internal/ssprove/fxmss/guard/batch.v",
    "proof/internal/ssprove/fxmss/guard/leaf.v",
    "proof/internal/ssprove/fxmss/games.v",
]


def git_out(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/src/libshrincs-full")
    head = git_out(repo, "rev-parse", "HEAD")
    print(f"repo_head={head}")
    assert head == EXPECTED_COMMIT, f"expected {EXPECTED_COMMIT}, got {head}"

    print("\n=== 1. Git blob SHA-1 verification ===")
    for rel in CITED_FILES:
        blob = git_out(repo, "rev-parse", f"HEAD:{rel}")
        print(f"  {rel}: {blob}")

    proof = repo / "proof"
    guards_src = (proof / "audit/guards.v").read_text(encoding="utf-8")
    inv_v_in = (proof / "audit/guard_inventory.v.in").read_text(encoding="utf-8")

    print("\n=== 2. All Definition G_* under proof/internal/ssprove (non-guard) ===")
    g_defs = []
    for p in sorted((proof / "internal/ssprove").rglob("*.v")):
        if "guard" in p.parts:
            continue
        txt = p.read_text(encoding="utf-8")
        for m in re.finditer(r"Definition\s+(G_\w+)([^.]*)\.", txt, re.S):
            name, rest = m.group(1), m.group(2)
            head_sig = rest.split(":=")[0]
            body = rest.split(":=", 1)[1] if ":=" in rest else ""
            uses_link = "∘" in body
            has_game_type = bool(re.search(r":\s*(?:bool\s*->\s*)?game\b", head_sig))
            g_defs.append((str(p.relative_to(proof)), name, has_game_type, uses_link))

    linked_games = [x for x in g_defs if x[3]]
    print(f"  Total Definition G_* in internal/ssprove (non-guard): {len(g_defs)}")
    print(f"  Definitions composed via sep_link (`∘`, inferred type nom_package, not `game ?E`): {len(linked_games)}")
    for rel, name, _, _ in linked_games:
        print(f"    {name:20s} ({rel})")
    assert len(g_defs) == 36
    assert [x[1] for x in linked_games] == [
        "G_leaf_batch_ud",
        "G_leaf_batch_pre",
        "G_fixed_ud",
        "G_fixed_pre",
    ]
    assert "| game ?E => found" in inv_v_in

    print("\n=== 3. Zero guard lemmas and zero Check pins for G_fixed_ud and G_fixed_pre ===")
    assert "leaf.fixed_batch" in guards_src, "guards.v imports leaf.fixed_batch at L2330"
    for name in ["G_fixed_ud", "G_fixed_pre", "G_leaf_batch_ud", "G_leaf_batch_pre", "G_known_message"]:
        n_guards = len(re.findall(r"\b" + name + r"\b", guards_src))
        n_guard_files = sum(
            len(re.findall(r"\b" + name + r"\b", gp.read_text(encoding="utf-8")))
            for gp in (proof / "internal/ssprove").rglob("*.v")
            if "guard" in gp.parts
        )
        print(f"  {name:20s}: occurrences in guards.v={n_guards:2d}, in guard/*.v={n_guard_files:2d}")
        if name in ("G_fixed_ud", "G_fixed_pre"):
            assert n_guards == 0 and n_guard_files == 0

    print("\n=== 4. fxmss/guard/batch.v docstring vs actual lemmas ===")
    batch_guard = (proof / "internal/ssprove/fxmss/guard/batch.v").read_text(encoding="utf-8")
    batch_lemmas = re.findall(r"Lemma\s+(\w+)", batch_guard)
    doc_mentions_eval = "EVAL does not consult the distinguishing bit" in re.sub(r"\s+", " ", batch_guard)
    code_body = batch_guard.split("Lemma ", 1)[1]
    eval_in_lemmas = len(re.findall(r"\bEVAL\b", code_body))
    gen_in_lemmas = len(re.findall(r"\bleaf_batch_gen\b", code_body))
    fail_in_lemmas = len(re.findall(r"Pr_code\s+fail", code_body))
    print(f"  docstring claims EVAL guard: {doc_mentions_eval}")
    print(f"  lemmas ({len(batch_lemmas)}): {batch_lemmas}")
    print(f"  lemma occurrences: EVAL={eval_in_lemmas}, leaf_batch_gen={gen_in_lemmas}, Pr_code fail={fail_in_lemmas}")
    assert doc_mentions_eval and len(batch_lemmas) == 3
    assert eval_in_lemmas == 0 and gen_in_lemmas == 0 and fail_in_lemmas == 0

    print("\n=== 5. fxmss/guard/leaf.v omissions on G_known_message ===")
    km_game = (proof / "internal/ssprove/fxmss/leaf/known_message_game.v").read_text(encoding="utf-8")
    leaf_guard = (proof / "internal/ssprove/fxmss/guard/leaf.v").read_text(encoding="utf-8")
    km_gen_body = km_game.split("Definition known_message_gen_body", 1)[1].split("Definition known_message_sign_body", 1)[0]
    km_sign_body = km_game.split("Definition known_message_sign_body", 1)[1].split("Definition known_message_check_body", 1)[0]
    gen_asserts = re.findall(r"#assert\s+[^;]+", km_gen_body)
    sign_guards = re.findall(r"(?:getSome\s+\w+|#assert\s+[^;]+)", km_sign_body)
    print(f"  known_message_gen_body guards ({len(gen_asserts)}): {[g.strip() for g in gen_asserts]}")
    print(f"  known_message_sign_body guards ({len(sign_guards)}): {[g.strip() for g in sign_guards]}")
    assert len(gen_asserts) == 3 and len(sign_guards) == 3

    km_section = leaf_guard.split("leaf.known_message_game.", 1)[1]
    km_lemmas = re.findall(r"Lemma\s+(\w+)", km_section)
    lo_section = leaf_guard.split("leaf.known_message_game.", 1)[0]
    lo_lemmas = re.findall(r"Lemma\s+(\w+)", lo_section)
    print(f"  G_leaf_opening lemmas ({len(lo_lemmas)}): {lo_lemmas}")
    print(f"  G_known_message lemmas ({len(km_lemmas)}): {km_lemmas}")
    assert len(lo_lemmas) == 5 and len(km_lemmas) == 3
    assert all("gen" not in lm and "eval" not in lm for lm in km_lemmas)
    assert "known_message_sign_body" in km_section and "Pr_code fail" not in km_section.split("Lemma known_message_sign_consumes_failed", 1)[1]

    print("\nALL_ASSERTIONS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
