"""Verify the Bitcoin genesis header using standard-library SHA-256."""
import hashlib
import struct

HEADER = bytes.fromhex('01000000' + '00'*32 + '3ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a' + '29ab5f49ffff001d1dac2b7c')

def hash256(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def target(bits):
    exponent, mantissa = bits >> 24, bits & 0x007fffff
    if bits & 0x00800000 or not mantissa:
        raise ValueError('Invalid compact target')
    return mantissa << (8*(exponent-3)) if exponent >= 3 else mantissa >> (8*(3-exponent))

if __name__ == '__main__':
    assert len(HEADER) == 80
    digest = hash256(HEADER)
    assert digest[::-1].hex() == '000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f'
    bits = struct.unpack_from('<I', HEADER, 72)[0]
    assert int.from_bytes(digest, 'little') <= target(bits)
    print(digest[::-1].hex())
