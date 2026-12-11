"""Read mainnet blk*.dat records without modifying them. Unencrypted files only."""
import argparse
import hashlib
import struct

MAGIC = bytes.fromhex('f9beb4d9')

def headers(stream):
    while True:
        prefix = stream.read(8)
        if not prefix or prefix == b'\0'*8:
            return
        if len(prefix) != 8 or prefix[:4] != MAGIC:
            raise ValueError('Invalid framing; encrypted/XOR files require decoding first')
        size = struct.unpack('<I', prefix[4:])[0]
        if not 81 <= size <= 4_000_000:
            raise ValueError('Invalid block size')
        block = stream.read(size)
        if len(block) != size:
            raise EOFError('Truncated block')
        yield block[:80]

def block_hash(header):
    return hashlib.sha256(hashlib.sha256(header).digest()).digest()[::-1].hex()

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file')
    args = p.parse_args()
    with open(args.file, 'rb') as stream:
        for header in headers(stream):
            print(block_hash(header), struct.unpack_from('<I', header, 68)[0])
