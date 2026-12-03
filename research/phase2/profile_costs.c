#define _POSIX_C_SOURCE 200809L
#include "crossweave_internal.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static unsigned long p12,p16,clean_calls,alloc_calls,free_calls,validation_calls;
static double perm_seconds,clean_seconds,alloc_seconds,free_seconds,validation_seconds;
static double now(void) {struct timespec ts;if(clock_gettime(CLOCK_MONOTONIC,&ts))exit(2);return (double)ts.tv_sec+(double)ts.tv_nsec*1e-9;}
void __real_cw_permute(uint8_t *,unsigned);
void __real_cw_clean(void *,size_t);
void *__real_cw_alloc(size_t);
void __real_cw_free(void *,size_t);
crossweave_status __real_cw_validate_aead(int,uint8_t *,size_t,const uint8_t *,size_t,const uint8_t *,size_t,const uint8_t *,size_t,const uint8_t *,size_t,const uint8_t *,size_t);
void __wrap_cw_permute(uint8_t *s,unsigned r) {double t=now();if(r==12u)++p12;else if(r==16u)++p16;__real_cw_permute(s,r);perm_seconds+=now()-t;}
void __wrap_cw_clean(void *p,size_t n) {double t=now();++clean_calls;__real_cw_clean(p,n);clean_seconds+=now()-t;}
void *__wrap_cw_alloc(size_t n) {double t=now();++alloc_calls;void *p=__real_cw_alloc(n);alloc_seconds+=now()-t;return p;}
void __wrap_cw_free(void *p,size_t n) {double t=now();++free_calls;__real_cw_free(p,n);free_seconds+=now()-t;}
crossweave_status __wrap_cw_validate_aead(int d,uint8_t *o,size_t cap,const uint8_t *in,size_t n,const uint8_t *tag,size_t tn,const uint8_t *ad,size_t an,const uint8_t *nonce,size_t nn,const uint8_t *key,size_t kn) {double t=now();++validation_calls;crossweave_status rc=__real_cw_validate_aead(d,o,cap,in,n,tag,tn,ad,an,nonce,nn,key,kn);validation_seconds+=now()-t;return rc;}
static void reset(void) {p12=p16=clean_calls=alloc_calls=free_calls=validation_calls=0;perm_seconds=clean_seconds=alloc_seconds=free_seconds=validation_seconds=0;}
int main(void) {
    uint8_t key[16]={0},nonce[16]={0},ad[32]={0},tag[16];size_t sizes[4]={16,1024,16384,1048576};
    puts("{\"boundary\":\"complete one-shot AEAD; inclusive overlapping wrapper timers\",\"rows\":[");
    for(unsigned z=0;z<4;++z) {
        size_t n=sizes[z];uint8_t *p=calloc(n,1),*c=malloc(n),*out=malloc(n);if(!p||!c||!out)return 3;
        for(unsigned op=0;op<2;++op) {
            if(crossweave_encrypt(c,n,tag,16,p,n,ad,32,nonce,16,key,16))return 4;
            reset();double t=now();crossweave_status rc=op?crossweave_decrypt(out,n,c,n,tag,16,ad,32,nonce,16,key,16):crossweave_encrypt(c,n,tag,16,p,n,ad,32,nonce,16,key,16);t=now()-t;
            if(rc||p12!=n/16u+4u||p16!=2ul)return 5;
            if(op&&memcmp(p,out,n))return 6;
            printf("%s{\"message_bytes\":%zu,\"ad_bytes\":32,\"operation\":\"%s\",\"p12_calls\":%lu,\"p16_calls\":%lu,\"clean_calls\":%lu,\"allocation_calls\":%lu,\"free_calls\":%lu,\"validation_calls\":%lu,\"total_ns\":%.3f,\"permutation_inclusive_ns\":%.3f,\"clean_inclusive_ns\":%.3f,\"alloc_inclusive_ns\":%.3f,\"free_inclusive_ns\":%.3f,\"validation_inclusive_ns\":%.3f}",z||op?",":"",n,op?"decrypt":"encrypt",p12,p16,clean_calls,alloc_calls,free_calls,validation_calls,t*1e9,perm_seconds*1e9,clean_seconds*1e9,alloc_seconds*1e9,free_seconds*1e9,validation_seconds*1e9);
        }
        free(out);free(c);free(p);
    }
    puts("]}");return 0;
}
