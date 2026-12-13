"""Public transaction and launch-week comparison. No network or wallet needed."""
import csv
import json
import sys
import runpy
from pathlib import Path
from datetime import datetime, timezone, timedelta
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction

if not __debug__:
    raise RuntimeError('Assertions required')
D = Path(__file__).resolve().parent
four = D.parent / 'four-rewards'
sys.path.insert(0, str(four))
from proof import blocks, digest, BTC, number
sys.path.insert(0, str(D.parent/'extranonce-1039'))
from scan import counters

# Reuse the existing SIGHASH_ALL verifier and validated headers.
with redirect_stdout(StringIO()):
    env = runpy.run_path(str(D.parent/'bohm-return/check.py'))
parse, verify, raw = env['parse'], env['verify'], env['headers']
cb = {int(h):bytes.fromhex(v) for h,v in json.loads((D/'rewards.json').read_text()).items()}
tx = {h:bytes.fromhex((D/f'{h}.hex').read_text()) for h in (2518,3510)}
siblings = {707:bytes.fromhex('5439c37c4c6dad4ad93b1d5598d57f1aace9d0f68b892236da903b3f136451a1')[::-1],
            **{h:digest(t) for h,t in tx.items()}}
B = [raw[i:i+80] for i in range(0, 5328*80, 80)]
E = counters()
for h, c in cb.items():
    root, ins, outs = parse(c)
    assert ins == [(bytes(32), 0xffffffff)] and len(outs)==1 and outs[0][0]==50*BTC
    assert number(c[48:42+c[41]])==E[h]
    if h in siblings:
        root = digest(root+siblings[h])
    assert root == B[h][36:68], h
lookup = {digest(c):h for h,c in cb.items()}
inputs = [lookup[t] for t,j in parse(tx[2518])[1]]
assert len(set(inputs))==len(inputs)==20
verify(tx[2518],[cb[h] for h in inputs])
verify(tx[3510],[tx[2518]])
for h,t in tx.items():
    assert [v for v,s in parse(t)[2]]==[1000*BTC]
    print(h,digest(t)[::-1].hex())

# Anchor the screenshot fragments to the address derived from each script.
import hashlib
def address(pub):
    v = b'\0'+hashlib.new('ripemd160',hashlib.sha256(pub).digest()).digest()
    n = int.from_bytes(v+digest(v)[:4],'big')
    s = ''
    while n:
        n,j = divmod(n,58)
        s = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'[j]+s
    return '1'+s

def time(h):
    return number(B[h][68:72])

def date(h,offset=0):
    return datetime.fromtimestamp(time(h),timezone(timedelta(hours=offset)))

assert all(b[:80]==B[h] for h,b in enumerate(blocks()))
pay170 = bytes.fromhex((four/'170.hex').read_text())[215:]
assert bytes.fromhex((four/'170.hex').read_text())==next(b for h,b in enumerate(blocks()) if h==170)
pay524 = bytes.fromhex((four/'524payment.hex').read_text())
verify(pay170,[cb[9]])
verify(pay524,[cb[286]])
verify(env['pay'][2616],[cb[2485],cb[2459]])
visible = set()
for r in csv.DictReader((four/'visible.csv').read_text().splitlines()):
    h = int(r['height'])
    if h==170:
        value, script = parse(pay170)[2][0]
        assert value==10*BTC
    else:
        visible.add(h)
        script = parse(cb[h])[2][0][1]
        assert date(h,-8).strftime('%d %H:%M')==r['day_time_PST']
    addr = address(script[1:-1])
    assert addr.startswith(r['visible_prefix']) and addr.endswith(r['visible_suffix'])
assert visible & set(inputs)=={419,528,651,685}
hal = visible | set(inputs)
assert len(hal)==28
sat = {9,286,2459,2485}
print('Overlap',sorted(visible & set(inputs)),'union',len(hal))
keys = [parse(cb[h])[2][0][1] for h in hal|sat|{12,278}]
assert len(set(keys))==len(keys)
assert all(address(s[1:-1])!='1NSwywA5Dvuyw89sfs3oLPvLiDNGf48cPD' for s in keys)
log = json.loads((D.parents[1]/'archives/finney-101/observations.json').read_text())
for stage in ['got inventory:','askfor','sending getdata:']:
    assert log[stage]==[digest(B[h])[::-1].hex()[:12] for h in range(1,50)]
print('Block 12 in all three stages',log['askfor'][11])
for h in (12,64,78,127,131,235,278):
    print(h,'PST',date(h,-8),'maturity',h+119,date(h+119))
for h in (179,192,197,232,374,375):
    print('tip',h,date(h),'remaining for 78,127,131',[max(0,i+119-h) for i in (78,127,131)])

def nonce(h):
    return number(B[h][76:])

def work(h):
    return max(0,(nonce(h)//262144)*262144-1)

def window(h):
    return time(h+1)-time(h-1)+1

def rate(h):
    return Fraction(work(h),window(h))

def band(h):
    b = nonce(h)%256
    return b<=9 or 19<=b<=58

def step(h):
    return E[h+1]==E[h-1]+1 and E[h] not in (E[h-1],E[h+1])

def pattern(h):
    return step(h) and band(h-1) and band(h+1) and not band(h)

assert all(window(h)>0 for h in hal|sat|{12,278})
hi,lo = max(hal,key=rate),min(sat,key=rate)
assert hi==528 and lo==286
print('Upper end of Hal sample and lower end of Satoshi sample',hi,float(rate(hi)),lo,float(rate(lo)))
for h in (12,278):
    assert rate(hi)<rate(h)<rate(lo)
    print(h,work(h),window(h),round(rate(h)), 'extra seconds to Hal maximum',
          float(work(h)/rate(hi)-window(h)))
for end in (278,707,1614):
    hits = [h for h in range(2,end+1) if pattern(h)]
    print(end,'step only',sum(step(h) for h in range(2,end+1)),'pattern',hits)
    print('between reference ranges',[h for h in hits if window(h)>0 and rate(hi)<rate(h)<rate(lo)])
assert [sum(pattern(h) for h in range(2,end+1)) for end in (278,707,1614)] == [3,13,26]
assert [h for h in range(2,279) if pattern(h)]==[12,210,278]
assert {h for h in hal if pattern(h)}=={372,419,707,1233}
assert 278-12-(E[278]-E[12])==230
data = StringIO()
writer = csv.writer(data,lineterminator='\n')
writer.writerow(['height','sample','utc','counter_before','counter','counter_after','nonce_low_byte',
                 'step','pattern','work','seconds','floor_hashes_per_s'])
for h in sorted(hal|sat|{12,64,127,131,210,278,5326}|{h for h in range(2,1615) if step(h)}):
    group = ('screen+spend' if h in visible and h in inputs else 'screen' if h in visible
             else 'spend' if h in inputs else 'payment' if h in sat else 'comparison')
    writer.writerow([h,group,date(h).isoformat(),*E[h-1:h+2],nonce(h)%256,step(h),pattern(h),
                     work(h),window(h),round(float(rate(h)),2) if window(h)>0 else ''])
if '--write' in sys.argv:
    (D/'results.csv').write_text(data.getvalue())
else:
    assert (D/'results.csv').read_text()==data.getvalue()
