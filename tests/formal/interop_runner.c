/* Binary test adapter over the unmodified public C API. Synthetic fixtures only. */
#include "crossweave.h"
#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
static int read_bytes(uint8_t *p, size_t n) { return n==0 || fread(p,1,n,stdin)==n; }
static uint64_t read_length(const uint8_t p[8]) {
    uint64_t n=0;
    for(unsigned j=0;j<8;++j) n|=(uint64_t)p[j]<<(8u*j);
    return n;
}
int main(void) {
#ifdef _WIN32
    if(_setmode(_fileno(stdin),_O_BINARY)==-1 || _setmode(_fileno(stdout),_O_BINARY)==-1) return 3;
#endif
    int op=getchar();
    if(op==0 || op==1) {
        uint8_t input[48],output[48];
        if(!read_bytes(input,48) || getchar()!=EOF) return 2;
        crossweave_status s=op==0?crossweave_p384_12(output,48,input,48):crossweave_p384_16(output,48,input,48);
        if(s!=CROSSWEAVE_OK) return (int)s;
        return fwrite(output,1,48,stdout)==48?0:3;
    }
    if(op!=2 && op!=3) return 2;
    uint8_t header[48],tag[16];
    if(!read_bytes(header,sizeof header)) return 2;
    uint64_t aa=read_length(header+32),mm=read_length(header+40);
    if(aa>CROSSWEAVE_MAX_INPUT_BYTES || mm>CROSSWEAVE_MAX_INPUT_BYTES) return 2;
    size_t a=(size_t)aa,m=(size_t)mm;
    uint8_t *ad=a!=0?malloc(a):NULL,*data=m!=0?malloc(m):NULL,*output=m!=0?malloc(m):NULL;
    int result=5;
    if((a!=0 && ad==NULL) || (m!=0 && (data==NULL || output==NULL))) goto done;
    result=2;
    if(!read_bytes(ad,a) || !read_bytes(data,m) || (op==3 && !read_bytes(tag,16)) || getchar()!=EOF) goto done;
    crossweave_status status;
    if(op==2) status=crossweave_encrypt(output,m,tag,16,data,m,ad,a,header+16,16,header,16);
    else status=crossweave_decrypt(output,m,data,m,tag,16,ad,a,header+16,16,header,16);
    result=(int)status;
    if(status!=CROSSWEAVE_OK) goto done;
    if((m!=0 && fwrite(output,1,m,stdout)!=m) || (op==2 && fwrite(tag,1,16,stdout)!=16)) result=3;
done:
    free(output);free(data);free(ad);
    return result;
}
