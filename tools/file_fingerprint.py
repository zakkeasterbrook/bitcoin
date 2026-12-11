"""Print SHA-256 fingerprints without modifying inputs."""
import hashlib
import sys
from pathlib import Path

for name in sys.argv[1:]:
    path = Path(name)
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    print(f'{digest}  {path.name}')
