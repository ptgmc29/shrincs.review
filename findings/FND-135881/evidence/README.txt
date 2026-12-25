Evidence for FND-135881 (own work; no upstream code was executed)

Question answered: for p521_fe_impl_mul_int_unchecked on 32-bit ARM, which instruction or helper is
emitted per backend at -O0 and -O2, and does its cycle count depend on the limb values for the literal
multipliers 2, 3, 4 and 8?

Files
  h.c             harness: mi2/mi3/mi4/mi8 call p521_fe_mul_int(r, k) exactly as the library callers do;
                  mi_var passes a runtime multiplier (shape of the out-of-line -O0 call).
  run.sh          compiles h.c, the library TU p521/src/secp521r1.c and compiler-rt 21.1.8 muldi3.c to
                  assembly with clang 21.1.8 for ARM7TDMI (ARM and Thumb), ARM920T, Cortex-M0, Cortex-M3.
  perfn.awk       per-function count of multiply instructions / helper calls / shift-add-only bodies.
  ana.py          finds Thumb MULS whose Rn register holds an immediate (the multiplier) in full-library asm.
  thumbsim.py     small Python interpreter for the emitted Thumb-1 code of the harness. Cycle model: ARM7TDMI
                  Thumb timings, zero-wait memory; MUL costs 1S + mI where m (1..4) is taken from the Rdm
                  register value (Thumb MUL Rd,Rs is ARM MULS Rd,Rs,Rd; the ARM7TDMI multiplier terminates
                  early on ARM Rs = Thumb Rd). The m rule is the one implemented by the mGBA emulator
                  (ARM_WAIT_SMUL applied to gprs[rd] for Thumb MUL, to gprs[rs] for ARM MUL). Results are
                  checked against Python big-integer products for every input.
  results.txt     output of all of the above.
  asm-excerpts.txt  the relevant instruction sequences.

Limits
  * Cycle counts are modelled, not measured on an ARM7TDMI/ARM9TDMI device or a cycle-accurate simulator.
  * clang 21.1.8 only. No arm-none-eabi-gcc/libgcc was available, so gcc lowering and libgcc's
    __aeabi_lmul were not compiled (FND-125301 covers libgcc's helper on Cortex-M0).
  * Cortex-M3 UMULL (9x58 backend, forced) is early-terminating per its manual but its exact operand rule
    was not modelled (see FND-129881).
  * Limb inputs are modelled as normalized random field elements (and two extreme sets), not traced from a
    real signing run.
