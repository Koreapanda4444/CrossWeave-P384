#define _GNU_SOURCE
#include "crossweave.h"
#include <math.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <stdint.h>
static uint64_t rng=UINT64_C(0x4357504832303236);
static volatile unsigned sink;
static uint64_t random_word(void) {rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return rng;}
static double now(void) {struct timespec ts;if(clock_gettime(CLOCK_MONOTONIC,&ts)) exit(2);return (double)ts.tv_sec+(double)ts.tv_nsec*1e-9;}
typedef struct {unsigned n;double mean,m2;} moments;
static void add(moments *m,double x) {double d=x-m->mean;++m->n;m->mean+=d/(double)m->n;m->m2+=d*(x-m->mean);}
int main(int argc,char **argv) {
    uint8_t key[16]={0},nonce[16]={0},ad[32]={0},plain[16]={0},c[16],tag[16],bad[2][16],out[16];
    unsigned target=1048576u;int affinity=-1;
    if(argc==2) {char *end;unsigned long v=strtoul(argv[1],&end,10);if(*end||v<1024ul||v>1048576ul)return 2;target=(unsigned)v;}
    if(getenv("CW_AFFINITY_CPU")) {
        unsigned long cpu=strtoul(getenv("CW_AFFINITY_CPU"),NULL,10);cpu_set_t set;
        if(cpu<CPU_SETSIZE) {CPU_ZERO(&set);CPU_SET((size_t)cpu,&set);affinity=sched_setaffinity(0,sizeof set,&set);}
    }
    if(crossweave_encrypt(c,16,tag,16,plain,16,ad,32,nonce,16,key,16)) return 3;
    memcpy(bad[0],tag,16);memcpy(bad[1],tag,16);bad[0][0]^=1;bad[1][15]^=1;
    printf("{\"timer\":\"CLOCK_MONOTONIC\",\"affinity_status\":%d,\"planned_per_experiment\":%u,\"warmup_calls_per_experiment\":512,\"experiments\":[",affinity,target);
    for(unsigned mode=0;mode<2;++mode) {
        moments groups[2]={{0,0,0},{0,0,0}};double deadline=now()+150.0;unsigned done=0;memset(key,0,16);
        for(unsigned j=0;j<512;++j) if(crossweave_encrypt(c,16,tag,16,plain,16,ad,32,nonce,16,key,16)) return 4;
        memcpy(bad[0],tag,16);memcpy(bad[1],tag,16);bad[0][0]^=1;bad[1][15]^=1;
        while(done<target && now()<deadline) {
            unsigned cls=(unsigned)(random_word()&1u);crossweave_status rc;double t;
            memset(key,0,16);memset(out,0xa5,16);
            if(mode==0u&&cls) for(unsigned j=0;j<16;++j) key[j]=(uint8_t)random_word();
            t=now();
            if(mode==0u) rc=crossweave_encrypt(c,16,tag,16,plain,16,ad,32,nonce,16,key,16);
            else rc=crossweave_decrypt(out,16,c,16,bad[cls],16,ad,32,nonce,16,key,16);
            t=(now()-t)*1e9;
            if((mode==0u&&rc!=CROSSWEAVE_OK)||(mode==1u&&rc!=CROSSWEAVE_EAUTH)) return 5;
            if(mode==1u) for(unsigned j=0;j<16;++j) if(out[j]!=0xa5) return 6;
            sink+=(unsigned)rc+(unsigned)tag[0];add(&groups[cls],t);++done;
        }
        double v0=groups[0].n>1u?groups[0].m2/(double)(groups[0].n-1u):0;
        double v1=groups[1].n>1u?groups[1].m2/(double)(groups[1].n-1u):0;
        double se=sqrt(v0/(double)groups[0].n+v1/(double)groups[1].n);
        double t=se>0?(groups[0].mean-groups[1].mean)/se:0;
        printf("%s{\"name\":\"%s\",\"completed\":%u,\"class_counts\":[%u,%u],\"mean_ns\":[%.9f,%.9f],\"variance_ns2\":[%.9f,%.9f],\"welch_t\":%.9f,\"signal_abs_t_gt_4_5\":%s}",mode?",":"",mode?"all-fail-tag-first-vs-last":"fixed-vs-random-key",done,groups[0].n,groups[1].n,groups[0].mean,groups[1].mean,v0,v1,t,fabs(t)>4.5?"true":"false");
    }
    printf("],\"checksum\":%u}\n",sink);return 0;
}
