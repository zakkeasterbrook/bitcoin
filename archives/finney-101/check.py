"""Offline header, log and serialization checks. Python 3.10+ and a C++ compiler."""
import datetime,hashlib,json,shutil,struct,subprocess,tempfile
from pathlib import Path
if not __debug__:raise RuntimeError('Enable assertions')
P=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).digest()
def utc(t):return datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat()
def le(i):return struct.pack('<I',i)
o=json.loads((P/'observations.json').read_text())
raw=(P/'headers.bin').read_bytes()
assert len(raw)==51*80
hashes=[]
for i in range(51):
    h=raw[80*i:80*i+80]
    assert h[4:36]==(hashes[-1] if i else bytes(32))
    assert h[72:76]==le(0x1d00ffff)
    hashes.append(sha(sha(h)))
    assert int.from_bytes(hashes[-1],'little')<=0xffff<<208
assert hashes[0][::-1].hex()=='000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f'
prefixes=[x[::-1].hex()[:12] for x in hashes[1:50]]
assert len(set(prefixes))==49
for k in ('got inventory:','askfor','sending getdata:'):assert o[k]==prefixes
print('49/49 prefixes in all three lists, same order')
ver,flags,t=struct.unpack_from('<iQq',bytes.fromhex(o['version']))
assert (ver,flags)==(100,1)
print('Peer clock',utc(t),'inferred local sample',utc(t-o['delta']))
for i in (49,50):
    ht=struct.unpack_from('<I',raw,i*80+68)[0]
    print('Block',i,utc(ht),'difference from peer seconds',ht-t)
inv=bytes([49])+b''.join(le(2)+x for x in hashes[1:50])
assert len(inv)==o['getdata']==1765 and inv.startswith(bytes.fromhex(o['inv']))
print('Model inventory',len(inv),'bytes. SHA256',sha(inv).hex())
# Extract exact historical Set methods. Replace disk/index access with a height
# identifier. The simulated chain has one index per height, 0 being genesis.
methods=[]
for name,expected in [('november','47983339faeef9af50ad1b77bfaf649ac3b320506cb15bb7ad2f9824ec678816'),('january','f134c66c90c9ee054573a4f3199a0231b95c9e7a26e1ee45a73748ff4ac3511e')]:
    source=(P/(name+'.h')).read_bytes()
    assert sha(source).hex()==expected
    s=source.decode('latin1').replace('\r\n','\n')
    start=s.index('void Set(const CBlockIndex* pindex)')
    method=s[start:s.index('\n    }',start)+6]
    methods.append('struct '+name+' { vector<int> vHave; '+method+' };')
cpp="""
#include <vector>
#include <iostream>
using namespace std;
const int hashGenesisBlock=0;
struct CBlockIndex {int height; CBlockIndex* pprev; int GetBlockHash()const{return height;}};
struct CBlock {int h; void ReadFromDisk(const CBlockIndex* p,bool){h=p->height;} int GetHash(){return h;}};
""" + '\n'.join(methods) + """
int main(){
 CBlockIndex data[51];
 for(int i=0;i<51;i++){
  data[i]={i,i?&data[i-1]:nullptr};
  november n; january j;
  n.Set(data+i); j.Set(data+i);
  for(auto a:{n.vHave,j.vHave}){for(int h:a)cout<<h<<" ";cout<<endl;}
 }
}
"""
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)/'locator'
    subprocess.run([shutil.which('g++') or 'clang++','-std=c++11','-x','c++','-','-o',str(dest)],input=cpp,text=True,check=True)
    loc=[list(map(int,l.split())) for l in subprocess.check_output([str(dest)],text=True).splitlines()]
assert loc[0]==[0] and loc[1]==[0,0]
assert loc[2]==[1,0] and loc[3]==[1,0,0]
assert o["inv"].count(" ")+1==25 and o["version"].count(" ")+1==25
assert all(loc[2*i]+[0]==loc[2*i+1] for i in range(51))
print('First tip skipping genesis in the November loop',next(i for i in range(51) if 0 not in loc[2*i]))
for name,seq in zip(('November','January'),loc[:2]):
    request=le(ver)+bytes([len(seq)])+b''.join(hashes[i] for i in seq)+bytes(32)
    print(name,'indices',seq,'bytes',len(request),'matches length',len(request)==o['getblocks'])
    if name=='January':
        assert len(request)==101==o['getblocks']
        print('Model getblocks SHA256',sha(request).hex())

