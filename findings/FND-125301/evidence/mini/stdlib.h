#ifndef MINI_STDLIB_H
#define MINI_STDLIB_H
#include <stddef.h>
void abort(void) __attribute__((noreturn));
void *malloc(size_t n); void free(void *p);
int atoi(const char *s); unsigned long long strtoull(const char *s, char **e, int base);
#endif
