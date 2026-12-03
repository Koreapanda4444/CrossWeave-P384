/* Separate linear/rotation/cube counter; production equations remain in crossweave. */
#include "crossweave_internal.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
static unsigned num(const char *p,unsigned limit) {
    char *end;unsigned long v;if(*p<'0'||*p>'9') exit(2);
    v=strtoul(p,&end,10);if(*end!='\0'||v>limit) exit(2);return (unsigned)v;
}
static unsigned parity(uint64_t v) {
    v^=v>>32;v^=v>>16;v^=v>>8;v^=v>>4;
    return (unsigned)((UINT64_C(0x6996)>>(unsigned)(v&15u))&1u);
}
static void masks(uint64_t pool[69][6]) {
    static const unsigned positions[8]={0,1,7,15,31,32,47,63};unsigned k=0;
    memset(pool,0,sizeof(uint64_t)*69u*6u);
    for(unsigned i=0;i<6;++i) for(unsigned j=0;j<8;++j) pool[k++][i]=UINT64_C(1)<<positions[j];
    for(unsigned i=0;i<6;++i) for(unsigned j=i+1u;j<6;++j) {pool[k][i]=pool[k][j]=UINT64_C(1)<<63;++k;}
    for(unsigned i=0;i<6;++i) pool[k++][i]=UINT64_MAX;
}
static unsigned dot(const uint64_t s[6],const uint64_t mask[6]) {
    uint64_t x=0;for(unsigned i=0;i<6;++i) x^=s[i]&mask[i];return parity(x);
}
int main(int argc,char **argv) {
    uint8_t raw[48];uint64_t a[6],b[6],xors[6]={0},pool[69][6],counts[4761]={0};size_t bytes;
    unsigned start,count,arg1,arg2,n=0,width=1,mode;
    if(argc!=6) return 2;
    if(strcmp(argv[1],"linear")==0) mode=0;
    else if(strcmp(argv[1],"linear_pair")==0) mode=1;
    else if(strcmp(argv[1],"rot")==0) mode=2;
    else if(strcmp(argv[1],"cube")==0) mode=3;
    else return 2;
    start=num(argv[2],16);count=num(argv[3],16);arg1=num(argv[4],68);arg2=num(argv[5],384);
    if(count>16u-start||(mode==1u&&arg2>=69u)) return 2;
    masks(pool);
#ifdef _WIN32
    if(_setmode(_fileno(stdin),_O_BINARY)==-1) return 3;
#endif
    while((bytes=fread(raw,1,48,stdin))!=0u) {
        unsigned in[69],out[69];
        if(bytes!=48u||++n>4096u) return 4;
        for(unsigned i=0;i<6;++i) a[i]=cw_load64(raw+8u*i);
        if(mode==0u) for(unsigned i=0;i<69;++i) in[i]=dot(a,pool[i]);
        if(mode==1u) in[0]=dot(a,pool[arg1]);
        for(unsigned i=0;i<6;++i) b[i]=mode==2u?cw_rol(a[i],arg1):a[i];
        for(unsigned r=start;r<start+count;++r) cw_round(b,r);
        if(mode==0u) {
            for(unsigned j=0;j<69;++j) out[j]=dot(b,pool[j]);
            for(unsigned i=0;i<69;++i) for(unsigned j=0;j<69;++j) counts[i*69u+j]+=in[i]^out[j];
        } else if(mode==1u) counts[0]+=in[0]^dot(b,pool[arg2]);
        else if(mode==2u) {
            for(unsigned r=start;r<start+count;++r) cw_round(a,r);
            for(unsigned i=0;i<6;++i) b[i]^=cw_rol(a[i],arg1);
            if(arg2<384u) counts[0]+=(b[arg2/64u]>>(arg2%64u))&UINT64_C(1);
            else for(unsigned i=0;i<384u;++i) counts[i]+=(b[i/64u]>>(i%64u))&UINT64_C(1);
        } else for(unsigned i=0;i<6;++i) xors[i]^=b[i];
    }
    if(ferror(stdin)) return 5;
    if(mode==3u) {
        for(unsigned i=0;i<6;++i) cw_store64(raw+8u*i,xors[i]);
        printf("{\"n\":%u,\"xor_hex\":\"",n);
        for(unsigned i=0;i<48;++i) printf("%02x",(unsigned)raw[i]);
        puts("\"}");
    } else {
        if(mode==0u) width=4761;else if(mode==2u&&arg2==384u) width=384;
        printf("{\"n\":%u,\"counts\":[",n);
        for(unsigned i=0;i<width;++i) printf("%s%llu",i?",":"",(unsigned long long)counts[i]);
        puts("]}");
    }
    cw_clean(a,sizeof a);cw_clean(b,sizeof b);return fflush(stdout)!=0?6:0;
}
