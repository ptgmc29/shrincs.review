Evidence for the finding on p521_fe_impl_normalize (21x25 back-end) in rbitcoin-org/libsecp521r1
at 5576d1da62415864b2046e0e208ad63f89d95258. All files are my own except the compiler output
x86_64-clang-O3-normalize.s, which clang generated from the pinned source.

Layout expected by the scripts inside a "--network none" container:
  /work/src        the pinned tree (tarball of the commit; blob hashes are printed by run_all.sh)
  /work/harness/   norm_stack.c wrap.c run.sh run_fixed.sh asm.sh run_all.sh shim/
Run: sh harness/run_all.sh   (output.txt is that run's output, aarch64, gcc 13.3.0, clang 23.1.8)

norm_stack.c  runs p521_fe_impl_normalize on a 256 KB stack filled with 0xA5 (ucontext), input and output
              static, then searches that stack for 4-byte copies of result limbs, of "derived" limbs (result
              limbs equal to no input limb, so only normalize computed them), of input limbs that differ from
              the result, and of the mask m. 16 inputs per build, half of them with carries (x = 1 path).
              Checks every result against p521_fe_impl_normalize_var. -DNO_NORM skips the call (control).
run.sh        native aarch64, gcc and clang, -O0 -O1 -O2 -O3 -Os; "pin" = pinned source, "mut" = the same tree
              with line 67 (secp256k1_memclear_explicit(t, sizeof(t))) deleted.
run_fixed.sh  the same on aarch64 with general registers reserved by -ffixed-x*, to give the compiler about as
              few allocatable registers as x86-64 (mid: 17 reserved) or fewer (low: 22, gcc only; clang refuses
              to reserve argument registers). "ctl" = control without the call.
asm.sh        clang -S of wrap.c for x86-64, i386, ARMv7-A, Cortex-M0 (thumbv6m) and aarch64; counts clang's
              "Spill"/"Reload" annotations, memset calls and zero stores. The libc headers of those targets are
              not installed, so shim/ declares the four libc functions util.h needs (hosted mode, -nostdlibinc).
