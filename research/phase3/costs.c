#include "crossweave_internal.h"
#include <stdio.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <time.h>
#endif
static volatile uint64_t checksum;
static double now(void) {
#ifdef _WIN32
    LARGE_INTEGER value,freq;
    if(!QueryPerformanceCounter(&value)||!QueryPerformanceFrequency(&freq))return 0;
    return (double)value.QuadPart/(double)freq.QuadPart;
#else
    struct timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t)!=0)return 0;
    return (double)t.tv_sec+(double)t.tv_nsec/1e9;
#endif
}
int main(void) {
    uint8_t bytes[48]={0};uint64_t s[6]={0};const unsigned iterations=16384;
    const char *names[5]={"serialization_xor_cleanup","rounds12_cleanup","rounds16_cleanup","permute12","permute16"};
    puts("{\"iterations\":16384,\"samples\":[");
    for(unsigned mode=0;mode<5;++mode) {
        printf("%s{\"mode\":\"%s\",\"ns\":[",mode?",":"",names[mode]);
        for(unsigned sample=0;sample<5;++sample) {
            double begun=now();
            for(unsigned j=0;j<iterations;++j) {
                if(mode==0u) {
                    for(unsigned i=0;i<6;++i){s[i]=cw_load64(bytes+8u*i)^((uint64_t)j+i);cw_store64(bytes+8u*i,s[i]);checksum^=s[i];}
                    cw_clean(s,sizeof s);
                } else if(mode<3u) {
                    unsigned rounds=mode==1u?12u:16u;
                    for(unsigned r=0;r<rounds;++r)cw_round(s,r);
                    checksum^=s[j%6u];
                } else {
                    cw_permute(bytes,mode==3u?12u:16u);checksum^=bytes[j%48u];
                }
            }
            printf("%s%.3f",sample?",":"",(now()-begun)*1e9/(double)iterations);
        }
        puts("]}");
    }
    printf("],\"checksum\":%llu}\n",(unsigned long long)checksum);
    cw_clean(bytes,sizeof bytes);cw_clean(s,sizeof s);return 0;
}
