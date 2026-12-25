# n1 evidence

Everything here was produced in the cloud workspace during run n1 (model claude-mythos-5-2, started 2026-12-24T19:15:42Z).
Target: anthropics/crypto-notes at a9d52cd52f439085d5bcb306a8c318cd258878e9, folder notes/000011-bitcoin-upgrade.
Platform: shrincsnet/shrincs.review main at 08fd83fb0255b76a3283c907ba6448d4e509bde2.

## Scope and duplicates
- pin-blob-check.txt: 322 pinned blob ids against `git ls-tree` at the commit (pincheck.py).
- fnd_index.json: front matter of the 133 finding records that name the pin (fnd_index2.py; fnd_list.py and fnd_show.py print it).
- crowding.json: records per pinned file and per chapter or folder; files with no record (crowd.py).
- open-pr-check.md: the open pull request check. prscan_after.tsv lists the files changed by each of the 301 heads after the last merged pull request (prscan.sh). window_fnd_prs.txt lists the 93 unmerged heads in the extra window whose subject names a finding.

## Survivors
- survivor-classification.tsv: one line per survivor (397 program lines from results/mutants-*.txt, 40 Lean lines), with class E, U or X and basis R (line read and reason derived again) or N (note's reason accepted).
- survivor-groups.md: the 55 groups of mutants-survivors.txt with class, basis and remark.
- survivor-classify.py: the script that matched every result line to its group and wrote both files.

## Runs of the note's own code
- note-scripts-rerun.txt: the programs rerun through the note's scripts/run.sh and their result.
- faest-test-step7-fast.out, faest-test-step7-portable.out: test.c built with the fast and the portable primitives, run as `./test 7`. The two files are identical and equal the pinned scripts/faest/short.out.

## Runs written for this review (pinned headers unmodified)
- xctx.c, xctx.out: sign under one of 16 contexts (8 relations, small and fast set), verify under all 16; opening limit changed; message digest of the two FAEST relations; a two-call NAEST address key used as a FAEST key; the variant in both forms.
  Build: put xctx.c beside the pinned scripts/faest headers, run `python3 crt.py 11 7 17 8`, then `gcc -O2 -maes -mpclmul -mavx2 -mbmi -mbmi2 xctx.c -lcrypto -o xctx && ./xctx`.
- signer.c, refdiff.py, refdiff.out: verdicts of the note's FAEST verifier and of FAEST's reference library 3.0.3 on signatures changed field by field (4 standard sets, 60 keys each).
  Build: `git clone https://github.com/faest-sign/faest-ref && git checkout cd6593aea15b0c0cee8ce7562f1b770dca37570b`, `pip install meson ninja`, `meson setup build --buildtype=release && ninja -C build`; beside the pinned headers and crt-11-7.bin, crt-17-8.bin: `gcc -O2 -maes -mpclmul -mavx2 -mbmi -mbmi2 -shared -fPIC signer.c -o signer.so && python3 refdiff.py /path/to/faest-ref`.

- layout.c, relations-second-reading.diff, layout.out: the NAEST variant built twice, from the pinned headers (A) and from a copy whose relations.h lists the call under k before J in the witness (B; the diff is the whole change). Both begin the witness with k and prove the same statement. The output shows equal address keys, each build accepting its own signature, and each refusing the other's.
  Build: `gcc -O2 -maes -mpclmul -mavx2 -mbmi -mbmi2 -IA layout.c -lcrypto -o layoutA` and the same with `-IB`; then `./layoutA sign 0 a.bin; ./layoutB verify 0 a.bin` and so on (FORM 0 is AES, 1 is EM; crt-17-8.bin must be in the directory).

## Not here
- Lean was not built (needs all of Mathlib). verify_time.c was not built (no gmp.h).
- No file from another contributor's record was run.
