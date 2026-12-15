"""Offline verification for the April 11, 2011 one-bitcoin study."""
from pathlib import Path
import csv, json
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib, glob

def H(x):
    return hashlib.sha256(hashlib.sha256(x).digest()).digest()

def I(n, k=4):
    return n.to_bytes(k, 'little')

def s(x):
    return compact(len(x)) + x

def serial(d, k=None):
    a = I(d['version']) + compact(len(d['vin']))
    for i, j in enumerate(d['vin']):
        z = j['scriptsig'] if k == None else j['prevout']['scriptpubkey'] if i == k else ''
        a += bytes.fromhex(j['txid'])[::-1] + I(j['vout']) + s(bytes.fromhex(z)) + I(j['sequence'])
    a += compact(len(d['vout']))
    for j in d['vout']:
        a += I(j['value'], 8) + s(bytes.fromhex(j['scriptpubkey']))
    return a + I(d['locktime'])

def compact(n):
    return bytes([n]) if n < 253 else b'\xfd' + I(n, 2)
import csv, json, base64
from cryptography.hazmat.primitives.asymmetric import ec, utils
from cryptography.hazmat.primitives import hashes

def hash160(x):
    return hashlib.new('ripemd160', hashlib.sha256(x).digest()).digest()

def outpoint(j):
    return bytes.fromhex(j['txid'])[::-1] + I(j['vout'])

def check(d):
    assert H(serial(d))[::-1].hex() == d['txid']
    v = d['vin']
    for i, j in enumerate(v):
        pk = bytes.fromhex(j['prevout']['scriptpubkey'])
        z = bytes.fromhex(j['scriptsig'])
        if j.get('witness'):
            sig, key = map(bytes.fromhex, j['witness'])
            sc = hash160(key)
            assert z == b'\x16\x00\x14' + sc and pk == b'\xa9\x14' + hash160(z[1:]) + b'\x87'
            msg = I(d['version']) + H(b''.join(map(outpoint, v))) + H(b''.join((I(y['sequence']) for y in v))) + outpoint(j) + s(b'v\xa9\x14' + sc + b'\x88\xac') + I(j['prevout']['value'], 8) + I(j['sequence']) + H(b''.join((I(y['value'], 8) + s(bytes.fromhex(y['scriptpubkey'])) for y in d['vout']))) + I(d['locktime'])
        else:
            sig = z[1:z[0] + 1]
            msg = serial(d, i)
            if pk[0] == 65:
                key = pk[1:-1]
            else:
                key = z[z[0] + 2:]
                assert hash160(key) == pk[3:23]
        assert sig[-1] == 1
        ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(), key).verify(sig[:-1], H(msg + I(1)), ec.ECDSA(utils.Prehashed(hashes.SHA256())))
    return len(v)

def proof(p, t):
    k = p
    assert H(serial(t))[::-1].hex() == k == t['txid']
    hdr = bytes.fromhex(t['header'])
    mp = t['proof']
    assert H(hdr)[::-1].hex() == t['status']['block_hash'] and t['status']['block_height'] == mp['block_height']
    assert int.from_bytes(H(hdr), 'little') <= int.from_bytes(hdr[72:75], 'little') << 8 * (hdr[75] - 3)
    v = bytes.fromhex(k)[::-1]
    pos = mp['pos']
    for x in mp['merkle']:
        q = bytes.fromhex(x)[::-1]
        v = H(q + v if pos % 2 else v + q)
        pos //= 2
    assert pos == 0 and hdr[36:68] == v

def addr(key):
    b = b'\x00' + hash160(key)
    n = int.from_bytes(b + H(b)[:4], 'big')
    a = ''
    while n:
        n, r = divmod(n, 58)
        a = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'[r] + a
    return '1' + a
if not __debug__:
    raise RuntimeError('Enable Python assertions')
BTC = 10 ** 8

def coins(n):
    return f'{n // BTC}.{n % BTC:08d}'
import gzip
T = json.loads(gzip.decompress(Path('transactions.json.gz').read_bytes()))

