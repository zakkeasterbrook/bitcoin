"""Descriptive robustness checks. No p-values or independence assumptions."""
from contextlib import redirect_stdout
from io import StringIO
from collections import Counter
import csv
with redirect_stdout(StringIO()):
    from audit import combined, march_heights, signed, late_heights, hits, v, P

def shortest(heights,n):
    ordered=sorted(heights)
    return sorted((end-start+1,start,end) for start,end in zip(ordered,ordered[n-1:]))

def sequences(heights):
    for start in sorted(heights):
        for second in sorted(heights):
            step=second-start
            if step<=0 or start-step in heights:continue
            r=[start,second]
            while r[-1]+step in heights:r.append(r[-1]+step)
            if len(r)>=5:yield step,r

later=signed|late_heights
for name,group in [('all',combined),('without March',later),('without signature list',march_heights|late_heights),('without spending list',march_heights|signed)]:
    print(name,len(group),'minimum eight-hit span and endpoints',shortest(group,8)[0])
for n in range(5,10):
    print('Height only',n,shortest(combined,n)[:2])
assert shortest(combined,8)[:2]==[(14,32247,32260),(18,30123,30140)]
for group in [combined,later]:
    runs=sorted(sequences(group))
    print(len(group),'maximal progressions of length >=5',len(runs),'shortest steps',runs[:2])
    assert runs[0]==(3,[32248,32251,32254,32257,32260])
# Circularly translate March heights in the same interval, leaving both later
# sets in place. Retain every internal cyclic gap, including short runs.
# The crossing test is linear, so a window cannot wrap across the endpoints.
def rotate(lo,hi):
    length=hi-lo
    m=[i-lo for i in march_heights if lo<=i<hi]
    fixed={i for i in later if lo<=i<hi}
    results=Counter()
    for shift in range(length):
        merged=sorted(fixed.union(lo+(i+shift)%length for i in m))
        dense=two=cross=both=False
        for index,h in enumerate(merged[:-7]):
            if merged[index+7]-h>=14:continue
            dense=True
            group=merged[index:index+8]
            crosses=h<32256<=group[-1]
            cross|=crosses
            # A ninth point might interrupt a pair. Search all hits up to h+13.
            j=index+8
            while j<len(merged) and merged[j]-h<14:j+=1
            q=merged[index:j]
            f=Counter(i-v[i] for i in q)
            if len(f)<2 or sum(x[1] for x in f.most_common(2))<8: continue
            two=True
            if h<32256<=q[-1]:
                for a in f:
                    for b in f:
                        if a<b and f[a]+f[b]>=8:
                            rr=[i for i in q if i-v[i] in (a,b)]
                            both|=rr[0]<32256<=rr[-1]
        for k,flag in zip(['dense','two','cross','both'],[dense,two,cross,both]):results[k]+=int(flag)
        if shift==0:assert both
    print(lo,hi-1,len(m),len(fixed),length,dict(results))
for radius in [1008,2016,4032]:
    rotate(32256-radius,32256+radius)
# Keep the entire labelled cluster and the counter structure together.
# Move only the place at which a 2016-block period is declared to begin.
def peak(q):
    f=Counter(i-v[i] for i in q)
    return sum(count for _,count in f.most_common(2)) if len(f)>=2 else 0
print('All 14-block windows with at least 8 on two offsets, labels ignored',sum(peak(range(i,i+14))>=8 for i in range(1,len(v)-13)))
print('All selected windows of width 14 with 8+ rewards ignoring counters',sum(sum(h in combined for h in range(i,i+14))>=8 for i in range(1,len(v)-13)))
print('Boundary positions strictly separating at least one of the eight on either side',hits[-1]-hits[0])
