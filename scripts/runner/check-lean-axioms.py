#!/usr/bin/env python3
"""Offline Lean 4 axiom & sorry audit helper for shrincs.review runner VMs.

Stdlib only (Python 3.12+). Scans Lean proof files under `proofs/lean/` (or specified paths) for:
  1. Static forbidden constructs outside comments/strings (rejecting any file/directory symlinks):
     - `sorry`, `admit`, `sorryAx`, `native_decide`, `ofReduceBool`, `trustCompiler`
       (including guillemet-escaped identifiers such as `«sorryAx»` or `Lean.«ofReduceBool»`),
     - `axiom`/`opaque` declarations (with any modifier, balanced nested attributes, or inline
       prefixes such as `open Foo in axiom ...` or `section; axiom ...`),
     - `unsafe`/`partial` modifiers,
     - `implemented_by`/`extern` attributes (both `@[...]` and command-form `attribute [...]`,
       with balanced nested-bracket parsing).
  2. Optional dynamic audit via `lake env lean` (when `--run-lean` is passed and `lake` is available):
     loads compiled `.olean` module environments programmatically via `Lean.importModules` inside a
     script that ONLY imports `Lean` (NEVER `import {mod}`!), preventing untrusted elaborator,
     syntax, or macro hijacking. Inspects EVERY constant across all imported non-stdlib / project
     modules for custom axioms, opaque declarations, unsafe declarations, `@[implemented_by]`,
     `@[extern]`, and non-standard transitive axioms via `Lean.collectAxioms`.

Outputs a structured JSON summary to stdout and exits 0 iff zero violations are found.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
STD_MODULE_PREFIXES = (
    "Lean",
    "Init",
    "Std",
    "Batteries",
    "Mathlib",
    "Aesop",
    "Qq",
    "ProofWidgets",
    "ImportGraph",
    "Lake",
)
FORBIDDEN_TOKEN_RE = re.compile(
    r"(?<![\w'])(sorryAx|native_decide|sorry|admit|ofReduceBool|trustCompiler)(?![\w'])"
)

_LEAN_COMPONENT = r"(?:«[^»\n]+»|[^\W\d][\w'!?]*)"
_LEAN_NAME = _LEAN_COMPONENT + r"(?:\." + _LEAN_COMPONENT + r")*"

CUSTOM_AXIOM_RE = re.compile(
    r"(?:^|(?<=[\s;]))(axiom|opaque)\s+(" + _LEAN_NAME + r")",
    re.MULTILINE,
)
UNSAFE_MODIFIER_RE = re.compile(
    r"(?:^|(?<=[\s;]))(unsafe|partial)(?![\w'])",
    re.MULTILINE,
)
ATTR_CMD_START_RE = re.compile(
    r"(?:^|(?<=[\s;]))(?:(?:local|scoped)\s+)*attribute\s*\[",
    re.MULTILINE,
)
UNSAFE_ATTR_TOKEN_RE = re.compile(
    r"(?<![\w'])(implemented_by|extern)(?![\w'])"
)
VALID_MODULE_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)*$")
VIOLATION_LINE_RE = re.compile(r"^SHRINCS_VIOLATION\s+([A-Za-z0-9_-]+)\s+(.*)$", re.MULTILINE)
AUDIT_OK_RE = re.compile(r"^SHRINCS_AUDIT_OK\s+checked=(\d+)$", re.MULTILINE)

RAW_STRING_RE = re.compile(r'r(#*)"')
CHAR_LITERAL_RE = re.compile(r"'(?:\\u\{[0-9A-Fa-f]+\}|\\u[0-9A-Fa-f]{4}|\\x[0-9A-Fa-f]{2}|\\.|[^\\'\n])'")


class SymlinkError(ValueError):
    """Raised when a symlink is encountered inside a scanned Lean tree."""

    def __init__(self, violations: list[dict]):
        super().__init__(f"symlink(s) rejected: {len(violations)}")
        self.violations = violations


def _is_ident_char(ch: str) -> bool:
    return bool(ch) and (ch.isalnum() or ch in "_'!?")


def _string_end(src: str, i: int) -> int:
    quote = '"""' if src.startswith('"""', i) else '"'
    j = i + len(quote)
    n = len(src)
    while j < n:
        if src[j] == "\\" and j + 1 < n:
            j += 2
            continue
        if src.startswith(quote, j):
            return j + len(quote)
        j += 1
    return n


def _raw_string_end(src: str, i: int) -> int | None:
    m = RAW_STRING_RE.match(src, i)
    if not m:
        return None
    if i > 0 and _is_ident_char(src[i - 1]):
        return None
    close = '"' + m.group(1)
    end = src.find(close, m.end())
    return len(src) if end == -1 else end + len(close)


def _char_literal_end(src: str, i: int) -> int | None:
    if i > 0 and _is_ident_char(src[i - 1]):
        return None
    m = CHAR_LITERAL_RE.match(src, i)
    return m.end() if m else None


def strip_lean_comments(src: str) -> str:
    """Blank Lean line/nested block comments while preserving offsets, newlines and literals.

    Handles Lean character literals (`'"'`, `'\\''`, `'\\u0022'`), raw strings (`r#"..."#`), and
    guillemet-escaped identifiers (`«...»`) so comment and string boundaries are tracked accurately.
    """
    out: list[str] = []
    i = 0
    n = len(src)
    depth = 0
    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if depth > 0:
            if ch == "/" and nxt == "-":
                depth += 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                depth -= 1
                out.append("  ")
                i += 2
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
            continue
        if ch == '"':
            end = _string_end(src, i)
            out.append(src[i:end])
            i = end
            continue
        if ch == "r":
            end = _raw_string_end(src, i)
            if end is not None:
                out.append(src[i:end])
                i = end
                continue
        if ch == "'":
            end = _char_literal_end(src, i)
            if end is not None:
                out.append(src[i:end])
                i = end
                continue
        if ch == "«":
            end = src.find("»", i + 1)
            if end != -1:
                out.append(src[i : end + 1])
                i = end + 1
                continue
        if ch == "/" and nxt == "-":
            depth = 1
            out.append("  ")
            i += 2
            continue
        if ch == "-" and nxt == "-":
            while i < n and src[i] != "\n":
                out.append(" ")
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def mask_literals(src: str, *, unwrap_guillemets: bool = False) -> str:
    """Blank string/character literal contents, preserving offsets and newlines.

    When `unwrap_guillemets=True`, replaces ONLY the `«` and `»` delimiter characters with spaces
    (never blanking the interior!), so guillemet-escaped tokens like `«sorryAx»` or
    `Lean.«ofReduceBool»` remain visible to static token/attribute scanners.
    """
    out = list(src)
    i = 0
    n = len(src)

    def blank(start: int, end: int) -> None:
        for k in range(start, end):
            if out[k] != "\n":
                out[k] = " "

    while i < n:
        ch = src[i]
        if ch == '"':
            end = _string_end(src, i)
            blank(i, end)
            i = end
            continue
        if ch == "r":
            end = _raw_string_end(src, i)
            if end is not None:
                blank(i, end)
                i = end
                continue
        if ch == "'":
            end = _char_literal_end(src, i)
            if end is not None:
                blank(i, end)
                i = end
                continue
        if unwrap_guillemets and ch in ("«", "»"):
            out[i] = " "
        i += 1
    return "".join(out)


def _find_matching_bracket(src: str, open_idx: int) -> int:
    """Return index of matching `]` for `[` at `open_idx`, or `len(src)` if unclosed."""
    depth = 0
    n = len(src)
    i = open_idx
    while i < n:
        ch = src[i]
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n


def _iter_attribute_blocks(src: str) -> list[tuple[int, int, str]]:
    """Find balanced `@[...]` and `[local|scoped] attribute [...]` blocks without regex bracket fragility."""
    blocks: list[tuple[int, int, str]] = []
    n = len(src)
    i = 0
    while i < n:
        if src[i] == "@" and i + 1 < n and src[i + 1] == "[":
            open_idx = i + 1
            close_idx = _find_matching_bracket(src, open_idx)
            blocks.append((open_idx, close_idx, src[open_idx + 1 : close_idx]))
            i = close_idx + 1
            continue
        m = ATTR_CMD_START_RE.match(src, i)
        if m:
            open_idx = m.end() - 1
            close_idx = _find_matching_bracket(src, open_idx)
            blocks.append((open_idx, close_idx, src[open_idx + 1 : close_idx]))
            i = close_idx + 1
            continue
        i += 1
    return blocks


def strip_balanced_attributes(src: str) -> str:
    """Blank balanced `@[...]` attribute lists while preserving newlines and offsets."""
    out = list(src)
    n = len(src)
    i = 0
    while i < n:
        if src[i] == "@" and i + 1 < n and src[i + 1] == "[":
            close_idx = _find_matching_bracket(src, i + 1)
            end = min(close_idx + 1, n)
            for k in range(i, end):
                if out[k] != "\n":
                    out[k] = " "
            i = end
            continue
        i += 1
    return "".join(out)


def _line_of(src: str, pos: int) -> int:
    return src.count("\n", 0, pos) + 1


def scan_file(path: Path) -> list[dict]:
    if path.is_symlink():
        return [{
            "file": str(path),
            "line": 0,
            "kind": "symlink-rejected",
            "detail": "symlinks are forbidden under Lean proof trees",
        }]
    text = path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_lean_comments(text)
    token_view = mask_literals(cleaned, unwrap_guillemets=True)
    code_view = strip_balanced_attributes(mask_literals(cleaned, unwrap_guillemets=False))
    violations: list[dict] = []
    for m in FORBIDDEN_TOKEN_RE.finditer(token_view):
        violations.append({
            "file": str(path),
            "line": _line_of(token_view, m.start()),
            "kind": m.group(1),
            "detail": f"forbidden `{m.group(1)}`",
        })
    for m in CUSTOM_AXIOM_RE.finditer(code_view):
        violations.append({
            "file": str(path),
            "line": _line_of(code_view, m.start(1)),
            "kind": "custom-axiom",
            "detail": f"custom {m.group(1)} `{m.group(2)}`",
        })
    for m in UNSAFE_MODIFIER_RE.finditer(code_view):
        violations.append({
            "file": str(path),
            "line": _line_of(code_view, m.start(1)),
            "kind": m.group(1),
            "detail": f"unsafe modifier `{m.group(1)}`",
        })
    for open_idx, _close_idx, inner in _iter_attribute_blocks(token_view):
        for m in UNSAFE_ATTR_TOKEN_RE.finditer(inner):
            violations.append({
                "file": str(path),
                "line": _line_of(token_view, open_idx + 1 + m.start()),
                "kind": m.group(1),
                "detail": f"unsafe attribute `{m.group(1)}`",
            })
    return violations


def _walk_lean_targets(targets: list[str]) -> tuple[list[Path], list[dict]]:
    """Collect `.lean` files via explicit `os.walk(..., followlinks=False)` and fail closed on any symlink."""
    files: list[Path] = []
    symlink_violations: list[dict] = []
    seen_symlinks: set[str] = set()

    def record_symlink(p: Path, detail: str) -> None:
        key = str(p)
        if key not in seen_symlinks:
            seen_symlinks.add(key)
            symlink_violations.append({
                "file": key,
                "line": 0,
                "kind": "symlink-rejected",
                "detail": detail,
            })

    for t in targets:
        p = Path(t)
        if p.is_symlink():
            record_symlink(p, "target path is a symlink")
            continue
        if p.is_file():
            if p.suffix == ".lean":
                files.append(p)
            continue
        if p.is_dir():
            for dirpath, dirnames, filenames in os.walk(p, topdown=True, followlinks=False):
                kept_dirs: list[str] = []
                for dname in sorted(dirnames):
                    dp = Path(dirpath) / dname
                    if dp.is_symlink():
                        record_symlink(dp, "directory symlink inside Lean tree")
                    else:
                        kept_dirs.append(dname)
                dirnames[:] = kept_dirs
                for fname in sorted(filenames):
                    fp = Path(dirpath) / fname
                    if fp.is_symlink():
                        record_symlink(fp, "file symlink inside Lean tree")
                    elif fp.suffix == ".lean":
                        files.append(fp)
    return sorted(set(files)), symlink_violations


def collect_lean_files(targets: list[str]) -> list[Path]:
    files, symlink_violations = _walk_lean_targets(targets)
    if symlink_violations:
        raise SymlinkError(symlink_violations)
    return files


def build_lean_audit_snippet(mod: str, project_modules: list[str] | None = None) -> str:
    """Build a Lean 4 audit script that loads `.olean` files via `Lean.importModules`.

    NEVER writes `import {mod}` so untrusted PR syntax, macros, or command elaborators cannot
    execute during the audit. Inspects every constant in all non-stdlib / project modules.
    """
    if not VALID_MODULE_RE.fullmatch(mod):
        raise ValueError(f"unsafe Lean module name: {mod!r}")
    all_mods: list[str] = [mod]
    for pm in project_modules or []:
        if VALID_MODULE_RE.fullmatch(pm) and pm not in all_mods:
            all_mods.append(pm)
    pr_mods_lit = ", ".join(f"`{m}" for m in all_mods)
    std_prefixes_lit = ", ".join(f"`{p}" for p in STD_MODULE_PREFIXES)
    return "\n".join([
        "import Lean",
        "",
        "open Lean in",
        "#eval show CoreM Unit from do",
        "  Lean.initSearchPath (← Lean.findSysroot)",
        f"  let targetMod : Name := `{mod}",
        "  let env ← Lean.importModules #[{ module := targetMod }] {} 0",
        "  let some _ := env.getModuleIdx? targetMod",
        f'    | throwError "SHRINCS_AUDIT_ERROR: module not found: {mod}"',
        "  let allowed : Array Name := #[`propext, `Classical.choice, `Quot.sound]",
        f"  let stdPrefixes : Array Name := #[{std_prefixes_lit}]",
        "  let isStdModule (m : Name) : Bool := stdPrefixes.any fun p => p.isPrefixOf m",
        f"  let prModules : Array Name := #[{pr_mods_lit}]",
        "  let savedEnv ← getEnv",
        "  let mut checked : Nat := 0",
        "  let mut failed : Bool := false",
        "  try",
        "    setEnv env",
        "    for idx in [:env.header.moduleNames.size] do",
        "      let m := env.header.moduleNames[idx]!",
        "      if m == targetMod || prModules.contains m || !isStdModule m then",
        "        let modData := env.header.moduleData[idx]!",
        "        for info in modData.constants do",
        "          let name := info.name",
        "          checked := checked + 1",
        "          match info with",
        "          | .axiomInfo _ =>",
        "            if !allowed.contains name then",
        '              IO.println s!"SHRINCS_VIOLATION custom-axiom {name}"',
        "              failed := true",
        "          | .opaqueInfo _ =>",
        '            IO.println s!"SHRINCS_VIOLATION opaque-decl {name}"',
        "            failed := true",
        "          | _ => pure ()",
        "          if info.isUnsafe then",
        '            IO.println s!"SHRINCS_VIOLATION unsafe-decl {name}"',
        "            failed := true",
        "          if (Lean.Compiler.getImplementedBy? env name).isSome then",
        '            IO.println s!"SHRINCS_VIOLATION implemented-by {name}"',
        "            failed := true",
        "          if Lean.isExtern env name then",
        '            IO.println s!"SHRINCS_VIOLATION extern-decl {name}"',
        "            failed := true",
        "          let axioms ← Lean.collectAxioms name",
        "          let bad := axioms.filter fun a => !allowed.contains a",
        "          if !bad.isEmpty then",
        '            let badList := ", ".intercalate (bad.toList.map toString)',
        '            IO.println s!"SHRINCS_VIOLATION non-standard-axiom {name}: [{badList}]"',
        "            failed := true",
        "  finally",
        "    setEnv savedEnv",
        '  IO.println s!"SHRINCS_AUDIT_OK checked={checked}"',
        "  if failed then",
        '    throwError "SHRINCS_AUDIT_FAILED"',
    ])


def run_lean_axiom_print(lean_dir: Path, files: list[Path]) -> list[dict]:
    """Dynamic module-wide axiom and safety audit using `lake env lean` + `Lean.importModules`."""
    if lean_dir.is_symlink():
        return [{
            "file": str(lean_dir),
            "line": 0,
            "kind": "symlink-rejected",
            "detail": "lean-dir must not be a symlink",
        }]
    if not shutil.which("lake"):
        return [{"file": str(lean_dir), "line": 0, "kind": "toolchain-missing", "detail": "`lake` not found on PATH"}]
    violations: list[dict] = []
    review_dir = lean_dir / "review"
    resolved_review = review_dir.resolve()

    # Pre-resolve all valid project module names so even modules placed under stdlib-like prefixes are audited.
    file_modules: list[tuple[Path, str]] = []
    for f in files:
        if f.is_symlink():
            violations.append({
                "file": str(f),
                "line": 0,
                "kind": "symlink-rejected",
                "detail": "symlinks are forbidden under Lean proof trees",
            })
            continue
        try:
            rel = f.resolve().relative_to(resolved_review)
        except ValueError:
            violations.append({
                "file": str(f),
                "line": 0,
                "kind": "outside-review-dir",
                "detail": f"file is outside {review_dir}",
            })
            continue
        mod = ".".join(rel.with_suffix("").parts)
        if not VALID_MODULE_RE.fullmatch(mod):
            violations.append({
                "file": str(f),
                "line": 0,
                "kind": "invalid-module-name",
                "detail": f"unsafe Lean module name `{mod}`",
            })
            continue
        file_modules.append((f, mod))

    project_modules = [m for _, m in file_modules]
    for f, mod in file_modules:
        snippet = build_lean_audit_snippet(mod, project_modules=project_modules)
        proc = subprocess.run(
            ["lake", "env", "lean", "--stdin"],
            cwd=str(lean_dir),
            input=snippet.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=180,
            env={**os.environ, "LAKE_NO_FETCH": "1"},
        )
        output = proc.stdout.decode("utf-8", errors="replace")
        file_violations: list[dict] = []
        for m in VIOLATION_LINE_RE.finditer(output):
            file_violations.append({"file": str(f), "line": 0, "kind": m.group(1), "detail": m.group(2).strip()})
        if file_violations:
            violations.extend(file_violations)
            continue
        if proc.returncode != 0:
            violations.append({
                "file": str(f),
                "line": 0,
                "kind": "lean-check-failed",
                "detail": f"lake env lean exited {proc.returncode}: {output.strip()[:200]}",
            })
            continue
        if not AUDIT_OK_RE.search(output):
            violations.append({
                "file": str(f),
                "line": 0,
                "kind": "lean-check-failed",
                "detail": f"lake env lean did not emit SHRINCS_AUDIT_OK sentinel: {output.strip()[:200]}",
            })
            continue
    return violations


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check Lean 4 files for sorry/admit/custom axioms.")
    ap.add_argument("targets", nargs="*", default=["proofs/lean/review"], help="Lean files or directories to audit")
    ap.add_argument("--lean-dir", default="proofs/lean", help="Lake project root directory")
    ap.add_argument("--run-lean", action="store_true", help="Also run offline `lake env lean` full module axiom audit")
    args = ap.parse_args(argv)

    files, violations = _walk_lean_targets(args.targets)
    for f in files:
        violations.extend(scan_file(f))
    if args.run_lean and files:
        violations.extend(run_lean_axiom_print(Path(args.lean_dir), files))

    summary = {
        "schema": "shrincs-lean-axioms/1",
        "files_checked": len(files),
        "passed": len(files) if not violations else max(0, len(files) - len({v["file"] for v in violations})),
        "failed": len({v["file"] for v in violations}),
        "skipped": 0,
        "total": len(files),
        "violations": violations,
    }
    print(json.dumps(summary, sort_keys=True))
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main())
