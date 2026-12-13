"""Check all nonces through the recorded winner at fixed header time."""
import hashlib
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

D = Path(__file__).resolve().parent
with ZipFile(D.parents[1]/'datasets/patoshi-timing.zip') as archive:
    raw = archive.read('data/headers_0_49999.bin')
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp)/'scan'
    subprocess.run(['gcc','-O3','-fopenmp','-Wno-deprecated-declarations',
                    str(D/'lower.c'),'-lcrypto','-o',str(exe)],check=True)
    for h in (12,210,278,334,541):
        head = raw[h*80:h*80+80]
        last = int.from_bytes(head[76:],'little')
        out = subprocess.check_output([str(exe)],input=head)
        hits = []
        for row in out.splitlines():
            n = int(row.split()[2])
            candidate = head[:76]+n.to_bytes(4,'little')
            digest = hashlib.sha256(hashlib.sha256(candidate).digest()).digest()
            if int.from_bytes(digest,'little') <= 65535<<208:
                hits.append(n)
        if last not in hits:
            raise RuntimeError('Recorded solution missing')
        print(h,last+1,sorted(hits),flush=True)
