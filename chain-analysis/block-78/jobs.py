import csv,hashlib,struct
from pathlib import Path
def d(v):return hashlib.sha256(hashlib.sha256(v).digest()).digest()
def u(b):return int.from_bytes(b,'little')
raw=Path('headers.bin').read_bytes()
H=[raw[i:i+80] for i in range(0,len(raw),80)]
T=[u(b[68:72]) for b in H]
C={int(r['height']):bytes.fromhex(r['coinbase_hex']) for r in csv.DictReader(open('data.csv'))}
J=[]
for i,r in [(78,200000),(64,400000),(78,196000),(265,400000),(12,400000),(131,400000),(278,400000),(127,400000)]:
 J.append((i,H[i],r))
for goal,start,r in [(64,59,400000),(78,65,196000)]:
 for count,i in enumerate(([65] if goal==78 else [])+list(range(start,goal)),1):
  c=bytearray(C[goal]);c[48]=count
  t=T[i-1]+(65 if i==65 and count==2 else 2)
  J.append((i,H[i][:36]+d(c)+struct.pack('<III',t,0x1d00ffff,262143),r))
if __name__=='__main__':
 import sys
 for i,b,r in J:sys.stdout.buffer.write(b+struct.pack('<I',r))
