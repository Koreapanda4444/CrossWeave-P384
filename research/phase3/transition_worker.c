#include "crossweave_internal.h"
#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
int main(int argc,char **argv) {
    uint8_t s[48],cipher[16],plain[16];char *end;unsigned long n,full;
    if(argc!=3)return 2;
    n=strtoul(argv[1],&end,10);if(*end!='\0'||n>16u)return 2;
    full=strtoul(argv[2],&end,10);if(*end!='\0'||full>1u||(full==1u&&n!=16u)||(full==0u&&n==16u))return 2;
#ifdef _WIN32
    if(_setmode(_fileno(stdin),_O_BINARY)==-1||_setmode(_fileno(stdout),_O_BINARY)==-1)return 3;
#endif
    if(fread(s,1,48,stdin)!=48u||fread(cipher,1,16,stdin)!=16u)return 4;
    cw_message_block(s,plain,cipher,(size_t)n,1,(int)full);
    if(fwrite(s,1,48,stdout)!=48u)return 5;
    cw_clean(s,sizeof s);cw_clean(cipher,sizeof cipher);cw_clean(plain,sizeof plain);
    return fflush(stdout)!=0?6:0;
}
