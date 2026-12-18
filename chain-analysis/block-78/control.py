from jobs import *
if not __debug__:raise RuntimeError()
prev=H[-1]
v=Path('extension.bin').read_bytes()
assert len(v)==80*(18233-11111)
for j in range(0,len(v),80):
 b=v[j:j+80]
 assert b[4:36]==d(prev) and u(b[72:76])==0x1d00ffff and u(d(b))<=65535<<208
 prev=b
assert d(b)[::-1].hex()=='00000000a01fab44cb0120ce1f4ae0348ddc77411b25d407453460d58d313094'
start=u(b[76:])//262144*262144
solutions=[m for m in range(start,start+262144) if u(d(b[:76]+struct.pack('<I',m)))<=65535<<208]
assert solutions==[4085388670,4085509670] and solutions[-1]==u(b[76:])
print('18233 control',solutions)
for i,m,t,r in [(78,348649101,1231634977,200000),(278,65922185,1231815346,400000)]:
 delta=(u(H[i][76:])//262144-m//262144)*262144
 for shift in [-1,0,1]:
  v=H[i][:68]+struct.pack('<I',t+shift)+H[i][72:76]+struct.pack('<I',m)
  print(i,shift,d(v)[::-1].hex())
  assert (u(d(v))<=65535<<208)==(shift==0)
 print('distance, seconds, phase cutoff',delta,T[i]-t,delta%r/r)
