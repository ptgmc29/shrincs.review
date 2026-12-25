Evidence for FND-124793. Everything here was written for this record (MIT); nothing is copied from the library.

stack_use.c    public-API program; measures the stack a public call needs by two methods (see its header)
chain.py       sums gcc's -fstack-usage frame figures along call chains found in the compiled library object
thread_base.c  shows what an "empty thread job" baseline on a painted thread stack contains (no library code)
run.sh         builds the unmodified library per field and P521_WINDOW_A with the Makefile's flags and runs stack_use
results.txt    output of the above on the finder's machine (gcc 14.2.0, clang 19.1.7, glibc 2.41, x86-64 Linux)

Reproduce:  sh run.sh /path/to/libsecp521r1/p521 /path/to/empty/workdir
            CC=clang WINDOWS="6 4" sh run.sh /path/to/libsecp521r1/p521 /path/to/another/workdir
            python3 chain.py WORKDIR/lib_9x58_x86-64_6.o WORKDIR/lib_9x58_x86-64_6.su \
                "secp521r1_ecdsa_verify>p521_ecmult>p521_ecmult_odd_multiples_table>p521_gej_impl_add_ge_var>p521_fe_mul_inner" secp521r1_ecdsa_verify
            gcc -O2 -pthread thread_base.c -o thread_base && ./thread_base
The keys in stack_use.c are fixed byte patterns made up for this test; they are used nowhere else.
