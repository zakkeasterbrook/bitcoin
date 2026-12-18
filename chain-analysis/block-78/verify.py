"""Offline Python 3.9+ verification of saved evidence. Rerun scan.c for completeness."""
from jobs import H,T,C,J,d,u,struct,Path
from fractions import Fraction
from collections import defaultdict
if not __debug__: raise RuntimeError('Assertions required')
target=65535<<208
assert len(H)==11112
assert d(H[0])[::-1].hex()=='000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f'
assert d(H[-1])[::-1].hex()=='0000000069e244f73d78e8fd29ba2fd2ed618bd6fa2ee92559f542fdb26e7c1d'
for i,b in enumerate(H):
 assert len(b)==80 and u(b[72:76])==0x1d00ffff and u(d(b))<=target
 if i: assert b[4:36]==d(H[i-1])
for i,c in [(64,6),(78,15)]:
 assert d(C[i])==H[i][36:68] and C[i][41:49]==bytes.fromhex('0704ffff001d01')+bytes([c])
print('11112 linked proofs, two reward commitments OK')
print('65..78 gaps',*[T[i]-T[i-1] for i in range(65,79)])
def header(i,t,n):return H[i][:68]+struct.pack('<I',t)+H[i][72:76]+struct.pack('<I',n)
s=262144
n=348649101
N=u(H[78][76:])
D=(N//s-n//s)*s
assert D==135266304 and T[78]==1231635654 and N==483699940
for shift in (-1,0,1):
 v=header(78,T[78]-677+shift,n)
 assert (u(d(v))<=target)==(shift==0)
 print('shift',shift,d(v)[::-1].hex())
assert Fraction(D,200000)-676==Fraction(1036,3125)
print('all-phase exclusion',Fraction(D,677),'H/s')
seen=defaultdict(list)
for line in Path('hits').read_text().splitlines():
 j,t,m=map(int,line.split())
 assert 0<=j<len(J)
 i,b,r=J[j]
 assert 1<=m<=u(b[76:])
 stamp=u(b[68:72])+((m//s-u(b[76:])//s)*s)//r
 assert stamp==t
 candidate=b[:68]+struct.pack('<I',stamp)+b[72:76]+struct.pack('<I',m)
 assert u(d(candidate))<=target
 seen[j].append(m)
 print('job',j,'height',i,'rate',r,'stamp',stamp,'nonce',m,d(candidate)[::-1].hex())
 if m==u(b[76:]):assert candidate==H[i]
for j,(i,b,r) in enumerate(J):
 end=u(b[76:])
 first=u(b[68:72])-(end//s*s+r-1)//r
 history=sorted(T[max(i-11,0):i])
 assert first>history[len(history)//2] and first>T[i-1]
 if j<8:assert end in seen[j]
 else:assert not seen[j]
assert sorted(seen[0])==[n,N] and seen[1]==[82803279] and seen[2]==[N]
assert Path('progress').read_text().splitlines()==[f'finished {j} {u(b[76:])}' for j,(_,b,r) in enumerate(J)]
print('accepted 64/78',sum(u(b[76:]) for j,(_,b,r) in enumerate(J) if j in (1,2) or j>=8))
print('total including repeated inputs',sum(u(b[76:]) for _,b,r in J))
# At 200000 H/s, each earlier chunk has at most two possible whole-second times.
# Chunk zero covers trials 1..262143, so its first stamp needs one fewer elapsed trial.
rate=200000
for k in range(N//s+1):
 delta=(N//s-k)*s
 exact=delta-int(k==0)
 assert (delta+rate-1)//rate==(exact+rate-1)//rate
 assert delta//rate==exact//rate
for i,b,r in J[:8]:
 delta=u(b[76:])//s*s
 assert (delta+r-1)//r==(delta-1+r-1)//r
assert Path('upper-progress').read_text().strip()==f'finished 0 {N}'
assert Path('upper').read_text().splitlines()==['0 1231634788 310537107',f'0 {T[78]} {N}']
n2=310537107
B=(N//s-n2//s)*s
assert B==173277184
for shift in [-1,0,1]:
 v=header(78,T[78]-866+shift,n2)
 print('second hit shift',shift,d(v)[::-1].hex())
 assert (u(d(v))<=target)==(shift==0)
# An earlier hit delta seconds below the final stamp holds exactly for
# distance/r - delta <= phase < distance/r - delta + 1.
def limits(r):
 return Fraction(D,r)-677,Fraction(B,r)-866
a,b=limits(200000)
assert a+1==Fraction(33152,100000) and b==Fraction(38592,100000)
assert b-a-1==Fraction(34,625)
print('surviving phase interval at 200000',a+1,b,'width',b-a-1)
lo=Fraction(B-D,190)
hi=Fraction(B,866)
assert lo<hi
# Each inequality is affine in 1/r. Endpoint checks prove it throughout.
for r in (lo,hi):
 a,b=limits(r)
 assert -1<=a<=0 and 0<=b<=1 and b<=a+1
 print('excluded endpoint',r,float(r),'low hit ends',a+1,'high hit starts',b)
# Independent enumeration of all distinct boundary points and open cells at integer rates.
def good(r,p):
 for nonce,delta in [(348649101,677),(310537107,866)]:
  steps=N//s-nonce//s
  stamp=T[78]+(p-Fraction(steps*s,r))//1
  if stamp==T[78]-delta:return False
 return True
for r in range(200056,200091):
 points=sorted({Fraction(0),Fraction(1),Fraction(D%r,r),Fraction(B%r,r)})
 allowed=any(good(r,p) for x,y in zip(points,points[1:]) for p in (x,(x+y)/2))
 assert allowed==(not lo<=r<=hi)
print('two-hit coverage verified for 32 whole rates, 200058 to 200089 inclusive')
