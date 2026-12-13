#include "crossweave_internal.h"
uint64_t cw_local(uint64_t a, uint64_t b, unsigned r, unsigned i) {
    unsigned alpha=(7u*i+3u*r)%63u+1u, beta=(13u*i+5u*r)%63u+1u;
    return cw_rol(a,alpha)^cw_rol(b,beta)^(a&cw_rol(b,11))^(a+b);
}
void cw_lane_update(uint64_t s[6], unsigned r, unsigned i) {
    s[i]^=cw_local(s[(i+1u)%6u],s[(i+3u)%6u],r,i);
}
void cw_updates(uint64_t s[6], unsigned r) {
    static const unsigned order[6]={0,2,4,1,3,5};
    for(unsigned k=0;k<6;++k) cw_lane_update(s,r,order[k]);
}
void cw_round(uint64_t s[6], unsigned r) {
    static const unsigned perm[6]={2,5,1,4,0,3}, rot[6]={1,7,19,31,43,57};
    uint64_t t[6];
    cw_updates(s,r); s[0]^=cw_rc[r][0]; s[3]^=cw_rc[r][1];
    for(unsigned i=0;i<6;++i) t[i]=cw_rol(s[perm[i]],rot[i]);
    for(unsigned i=0;i<6;++i) s[i]=t[i];
    cw_clean(t,sizeof t);
}
/* Generated constant-round implementation; see research generator. */
static void fixed_updates(uint64_t s[6], unsigned r) {
    switch(r) {
    case 0: {
        s[0] ^= cw_rol(s[1],1) ^ cw_rol(s[3],1) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],15) ^ cw_rol(s[5],27) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],29) ^ cw_rol(s[1],53) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],8) ^ cw_rol(s[4],14) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],22) ^ cw_rol(s[0],40) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],36) ^ cw_rol(s[2],3) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 1: {
        s[0] ^= cw_rol(s[1],4) ^ cw_rol(s[3],6) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],18) ^ cw_rol(s[5],32) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],32) ^ cw_rol(s[1],58) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],11) ^ cw_rol(s[4],19) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],25) ^ cw_rol(s[0],45) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],39) ^ cw_rol(s[2],8) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 2: {
        s[0] ^= cw_rol(s[1],7) ^ cw_rol(s[3],11) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],21) ^ cw_rol(s[5],37) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],35) ^ cw_rol(s[1],63) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],14) ^ cw_rol(s[4],24) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],28) ^ cw_rol(s[0],50) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],42) ^ cw_rol(s[2],13) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 3: {
        s[0] ^= cw_rol(s[1],10) ^ cw_rol(s[3],16) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],24) ^ cw_rol(s[5],42) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],38) ^ cw_rol(s[1],5) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],17) ^ cw_rol(s[4],29) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],31) ^ cw_rol(s[0],55) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],45) ^ cw_rol(s[2],18) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 4: {
        s[0] ^= cw_rol(s[1],13) ^ cw_rol(s[3],21) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],27) ^ cw_rol(s[5],47) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],41) ^ cw_rol(s[1],10) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],20) ^ cw_rol(s[4],34) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],34) ^ cw_rol(s[0],60) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],48) ^ cw_rol(s[2],23) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 5: {
        s[0] ^= cw_rol(s[1],16) ^ cw_rol(s[3],26) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],30) ^ cw_rol(s[5],52) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],44) ^ cw_rol(s[1],15) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],23) ^ cw_rol(s[4],39) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],37) ^ cw_rol(s[0],2) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],51) ^ cw_rol(s[2],28) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 6: {
        s[0] ^= cw_rol(s[1],19) ^ cw_rol(s[3],31) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],33) ^ cw_rol(s[5],57) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],47) ^ cw_rol(s[1],20) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],26) ^ cw_rol(s[4],44) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],40) ^ cw_rol(s[0],7) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],54) ^ cw_rol(s[2],33) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 7: {
        s[0] ^= cw_rol(s[1],22) ^ cw_rol(s[3],36) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],36) ^ cw_rol(s[5],62) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],50) ^ cw_rol(s[1],25) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],29) ^ cw_rol(s[4],49) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],43) ^ cw_rol(s[0],12) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],57) ^ cw_rol(s[2],38) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 8: {
        s[0] ^= cw_rol(s[1],25) ^ cw_rol(s[3],41) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],39) ^ cw_rol(s[5],4) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],53) ^ cw_rol(s[1],30) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],32) ^ cw_rol(s[4],54) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],46) ^ cw_rol(s[0],17) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],60) ^ cw_rol(s[2],43) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 9: {
        s[0] ^= cw_rol(s[1],28) ^ cw_rol(s[3],46) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],42) ^ cw_rol(s[5],9) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],56) ^ cw_rol(s[1],35) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],35) ^ cw_rol(s[4],59) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],49) ^ cw_rol(s[0],22) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],63) ^ cw_rol(s[2],48) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 10: {
        s[0] ^= cw_rol(s[1],31) ^ cw_rol(s[3],51) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],45) ^ cw_rol(s[5],14) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],59) ^ cw_rol(s[1],40) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],38) ^ cw_rol(s[4],1) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],52) ^ cw_rol(s[0],27) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],3) ^ cw_rol(s[2],53) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 11: {
        s[0] ^= cw_rol(s[1],34) ^ cw_rol(s[3],56) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],48) ^ cw_rol(s[5],19) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],62) ^ cw_rol(s[1],45) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],41) ^ cw_rol(s[4],6) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],55) ^ cw_rol(s[0],32) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],6) ^ cw_rol(s[2],58) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 12: {
        s[0] ^= cw_rol(s[1],37) ^ cw_rol(s[3],61) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],51) ^ cw_rol(s[5],24) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],2) ^ cw_rol(s[1],50) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],44) ^ cw_rol(s[4],11) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],58) ^ cw_rol(s[0],37) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],9) ^ cw_rol(s[2],63) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 13: {
        s[0] ^= cw_rol(s[1],40) ^ cw_rol(s[3],3) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],54) ^ cw_rol(s[5],29) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],5) ^ cw_rol(s[1],55) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],47) ^ cw_rol(s[4],16) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],61) ^ cw_rol(s[0],42) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],12) ^ cw_rol(s[2],5) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 14: {
        s[0] ^= cw_rol(s[1],43) ^ cw_rol(s[3],8) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],57) ^ cw_rol(s[5],34) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],8) ^ cw_rol(s[1],60) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],50) ^ cw_rol(s[4],21) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],1) ^ cw_rol(s[0],47) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],15) ^ cw_rol(s[2],10) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    case 15: {
        s[0] ^= cw_rol(s[1],46) ^ cw_rol(s[3],13) ^ (s[1]&cw_rol(s[3],11)) ^ (s[1]+s[3]);
        s[2] ^= cw_rol(s[3],60) ^ cw_rol(s[5],39) ^ (s[3]&cw_rol(s[5],11)) ^ (s[3]+s[5]);
        s[4] ^= cw_rol(s[5],11) ^ cw_rol(s[1],2) ^ (s[5]&cw_rol(s[1],11)) ^ (s[5]+s[1]);
        s[1] ^= cw_rol(s[2],53) ^ cw_rol(s[4],26) ^ (s[2]&cw_rol(s[4],11)) ^ (s[2]+s[4]);
        s[3] ^= cw_rol(s[4],4) ^ cw_rol(s[0],52) ^ (s[4]&cw_rol(s[0],11)) ^ (s[4]+s[0]);
        s[5] ^= cw_rol(s[0],18) ^ cw_rol(s[2],15) ^ (s[0]&cw_rol(s[2],11)) ^ (s[0]+s[2]);
        return;
    }
    default: cw_updates(s,r); return;
    }
}

