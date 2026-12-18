// Little endian, OpenSSL low-level SHA-256, manually padded.
#include <openssl/sha.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
int main(void){
 uint32_t w[20],rate; unsigned job=0;
 while(fread(w,80,1,stdin)){
  assert(fread(&rate,4,1,stdin)==1 && rate);
  SHA256_CTX base,iv;
  SHA256_Init(&iv);base=iv;SHA256_Transform(&base,(unsigned char*)w);
  uint64_t end=w[19];
  #pragma omp parallel for schedule(dynamic,4)
  for(long k=0;k<=(long)(end>>18);k++){
   uint32_t stamp=w[17]-((((end>>18)-k)<<18)+rate-1)/rate;
   uint32_t tail[16]={w[16],stamp,w[18],0,128}, second[16]={0};
   tail[15]=__builtin_bswap32(640);second[8]=128;second[15]=__builtin_bswap32(256);
   uint64_t stop=((uint64_t)k+1)<<18;
   for(uint64_t n=k?k*262144:1;n<stop && n<=end;n++){
    tail[3]=n;
    SHA256_CTX a=base,b=iv;
    SHA256_Transform(&a,(unsigned char*)tail);
    for(int i=0;i<8;i++)second[i]=__builtin_bswap32(a.h[i]);
    SHA256_Transform(&b,(unsigned char*)second);
    if(!b.h[7])printf("%u %u %lu\n",job,stamp,(unsigned long)n);
   }
  }
  fprintf(stderr,"finished %u %u\n",job++,w[19]);fflush(stdout);
 }
}
