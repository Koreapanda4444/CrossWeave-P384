#include "crossweave_internal.h"
#include <stdio.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
static void apply(uint64_t x[6]) {for(unsigned r=0;r<3;++r)cw_round(x,r);}
int main(void) {
    uint8_t raw[48];uint64_t a[6],b[6],c[6],hist[4]={0};size_t bytes;unsigned n=0;
#ifdef _WIN32
    if(_setmode(_fileno(stdin),_O_BINARY)==-1)return 2;
#endif
    while((bytes=fread(raw,1,48,stdin))!=0u) {
        if(bytes!=48u||++n>4096u)return 3;
        for(unsigned i=0;i<6;++i)a[i]=b[i]=c[i]=cw_load64(raw+8u*i);
        b[2]^=UINT64_C(1)<<58;c[2]^=UINT64_C(1)<<59;
        apply(a);apply(b);apply(c);
        unsigned x=(unsigned)((a[4]^b[4])>>43)&1u;
        unsigned y=(unsigned)((a[4]^c[4])>>44)&1u;
        ++hist[2u*x+y];
    }
    if(ferror(stdin))return 4;
    printf("{\"n\":%u,\"cells\":[%llu,%llu,%llu,%llu]}\n",n,
           (unsigned long long)hist[0],(unsigned long long)hist[1],(unsigned long long)hist[2],(unsigned long long)hist[3]);
    cw_clean(a,sizeof a);cw_clean(b,sizeof b);cw_clean(c,sizeof c);
    return fflush(stdout)!=0?5:0;
}
