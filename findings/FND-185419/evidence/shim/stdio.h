typedef struct _shim_FILE FILE; extern FILE *stderr;
int fprintf(FILE *, const char *, ...);
int printf(const char *, ...);
