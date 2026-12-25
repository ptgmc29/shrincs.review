### ct_claim

1. `scripts/frontier/hashsig.cpp:192`: "WOTS+C accepts only if the unused bits are zero and the digits add up to SUM."
2. `appendices/j-measurements.md:48`: the signer hashes "until the digits have a fixed sum and any bits left over are zero".
3. `scripts/frontier/hashsig_test.py:100-106`: the note's plain Python verifier requires the unused bits to be zero, with the rule `% 2 ** (128 - l * bits)`.
4. `hashsig.cpp:5` takes `h d w l sum k t m` from the command line, and `main` (L450-452) asserts nothing about `l*log2(w)`.

Permalinks:
- https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp#L192-L200
- https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp#L450-L452
- https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/frontier/hashsig_test.py#L100-L106
- https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/frontier/search.py#L163-L171

Full cited lines: `evidence/cited_lines.txt`.

### the_issue

`encode` (L195) builds the unused-bit mask as `(1u << (128 - n * LOGW)) - 1` on the 32-bit word `x[3]`. When `sum > 0` and `l*log2(w) <= 96`, the shift is 32 or more. That is undefined behaviour, and on x86-64 the count is taken mod 32, so with 48 unused bits (w = 16, l = 20) only 16 are checked, and with exactly 32 unused bits (w = 16, l = 24; w = 256, l = 12) none are. The signer and the C verifier share `encode`, so they agree with each other and both disagree with the note's own Python verifier. The self-test at L497 flips bit 0 of `x[3]`: it aborts in the 32-bit case and passes in the 48-bit case.

### repro_recipe

```
git clone https://github.com/anthropics/crypto-notes && cd crypto-notes && git checkout a9d52cd52f439085d5bcb306a8c318cd258878e9
bash evidence/run.sh "$PWD"      # g++ and python3; about 30 s
```
`run.sh` builds hashsig.cpp at -O2 -mavx2 and with -fsanitize=undefined. For each set it signs (`vector`), runs `count` (which asserts that the C verifier accepts), and checks the signature with `hashsig_test.py`'s plain verifier through `check.py`. The control is the published set `41 5 32 24 386 11 81920 111`.

| set (h d w l sum k t m) | unused bits | C signs and verifies | Python verifier | UBSan at L195 | C test mode |
|---|---|---|---|---|---|
| 8 2 16 20 150 8 512 0 | 48 | yes, 0.17 s | False | shift exponent 48 | passes |
| 8 2 16 24 180 8 512 0 | 32 | yes | False | shift exponent 32 | aborts at L497 |
| 8 2 256 12 1530 8 512 0 | 32 | yes | False | shift exponent 32 | aborts at L497 |
| 41 5 32 24 386 11 81920 111 (control) | 8 | yes | True | clean | passes |

Run output, g++ 13.3.0: `evidence/output.txt`.

### prior_art

- FND-209291 (kept info): same file and function, the `sum = 0` branch. There the mask is well defined, `encode` returns false, and the signer pushes a counter word that the verifier never reads.
- FND-187273 (sanitizer coverage of the ACVP build) and FND-200858 (no ACVP vector for WOTS+C): coverage only.

### why_not_duplicate

FND-209291 is the `sum = 0` branch, where a well-defined mask makes `encode` reject and the result is an unread counter. This record is the `sum > 0` branch, where an undefined shift of 32 or more makes the mask too small or empty. The error goes the other way: the C signer and verifier accept digests whose unused bits are not zero, which the note's Python verifier rejects, and the grind is 2^32 or more cheaper than the stated rule. Fixing FND-209291 does not fix this.

### self_refutation_attempts

1. Does a set the note runs reach it? No. `search.py:168` keeps `l*b >= 108`, so unused bits are at most 20, and L170 drops sets with an expected grind above 2^25. All 15 sets in `hashsig_test.py` and the 5 in `sanitize.sh` have at most 9 unused bits, so no published number is wrong. This is why the claim is low.
2. Is it just undefined behaviour that happens to work? The result was run, not inferred. Other targets may give a different mask, which is no better.
3. Is the Python verifier the right reference? Its rule matches the comment at L192 and Appendix J L48.
4. Is it caught already? Only in part: the L497 self-test catches the exactly-32-bit case and misses 33 to 64 unused bits.