# Compare the six occurrences using only their adjacent log events.
events=o['events']
starts=events[::2]
connections=events[1::2]
assert o['version_mentions']==len(events)==6 and o['init_mentions']==3
assert [e['offset'] for e in starts]==[0,14814,21230]
assert [e['after_join'] for e in starts]==[False,True,True]
assert all(e['seed_line']==e['line']+1 and e['blank_lines']==20 and e['init_line']==e['line']+22 for e in starts)
assert len({e['startup_hash'] for e in starts})==1
assert all(e['after_connect'] and e['next_sizes']==[27,0] for e in connections)
assert o['terminal_join'] and o['heights']==[0]*3 and o['sizes']==[1]*3
assert o['receive_sizes']==[46+20,1765+20]
ends=[e['offset'] for e in starts[1:]]+[o['bytes']]
for i,(a,b,c,end) in enumerate(zip(starts,connections,o['ends'],ends),1):
    assert c['unfinished']==29 and c['size']==end-a['offset']
    print('Run',i,'byte range [start,end)',a['offset'],end,'init line',a['init_line'],'connected version line',b['line'],'unfinished join offset',end-29)
assert o['common_suffix_bytes']==263 and o['same_from_connected_version']
print('Runs 2 and 3 share the last 263 bytes in the original CRLF copy.')

# Second implementation: serialize via the archived January template code.
# Only traits, output buffering and the 32-byte value wrapper are substituted.
ser=(P/'serialize.h').read_bytes()
assert sha(ser).hex()=='797ab9b03e7abaf78a614ec2dde76365f1ef29cdc493fa86addc51cf936c678a'
defs=ser.decode('latin1').replace('\r\n','\n').split('struct secure_allocator')[0]
defs=defs[:defs.index('// Allocator that clears')]
# C++11 type fix in an unused vector reader, never in the write path.
defs=defs.replace('min(nSize - i,', 'std::min<size_t>(nSize - i,')
defs=defs.replace('#include <boost/type_traits/is_fundamental.hpp>','#include <type_traits>\nnamespace boost {using std::true_type;using std::false_type;using std::is_fundamental;}')
body=s[s.index('IMPLEMENT_SERIALIZE',s.index('class CBlockLocator\n{')):s.index('    CBlockIndex* GetBlockIndex()',s.index('class CBlockLocator\n{'))]
test="""
#include <iostream>
#include <cstring>
#include <set>
#include <limits>
#include <climits>
#include <string>
using namespace std;
""" + defs + """
struct Sink {string b;void write(const char* x,int n){ b.append(x,n); }};
struct uint256 {
    char v[32];
    unsigned int GetSerializeSize(int,int) const{return 32;}
    template<class S> void Serialize(S& os,int,int)const{os.write(v,32);}
};
uint256 hashGenesisBlock;
struct CBlockIndex {CBlockIndex* pprev; uint256 GetBlockHash()const{return hashGenesisBlock;}};
struct Locator {vector<uint256> vHave;
""" + body + """
};
int main(){
    CBlockIndex genesis={nullptr};
    cin.read(hashGenesisBlock.v,32);
    Locator locator;
    locator.Set(&genesis);
    Sink sink;
    locator.Serialize(sink,SER_NETWORK,100);
    uint256 stop={};
    stop.Serialize(sink,SER_NETWORK,100);
    cout.write(sink.b.data(),sink.b.size());
}
"""
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)/'serialize'
    subprocess.run([shutil.which('g++') or 'clang++','-std=c++11','-x','c++','-','-o',str(dest)],input=test,text=True,check=True)
    wire=subprocess.check_output([str(dest)],input=hashes[0])
    assert wire==request
    print('January vector serializer matches Python model byte for byte.')
