"""Inspect push-only historical coinbase scriptSig bytes; no miner attribution."""
def pushes(script):
    i = 0
    while i < len(script):
        op = script[i]; i += 1
        if op <= 75:
            n = op
        elif op in (76,77,78):
            width = {76:1,77:2,78:4}[op]
            if i+width > len(script): raise ValueError('Truncated push length')
            n = int.from_bytes(script[i:i+width], 'little'); i += width
        else:
            raise ValueError('Not a direct data push')
        if i+n > len(script): raise ValueError('Truncated push')
        yield script[i:i+n]
        i += n

if __name__ == '__main__':
    assert list(pushes(bytes.fromhex('04ffff001d0104'))) == [bytes.fromhex('ffff001d'), b'\x04']
    print([x.hex() for x in pushes(bytes.fromhex('04ffff001d0104'))])
