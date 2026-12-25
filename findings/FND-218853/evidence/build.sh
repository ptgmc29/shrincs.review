# 1) nios2-elf cc1 from GCC 14.2.0 (github gcc-mirror tag releases/gcc-14.2.0)
../gcc-14.2.0/configure --target=nios2-elf --enable-languages=c --disable-nls --disable-multilib --without-headers --enable-obsolete --disable-bootstrap && make all-gcc
# 2) whole library, pin 5576d1da, Makefile DEFS, 21x25/INT64 (nios2 has no __int128); stub string.h/stdlib.h/stdio.h (prototypes only)
DEFS="-DECMULT_WINDOW_SIZE=15 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
for f in -mno-hw-mul -mhw-mul "-mhw-mul -mhw-mulx"; do xgcc -B$G -O2 $f -ffreestanding -Istub -Iinclude -Isrc -I../src $DEFS -S src/secp521r1.c; done
# 3) libgcc __muldi3: libgcc2.c L_muldi3 (L526-538) + include/longlong.h generic umul_ppmm (L1660-1684); longlong.h has no nios2 section, config/nios2/t-nios2 adds only lib2-divmod/lib2-mul (__mulsi3)/tramp
for o in -O2 -Os -O3; do for f in -mno-hw-mul -mhw-mul "-mhw-mul -mhw-mulx"; do xgcc -B$G $o $f -S nios2_muldi3_libgcc.c; done; done
# 4) host model (x86-64 gcc 13.3 -O1 -DUSE_FORCE_WIDEMUL_INT64): every int64 product in update_de_30/update_fg_30(_var)/modinv32 and p521_mul64 routed through the same helper C, counting the carry fall-through
./model 200 > model_out.txt
