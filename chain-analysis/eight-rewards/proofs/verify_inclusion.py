"""Offline proof checker. Run beside the two JSON files using Python 3 and OpenSSL."""
from collections import Counter
from hashlib import new, sha256
import json
from pathlib import Path
from struct import pack, unpack_from
from subprocess import run
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def hash256(raw):
    return sha256(sha256(raw).digest()).digest()


def verify_header(header, expected):
    assert len(header) == 80
    digest = hash256(header)
    assert digest[::-1].hex() == expected
    bits = unpack_from('<I', header, 72)[0]
    exponent = bits >> 24
    coefficient = bits & 0x007fffff
    assert coefficient > 0 and bits & 0x00800000 == 0 and exponent >= 3
    assert int.from_bytes(digest, 'little') <= coefficient << (8 * (exponent - 3))


def merkle_proof(raw, txid, branch, pos, header):
    digest = hash256(raw)
    assert digest[::-1].hex() == txid
    for hexd in branch:
        other = bytes.fromhex(hexd)[::-1]
        digest = hash256(other + digest if pos & 1 else digest + other)
        pos //= 2
    assert digest == header[36:68] and pos == 0


def read_compact(raw, offset):
    value = raw[offset]
    if value < 253:
        return value, offset + 1
    length = {253: 2, 254: 4, 255: 8}[value]
    return int.from_bytes(raw[offset+1:offset+1+length], 'little'), offset+1+length


def compact(value):
    if value < 253:
        return bytes([value])
    if value < 65536:
        return b'\xfd' + pack('<H', value)
    return b'\xfe' + pack('<I', value)


def parse_tx(raw):
    # All 188 audited transactions and their coinbases use legacy input serialization.
    assert raw[4] != 0
    count, pos = read_compact(raw, 4)
    inputs = []
    for _ in range(count):
        outpoint = raw[pos:pos+36]
        length, pos = read_compact(raw, pos+36)
        script = raw[pos:pos+length]
        seq = raw[pos+length:pos+length+4]
        pos += length + 4
        inputs.append((outpoint, script, seq))
    outputs_start = pos
    nout, pos = read_compact(raw, pos)
    outputs = []
    for _ in range(nout):
        value = int.from_bytes(raw[pos:pos+8], 'little')
        size, pos = read_compact(raw, pos+8)
        outputs.append((value, raw[pos:pos+size]))
        pos += size
    assert pos+4 == len(raw)
    return raw[:4], inputs, outputs, raw[outputs_start:]


def verify_spend_sig(version, inputs, tail, which, script_code, public_key, der_sig, directory):
    # Legacy SIGHASH_ALL for the original 50 BTC pay-to-public-key output.
    assert der_sig[-1] == 1
    items = []
    for index,(outpoint, old_script, sequence) in enumerate(inputs):
        script = script_code if index == which else b''
        items.append(outpoint + compact(len(script)) + script + sequence)
    preimage = version + compact(len(inputs)) + b''.join(items) + tail + pack('<I', 1)
    spki = bytes.fromhex('3056301006072a8648ce3d020106052b8104000a034200') + public_key
    (directory/'pub.der').write_bytes(spki)
    (directory/'sig.der').write_bytes(der_sig[:-1])
    # dgst performs the second SHA-256 inside OpenSSL.
    result = run(['openssl','dgst','-sha256','-keyform','DER','-verify',str(directory/'pub.der'),'-signature',str(directory/'sig.der')],input=sha256(preimage).digest(),capture_output=True)
    assert result.returncode==0, result.stderr.decode(errors='replace')


def main():
    original = json.loads((ROOT/'original_reward_inclusion_188.json').read_text())
    bundle = json.loads((ROOT/'spend_inclusion_188.json').read_text())
    txs = bundle['transactions']
    blocks = bundle['blocks']
    assert len(set(txs)) == len(original) == 188 and len(blocks)==77
    status = Counter()
    dust_verified = 0
    with TemporaryDirectory() as tmp:
        for cbid, coin in original.items():
            cbraw = bytes.fromhex(coin['raw_hex'])
            oldheader = bytes.fromhex(coin['mined_block_header'])
            verify_header(oldheader, coin['mined_block_hash'])
            assert coin['tx_count']==1 and not coin['merkle_branch'] and coin['position']==0
            merkle_proof(cbraw, cbid, coin['merkle_branch'], coin['position'], oldheader)
            _, ins, outs, __ = parse_tx(cbraw)
            assert len(ins)==1 and ins[0][0]==bytes(32)+b'\xff'*4 and len(outs)==1
            value, script = outs[0]
            assert value == 5_000_000_000 and script[0]==65 and script[-1]==172 and len(script)==67
            spend = txs[coin['spend_txid']]
            block = blocks[str(spend['block_height'])]
            header = bytes.fromhex(block['header_hex'])
            verify_header(header, block['hash'])
            raw = bytes.fromhex(spend['raw_hex'])
            pos = spend['position']
            assert 0<=pos<block['transactions_in_block']
            merkle_proof(raw, coin['spend_txid'], spend['merkle_branch'], pos, header)
            version, vin, outputs, tail = parse_tx(raw)
            assert len(outputs)==1
            prev = bytes.fromhex(cbid)[::-1] + bytes(4)
            hit = [index for index,(outpoint,_,_) in enumerate(vin) if outpoint==prev]
            assert len(hit)==1
            assert spend['spending_inputs'] == [[o[:32][::-1].hex(),int.from_bytes(o[32:], 'little')] for o,_,_ in vin]
            index = hit[0]
            unlock = vin[index][1]
            assert unlock[0] == len(unlock)-1
            verify_spend_sig(version,vin,tail,index,script,script[1:-1],unlock[1:],Path(tmp))
            # Verify the other inputs' signatures against the P2PKH script of the same
            # uncompressed public key. Their previous funding transactions are outside
            # this compact bundle, so their exact satoshi values are not proved here.
            public_key = script[1:-1]
            keyhash = new('ripemd160',sha256(public_key).digest()).digest()
            key_script = b'\x76\xa9\x14' + keyhash + b'\x88\xac'
            for extra,(_,script_sig,_) in enumerate(vin):
                if extra == index:
                    continue
                n = script_sig[0]
                assert n <= 75 and script_sig[n+1:] == b'\x41' + public_key
                verify_spend_sig(version,vin,tail,extra,key_script,public_key,script_sig[1:1+n],Path(tmp))
                dust_verified += 1
            dest = outputs[0][1]
            if len(dest)==34 and dest[:2]==b'\x00\x20':
                assert len(vin)>1
                status['P2WSH, multiple inputs']+=1
            elif len(dest)==22 and dest[:2]==b'\x00\x14':
                assert len(vin)==1
                status['P2WPKH, single input']+=1
            else:
                raise AssertionError('Unexpected destination script')
    assert sorted(status.values()) == [6,182]
    print('188 original coinbases and spending transactions match their headers.')
    print(f'188 original reward signatures and {dust_verified} additional same-key input signatures verified. 77 spending blocks.')
    for name, total in status.items():
        print(name,total)
    print('The headers included here are independently comparable to a Bitcoin node. This checker does not revalidate the whole chain or establish personal identity.')


if __name__ == '__main__':
    main()
