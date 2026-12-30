#include "crossweave.h"
#include "check.h"
#include <string.h>
static const size_t lengths[]={0,1,7,8,15,16,17,31,32,33,63,64,65,127,128,129,255,256,257,1023,1024,1025};
static size_t checks;
static void unchanged(const uint8_t *a,const uint8_t *b,size_t n) { CHECK(memcmp(a,b,n)==0);++checks; }
int main(void) {
    uint8_t key[16]={0},nonce[16]={0},ad[33],plain[1025],expected[1025],tag[16];
    for(size_t i=0;i<sizeof ad;++i) ad[i]=(uint8_t)(i*17u);
    for(size_t i=0;i<sizeof plain;++i) plain[i]=(uint8_t)(i*23u+5u);
    size_t cases=0;
    for(size_t li=0;li<sizeof lengths/sizeof lengths[0];++li) for(size_t align=0;align<32;++align) {
        size_t n=lengths[li],start=32+align;
        uint8_t arena[1200],before[1200],saved_tag[16];
        uint8_t *data=arena+start,*adjacent_tag=data+n;
        size_t cap=sizeof arena-start;
        nonce[0]=(uint8_t)li;nonce[1]=(uint8_t)align;
        CHECK(crossweave_encrypt(expected,n,tag,16,plain,n,ad,33,nonce,16,key,16)==CROSSWEAVE_OK);
        memset(arena,0x95,sizeof arena);memcpy(data,plain,n);memcpy(before,arena,sizeof arena);
        CHECK(crossweave_encrypt(data,cap,adjacent_tag,cap-n,data,n,ad,33,nonce,16,key,16)==CROSSWEAVE_OK);
        unchanged(data,expected,n);unchanged(adjacent_tag,tag,16);
        unchanged(arena,before,start);unchanged(adjacent_tag+16,before+start+n+16,cap-n-16);
        adjacent_tag[15]^=1;memcpy(before,arena,sizeof arena);
        CHECK(crossweave_decrypt(data,cap,data,n,adjacent_tag,16,ad,33,nonce,16,key,16)==CROSSWEAVE_EAUTH);
        unchanged(arena,before,sizeof arena);
        adjacent_tag[15]^=1;memcpy(saved_tag,adjacent_tag,16);memcpy(before,arena,sizeof arena);
        CHECK(crossweave_decrypt(data,cap,data,n,adjacent_tag,16,ad,33,nonce,16,key,16)==CROSSWEAVE_OK);
        unchanged(data,plain,n);unchanged(adjacent_tag,saved_tag,16);
        unchanged(arena,before,start);unchanged(adjacent_tag+16,before+start+n+16,cap-n-16);
        memcpy(before,arena,sizeof arena);
        CHECK(crossweave_encrypt(data,n!=0?n-1:0,adjacent_tag,n!=0?16:15,data,n,ad,33,nonce,16,key,16)==CROSSWEAVE_ECAPACITY);
        unchanged(arena,before,sizeof arena);
        CHECK(crossweave_decrypt(data,n!=0?n-1:0,data,n,adjacent_tag,n!=0?16:15,ad,33,nonce,16,key,16)==(n!=0?CROSSWEAVE_ECAPACITY:CROSSWEAVE_ELENGTH));
        unchanged(arena,before,sizeof arena);
        if(n>1) for(int delta=-1;delta<=1;delta+=2) {
            CHECK(crossweave_encrypt(data+delta,cap-1,adjacent_tag,16,data,n,ad,33,nonce,16,key,16)==CROSSWEAVE_EOVERLAP);
            unchanged(arena,before,sizeof arena);
        }
        ++cases;
    }
    printf("%zu aligned/unaligned packed in-place cases; %zu whole-region preservation comparisons\n",cases,checks);
    return 0;
}