def height(t):
    return t['status']['block_height']

def timeutc(t):
    return datetime.fromtimestamp(t['status']['block_time'], timezone.utc).isoformat()

def tx(prefix):
    k, = [k for k in T if k.startswith(prefix)]
    return T[k]

def val(t, n=0):
    return t['vout'][n]['value']
done = set()
proved = set()
signed = set()

def verify(t, merkle=True, signatures=True):
    k = t['txid']
    if k not in done:
        assert T[k] == t and H(serial(t))[::-1].hex() == k
        done.add(k)
    if merkle and k not in proved:
        proof(k, t)
        proved.add(k)
    if signatures and k not in signed:
        assert check(t) == len(t['vin'])
        signed.add(k)

def connect(t, j, u):
    a, = [i for i in u['vin'] if i['txid'] == t['txid'] and i['vout'] == j]
    o = t['vout'][j]
    assert all((a['prevout'][f] == o[f] for f in ('value', 'scriptpubkey')))
    return o['value']

def balance(t):
    for i in t['vin']:
        p = T[i['txid']]
        verify(p, False, False)
        connect(p, i['vout'], t)
    assert sum((i['prevout']['value'] for i in t['vin'])) == sum((o['value'] for o in t['vout'])) + t['fee']

def stats():
    print(len(done), 'transaction IDs,', len(proved), 'header inclusion proofs,', sum((len(T[k]['vin']) for k in signed)), 'input signatures')

