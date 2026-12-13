"""Read the pinned public log locally. Keep only non-identifying observations."""
from pathlib import Path
import hashlib, json, re, sys

def extract(source):
    raw=Path(source).read_bytes()
    fingerprint=hashlib.sha256(raw).hexdigest()
    if fingerprint!='ab02bbfe5bffdd0eab9c58fd21af246d56dee5e511ca876790c3132f9c19bb3a':
        raise ValueError('Expected the original 27,660-byte log with CRLF line endings')
    text=raw.decode('latin1')
    def field(pattern):return re.search(pattern,text)[1].strip()
    out={i:re.findall(i+' block ([0-9a-f]{12})',text) for i in ['got inventory:','askfor','sending getdata:']}
    out.update(version=field(r'received: version +\(46 bytes\) +(.+)'),inv=field(r'received: inv +\(1765 bytes\) +(.+)'),delta=int(field(r'offset (-?\d+) ')),getblocks=int(field(r'sending: getblocks +\((\d+) bytes')),getdata=int(field(r'sending: getdata +\((\d+) bytes')))
    out['sha256']=fingerprint
    out['bytes']=len(raw)
    out['events']=[]
    for m in re.finditer(rb'sending: version +\(46 bytes\)  \r\n',raw):
        pos=m.start()
        # Save context restricted to public message labels. Suppress identifiers.
        before=raw[:pos].split(b'\r\n')
        after=raw[pos:].split(b'\r\n')
        event=dict(offset=pos,line=len(before),after_join=bool(re.fullmatch(rb'GOT JOIN: \[[^]]+\]  ',before[-1])),after_connect=len(before)>1 and before[-2].startswith(b'connected '))
        if after[1].startswith(b'RandAddSeed'):
            end=after.index(b'Bitcoin CMyApp::OnInit()')
            segment=b'\r\n'.join(after[:end+1])
            masked=re.sub(rb'got [0-9]+ bytes',b'got N bytes',segment)
            event.update(seed_line=len(before)+1,blank_lines=sum(x==b'' for x in after[2:end]),init_line=len(before)+end,startup_hash=hashlib.sha256(masked).hexdigest())
        if after[1].startswith(b'sending: addr '):
            event['next_sizes']=[int(re.search(rb'\((\d+) bytes\)',l)[1]) for l in after[1:3]]
        out['events'].append(event)
    out['heights']=[int(x) for x in re.findall(r'nBestHeight = (\d+)',text)]
    out['sizes']=[int(x) for x in re.findall(r'mapBlockIndex.size\(\) = (\d+)',text)]
    out['terminal_join']=bool(re.search(rb'GOT JOIN: \[[^]]+\]  \Z',raw))
    out['version_mentions']=raw.count(b'sending: version')
    out['init_mentions']=raw.count(b'Bitcoin CMyApp::OnInit()')
    out['receive_sizes']=[int(x) for x in re.findall(r'ProcessMessages\((\d+) bytes\)',text)]
    starts=[e['offset'] for e in out['events'] if 'seed_line' in e]
    sessions=[raw[x:y] for x,y in zip(starts,starts[1:]+[len(raw)])]
    out['ends']=[]
    for session in sessions:
        tail=session[session.rindex(b'GOT JOIN: '):]
        assert re.fullmatch(rb'GOT JOIN: \[[^]]+\]  ',tail)
        out['ends'].append(dict(size=len(session),unfinished=len(tail)))
    left,right=sessions[-2:]
    n=0
    for a,b in zip(reversed(left),reversed(right)):
        if a!=b:break
        n+=1
    out['common_suffix_bytes']=n
    out['common_suffix_sha256']=hashlib.sha256(right[-n:]).hexdigest()
    out['same_from_connected_version']=left[left.rindex(b'sending: version'):]==right[right.rindex(b'sending: version'):]
    return out

if __name__=='__main__':
    print(json.dumps(extract(sys.argv[1]),indent=2))
