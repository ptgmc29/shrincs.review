#!/usr/bin/env python3
"""Static CI configuration census for TASK-088767; reads pinned text only."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else '/work/scratch/libsecp521r1')
ci = (root / '.github/workflows/ci.yml').read_text()
bench = (root / '.github/workflows/p521-bench.yml').read_text()
driver = (root / 'p521/ci/ci.sh').read_text()
repro = (root / 'p521/ci/check_repro.sh').read_text()
gcp_worker = (root / 'p521/ci/gcp_worker.py').read_text()
makefile = (root / 'p521/Makefile').read_text()

# The driver defaults and forced backend mapping used by the census.
assert 'WITH_VALGRIND: \'yes\'' in ci
assert 'CTIMETESTS: \'yes\'' in ci
assert 'WITH_VALGRIND="${WITH_VALGRIND:-no}"' in driver
assert 'CTIMETESTS="${CTIMETESTS:-no}"' in driver
assert 'int64)         P521_WIDE="-DUSE_FORCE_WIDEMUL_INT64"' in driver

# Direct WIDEMUL=int64 ci.sh invocations are a deliberately labelled subset.
rows = [
    ('ci.yml:x86_64-debian', 'x86_64', 4, True, 'global WITH_VALGRIND/CTIMETESTS=yes'),
    ('ci.yml:arm64-macos-native', 'arm64', 1, False, 'job overrides WITH_VALGRIND/CTIMETESTS=no'),
    ('p521-bench.yml:linux-x86_64', 'x86_64', 2, False, 'second, forced-INT64 driver invocation defaults no/no'),
    ('p521-bench.yml:linux-arm64', 'arm64', 1, False, 'driver defaults no/no'),
    ('p521-bench.yml:macos-arm64', 'arm64', 1, False, 'driver defaults no/no'),
]
for name, arch, count, ctime, why in rows:
    print(f'DIRECT {name}: int64_invocations={count}, valgrind_ctime={str(ctime).lower()} ({why})')
assert ci.count("WIDEMUL: 'int64'") == 2
assert bench.count('WIDEMUL=int64') == 3  # one is instantiated for gcc and clang

arm64_int64 = sum(count for _, arch, count, _, _ in rows if arch == 'arm64')
arm64_direct_ctime = sum(count for _, arch, count, ctime, _ in rows if arch == 'arm64' and ctime)
x86_direct_ctime = sum(count for _, arch, count, ctime, _ in rows if arch == 'x86_64' and ctime)
print(f'direct_int64_invocations={sum(row[2] for row in rows)}')
print(f'direct_arm64_int64_invocations={arm64_int64}')
print(f'direct_arm64_int64_with_valgrind_ctime={arm64_direct_ctime}')
print(f'direct_x86_64_int64_with_valgrind_ctime={x86_direct_ctime}')
assert (sum(row[2] for row in rows), arm64_int64, arm64_direct_ctime, x86_direct_ctime) == (9, 3, 0, 4)

# Extract complete two-space-indented job definitions, not a prefix ending at
# the first more-indented line. This makes the no-WIDEMUL assertions non-vacuous.
def job_section(job_name):
    start_match = re.search(r'(?m)^  ' + re.escape(job_name) + r':\s*$', ci)
    assert start_match is not None, job_name
    start = start_match.end()
    next_match = re.search(r'(?m)^  [A-Za-z0-9_-]+:\s*$', ci[start:])
    end = start + next_match.start() if next_match else len(ci)
    section = ci[start_match.start():end]
    assert 'runs-on:' in section and 'steps:' in section
    return section

for section_name in ('arm64-debian', 'valgrind_arm64_debian'):
    section = job_section(section_name)
    assert len(section) > 200
    assert re.search(r'\bWIDEMUL\s*:', section) is None
    print(f'ci.yml:{section_name}: valgrind ctime job, no WIDEMUL key (native int128/modinv64)')

# check_repro.sh contributes one forced-INT64 Valgrind execution each time it
# runs. The two committed invocations are both on x86-64, not ARM64.
assert 'for w in "" "-DUSE_FORCE_WIDEMUL_INT128_STRUCT" "-DUSE_FORCE_WIDEMUL_INT64"; do' in repro
assert 'make -C p521 CFLAGS="-O2 -g $w" CPPFLAGS="$VG_INC" check-ctime' in repro
assert 'valgrind --error-exitcode=42 $(RUN_PREFIX)$(B)/ctime_tests' in makefile
repro_ci = job_section('p521_checks_debian')
assert 'x64_runner' in repro_ci and './p521/ci/check_repro.sh' in repro_ci
bench_repro = bench.split('  linux-x86_64:', 1)[1].split('  linux-arm64:', 1)[0]
assert "if: matrix.compiler == 'gcc'" in bench_repro
assert 'STRICT_CI=1 bash p521/ci/check_repro.sh' in bench_repro
print('ci.yml:p521_checks_debian -> check_repro.sh: +1 x86_64 forced-INT64 Valgrind ctime execution')
print('p521-bench.yml:linux-x86_64(gcc) -> check_repro.sh: +1 x86_64 forced-INT64 Valgrind ctime execution')
print('check_repro_forced_int64_valgrind_ctime=2')
print(f'workflow_check_repro_x86_64_forced_int64_valgrind_ctime_subtotal={x86_direct_ctime + 2}')
assert x86_direct_ctime + 2 == 6

# The optional GCP extras path contributes one further x86-64 execution. It is
# conditional on --include-p521-extras and does not add an ARM64 configuration.
assert 'if include_p521_extras and arch_filter in ("x86_64", "all"):' in gcp_worker
gcp_extra = gcp_worker.split('"job_id": "p521-32bit-checks"', 1)[1].split(
    '"priority": JOB_PRIORITY["p521-32bit-checks"]', 1)[0]
assert '"arch": "x86_64"' in gcp_extra
assert "make B=build-ctime32 CFLAGS='-O2 -DUSE_FORCE_WIDEMUL_INT64' check-ctime" in gcp_extra
assert 'ap.add_argument("--include-p521-extras", action="store_true"' in gcp_worker
print('gcp_worker.py:p521-32bit-checks(--include-p521-extras): +1 conditional x86_64 forced-INT64 Valgrind ctime execution')
print('gcp_optional_x86_64_forced_int64_valgrind_ctime=1')
print(f'committed_definitions_with_gcp_extra_x86_64_forced_int64_valgrind_ctime={x86_direct_ctime + 3}')
assert x86_direct_ctime + 3 == 7
print('committed_arm64_forced_int64_valgrind_ctime_total=0')
print('RESULT: no committed ARM64 configuration combines forced INT64 (21x25/modinv32) with Valgrind ctime_tests')
