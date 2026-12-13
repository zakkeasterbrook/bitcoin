// Offline, synthetic 76-byte preview headers only. No network or wallet.
#include <openssl/sha.h>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <algorithm>
#include <climits>
#include <omp.h>
using namespace std;
using B=unsigned char;
void digest(B* p,int n,B* out){
 SHA256_CTX ctx; B x[32];
 SHA256_Init(&ctx); SHA256_Update(&ctx,p,n); SHA256_Final(x,&ctx);
 SHA256_Init(&ctx); SHA256_Update(&ctx,x,32); SHA256_Final(out,&ctx);
}
void put(B* p,uint32_t x){for(int i=0;i<4;i++) p[i]=x>>(8*i);}
void make(B* parent,B* root,uint32_t t,unsigned bits,B* out){
 B header[76]; memcpy(header,parent,32);memcpy(header+32,root,32);put(header+64,t);put(header+68,bits);
 SHA256_CTX init; SHA256_Init(&init); SHA256_Update(&init,header,64);
 uint32_t best=UINT_MAX;
 for(uint32_t base=1;best==UINT_MAX && base<4000000000U;base+=262144){
 #pragma omp parallel reduction(min:best)
 {
  B tail[12],x[32],y[32]; memcpy(tail,header+64,8);
  #pragma omp for schedule(static)
  for(uint32_t n=base;n<base+262144;n++){
   if(n>=best)continue;
   put(tail+8,n);
   SHA256_CTX ctx=init;SHA256_Update(&ctx,tail,12);SHA256_Final(x,&ctx);
   SHA256_Init(&ctx);SHA256_Update(&ctx,x,32);SHA256_Final(y,&ctx);
   if(y[31]==0 && y[30]==0 && y[29]<16)best=n;
  }
 }
 }
 if(best==UINT_MAX) abort();
 put(header+72,best);digest(header,76,out);fwrite(header,1,76,stdout);
}
int main(){
 B prev[32],root[32],a[32],b[32],out[32];
 if(fread(prev,1,32,stdin)!=32)return 1;
 unsigned g=1221069728, end=g+5184000;
 for(unsigned i=1;i<=2881;i++){
  if(fread(root,1,32,stdin)!=32)return 1;
  if(i<2880)make(prev,root,g+i*1800,20,prev);
  if(i==2880){make(prev,root,end,20,a);make(prev,root,end+1,20,b);}
  if(i==2881){make(a,root,end+900,20,out);make(b,root,end+900,20,out);make(b,root,end+900,19,out);}
  if(i%100==0){fprintf(stderr,"%u\n",i);fflush(stdout);}
 }
}
