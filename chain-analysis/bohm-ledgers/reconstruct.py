"""Recover wallet tips from the public correspondence, then test both payers."""
from collections import Counter, defaultdict
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'four-rewards'))
from proof import ledger, digest, split_transactions, number, BTC

if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def rows(path):
    return list(csv.DictReader(path.read_text().splitlines()))


def minute(s):
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp())//60


def parse(raw):
    row, = split_transactions(bytes(80)+b'\x01'+raw)
    return row


with ZipFile(D.parents[1]/'datasets/patoshi-timing.zip') as archive:
    raw = archive.read('data/headers_0_49999.bin')
headers = [raw[i:i+80] for i in range(0, 20001*80, 80)]
prev = bytes(32)
for b in headers:
    assert b[4:36] == prev and number(b[72:76]) == 0x1d00ffff
    prev = digest(b)
    assert number(prev) <= 65535 << 208
times = [number(b[68:72]) for b in headers]
median = [sorted(times[h-5:h+6])[5] if 5 <= h < len(times)-5 else t
          for h,t in enumerate(times)]
sessions = defaultdict(list)
for r in rows(D/'observations.csv'):
    if r['kind'] != 'receipt':
        sessions[r['message_utc']].append((int(r['depth']), minute(r['wallet_local'])))


def solve(clock, session, offset):
    by_minute = defaultdict(list)
    for h, sec in enumerate(clock):
        by_minute[sec//60 + offset].append(h)
    votes = Counter(h+n-1 for n, m in session for h in by_minute[m])
    return votes.most_common(2)


sets = []
tips = []
for date, session in sessions.items():
    offset = 0 if date.startswith('2009-02') else 60
    best = solve(median, session, offset)
    tip, count = best[0]
    assert count == len(session) and (len(best)==1 or best[1][1]<count)
    tips.append(tip)
    raw_hits = sum(times[tip-n+1]//60 + offset == m for n,m in session)
    print(date, 'tip', tip, 'median matches', count, 'raw', raw_hits,
          'runner-up', best[1:] or 'none', 'email minus tip (s)', minute(date)*60-times[tip])
    sets.append({tip-n+1 for n,m in session})
assert tips == [2856,14777,15138,16352]
assert sets[0] == {2760} and sets[1] == {14047}
assert len(sets[2] & sets[3]) == 10
matched = set.union(*sets)
assert len(matched) == 61 and 2760+119 == 2879
assert times[2879] < minute('2009-02-03 22:51')*60
receipt, = [r for r in rows(D/'observations.csv') if r['kind']=='receipt']
assert tips[-1]-int(receipt['depth'])+1 == 16226
ids = {}
for r in rows(D/'commitments.csv'):
    h = int(r['height'])
    cb = bytes.fromhex(r['coinbase_hex'])
    root, inputs, outputs = parse(cb)
    ids[h] = root
    assert inputs == [(bytes(32), 0xffffffff)]
    assert sum(x for x,_ in outputs) == 50*BTC + (BTC//10 if h==14047 else 0)
    if r['second_txid']:
        root = digest(root+bytes.fromhex(r['second_txid'])[::-1])
    assert root == headers[h][36:68]
assert set(ids) == matched | {1285,16226}
signed = {int(r['height']) for r in rows(D.parent/'extranonce-1039/data/signatures.csv')}
assert len(signed)==145 and not signed & (matched | {1285})

payments = json.loads((D.parent/'bohm-return/payments.json').read_text())
before, after = [parse(bytes.fromhex(payments[str(h)])) for h in (2914,2915)]
assert before[1] == [(ids[1285],0)] and before[2][0][0] == 19*BTC
assert after[1] == [(digest(bytes.fromhex(payments['2754'])),0)]
ids[2754] = after[1][0][0]
ids[2616] = digest(bytes.fromhex(payments['2616']))
assert parse(bytes.fromhex(payments['2616']))[2][0][0] == 100*BTC
early, spent = ledger()
ids.update(early)
pool = sorted(h for h in early if 1 <= h <= 404 and spent.get(h,524)>=524 and h != 286)
assert len(pool)==401
# The pool is fixed at the January cutoff. Test hypothetical availability,
# without assuming these credits persisted into February.
cases = []
for anchor, target, base in [(286,2500,{}),(1285,1900,{2760:5000,2616:10000}),
                             (2754,1901,{2914:1900})]:
    ids[2914] = before[0]
    for k in [None]+pool:
        coins = {anchor:5000, **base}
        if k is not None:
            coins[k] = 5000
        cases.append(str(target)+''.join(f' {j} {ids[j][::-1].hex()} {v}' for j,v in coins.items()))
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp)/'selector'
    subprocess.run(['c++','-std=c++17',str(D.parent/'bohm-return/choice.cpp'),'-o',str(exe)],check=True)
    lines = subprocess.check_output([str(exe)],input='\n'.join(cases)+'\n',text=True).splitlines()
assert len(lines)==len(cases)==1206
groups = []
for i, anchor in enumerate([286,1285,2754]):
    run = lines[402*i:402*(i+1)]
    assert run[0] == f'result {anchor}'
    excluded = {k for k,result in zip(pool,run[1:]) if result != run[0]}
    assert excluded == {k for k in pool if ids[k][::-1]<ids[anchor][::-1]}
    groups.append(excluded)
    print('anchor',anchor,'would replace',len(excluded),'focus',sorted(excluded & {12,64,127,131,278}))
assert groups[1] == {162,163,278} and len(groups[2]) == 131
assert groups[0] == {278} and groups[0]<groups[1]<groups[2]
print('Bohm displacements',sorted(groups[1]),'all three',sorted(set.intersection(*groups)))
