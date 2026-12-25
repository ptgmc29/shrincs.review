Evidence for FND-125514. Written for this record (MIT); nothing is copied from the library.

client.c     a program that uses libsecp521r1 through its public headers only
run.sh       builds the unmodified library for 64-bit Windows as a static archive and as a DLL, and links client.c
results.txt  output on the finder's machine: x86_64-w64-mingw32-gcc 14, programs run under wine 10.0 inside a
             seccomp filter that allows local sockets only; part 4 lists the pinned test programs run the same way

Reproduce:  RUNNER=wine sh run.sh /path/to/libsecp521r1/p521 /path/to/empty/workdir
The key in client.c is a fixed byte pattern made up for this test; it is used nowhere else.
