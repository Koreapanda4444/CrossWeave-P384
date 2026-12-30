#ifndef CW_LIFECYCLE_HOOKS_H
#define CW_LIFECYCLE_HOOKS_H
/* Include platform import declarations before redirecting call sites. */
#include <stdlib.h>
#include <openssl/crypto.h>
void *cw_observe_malloc(size_t n);
void cw_observe_free(void *p);
void cw_observe_cleanse(void *p,size_t n);
#ifdef CW_OBSERVE_MEMORY
#define malloc cw_observe_malloc
#define free cw_observe_free
#endif
#ifdef CW_OBSERVE_CLEAN
#define OPENSSL_cleanse cw_observe_cleanse
#endif
#endif
