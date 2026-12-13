"""Reproduce the two-line search and the first 16 difficulty decisions."""
from pathlib import Path
import sys,struct,hashlib,json,csv,datetime
from collections import defaultdict, Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'extranonce-1039'))
from scan import counters,scan
from bitcoin import digest,utc,en,load
if not __debug__: raise RuntimeError('Assertions required')
v=counters()
g=scan(v)
d=defaultdict(list)
for h in range(1,len(v)): d[h-v[h]].append(h)
def spans(gap,n):
    for k,lo in d.items():
        if k+gap not in d:continue
        both=sorted(lo+d[k+gap])
        for i in range(len(both)-n+1):
            hits=both[i:i+n]
            if any(j-v[j]!=hits[0]-v[hits[0]] for j in hits[1:]):
                yield hits[-1]-hits[0]+1,k,hits
rows=sorted(spans(1039,8))
w,k,hits=rows[0]
print('Eight-hit groups, including overlaps:',len(rows),'shortest two',rows[:2])
assert hits==[32247,32248,32249,32251,32253,32254,32257,32260] and rows[1][0]==32
print('Other points on these two offsets:', sorted(set(d[k]+d[k+1039])-set(hits)))
print('Sensitivity by number of hits')
for n in range(4,13): print(n,min(spans(1039,n)))
print('Best width by gap, selected neighborhood')
for gap in range(1034,1045):print(gap,min(spans(gap,8),default=None))
# Centers assigned to their own epoch even if a neighbor crosses a boundary.
counts={gap:Counter(h//2016 for h in centers) for gap,centers in g.items() if gap}
cross=[(i*2016,gap) for i in range(1,70001//2016) for gap,c in counts.items() if c[i-1]>=2 and c[i]>=2]
print('At least two same signed nonzero triples in each of two adjacent epochs (first starts at 1)',cross)
assert cross==[(32256,1039)]
print('Signed gaps',g[1039],g[-1039])
from zipfile import ZipFile
with ZipFile(P.parents[1]/'datasets/patoshi-timing.zip') as archive:
    b=archive.read('data/headers_0_49999.bin')
assert hashlib.sha256(b).hexdigest()=='b9e200ba15c904e05283461469d5582a9580df15ff842436576a7490454b03ec'
headers=[b[i:i+80] for i in range(0,len(b),80)]
def compact(n):
    w=(n.bit_length()+8)//8
    return (w<<24)+(n>>(8*(w-3)))
limit=(1<<224)-1
def time(h):return int.from_bytes(headers[h][68:72],'little')
def bits(h):return int.from_bytes(headers[h][72:76],'little')
assert all(bits(i)==0x1d00ffff for i in range(32256))
print('Height, elapsed seconds, uncapped target in compact form, actual, cap active')
for h in range(2016,32257,2016):
    span=time(h-1)-time(h-2016)
    target=(0xffff<<208)*max(302400,min(4838400,span))//1209600
    assert compact(min(target,limit))==bits(h)
    assert (target>limit)==(h<32256)
    print(h,span,hex(compact(target)),hex(bits(h)),target>limit)
print('Target changed',utc(headers[32256]),'UTC')
# Independently connect supplied reward bytes to the linked 80-byte headers.
march=load('historical-proofs.json')
payment=march['transactions'][march['seeds'][0]]
assert march['seeds'][0].startswith('4681ae54')
ids={x[0]:i for i,x in enumerate(payment['i']) if x[1]==0}
signed={int(r['height']) for r in csv.DictReader(open(P.parent/'extranonce-1039/data/signatures.csv'))}
late=json.loads((P/'proofs/original_reward_inclusion_188.json').read_text())
blocks=load('blocks.json')
for h in hits:
    head=headers[h]
    cbid=head[36:68][::-1].hex()
    if cbid in late:
        raw=bytes.fromhex(late[cbid]['raw_hex'])
        assert late[cbid]['mined_block_header']==head.hex()
    else:
        hdr,tx,other=blocks[str(h)]
        assert hdr==head.hex() and not other
        raw=bytes.fromhex(tx)
    assert digest(raw)==head[36:68] and en(raw[42:42+raw[41]])==v[h]
    assert raw[43:47]==head[72:76] and int.from_bytes(raw[-80:-72],'little')==5000000000
    tags=[]
    if cbid in ids: tags.append('March 4 input '+str(ids[cbid]))
    if h in signed:
        assert blocks[str(h)][1]==raw.hex()
        tags.append('2020 signature')
    if cbid in late: tags.append('December '+late[cbid]['spend_txid'])
    assert tags
    print(h,utc(head),v[h],h-v[h],*tags)
march_heights={march['transactions'][tx]['h'] for tx in ids}
late_heights={row['mined_height'] for row in late.values()}
combined=march_heights|late_heights|signed
print('Membership',len(march_heights),len(signed),len(late_heights),len(combined))
print('All eight matched',[(w,k,r) for w,k,r in rows if set(r)<=combined][:10],sum(set(r)<=combined for w,k,r in rows))
triples=[(i,j,2*j-i) for i in sorted(signed) for j in sorted(signed) if j>i and 2*j-i in signed]
same=[r for r in triples if len({h-v[h] for h in r})==1]
print('Equal-spacing signature triples',len(triples),'on one line',len(same),'shortest',min(same,key=lambda r:r[2]-r[0]))
print('Straddling a target change on one line',[r for r in same if bits(r[0])!=bits(r[2])])
assert len(combined)==648
assert [r for w,k,r in rows if set(r)<=combined]==[hits]
assert set(range(32247,32261)) & combined ==set(hits)
print('Membership among eight-hit groups',sorted(Counter(len(set(r)&combined) for w,k,r in rows).items()))
# Wider scan, both offsets must occur in the union, with no restriction on separation.
from itertools import combinations
lines=sorted({h-v[h] for h in combined})
matches=[]
for a,b in combinations(lines,2):
    if len(d[a])+len(d[b])<8:continue
    q=sorted(d[a]+d[b])
    for i in range(len(q)-7):
        r=q[i:i+8]
        if r[-1]-r[0]>=14 or not set(r)<=combined: continue
        if len({h-v[h] for h in r})==2:matches.append((r[-1]-r[0]+1,b-a,r))
print('All separations, eight of eight in <=14 blocks',len(matches),sorted(matches)[:5])
# Remove the consecutiveness condition. Count every 14-height window containing
# at least eight archive hits on any two represented offsets, ignoring outsiders.
relaxed=[]
for start in range(1,len(v)-13):
    f=Counter(i-v[i] for i in range(start,start+14) if i in combined)
    for x,y in combinations(sorted(f),2):
        if f[x]+f[y]>=8: relaxed.append((start,x,y,f[x]+f[y]))
print('Relaxed windows',len(relaxed),relaxed[:10])
assert relaxed==[(32247,30311,31350,8)]
for width in [10,12,13,14,15,16,20,24,32,40,50,100]:
    # Only starts near known hits can qualify. Include each start once.
    candidates={i for h in combined for i in range(max(1,h-width+1),min(h+1,len(v)-width+1))}
    tallies=Counter()
    for i in candidates:
        f=Counter(j-v[j] for j in range(i,i+width) if j in combined)
        if len(f)<2:continue
        n=sum(r[1] for r in f.most_common(2))
        for threshold in (7,8,9):
            if n>=threshold:tallies[threshold]+=1
    print('Width and count of qualifying starts for 7+, 8+, 9+',width,*[tallies[t] for t in (7,8,9)])
# Tie each label to a coinbase and its script in the scan, including overlaps.
for j in combined:
    if j in signed or j in march_heights:
        header,raw,others=blocks[str(j)]
        raw=bytes.fromhex(raw)
        if j in march_heights:assert digest(raw)[::-1].hex() in ids
        if j in late_heights:assert late[digest(raw)[::-1].hex()]['mined_height']==j
    else:
        raw=bytes.fromhex(next(z['raw_hex'] for z in late.values() if z['mined_height']==j))
    assert en(raw[42:42+raw[41]])==v[j]
print('Checked the counter at all 648 archive heights.')
for n in range(5,13):
    ranked=[]
    for x,y in combinations(lines,2):
        if len(d[x])+len(d[y])<n:continue
        q=sorted(i for i in d[x]+d[y] if i in combined)
        for start in range(len(q)-n+1):
            group=q[start:start+n]
            if len({h-v[h] for h in group})==2:
                ranked.append((group[-1]-group[0]+1,group[0],x,y))
    print('Shortest archive-only spans for',n,sorted(ranked)[:2])
