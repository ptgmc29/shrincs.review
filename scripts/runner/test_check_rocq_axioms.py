#!/usr/bin/env python3
"""Unit tests for scripts/runner/check-rocq-axioms.py (T-18)."""

from __future__ import annotations

import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check-rocq-axioms.py"
SPEC = importlib.util.spec_from_file_location("check_rocq_axioms", SCRIPT_PATH)
assert SPEC and SPEC.loader
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class CheckRocqAxiomsTests(unittest.TestCase):
    def _scan_text(self, text: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "Sample.v"
            p.write_text(text, encoding="utf-8")
            return MOD.scan_file(p)

    def test_clean_rocq_with_nested_comments_strings_and_closed_section_passes(self) -> None:
        src = """
        (* Outer comment (* nested Axiom bad : False. Admitted. Declare ML Module "x". *) still comment *)
        (* String inside comment with closing marker: "*)" still comment *)
        Definition msg := "Admitted Axiom Parameter -type-in-type".
        Section LocalProof.
          Variable n : nat.
          Hypothesis H : n = n.
          Lemma sec_ok : n = n.
          Proof. exact H. Qed.
        End LocalProof.
        Theorem top_ok : forall x : nat, x = x.
        Proof. intros x. reflexivity. Qed.
        """
        self.assertEqual(self._scan_text(src), [])

    def test_static_scanner_rejects_all_forbidden_rocq_constructs(self) -> None:
        cases = [
            ("Theorem t : False. Proof. Admitted.", "admitted"),
            ("Theorem t : False. Proof. admit. Qed.", "admit"),
            ("Axiom bad : False.", "custom-axiom"),
            ("Axioms bad1 bad2 : False.", "custom-axiom"),
            ("Parameter p : False.", "parameter"),
            ("Conjecture c : False.", "conjecture"),
            ("Variable v : False.", "global-variable"),
            ("Hypothesis h : False.", "global-variable"),
            ("Section Unclosed. Variable v : False.", "global-variable"),
            ('Declare ML Module "evil_plugin".', "declare-ml-module"),
            ('Load "other.v".', "load"),
            ('Redirect "out.txt" Print nat.', "redirect"),
            ("Extraction nat.", "extract"),
            ("Extract Constant foo => \"bar\".", "extract"),
            ("#[bypass_check(guard)] Fixpoint f (n : nat) : nat := f n.", "unsafe"),
            ("Unsafe Definition x := 0.", "unsafe"),
            ("Set Type in Type.", "type-in-type"),
            ("(* ok *) -type-in-type", "unsafe-flag"),
            ("-bypass-qed", "unsafe-flag"),
            ("-impredicative-set", "unsafe-flag"),
            ("-indices-matter", "unsafe-flag"),
            ("-allow-sprop", "unsafe-flag"),
        ]
        for snippet, expected_kind in cases:
            with self.subTest(snippet=snippet):
                kinds = [v["kind"] for v in self._scan_text(snippet)]
                self.assertIn(expected_kind, kinds)

    def test_project_file_unsafe_flags_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "Good.v").write_text("Theorem ok : True. Proof. exact I. Qed.\n", encoding="utf-8")
            (root / "_CoqProject").write_text("-arg -type-in-type\nGood.v\n", encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--rocq-dir", str(root), str(root)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r.returncode, 1)
            payload = json.loads(r.stdout)
            self.assertEqual([v["kind"] for v in payload["violations"]], ["unsafe-flag"])

    def test_symlinks_under_rocq_tree_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as outside_td:
            root = Path(td)
            (root / "Good.v").write_text("Theorem ok : True. Proof. exact I. Qed.\n", encoding="utf-8")
            outside_v = Path(outside_td) / "Outside.v"
            outside_v.write_text("Theorem ok : True. Proof. exact I. Qed.\n", encoding="utf-8")
            (root / "Link.v").symlink_to(outside_v)

            with self.assertRaises(MOD.SymlinkError):
                MOD.collect_rocq_files([str(root)])

            r = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--rocq-dir", str(root), str(root)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r.returncode, 1)
            payload = json.loads(r.stdout)
            self.assertIn("symlink-rejected", [v["kind"] for v in payload["violations"]])

    def test_run_rocq_fails_closed_without_checker_and_verifies_kernel_and_assumptions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vfile = root / "Demo.v"
            vfile.write_text(
                "Theorem t1 : True. Proof. exact I. Qed.\n"
                "Lemma t2 : True. Proof. exact I. Qed.\n",
                encoding="utf-8",
            )
            vofile = root / "Demo.vo"
            vofile.write_bytes(b"fake-vo")

            empty_bin = root / "empty_bin"
            empty_bin.mkdir()

            # 1. Missing rocqchk & coqchk fails closed.
            r_missing = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--rocq-dir", str(root), "--run-rocq", str(root)],
                env={"PATH": str(empty_bin)},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_missing.returncode, 1)
            self.assertEqual(json.loads(r_missing.stdout)["violations"][0]["kind"], "toolchain-missing")

            bin_dir = root / "bin"
            bin_dir.mkdir()
            fake_chk = bin_dir / "rocqchk"
            fake_chk.write_text(
                """#!/usr/bin/env python3
import os, sys
if os.environ.get("FAKE_CHK_FAIL") == "1":
    print("kernel verification failed")
    sys.exit(1)
print("Modules were successfully checked")
sys.exit(0)
""",
                encoding="utf-8",
            )
            fake_chk.chmod(fake_chk.stat().st_mode | stat.S_IXUSR)

            fake_coqc = bin_dir / "coqc"
            fake_coqc.write_text(
                """#!/usr/bin/env python3
import os, sys
mode = os.environ.get("FAKE_ASSUMP_MODE", "closed")
if mode == "closed":
    print("Closed under the global context")
    print("Closed under the global context")
    sys.exit(0)
elif mode == "axiom":
    print("Axioms:")
    print("sneaky_ax : False")
    sys.exit(0)
else:
    print("Closed under the global context")
    sys.exit(0)
""",
                encoding="utf-8",
            )
            fake_coqc.chmod(fake_coqc.stat().st_mode | stat.S_IXUSR)

            base_env = {**os.environ, "PATH": f"{bin_dir}:{os.environ.get('PATH', '')}"}

            # 2. Clean kernel check + closed Print Assumptions passes.
            r_ok = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--rocq-dir", str(root), "--run-rocq", str(root)],
                env={**base_env, "FAKE_ASSUMP_MODE": "closed"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_ok.returncode, 0, r_ok.stdout + r_ok.stderr)
            self.assertEqual(json.loads(r_ok.stdout)["violations"], [])

            # 3. Kernel failure fails closed.
            r_kfail = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--rocq-dir", str(root), "--run-rocq", str(root)],
                env={**base_env, "FAKE_CHK_FAIL": "1"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_kfail.returncode, 1)
            self.assertEqual(json.loads(r_kfail.stdout)["violations"][0]["kind"], "kernel-check-failed")

            # 4. Axiomatized Print Assumptions fails closed.
            r_ax = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--rocq-dir", str(root), "--run-rocq", str(root)],
                env={**base_env, "FAKE_ASSUMP_MODE": "axiom"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_ax.returncode, 1)
            self.assertEqual(json.loads(r_ax.stdout)["violations"][0]["kind"], "non-closed-assumptions")

            # 5. Missing .vo fails closed.
            vofile.unlink()
            r_novo = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--rocq-dir", str(root), "--run-rocq", str(root)],
                env={**base_env, "FAKE_ASSUMP_MODE": "closed"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_novo.returncode, 1)
            self.assertEqual(json.loads(r_novo.stdout)["violations"][0]["kind"], "missing-vo")


if __name__ == "__main__":
    unittest.main()
