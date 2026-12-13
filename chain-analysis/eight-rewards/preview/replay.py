"""Rebuild every synthetic coinbase, check PoW and run the preview's two checks."""
from fixture import tx, H, genesis
from pathlib import Path
import tempfile,subprocess,shutil,struct,contextlib,io
if not __debug__:raise RuntimeError('Assertions required')
with contextlib.redirect_stdout(io.StringIO()):
    import check
base=Path(__file__).parent
b=(base/'synthetic.bin').read_bytes()
assert len(b)==2884*76
frames=[genesis]+[b[i:i+76] for i in range(0,len(b),76)]
parents=[None]+list(range(2879))+[2879,2879,2880,2881,2881]
records=[]
for i,block in enumerate(frames):
    height=min(i,2880) if i<=2881 else 2881
    t,bits,n=struct.unpack('<III',block[64:])
    assert block[32:64]==H(tx(height))
    assert int.from_bytes(H(block),'little')<1<<(256-bits)
    if i:
        assert block[:32]==H(frames[parents[i]]) and t>records[parents[i]][0]
    records.append((t,bits))
    if i==0 or i>=2880:print('Record',i,'height',height,'time',t,'bits',bits,'nonce',n,H(block)[::-1].hex())
assert frames[2880][:64]==frames[2881][:64] and records[2881][0]-records[2880][0]==1
assert all(records[i][0]==records[2882][0] for i in (2883,2884))
cpp=check.cpp.split('int main()')[0]+"""
int main(){
 CBlockIndex data[2885];
 for(int i=0;i<2885;i++){
  int parent;
  if(!(cin>>parent>>data[i].nTime>>data[i].nBits))return 1;
  data[i].pprev=i?&data[parent]:nullptr;
  if(i)cout<<GetNextWorkRequired(data[i].pprev)<<" "<<gates(data[i].nBits,data[i].pprev)<<endl;
 }
}
"""
with tempfile.TemporaryDirectory() as td:
    path=Path(td)/'replay'
    subprocess.run([shutil.which('g++') or 'clang++','-std=c++11','-x','c++','-','-o',str(path)],input=cpp,text=True,check=True)
    inputs=''.join(f'{parents[i] or 0} {t} {bits}\n' for i,(t,bits) in enumerate(records))
    result=subprocess.check_output([str(path)],input=inputs,text=True).splitlines()
    assert result==['20 1']*2882+['19 0','19 0']
    print('All prefix records and both parents pass the difficulty checks.')
    print('Children at height 2881. Required bits and pass flag:',result[-3:])
