import hashlib,csv,datetime as dt
def addr(k):
 a=b'\0'+hashlib.new('ripemd160',hashlib.sha256(k).digest()).digest()
 v=int.from_bytes(a+hashlib.sha256(hashlib.sha256(a).digest()).digest()[:4],'big');s=''
 while v:v,i=divmod(v,58);s='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'[i]+s
 return '1'+s
from pathlib import Path
if not __debug__: raise RuntimeError('Assertions required')
P=Path(__file__).resolve().parent
def H(v):return hashlib.sha256(hashlib.sha256(v).digest()).digest()
def u(v):return int.from_bytes(v,'little')
data=(P/'headers.bin').read_bytes()
assert len(data)==80*708
B=[data[i:i+80] for i in range(0,len(data),80)]
p=bytes(32)
for i,b in enumerate(B):
 assert b[4:36]==p and u(b[72:76])==0x1d00ffff
 p=H(b)
 assert u(p)<=65535<<208
assert p[::-1].hex()=='00000000bf9c7f7b8b72d82164a9328e331581e68885d1f5003da874f23fa474'
V={int(i):bytes.fromhex(v) for i,v in csv.reader((P/'coinbases.csv').read_text().splitlines())}
A={};E={}
for h,v in V.items():
 root=H(v)
 if h==707:root=H(root+bytes.fromhex('5439c37c4c6dad4ad93b1d5598d57f1aace9d0f68b892236da903b3f136451a1')[::-1])
 assert root==B[h][36:68]
 assert v[-81:-70]==bytes.fromhex('0100f2052a010000004341') and v[-5:]==bytes.fromhex('ac00000000')
 sc=v[42:42+v[41]]
 assert sc[:5]==bytes.fromhex('04ffff001d') and len(sc)==sc[5]+6 and sc[-1]<128
 E[h]=u(sc[6:])
 A[h]=addr(v[-70:-5])
b=bytes.fromhex((P/'170.hex').read_text())
tx=b[215:]
assert b[:80]==B[170] and b[80]==2 and H(H(b[81:215])+H(tx))==b[36:68]
assert tx[4]==1 and tx[5:37]==H(V[9]) and u(tx[37:41])==0
assert tx[118]==2 and u(tx[119:127])==10**9 and u(tx[195:203])==4*10**9
assert tx[204:271]==V[9][-71:-4]
A[170]=addr(tx[129:194])
assert len(set(A.values()))==len(A) and '1NSwywA5Dvuyw89sfs3oLPvLiDNGf48cPD' not in A.values()
def T(i):return u(B[i][68:72])
def pac(t):return dt.datetime.fromtimestamp(t,dt.timezone(dt.timedelta(hours=-8)))
visible=[]
for r in csv.DictReader((P/'visible.csv').read_text().splitlines()):
 h=int(r['height']);visible.append(h)
 assert A[h].startswith(r['visible_prefix']) and A[h].endswith(r['visible_suffix']), (h,A[h],r)
 if h!=170:assert pac(T(h)).strftime('%d %H:%M')==r['day_time_PST']
assert visible==sorted(set(visible)) and len(visible)==13
with (P/'audit.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['height','PST header','visible','address derived from public key','txid','extraNonce','height minus extraNonce','rate lower bound','outer lower bound'])
 for h in sorted(A):
  n=u(B[h][76:]);work=max(0,(n//262144)*262144-1)
  before=T(h)-T(h-1)+1
  two=T(h+1)-T(h-1)+1 if h<707 else None
  w.writerow([h,pac(T(h)).isoformat(),h in visible,A[h],H(tx if h==170 else V[h])[::-1].hex(),E.get(h,''),h-E[h] if h in E else '',round(work/before) if h!=170 else '',round(work/two) if two and h!=170 else ''])
print('Visible rows, oldest first',visible)
for i in [179,180,192,193,197,232,235]:
 print(i,pac(T(i)).isoformat(),'remaining for 78',max(0,78+119-i))
for i,j in [(78,127),(127,131),(12,131),(361,419)]:
 print(i,j,'counter delta',E[j]-E[i],'height delta',j-i)
print('Elapsed 127 to 131',T(131)-T(127))
