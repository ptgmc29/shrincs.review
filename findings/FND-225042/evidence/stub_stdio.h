#ifndef STUB_STDIO_H
#define STUB_STDIO_H
typedef struct stub_FILE FILE; extern FILE *stderr;
int fprintf(FILE *, const char *, ...);
int printf(const char *, ...);
#endif
