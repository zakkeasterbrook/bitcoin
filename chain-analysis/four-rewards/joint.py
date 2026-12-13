"""Reproduce the joint constraints. Requires Python 3.9+."""
from verify import B,P,H,u,T,V,E,visible,addr
from fractions import Fraction as F
import itertools,csv
targets=(12,64,127,131)
def work(i):return max(0,(u(B[i][76:])&~262143)-1)
def gap(i):return T(i)-T(i-1)
def readhex(f):return bytes.fromhex((P/f).read_text())
for i in [278,286]:
 V[i]=readhex(f'{i}.hex')
 assert H(V[i])==B[i][36:68] and V[i][-81:-70]==bytes.fromhex('0100f2052a010000004341')
pay=readhex('524payment.hex')
sib=bytes.fromhex('52c81ac33227ec10664ba42b9869fcbb2ba74310e7df9ea972780ac04357d029')[::-1]
assert H(sib+H(pay))==B[524][36:68]
assert pay[4]==1 and pay[5:37]==H(V[286]) and u(pay[37:41])==0 and pay[118]==2
assert u(pay[119:127])==u(pay[195:203])==2500000000
assert addr(pay[129:194])=='1DCbY2GYVaAMCBpuBNN5GVg3a47pNK1wdi'
assert pay[204:271]==V[286][-71:-4]
def ident(i):return H(V[i])[::-1].hex()
print('Trammell payment',H(pay)[::-1].hex())
for h in sorted(targets+(9,278,286),key=ident):print(h,ident(h),'maturity',h+119)
# Conditional on selecting one 50 BTC reward, only the smallest eligible txid can win.
def first(available,tip):return min((h for h in available if h+119<=tip),key=ident)
with (P/'wallet-cases.csv').open('w',newline='') as f:
 o=csv.writer(f,lineterminator='\n');o.writerow(['optional rewards in wallet','choice at 169 with 9','choice at 523 with 286','choice adding 278 at 523'])
 for bits in itertools.product([0,1],repeat=4):
  pool=[h for h,x in zip(targets,bits) if x]
  choices=first(pool+[9],169),first(pool+[286],523),first(pool+[286,278],523)
  assert choices==(9,286,278)
  o.writerow([' '.join(map(str,pool)) or 'none',*choices])
print('All 16 wallet subsets match both choices. 278 displaces 286 in every control.')
def fit(g,outer=False):
 # A piecewise linear range reaches its minimum at a boundary or a line crossing.
 slopes={F(0)}
 for i,j in itertools.combinations(g,2):
  if work(i)!=work(j):slopes.add(F(gap(i)-gap(j),work(i)-work(j)))
 if outer:
  end=min(F(T(i+1)-T(i-1)+1,work(i)) for i in g)
  slopes={v for v in slopes if v<=end}|{end}
 def spread(s):
  y=[gap(i)-s*work(i) for i in g]
  return max(y)-min(y)
 return min((spread(s),s) for s in slopes if s>=0)
for i in targets:
 for j in [i-1,i,i+1]:assert T(j)>sorted(T(k) for k in range(j-11,j))[5]+1
for g in [targets,*itertools.combinations(targets,3),(361,372,413,419)]:
 for outer in [False,True]:
  width,s=fit(g,outer)
  print(g,'outer',outer,'residual range',round(float(width),6),'rate',round(float(1/s),3) if s else 'infinite')
min_rate=F(work(12),T(13)-T(11)+1)
delay=gap(127)-gap(131)-(work(127)-work(131))/min_rate
assert delay==fit(targets,True)[0]
print('127 minus 131 residual spread after allowing two seconds rounding',float(delay-2))
threshold=fit((12,64,131))[0]
hal=[i for i in visible if i!=170]
others=[i for i in range(1,708) if B[i][76] not in (*range(10),*range(19,59)) and i not in targets and gap(i)>0 and work(i)>0]
for label,items in [('visible',hal),('other outside-band',others)]:
 vals=[(fit(g)[0],g) for g in itertools.combinations(items,3)]
 print(label,len(items),'triples',len(vals),'at least as close',sum(v<=threshold for v,g in vals),'example',min(vals)[1])
print('Counter groups',[(i,E[i],i-E[i]) for i in targets])
assert E[12]>=E[64]>=E[127] and 131-E[131]==127-E[127]
hits={i:[] for i in targets}
for file,count in [('block12.txt',1),('other.txt',3)]:
 rows=(P/file).read_text().splitlines()
 assert rows[-1]==f'total {count*2**32}'
 for row in rows[:-1]:
  h,n,actual=map(int,row.split()[1:])
  assert actual==u(B[h][76:])
  digest=H(B[h][:76]+n.to_bytes(4,'little'))
  assert digest[-4:]==bytes(4)
  if u(digest)<=65535<<208:
   assert (B[h+1][4:36]==digest)==(actual==n)
   hits[h].append(n)
   print('Solution',h,n,n%256,digest[::-1].hex())
with (P/'solutions.csv').open('w',newline='') as f:
 o=csv.writer(f,lineterminator='\n');o.writerow(['height','nonce','low_byte','byte_swapped','child_links','hash'])
 for h in targets:
  actual=u(B[h][76:])
  assert min(hits[h])==actual
  for n in sorted(hits[h]):
   assert not (n%256<10 or 19<=n%256<=58)
   r=n.to_bytes(4,'little')
   o.writerow([h,n,n%256,int.from_bytes(r,'big'),actual==n,H(B[h][:76]+r)[::-1].hex()])
