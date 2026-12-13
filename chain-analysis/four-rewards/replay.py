"""Compile only the archived selection function with a small wallet fixture."""
from pathlib import Path
import subprocess
import tempfile
from proof import HERE, ledger

rewards, spent = ledger()
data = ''.join(f'{h} {rewards[h][::-1].hex()} {spent.get(h, 0)}\n'
               for h in range(1, 405))
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / 'select'
    subprocess.run(['g++', '-std=c++17', '-O2', str(HERE / 'replay.cpp'),
                    '-o', str(exe)], check=True)
    subprocess.run([str(exe)], input=data, text=True, check=True)
