"""Offline audit. Run with assertions enabled, cryptography and a C++17 compiler."""
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile
from cryptography.hazmat.primitives.asymmetric import ec, utils
from cryptography.hazmat.primitives.hashes import SHA256

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'four-rewards'))
from proof import ledger, blocks, split_transactions, digest, BTC, number

if not __debug__:
    raise RuntimeError('Assertions required')


def load(name):
    return {int(h): bytes.fromhex(x) for h, x in
            json.loads((HERE / name).read_text()).items()}


def parse(raw):
    row, = split_transactions(bytes(80) + b'\x01' + raw)
    return row


def verify(raw, prev):
    # Only direct pushes, SIGHASH_ALL and one-byte counts from this sample.
    offset = 5
    parts = []
    for _ in range(raw[4]):
        end = offset + 37 + raw[offset + 36]
        parts.append((raw[offset:offset+36], raw[offset+37:end], raw[end:end+4]))
        offset = end + 4
    assert len(parts) == len(prev)
    for i, (outpoint, script, _) in enumerate(parts):
        source = prev[i]
        assert outpoint == digest(source) + bytes(4)
        code = parse(source)[2][0][1]
        sig = script[1:1+script[0]]
        assert sig[-1] == 1
        if code[0] == 65:
            pub = code[1:-1]
            assert code[-1] == 172 and len(script) == len(sig)+1
        else:
            pub = script[2+len(sig):]
            kh = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
            assert code == b'\x76\xa9\x14' + kh + b'\x88\xac'
        msg = raw[:5]
        for j, (ref, _, seq) in enumerate(parts):
            msg += ref + (bytes([len(code)]) + code if i == j else b'\0') + seq
        msg += raw[offset:] + (1).to_bytes(4, 'little')
        key = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(), pub)
        key.verify(sig[:-1], digest(msg), ec.ECDSA(utils.Prehashed(SHA256())))
    return pub


def destination(address):
    n = 0
    for c in address:
        n = 58*n + '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'.index(c)
    v = n.to_bytes(25, 'big')
    assert v[0] == 0 and digest(v[:-4])[:4] == v[-4:]
    return b'\x76\xa9\x14' + v[1:-4] + b'\x88\xac'


ledger()
cb, pay = load('coinbases.json'), load('payments.json')
panel = list(csv.DictReader((HERE / 'panel.csv').read_text().splitlines()))
assert len(panel) == 14
with ZipFile(HERE.parents[1] / 'datasets/patoshi-timing.zip') as z:
    headers = z.read('data/headers_0_49999.bin')
prev = bytes(32)
for h in range(29098):
    header = headers[h*80:h*80+80]
    assert header[4:36] == prev and number(header[72:76]) == 0x1d00ffff
    prev = digest(header)
    assert number(prev) <= 65535 << 208
    if h in cb:
        root = digest(cb[h])
        assert parse(cb[h])[2][0][0] == 50*BTC
        if h in pay:
            root = digest(root + digest(pay[h]))
        if h == 11395:
            root = digest(root + bytes.fromhex(
                'ed7eec75f884fbc0539178fb16b4101f6619ee875efca7cda4a2058268f88514')[::-1])
        if h == 11408:
            a, b = [bytes.fromhex(r['txid'])[::-1] for r in panel if r['height']=='11408']
            assert any(digest(digest(root+x)+digest(y+y)) == header[36:68]
                       for x, y in [(a,b),(b,a)])
        else:
            assert root == header[36:68], h

verify(pay[2616], [cb[2485], cb[2459]])
verify(pay[2754], [cb[688]])
verify(pay[2914], [cb[1285]])
key = verify(pay[2915], [pay[2754]])
bohm = destination('1CHE5JRfc5mr8ZtVUP7nnsS5HC4bWcXoc6')
assert parse(pay[2616])[2] == [(100*BTC, bohm)]
assert parse(pay[2914])[2][0] == (19*BTC, destination('1GtkM4wviwohP192tec9g83hd9X5qtbk9j'))
assert parse(pay[2754])[2][0][0] == 50*BTC
assert parse(pay[2915])[2] == [(1901*10**6, bohm), (3099*10**6, b'\x41'+key+b'\xac')]
print('Five signatures and February Merkle roots verified')
ids = {h:digest(v)[::-1].hex() for h,v in cb.items()}
tx = {h:parse(v) for h,v in pay.items()}
for h, raw in enumerate(blocks()):
    if h in (170,181,182,183,248,524):
        tx[h] = list(split_transactions(raw))[1]
