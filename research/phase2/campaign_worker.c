/* Bounded streaming counter. No research-only changes to the production core. */
#include "crossweave_internal.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
static unsigned num(const char *p,unsigned limit) {
    char *end;unsigned long v;
    if (*p<'0'||*p>'9') exit(2);
    v=strtoul(p,&end,10);if (*end!='\0'||v>limit) exit(2);return (unsigned)v;
}
static unsigned nibble(char c) {
    if(c>='0'&&c<='9') return (unsigned)(c-'0');
    if(c>='a'&&c<='f') return (unsigned)(c-'a')+10u;
    exit(2);
}
static void apply(uint64_t s[6],unsigned start,unsigned count) {
    for(unsigned r=start;r<start+count;++r) cw_round(s,r);
}
int main(int argc,char **argv) {
    uint8_t raw[48],delta[48];uint64_t a[6],b[6],counts[384]={0};size_t bytes;
    unsigned start,count,projection,n=0,width;
    if(argc!=6||strcmp(argv[1],"diff")!=0) return 2;
    start=num(argv[2],16);count=num(argv[3],16);projection=num(argv[5],384);
    if(count>16u-start||strlen(argv[4])!=96u) return 2;
    for(unsigned i=0;i<48;++i) delta[i]=(uint8_t)(16u*nibble(argv[4][2u*i])+nibble(argv[4][2u*i+1u]));
#ifdef _WIN32
    if(_setmode(_fileno(stdin),_O_BINARY)==-1) return 3;
#endif
    while((bytes=fread(raw,1,sizeof raw,stdin))!=0u) {
        if(bytes!=48u||++n>4096u) return 4;
        for(unsigned i=0;i<6;++i) {a[i]=cw_load64(raw+8u*i);b[i]=a[i]^cw_load64(delta+8u*i);}
        apply(a,start,count);apply(b,start,count);
        if(projection<384u) counts[0]+=(a[projection/64u]^b[projection/64u])>>(projection%64u)&UINT64_C(1);
        else for(unsigned i=0;i<384u;++i) counts[i]+=(a[i/64u]^b[i/64u])>>(i%64u)&UINT64_C(1);
    }
    if(ferror(stdin)) return 5;
    width=projection<384u?1u:384u;
    printf("{\"n\":%u,\"counts\":[",n);
    for(unsigned i=0;i<width;++i) printf("%s%llu",i?",":"",(unsigned long long)counts[i]);
    puts("]}");cw_clean(a,sizeof a);cw_clean(b,sizeof b);return fflush(stdout)!=0?6:0;
}
