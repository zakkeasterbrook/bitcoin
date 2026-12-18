import tarfile,hashlib,sys,pathlib
p=pathlib.Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='ce9da46516e3042741224a7f9061e3181a5a4d17abba72b6e82922af3753d756'
with tarfile.open(p) as t:
 def lines(n):return ['']+t.extractfile('bitcoin/src/'+n).read().decode('latin1').splitlines()
 m=lines('main.cpp');h=lines('main.h')
 assert 'COINBASE_MATURITY = 100' in h[20] and 'nMedianTimeSpan=11' in h[1084]
 g=pathlib.Path('guard.cpp').read_text()
 for i in [2201,1134,1136,2202,*range(2344,2355)]:assert m[i] in g
 for i,v in [(2190,'bnExtraNonce = 0'),(2212,'++bnExtraNonce'),(2297,'nNonce         = 1'),(2315,'hash <= hashTarget'),(2331,'MakeNewKey'),(2355,'GetAdjustedTime()')]:assert v in m[i]
 print('Source digest and selected statements match.')
 assert '\n'.join(m[2138:2182]) in pathlib.Path('original.cpp').read_text()
 for name in ('sha.h','sha.cpp'):
  assert t.extractfile('bitcoin/src/'+name).read()==pathlib.Path(name).read_bytes()
 print('Hashing files and original main.cpp functions match.')
