"""Audit the local copies of the reference log and January archive without executing the client."""
import hashlib, json, sys, tarfile
from pathlib import Path
from extract import extract

if not __debug__:
    raise RuntimeError('Assertions must be enabled')
P=Path(__file__).resolve().parent
if len(sys.argv)!=3:
    raise SystemExit('Usage: python3 sources.py hal-debug.log bitcoin-0.1.0.tgz')
log,archive=map(Path,sys.argv[1:])
assert extract(log)==json.loads((P/'observations.json').read_text())
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='ce9da46516e3042741224a7f9061e3181a5a4d17abba72b6e82922af3753d756'
with tarfile.open(archive) as tf:
    def get(name):
        return tf.extractfile('bitcoin/src/'+name).read()
    assert get('main.h')==(P/'january.h').read_bytes()
    assert get('serialize.h')==(P/'serialize.h').read_bytes()
    checks=[
        ('net.cpp',23,'CNode nodeLocalHost(INVALID_SOCKET,'),
        ('net.h',493,'PushMessage("version", VERSION, nLocalServices, nTime, addr);'),
        ('net.h',572,'printf("sending: %-12s ", pszCommand);'),
        ('net.h',599,'vSend.size() - nPushPos - sizeof(CMessageHeader)'),
        ('net.h',602,'printf("(%d bytes)  ", nSize);'),
        ('util.h',236,'fopen("debug.log", "a")'),
        ('util.cpp',41,'RandAddSeed(true);'),
        ('util.cpp',344,'nTime - GetTime()'),
        ('irc.cpp',216,'printf("GOT JOIN: [%s]  ", pszName);'),
        ('ui.cpp',2894,'printf("' + r'\n'*20 + '");'),
        ('ui.cpp',2895,'Bitcoin CMyApp::OnInit()'),
        ('main.cpp',1734,'PushMessage("getblocks", CBlockLocator(pindexBest), uint256(0));')
    ]
    for name,line,fragment in checks:
        assert fragment in get(name).decode('latin1').splitlines()[line-1], (name,line)
with tarfile.open(P.parent/'originals/bitcoin-nov08-current.tgz') as tf:
    assert tf.extractfile('main.h').read()==(P/'november.h').read_bytes()
print('Raw log matches derived observations. Three headers match the archives. All 12 source checks pass.')
