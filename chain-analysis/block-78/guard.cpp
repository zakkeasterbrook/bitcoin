#include <cassert>
#include <cstdio>
struct CBlockIndex{} oldTip,nextTip;
unsigned now;
unsigned GetTime(){return now;}
void CheckForShutdown(int){}
bool rebuild(int mode,unsigned elapsed){
 CBlockIndex *pindexBest=&oldTip,*pindexNew=&nextTip;
 unsigned nTransactionsUpdated=0,nStart=0;now=elapsed;
 bool fGenerateBitcoins=true;
 struct {struct {unsigned nNonce;}block;}tmp={{262143}};
        unsigned int nTransactionsUpdatedLast = nTransactionsUpdated;
if(mode==1){
        pindexBest = pindexNew;
        nTransactionsUpdated++;
}
        CBlockIndex* pindexPrev = pindexBest;
if(mode==2)pindexBest=pindexNew;
while(true){
            if ((++tmp.block.nNonce & 0x3ffff) == 0)
            {
                CheckForShutdown(3);
                if (tmp.block.nNonce == 0)
                    break;
                if (pindexPrev != pindexBest)
                    break;
                if (nTransactionsUpdated != nTransactionsUpdatedLast && GetTime() - nStart > 60)
                    break;
                if (!fGenerateBitcoins)
                    break;
 return false;
 }
 return false;
 }
 return true;
}
int main(){
 assert(!rebuild(0,61));assert(!rebuild(1,60));assert(rebuild(1,61));assert(rebuild(2,1));
 puts("PASS stable, mixed at 60, mixed at 61, changed parent");
}
