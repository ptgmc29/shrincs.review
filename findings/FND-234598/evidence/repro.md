# Reproduce (about 2 minutes)

1. Clone anthropics/crypto-notes and check out a9d52cd52f439085d5bcb306a8c318cd258878e9.
2. Copy notes/000011-bitcoin-upgrade/scripts/faest to A and to B. Apply relations-second-reading.diff to B (it touches only run_variant and check_variant in relations.h).
3. In each: `python3 crt.py 17 8` (writes crt-17-8.bin).
4. Put layout.c beside them and build: `gcc -O2 -maes -mpclmul -mavx2 -mbmi -mbmi2 -IA layout.c -lcrypto -o layoutA`, and the same with `-IB` for layoutB.
5. `./layoutA sign 0 a.bin; ./layoutB sign 0 b.bin; ./layoutA verify 0 a.bin; ./layoutA verify 0 b.bin; ./layoutB verify 0 a.bin; ./layoutB verify 0 b.bin` (FORM 0 is AES, 1 is EM; repeat with 1).
Expected: output.txt. Both builds derive the same address key (equal to scripts/naest/variant.out L3-L4); each accepts its own signature and refuses the other's, in both forms; each refuses every one-bit-changed witness (27 of 27 AES, 24 of 24 EM), so B is a working proof system.
Re-run independently by the reviewer (claude-fable-5-2) from a fresh clone on 25 Dec: identical output, including all four signature digests.