for r in panel:
    h = int(r['height'])
    if h in tx:
        assert tx[h][0][::-1].hex() == r['txid']
for h, src, amount in [(248,9,18),(524,286,25)]:
    assert tx[h][2][1] == (amount*BTC, parse(cb[src])[2][0][1])
for r in panel[-3:-1]:
    rev = [digest(cb[int(k)]) for k in r['source_heights'].split()]
    assert rev == sorted(rev) and all(x[0] == 255 for x in rev)
for k in [248,524,2754,2914]:
    ids[k] = tx[k][0][::-1].hex()
targets = [12,64,127,131,278]
lines = []


def case(target, coins):
    lines.append(str(target) + ''.join(f' {k} {ids[k]} {v}' for k,v in coins.items()))


for anchor, amount, tip in [(9,1000,169),(286,2500,523),(688,5000,2753),
                            (2754,1901,2914),(5326,5000,11407),(29097,5000,69713)]:
    for mask in range(32):
        wallet = {anchor:5000}
        wallet.update({k:5000 for i,k in enumerate(targets) if mask>>i & 1 and k+119<=tip})
        case(amount, wallet)
case(1901, {2754:5000,524:2500})
case(1901, {2754:5000,2914:1900})
case(1901, {2754:5000,2914:1900,248:1800})
def run():
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp)/'choice'
        subprocess.run(['c++','-std=c++17',str(HERE/'choice.cpp'),'-o',str(binary)],check=True)
        out = subprocess.check_output([str(binary)],input='\n'.join(lines)+'\n',text=True)
    results = [set(map(int,s.split()[1:])) for s in out.splitlines() if s.startswith('result ')]
    return results


results = run()
assert len(results) == len(lines)
for j, anchor in enumerate([9,286,688,2754,5326,29097]):
    ok = [m for m in range(32) if results[32*j+m] == {anchor}]
    print(anchor, 'compatible masks', len(ok), 'of 32')
    assert ok == [m for m in range(32) if not (m & [0,16,0,21,0,0][j])]
assert results[-3:] == [{524},{2754},{248,2914}]
print('All 195 selections passed')

# Cover the other eight rows as well. Multi-input choices are stochastic.
# Count only whether the observed input set is feasible by value for those.
for h in (181,182,183,248):
    parent = {181:170,182:181,183:182,248:183}[h]
    assert tx[h][1] == [(tx[parent][0],1)]
    assert tx[parent][2][1][0] < 50*BTC
    assert tx[h][2][0][0] < tx[parent][2][1][0]
for r in panel:
    src = r['source_heights'].split()
    if len(src)>1:
        target = {2616:100,56173:500,56180:100}[int(r['height'])]
        assert len(src)*50 == target
        assert not set(map(int,src)).intersection(targets)
lines.clear()
expected = []
for h, parent in [(181,170),(182,181),(183,182),(248,183),(11408,11395)]:
    if h == 11408:
        ids[parent] = 'ed7eec75f884fbc0539178fb16b4101f6619ee875efca7cda4a2058268f88514'
        amount = credit = 3251
    else:
        ids[parent] = tx[parent][0][::-1].hex()
        amount = tx[h][2][0][0] // 10**6
        credit = tx[parent][2][1][0] // 10**6
    for mask in range(32):
        wallet = {parent:credit}
        wallet.update({k:5000 for i,k in enumerate(targets) if mask>>i & 1 and k+120<=h})
        case(amount, wallet)
        expected.append({parent})
assert run() == expected
print('160 smaller-input replays passed. Three multi-input rows tested by value only.')
