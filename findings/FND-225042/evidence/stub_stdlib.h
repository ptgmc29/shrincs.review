#ifndef STUB_STDLIB_H
#define STUB_STDLIB_H
#include <stddef.h>
void *malloc(size_t); void free(void *); void abort(void);
#define EXIT_FAILURE 1
#endif
