"""Verify the signatures and transaction inclusions in this evidence packet."""
from pathlib import Path
import csv
import hashlib
import io
import json

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, utils
from compact_verification import address, dh, prefix, verify as verify_message

ROOT = Path(__file__).resolve().parent

def read(stream, length):
    result = stream.read(length)
    assert len(result) == length
    return result

def compact(stream):
    first = read(stream, 1)[0]
    if first < 253:
        return first
    return int.from_bytes(read(stream, {253:2,254:4,255:8}[first]), 'little')

def verify_inclusion(record):
    raw = bytes.fromhex(record['raw_hex'])
    head = bytes.fromhex(record['header_hex'])
    digest = dh(raw)
    assert digest[::-1].hex() == record['txid']
    index = record['pos']
    for sibling in record['merkle']:
        sibling = bytes.fromhex(sibling)[::-1]
        digest = dh(sibling + digest if index & 1 else digest + sibling)
        index //= 2
    assert index == 0 and digest == head[36:68] and len(head) == 80
    bits = int.from_bytes(head[72:76], 'little')
    assert 0 < int.from_bytes(dh(head), 'little') <= (bits & 0x7fffff) << (8*((bits >> 24)-3))
    return raw

def original_reward(record):
    raw = verify_inclusion(record)
    stream = io.BytesIO(raw)
    assert read(stream, 4) == b'\x01\x00\x00\x00' and compact(stream) == 1
    assert read(stream, 36) == bytes(32) + b'\xff'*4
    read(stream, compact(stream))
    assert read(stream, 4) == b'\xff'*4 and compact(stream) == 1
    assert int.from_bytes(read(stream, 8), 'little') == 5_000_000_000
    script = read(stream, compact(stream))
    assert len(script)==67 and script[:2] == b'\x41\x04' and script[-1:] == b'\xac'
    assert stream.read() == bytes(4)
    return script

def verify_spend(record, original_txid, reward_script):
    raw = verify_inclusion(record)
    key = reward_script[1:-1]
    pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(), key)
    keyhash = hashlib.new('ripemd160', hashlib.sha256(key).digest()).digest()
    dust_script = b'\x76\xa9\x14' + keyhash + b'\x88\xac'
    stream = io.BytesIO(raw)
    version = read(stream, 4)
    assert version == b'\x01\x00\x00\x00'
    number = compact(stream)
    assert 1 < number < 253
    inputs = []
    for _ in range(number):
        point = read(stream, 36)
        unlock = read(stream, compact(stream))
        seq = read(stream, 4)
        assert seq == b'\xfd\xff\xff\xff'
        inputs.append((point, unlock, seq))
    tail = raw[stream.tell():]
    assert compact(stream) == 1
    amount = int.from_bytes(read(stream, 8), 'little')
    destination = read(stream, compact(stream))
    assert len(destination) == 34 and destination[:2] == b'\x00\x20' and stream.read() == bytes(4)
    original_outpoint = bytes.fromhex(original_txid)[::-1] + bytes(4)
    assert sum(point == original_outpoint for point,_,_ in inputs) == 1
    for which,(point,unlock,_) in enumerate(inputs):
        siglen = unlock[0]
        signature = unlock[1:1+siglen]
        assert signature[-1] == 1 and siglen <= 75
        is_reward = point == original_outpoint
        suffix = unlock[1+siglen:]
        assert suffix == (b'' if is_reward else b'\x41'+key)
        script = reward_script if is_reward else dust_script
        preimage = bytearray(version + bytes([number]))
        for idx,(prev,_,seq) in enumerate(inputs):
            code = script if idx == which else b''
            preimage.extend(prev + bytes([len(code)]) + code + seq)
        digest = dh(bytes(preimage) + tail + b'\x01\x00\x00\x00')
        pub.verify(signature[:-1],digest,ec.ECDSA(utils.Prehashed(hashes.SHA256())))
    return number, amount, destination.hex()

def run():
    message = (ROOT / 'Signed-message.txt').read_bytes()
    digest = dh(prefix(b'Bitcoin Signed Message:\n') + prefix(message))
    with (ROOT / 'Forum-signatures-and-reward-spends.csv').open() as stream:
        records = list(csv.DictReader(stream))
    proofs = {p['spend']['txid']: p for p in json.loads((ROOT / 'Bitcoin-inclusion-proofs.json').read_text())}
    checked = set()
    today = 0
    for row in records:
        public_key = verify_message(row['Bitcoin address'], row['Signature repeated on forum'], digest)
        assert public_key == row['Public key recovered from 2020 signature']
        txid = row['December spending transaction ID']
        if txid:
            proof = proofs[txid]
            script = original_reward(proof['original'])
            assert script[1:-1].hex() == public_key
            assert proof['original']['txid'] == row['Original reward transaction ID (output 0)']
            verify_spend(proof['spend'], proof['original']['txid'], script)
            checked.add(txid)
            today += row['Matching December spend (Eastern, through block 978929)'].startswith('2026-12-05')
    assert len(records) == 21 and len(checked) == len(proofs) == 11 and today == 3
    print('Verified 21 signed message entries, 11 December reward spends and 3 December 5 reward spends.')


if __name__ == '__main__':
    run()
