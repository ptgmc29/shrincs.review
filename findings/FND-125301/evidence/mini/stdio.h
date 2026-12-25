#ifndef MINI_STDIO_H
#define MINI_STDIO_H
#include <stddef.h>
typedef struct mini_file FILE;
extern FILE *stderr, *stdout;
int fprintf(FILE *f, const char *fmt, ...);
int printf(const char *fmt, ...);
#endif
