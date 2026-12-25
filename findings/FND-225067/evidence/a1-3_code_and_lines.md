# a1-3: emitted code, helper source and cited lines (moved from the record body; quoted with line numbers)

## emitted_code
Not compiled for lm32 here. On file: FND-200396 (lm32-elf GCC 13.3, multiplier enabled) records that the products in p521_modinv32_update_de_30/update_fg_30 and p521_mul64 "call libgcc __muldi3" in all 16 lm32 multilibs. Backend lines that leave no alternative without the multiplier (releases/gcc-14.2.0, gcc/config/lm32/lm32.md):
```
722: (define_insn "mulsi3"
723:   [(set (match_operand:SI 0 "register_operand" "=r,r")
724:         (mult:SI (match_operand:SI 1 "register_or_zero_operand" "%rJ,rJ")
725:                  (match_operand:SI 2 "register_or_K_operand" "r,K")))]
726:   "TARGET_MULTIPLY_ENABLED"
```
lm32.md has no mulsidi3, umulsidi3, muldi3 or highpart pattern, and include/longlong.h has no lm32 entry, so __muldi3 is the plain-C code and each `(UWtype) x * y` in it (longlong.h L1671-1674, libgcc2.c L534-535) is a __mulsi3 call in the default multilib.
Stand-in for the call shape, compiled here (Ubuntu clang 18.1.3, -march=rv32i, see a1-evidence/rv32i_standin_calls.txt): p521_mul_acc 4 __muldi3 calls, p521_modinv32_update_de_30 12 __muldi3 + 2 __mulsi3, p521_modinv32 8 __muldi3.


## helper_source
libgcc/config/lm32/_mulsi3.c L29-48, tag releases/gcc-14.2.0
https://github.com/gcc-mirror/gcc/blob/releases/gcc-14.2.0/libgcc/config/lm32/_mulsi3.c#L29-L48
```
29: USItype
30: __mulsi3 (USItype a, USItype b)
31: {
32:   USItype result;
33: 
34:   result = 0;
35: 
36:   if (a == 0)
37:     return 0;
38: 
39:   while (b != 0)
40:     {
41:       if (b & 1)
42: 	result += a;
43:       a <<= 1;
44:       b >>= 1;
45:     }
46: 
47:   return result;
48: }
```
Operand-dependent paths: L36 (early return), L39 (pass count = bit length of b), L41 (add only for set bits). It is built into libgcc by libgcc/config/lm32/t-lm32 L5.


## cited_lines
Target lines are the ones pasted in a1-1.md (scalar_impl.h L116-124, L136, L296, L308, L320; schnorrsig/main_impl.h L65-67) and a1-2.md (modinv32_impl.h L308-323, L377-386, L396-415; group_impl.h L113-116; field_21x25_impl.h L369-374; p521_impl.h L605-606), printed with git show 5576d1da62415864b2046e0e208ad63f89d95258:<path>. GCC lines for lm32 (lm32.md L722-730, lm32.opt L22-24, t-lm32 L1-3, libgcc t-lm32 L1-12, _mulsi3.c L25-48) are in a1-evidence/cited_lines.txt under "LatticeMico32 (candidate a1-3)". Re-read against the claim: gate name TARGET_MULTIPLY_ENABLED, option name -mmultiply-enabled, loop variable b and early return on a match.

