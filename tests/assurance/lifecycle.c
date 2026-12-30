/* Observe the production allocation/cleanup wrappers with the real OpenSSL cleanse. */
#include "crossweave.h"
#include "check.h"
#include <openssl/crypto.h>
#include <stdlib.h>
#include <string.h>
static struct { size_t allocations,frees,active,wipes,last[2],size; void *pointer; } stats;
static int fail_allocation;
void *cw_observe_malloc(size_t n) {
    CHECK(n!=0);++stats.allocations;
    if(fail_allocation) return NULL;
    CHECK(stats.active==0);
    void *p=malloc(n);CHECK(p!=NULL);memset(p,0x6b,n);
    stats.pointer=p;stats.size=n;stats.active=1;return p;
}
void cw_observe_free(void *p) {
    if(p==NULL) return;
    CHECK(p==stats.pointer && stats.active==1);
    const volatile uint8_t *bytes=p;
    for(size_t i=0;i<stats.size;++i) CHECK(bytes[i]==0);
    ++stats.frees;stats.active=0;stats.pointer=NULL;free(p);
}
void cw_observe_cleanse(void *p,size_t n) {
    OPENSSL_cleanse(p,n);
    const volatile uint8_t *bytes=p;
    for(size_t i=0;i<n;++i) CHECK(bytes[i]==0);
    stats.last[0]=stats.last[1];stats.last[1]=n;++stats.wipes;
}
static void reset(int fail) { CHECK(stats.active==0);memset(&stats,0,sizeof stats);fail_allocation=fail; }
static void complete(size_t n) {
    CHECK(stats.allocations==(n!=0?1u:0u) && stats.frees==stats.allocations && stats.active==0);
    CHECK(stats.wipes>=2 && stats.last[0]==16 && stats.last[1]==48);
}
int main(void) {
    const size_t lengths[]={0,1,7,8,15,16,17,31,32,33,63,64,65,127,128,129,255,256,257,1023,1024,1025};
    uint8_t key[16]={0},nonce[16]={0},ad[33],p[1025],c[1088],out[1088],before[1088],tag[16],saved_tag[16];
    for(size_t i=0;i<sizeof p;++i) p[i]=(uint8_t)(i*3u+1u);
    for(size_t i=0;i<sizeof ad;++i) ad[i]=(uint8_t)(i*7u);
    size_t paths=0;
    for(size_t i=0;i<sizeof lengths/sizeof lengths[0];++i) {
        size_t n=lengths[i];nonce[0]=(uint8_t)i;
        reset(0);
        CHECK(crossweave_encrypt(c,sizeof c,tag,16,p,n,ad,33,nonce,16,key,16)==CROSSWEAVE_OK);
        complete(n);++paths;memcpy(saved_tag,tag,16);
        reset(0);memset(out,0xa3,sizeof out);
        CHECK(crossweave_decrypt(out,sizeof out,c,n,tag,16,ad,33,nonce,16,key,16)==CROSSWEAVE_OK);
        CHECK(memcmp(p,out,n)==0);complete(n);++paths;
        reset(0);tag[15]^=1;memset(out,0xa3,sizeof out);memcpy(before,out,sizeof out);
        CHECK(crossweave_decrypt(out,sizeof out,c,n,tag,16,ad,33,nonce,16,key,16)==CROSSWEAVE_EAUTH);
        CHECK(memcmp(out,before,sizeof out)==0);complete(n);++paths;tag[15]^=1;
        for(int decrypting=0;decrypting<2;++decrypting) {
            reset(1);memset(out,0xa3,sizeof out);memcpy(before,out,sizeof out);
            crossweave_status rc=decrypting?
              crossweave_decrypt(out,sizeof out,c,n,tag,16,ad,33,nonce,16,key,16):
              crossweave_encrypt(out,sizeof out,tag,16,p,n,ad,33,nonce,16,key,16);
            if(n==0) { CHECK(rc==CROSSWEAVE_OK);complete(0); }
            else { CHECK(rc==CROSSWEAVE_ENOMEM && stats.allocations==1 && stats.frees==0 && stats.wipes==0); }
            CHECK(memcmp(out,before,sizeof out)==0 && memcmp(tag,saved_tag,16)==0);++paths;
        }
        reset(0);
        CHECK(crossweave_encrypt(out,sizeof out,tag,16,p,n,ad,33,nonce,15,key,16)==CROSSWEAVE_ELENGTH);
        CHECK(stats.allocations==0 && stats.wipes==0);++paths;
        for(size_t j=0;j<16;++j) CHECK(key[j]==0 && nonce[j]==(j==0?(uint8_t)i:0));
    }
    printf("%zu lifecycle paths; actual cw_alloc/cw_free/cw_clean; real OPENSSL_cleanse; zero-before-free observed\n",paths);
    return 0;
}
