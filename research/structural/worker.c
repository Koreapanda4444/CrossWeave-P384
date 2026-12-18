/* Private bounded interval runner; binary 48-byte records in and out. */
#include "crossweave_internal.h"
#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
static unsigned number(const char *s) {
    char *end; unsigned long n;
    if (*s < '0' || *s > '9') exit(2);
    n = strtoul(s, &end, 10);
    if (*end != '\0' || n > 16ul) exit(2);
    return (unsigned)n;
}
static void inverse_round(uint64_t s[6], unsigned r) {
    static const unsigned perm[6] = {2,5,1,4,0,3};
    static const unsigned rot[6] = {1,7,19,31,43,57};
    static const unsigned rev[6] = {5,3,1,4,2,0};
    uint64_t t[6];
    for (unsigned i=0; i<6; ++i) t[perm[i]] = cw_ror(s[i],rot[i]);
    t[0] ^= cw_rc[r][0]; t[3] ^= cw_rc[r][1];
    for (unsigned i=0; i<6; ++i) cw_lane_update(t,r,rev[i]);
    for (unsigned i=0; i<6; ++i) s[i] = t[i];
    cw_clean(t,sizeof t);
}
int main(int argc, char **argv) {
    unsigned start,count,inverse; uint8_t raw[48]; uint64_t s[6]; size_t n;
    if (argc != 4) return 2;
    start=number(argv[1]); count=number(argv[2]); inverse=number(argv[3]);
    if (count > 16u-start || inverse > 1u) return 2;
#ifdef _WIN32
    if (_setmode(_fileno(stdin),_O_BINARY)==-1 || _setmode(_fileno(stdout),_O_BINARY)==-1) return 3;
#endif
    while ((n=fread(raw,1,sizeof raw,stdin)) != 0u) {
        if (n != sizeof raw) return 4;
        for (unsigned i=0;i<6;++i) s[i]=cw_load64(raw+8u*i);
        if (inverse) {
            for (unsigned r=start+count; r>start; ) inverse_round(s,--r);
        } else {
            for (unsigned r=start; r<start+count; ++r) cw_round(s,r);
        }
        for (unsigned i=0;i<6;++i) cw_store64(raw+8u*i,s[i]);
        if (fwrite(raw,1,sizeof raw,stdout) != sizeof raw) return 5;
    }
    cw_clean(s,sizeof s); cw_clean(raw,sizeof raw);
    return ferror(stdin) || fflush(stdout) != 0 ? 6 : 0;
}
