from jobs import *
import subprocess
if not __debug__:raise RuntimeError()
v=Path('extension.bin').read_bytes()
samples=H+[v[i:i+80] for i in range(0,569760,80)]
for i,n,t in [(78,310537107,1231634788),(78,348649101,1231634977),(278,65922185,1231815346)]:
 for k in (-1,0,1):
  samples.append(H[i][:68]+struct.pack('<III',t+k,0x1d00ffff,n))
out=subprocess.check_output(['./original'],input=b''.join(samples))
assert out==b''.join(map(d,samples))
print('Bitcoin 0.1.0 hash routines match Python for',len(samples),'headers')
