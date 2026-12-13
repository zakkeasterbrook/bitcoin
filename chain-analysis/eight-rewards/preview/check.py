"""Python 3.10+ and g++ or clang++. Run only with the supplied, pinned archives."""
from pathlib import Path
import tarfile, datetime, subprocess, hashlib, struct, tempfile, shutil
root=Path(__file__).resolve().parent
def read(name,sha):
    b=(root.parents[2]/'archives/originals'/name).read_bytes()
    if hashlib.sha256(b).hexdigest()!=sha: raise ValueError(name)
    return b
def sources(name,sha):
    import io
    with tarfile.open(fileobj=io.BytesIO(read(name,sha))) as t:
        return [t.extractfile(next(m for m in t if Path(m.name).name==n)).read().decode('latin1').replace('\r\n','\n') for n in ('main.cpp','main.h')]
src,h=sources('bitcoin-nov08-current.tgz','ababfeb72cf82ede27fd86a0eb330f3738afd7c5c9595e44a43570f32fcba5d7')
old,oh=sources('bitcoin-nov08-old.tgz','4920c1e66d617b7caa3c964d549c76c016cc0b3e6689b485ce130f07334cb8a9')
assert src.startswith(old) and h==oh and len(old.splitlines())==1307
assert src[len(old):].strip().splitlines()[2]=='// Messages'
print('Matching prefix',len(old.splitlines()),'lines. Same main.h. Next section: Messages.')
def lines(s,i,j): return '\n'.join(s.splitlines()[i-1:j])+'\n'
assert 'nTime <= blockPrev.nTime' in old
assert 'nBits < MINPROOFOFWORK' in lines(old,1172,1173)
assert 'nBits != GetNextWorkRequired' in lines(old,1217,1218)
# Mock disk reads and single-thread locking. Leave the actual retarget function intact.
cpp="""
#include <iostream>
#include <stdexcept>
using namespace std;
struct CBlockIndex { CBlockIndex* pprev; unsigned nTime,nBits; };
struct CBlock {
 unsigned nTime,nBits;
 bool ReadFromDisk(const CBlockIndex* p,bool) {nTime=p->nTime;nBits=p->nBits;return true;}
};
struct CCriticalSection {};
#define CRITICAL_BLOCK(x) if(true)
bool error(const char*) {return false;}
""" + lines(h,38,38)+lines(old,660,706)+"""
bool gates(unsigned nBits,const CBlockIndex* pindexPrev) {
"""+lines(old,1172,1173)+lines(old,1217,1218)+"""
return true;
}
int main(){
 unsigned span,level;
 while(cin>>span>>level){
 CBlockIndex chain[2881];
 for(unsigned i=0;i<=2880;i++)
  chain[i]={i?&chain[i-1]:nullptr,1221069728u+unsigned(1ULL*i*span/2880),level};
 cout<<GetNextWorkRequired(&chain[2879])<<" "<<GetNextWorkRequired(&chain[2880])<<" ";
 for(unsigned b=18;b<=22;b++)if(gates(b,&chain[2880]))cout<<b;
 cout<<endl;
 }
}
"""
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'test'
    subprocess.run([shutil.which('g++') or 'clang++','-std=c++11','-x','c++','-','-o',str(p)],input=cpp,text=True,check=True)
    for span,bits,expected in [(1295999,20,21),(1296000,20,20),(5183999,20,20),(5184000,20,20),(5184001,20,19),(5184001,21,20),(5702400,20,19)]:
        row=subprocess.check_output([str(p)],input=f'{span} {bits}\n',text=True).split()
        assert row==['20',str(expected)]+([str(expected)] if expected>=20 else [])
        print('span',span,'bits',bits,'required',row[1],'passes both gates',row[2:] or 'none')
utc=lambda t:datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat()
print('Latest possible block 1 for a first span <=60 days',utc(1221069728+5184000-2879))
print('Latest height 2880 within cutoff',utc(1221069728+5184000))
from zipfile import ZipFile
with ZipFile(root.parents[2]/'datasets/patoshi-timing.zip') as archive:
    raw=archive.read('data/headers_0_49999.bin')
assert hashlib.sha256(raw).hexdigest()=='b9e200ba15c904e05283461469d5582a9580df15ff842436576a7490454b03ec'
assert len(raw)==4000000
prev=bytes(32)
times=[]
for i in range(50000):
    b=raw[80*i:80*i+80]
    assert b[4:36]==prev
    prev=hashlib.sha256(hashlib.sha256(b).digest()).digest()
    t,bits=struct.unpack_from('<II',b,68)
    assert int.from_bytes(prev,'little')<=(bits&0x7fffff)<<(8*((bits>>24)-3))
    times.append(t)
assert times[0]==1231006505
print('Last linked header',prev[::-1].hex())
spans=[(times[i]-times[i-2880],i) for i in range(2880,50000)]
print('Endpoint spans',len(spans),'over 60 days',sum(s>5184000 for s,i in spans))
print('Longest span and end height',max(spans))
for i in (2880,31521,31748,32673,32898):
    print('End height',i,'seconds',times[i]-times[i-2880])
