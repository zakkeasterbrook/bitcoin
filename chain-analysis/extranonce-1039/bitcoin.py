"""Bitcoin serialization and signature checks for the supplied legacy transactions."""
import base64
import csv
import datetime
import json
from collections import Counter
from hashlib import sha256, new
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, utils

root = Path(__file__).resolve().parent / "data"
if not __debug__:
    raise RuntimeError("Run without -O so all checks are active.")

def digest(data):
    return sha256(sha256(data).digest()).digest()

def le(n, size=4):
    return n.to_bytes(size, "little")

def compact(n):
    if n>65535:return bytes([254])+le(n,4)
    return le(n, 1) if n < 253 else b'\xfd' + le(n, 2)

def field(data):
    return compact(len(data)) + data

def serialize(tx, signing_input=None):
    data = le(tx["version"]) + compact(len(tx["vin"]))
    for index, entry in enumerate(tx["vin"]):
        script = ""
        if signing_input is None:
            script = entry["scriptsig"]
        elif index == signing_input:
            script = entry["prevout"]["scriptpubkey"]
        data += bytes.fromhex(entry["txid"])[::-1] + le(entry["vout"])
        data += field(bytes.fromhex(script)) + le(entry["sequence"])
    data += compact(len(tx["vout"]))
    for output in tx["vout"]:
        data += le(output["value"], 8) + field(bytes.fromhex(output["scriptpubkey"]))
    return data + le(tx["locktime"])

def verify_signature(key, der, hash_bytes):
    public = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(), key)
    public.verify(der, hash_bytes, ec.ECDSA(utils.Prehashed(hashes.SHA256())))

def check_tx(tx):
    assert digest(serialize(tx))[::-1].hex() == tx["txid"]
    keys = []
    for n, entry in enumerate(tx["vin"]):
        script = bytes.fromhex(entry["scriptsig"])
        prev = bytes.fromhex(entry["prevout"]["scriptpubkey"])
        sig = script[1:1 + script[0]]
        assert sig[-1] == 1
        if prev[0] == 65:
            key = prev[1:-1]
            assert prev[-1] == 172
        else:
            key = script[2 + script[0]:]
            keyhash = new("ripemd160", sha256(key).digest()).digest()
            assert prev == bytes.fromhex('76a914') + keyhash + bytes.fromhex('88ac')
        verify_signature(key, sig[:-1], digest(serialize(tx, n) + le(1)))
        keys.append(key)
    return keys

def load(name):
    return json.loads((root / name).read_text())

def header(h,expected):
    b=bytes.fromhex(h)
    assert len(b)==80 and digest(b)[::-1].hex()==expected
    bits=int.from_bytes(b[72:76],'little')
    assert int(expected,16) <= (bits & 0x7fffff) << (8*((bits>>24)-3))
    return b

def utc(h):
    return datetime.datetime.fromtimestamp(int.from_bytes(h[68:72],'little'),datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

def en(script):
    assert script[0]==4 and len(script)==6+script[5] and script[-1]<128
    return int.from_bytes(script[6:],'little')

def get_merkle(nodes):
    while len(nodes)>1:
        if len(nodes)%2:nodes.append(nodes[-1])
        nodes=[digest(nodes[i]+nodes[i+1])for i in range(0,len(nodes),2)]
    return nodes[0]