def write(name, header, rows):
    with open(name, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(header.split('|'))
        w.writerows(rows)
one = tx('f25b250e')
verify(one)
balance(one)
assert len(one['vin']) == 11 and len(one['vout']) == 1 and (val(one) == BTC) and (one['fee'] == 709964)
parents = []
rewardrows = []
seen = set()
tot = Counter()
small = set()
left = []
for n, x in enumerate(one['vin']):
    p = T[x['txid']]
    verify(p)
    assert len(p['vout']) == 2 and p['fee'] == 0
    m = x['vout']
    face = val(p, 1 - m)
    change = connect(p, m, one)
    assert 0 < change < BTC and face % BTC == 0
    direct = 0
    extra = 0
    other = 0
    for j, i in enumerate(p['vin']):
        q = T.get(i['txid'])
        if q is None:
            raise ValueError('Missing ' + i['txid'])
        verify(q, False, False)
        v = connect(q, i['vout'], p)
        if q['vin'][0]['txid'] == '0' * 64:
            assert len(q['vin']) == 1 and q['vin'][0]['vout'] == 4294967295 and (len(q['vout']) == 1)
            assert q['txid'] not in seen and i['vout'] == 0 and (v >= 50 * BTC)
            seen.add(q['txid'])
            direct += 1
            extra += v - 50 * BTC
            rewardrows.append([n, p['txid'], j, q['txid'], height(q), v, v - 50 * BTC])
        else:
            other += v
            left.append((n, q['txid'], i['vout'], v))
    balance(p)
    assert extra == change and face == 50 * BTC * direct + other
    small.add(p['vout'][m]['scriptpubkey'])
    parents.append([n, height(p), p['txid'], m, direct, extra, change, coins(other), coins(face), p['vout'][1 - m]['scriptpubkey_address']])
    tot.update(rewards=direct, extra=extra, other=other, face=face)
assert len(small) == 11 and len(seen) == 588 and (tot == Counter(rewards=588, extra=BTC + one['fee'], other=2089 * BTC, face=31489 * BTC))
assert sorted((v for _, _, _, v in left)) == [40 * BTC, 49 * BTC, 2000 * BTC]
print('txid', one['txid'], timeutc(one), height(one))
print('direct rewards', len(seen), 'excess sats', tot['extra'], 'other inputs BTC', coins(tot['other']), 'gross whole BTC outputs', coins(tot['face']))
print('nonzero excess', sum((r[-1] > 0 for r in rewardrows)), 'heights', min((r[4] for r in rewardrows)), max((r[4] for r in rewardrows)))
for r in parents:
    print(r[0], r[2][:10], r[4], r[5], r[8])
write('eleven.csv', '1 BTC input|block|parent txid|small vout|direct rewards|above subsidy sats|small output sats|other input BTC|whole output BTC|whole output address', parents)
write('rewards588.csv', '1 BTC input|parent txid|parent vin|coinbase txid|explorer height|reward sats|above subsidy sats', rewardrows)

def path(a, n, b, amount):
    u, v = (tx(a), tx(b))
    verify(u)
    verify(v)
    assert connect(u, n, v) == amount * BTC
for a, n, b, v in [('89a8f9fb', 1, '14888abf', 2000), ('0e8ecff7', 0, '14888abf', 499), ('1673d990', 0, '14888abf', 1500), ('14888abf', 0, 'af132b2d', 9999), ('bcdaeabe', 1, '65e1ea14', 2500), ('f25b250e', 0, '32896737', 1), ('126e0076', 0, 'bea19f7f', 9000), ('396be300', 0, '1af2ad21', 49), ('1af2ad21', 0, 'b8296e1c', 40), ('396be300', 1, '14888abf', 1)]:
    path(a, n, b, v)
assert len(tx('32896737')['vin']) == len(tx('32896737')['vout']) == 1 and val(tx('32896737')) == BTC
r = tx('32896737')['vout'][0]['scriptpubkey']
assert r == tx('bea19f7f')['vout'][1]['scriptpubkey'] == tx('53f08225')['vout'][0]['scriptpubkey']
assert val(tx('bea19f7f'), 1) == 2000 * BTC
for prefix in ['65e1ea14', 'af132b2d']:
    t = tx(prefix)
    assert val(t) == 10000 * BTC and len(t['vout']) == 1
    assert sum((i['prevout']['value'] for i in t['vin'])) == 10000 * BTC
print('Return address', tx('32896737')['vout'][0]['scriptpubkey_address'])
from itertools import product
t = tx('f25b250e')
verify(t)
assert len(serial(t)) == 2027 and val(t) == BTC
CENT = 1000000

def change(n):
    return int(n >= CENT)
rows = []
c = Counter()
candidates = []
for n, i in enumerate(t['vin']):
    p = T[i['txid']]
    verify(p)
    candidates.append(connect(p, i['vout'], t))
    j = 1 - i['vout']
    u, = [u for u in T.values() if any((v['txid'] == p['txid'] and v['vout'] == j for v in u['vin']))]
    verify(u)
    big = connect(p, j, u)
    state = 'spent' if height(u) < height(t) else 'still live'
    c[state] += big
    rows.append([n, p['txid'], j, coins(big), state, u['txid'], height(u), timeutc(u)])
write('other-outputs.csv', 'input|source transaction|other index|other BTC|at 117840|spent by|spend height|UTC', rows)
assert c == {'spent': 15499 * BTC, 'still live': 15990 * BTC}
subsets = [sum((v for use, v in zip(mask, candidates) if use)) for mask in product([0, 1], repeat=11)]
ok = [v for v in subsets if v >= BTC]
assert ok == [100709964] and change(ok[0] - BTC) == 0
print('eligible subset count', len(ok), 'of', len(subsets), 'best proper subset', coins(max((v for v in subsets if v < BTC))))
print('change outputs for payment 1 BTC and 0.99 BTC assuming all selected', *[change(ok[0] - n) for n in (BTC, BTC - CENT)])
print('sibling outcomes', dict(c))
assert change(CENT) == 1 and change(CENT - 1) == 0
assert all((len([v for v in t['vin'] if v['txid'] == i['txid']]) == 1 for i in t['vin']))
assert sum((1 for mask in product([0, 1], repeat=11) if sum(mask) == 0)) == 1
print('v0.3.20 input loop cannot reproduce a selected parent with both outputs recognized')
print('conditional on wallet state, no historical wallet file or intent inferred')
stats()