void cw_permute(uint8_t bytes[48], unsigned rounds) {
    uint64_t s[6];
    for(unsigned i=0;i<6;++i) s[i]=cw_load64(bytes+8u*i);
    for(unsigned r=0;r<rounds;++r) {
        uint64_t t[6];
        fixed_updates(s,r);s[0]^=cw_rc[r][0];s[3]^=cw_rc[r][1];
        t[0]=cw_rol(s[2],1);t[1]=cw_rol(s[5],7);t[2]=cw_rol(s[1],19);
        t[3]=cw_rol(s[4],31);t[4]=cw_rol(s[0],43);t[5]=cw_rol(s[3],57);
        for(unsigned i=0;i<6;++i)s[i]=t[i];
        cw_clean(t,sizeof t);
    }
    for(unsigned i=0;i<6;++i) cw_store64(bytes+8u*i,s[i]);
    cw_clean(s,sizeof s);
}

static crossweave_status fixed_permutation(uint8_t *out, size_t cap,
        const uint8_t *in, size_t len, unsigned rounds) {
    cw_range output,input;
    if(len!=48u) return CROSSWEAVE_ELENGTH;
    if(cap<48u) return CROSSWEAVE_ECAPACITY;
    if(out==NULL || in==NULL) return CROSSWEAVE_EINVAL;
    if(!cw_make_range(out,48,&output) || !cw_make_range(in,48,&input))
        return CROSSWEAVE_EINVAL;
    if(out!=in && cw_overlap(output,input)) return CROSSWEAVE_EOVERLAP;
    uint8_t tmp[48];
    for(size_t i=0;i<48;++i) tmp[i]=in[i];
    cw_permute(tmp,rounds);
    for(size_t i=0;i<48;++i) out[i]=tmp[i];
    cw_clean(tmp,sizeof tmp); return CROSSWEAVE_OK;
}
crossweave_status crossweave_p384_12(uint8_t *out, size_t cap, const uint8_t *in, size_t len) {
    return fixed_permutation(out,cap,in,len,12);
}
crossweave_status crossweave_p384_16(uint8_t *out, size_t cap, const uint8_t *in, size_t len) {
    return fixed_permutation(out,cap,in,len,16);
}
