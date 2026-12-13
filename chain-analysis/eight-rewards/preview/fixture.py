import hashlib,struct,sys
def H(b):return hashlib.sha256(hashlib.sha256(b).digest()).digest()
key=bytes.fromhex('04d451b0d7e567c615719a630b9f44632a0f34f5e7101f9942fe0b39996151cef10a809c443df2fab7cd7e58a3538cd8afd08ccfaa49b637de4b1b383f088ad131')
def tx(h):
    # Synthetic distinct 4-byte values, no keys generated, no real coins.
    salt=247422313 if not h else 0x12340000+h
    return b'\x01'+bytes(32)+b'\xff'*4+bytes.fromhex('0504')+struct.pack('<IBQI',salt,1,100000000 if h else 10000,4294967295)+bytes.fromhex('44a941')+key+b'\xaa'+bytes(4)
genesis=bytes(32)+H(tx(0))+struct.pack('<III',1221069728,20,141755)
assert H(genesis)[::-1].hex()=='000006b15d1327d67e971d1de9116bd60a3a01556c91b6ebaa416ebc0cfaa646'
if __name__=='__main__':sys.stdout.buffer.write(H(genesis)+b''.join(H(tx(h)) for h in range(1,2882)))
