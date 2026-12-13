"""Rebuild the 19,000 BTC payment and verify all 380 inputs."""
import hashlib
import json
import struct
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, utils

def dh(x):
    return hashlib.sha256(hashlib.sha256(x).digest()).digest()
def u32(n):
    return struct.pack('<I',n)
def compact(n):
    if n < 253:
        return bytes([n])
    if n <= 65535:
        return b'\xfd'+struct.pack('<H',n)
    return b'\xfe'+u32(n)
def pref(x):
    return compact(len(x))+x
def raw(t,spending=None,locking=None):
    out=bytearray(u32(t['v'])+compact(len(t['i'])))
    for pos,(txid,n,rawscript,seq) in enumerate(t['i']):
        script=bytes.fromhex(rawscript) if spending is None else (locking if pos==spending else b'')
        out+=bytes.fromhex(txid)[::-1]+u32(n)+pref(script)+u32(seq)
    out+=compact(len(t['o']))
    for val,script in t['o']:
        out+=struct.pack('<Q',val)+pref(bytes.fromhex(script))
    return bytes(out)+u32(t['lock'])
def check():
    p=Path(__file__).parent/'data'/'historical-proofs.json'
    d=json.loads(p.read_text())
    txs=d['transactions']
    for txid,t in txs.items():
        h=dh(raw(t))
        assert h[::-1].hex()==txid
        header=bytes.fromhex(d['headers'][str(t['h'])])
        digest=h
        pos=t['index']
        for step in t['path']:
            sib=bytes.fromhex(step)
            digest=dh(sib+digest if pos&1 else digest+sib)
            pos >>= 1
        assert pos==0 and digest==header[36:68]
        bits=int.from_bytes(header[72:76],'little')
        assert int.from_bytes(dh(header),'little')<=((bits&0x7fffff)<<(8*((bits>>24)-3)))
    tests=0
    for txid in d['seeds']:
        t=txs[txid]
        for pos,(prev,n,script,seq) in enumerate(t['i']):
            lock=bytes.fromhex(txs[prev]['o'][n][1]); sigscript=bytes.fromhex(script)
            sig=sigscript[1:1+sigscript[0]];tail=sigscript[1+len(sig):]
            assert sig[-1]==1
            if lock[:3]==b'\x76\xa9\x14' and lock[-2:]==b'\x88\xac':
                key=tail[1:]
                assert len(key)==tail[0] and hashlib.new('ripemd160',hashlib.sha256(key).digest()).digest()==lock[3:-2]
            else:
                key=lock[1:-1]
                assert len(key)==lock[0] and lock[-1]==172 and not tail
            digest=dh(raw(t,pos,lock)+u32(1))
            ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(),key).verify(sig[:-1],digest,ec.ECDSA(utils.Prehashed(hashes.SHA256())))
            tests+=1
    assert tests == 380
