"""Standalone proof for Bitcoin block 18,233. Python 3.9+, no downloads."""
from hashlib import sha256

HEADER = bytes.fromhex(
    "01000000a13fd9459308e1e4cdf908b29657225bf2cb71f5a7213447207a9e90"
    "00000000161ff6830be4cd944a85be6589986354c53602ac9bf8068f6a6bea91"
    "583bf540eaa0464affff001d26ee83f3"
)


def double_hash(data):
    return sha256(sha256(data).digest()).digest()


def number(data):
    return int.from_bytes(data, "little")


def interval_proof():
    if not __debug__:
        raise RuntimeError("Run without -O so that checks are enabled")
    assert len(HEADER) == 80 and number(HEADER[72:76]) == 0x1D00FFFF
    target = 0xFFFF << 208
    recorded = number(HEADER[76:])
    start = recorded & ~0x3FFFF
    hits = []
    for nonce in range(start, start + 0x40000):
        digest = double_hash(HEADER[:76] + nonce.to_bytes(4, "little"))
        if number(digest) <= target:
            hits.append((nonce, digest[::-1].hex()))
    assert [n for n, _ in hits] == [4085388670, recorded]
    assert hits[1][1] == "00000000a01fab44cb0120ce1f4ae0348ddc77411b25d407453460d58d313094"
    assert recorded - hits[0][0] == 121000
    return hits


if __name__ == "__main__":
    for nonce, block_hash in interval_proof():
        print(nonce, block_hash)
    print("Two solutions in one interval, 121,000 steps apart.")
