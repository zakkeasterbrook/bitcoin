"""Bitcoin compact target, difficulty and per-block chainwork calculations."""
from fractions import Fraction
from sha256_header import target

POW_LIMIT = target(0x1d00ffff)

def difficulty(bits):
    return Fraction(POW_LIMIT, target(bits))

def block_work(bits):
    t = target(bits)
    if not 0 < t <= POW_LIMIT:
        raise ValueError('Invalid mainnet target')
    return (1 << 256) // (t + 1)

if __name__ == '__main__':
    assert difficulty(0x1d00ffff) == 1
    assert block_work(0x1d00ffff) == 4295032833
    print(block_work(0x1d00ffff))
