"""Check the archived data, replay the interval and validate both scan logs."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from proof import HEADER, double_hash, interval_proof, number

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "datasets" / "patoshi-timing.zip"


def target(header):
    bits = number(header[72:76])
    assert bits >> 24 >= 3 and not bits & 0x800000
    return (bits & 0x7FFFFF) << (8 * ((bits >> 24) - 3))


def load_headers():
    with ZipFile(ARCHIVE) as archive:
        raw = archive.read("data/headers_0_49999.bin")
    assert sha256(raw).hexdigest() == "b9e200ba15c904e05283461469d5582a9580df15ff842436576a7490454b03ec"
    headers = [raw[i:i+80] for i in range(0, len(raw), 80)]
    assert len(headers) == 50000
    previous = bytes(32)
    for header in headers:
        assert header[4:36] == previous
        previous = double_hash(header)
        assert number(previous) <= target(header) <= 0xFFFF << 208
    assert headers[18233] == HEADER
    assert headers[18234][4:36] == double_hash(HEADER)
    coinbase = bytes.fromhex((HERE / "coinbase.hex").read_text())
    assert len(coinbase) == 135 and double_hash(coinbase) == HEADER[36:68]
    return headers


def check_log(headers, path, count, exhaustive):
    lines = path.read_text().splitlines()
    assert lines.pop() == f"total {count}"
    passed = []
    for line in lines:
        kind, *fields = line.split()
        assert kind == "candidate"
        height, nonce, recorded = map(int, fields)
        assert 1 <= height < len(headers)
        header = headers[height]
        assert recorded == number(header[76:])
        if exhaustive:
            assert height == 18233
        else:
            assert max(1, recorded & ~0x3FFFF) <= nonce < recorded
        digest = double_hash(header[:76] + nonce.to_bytes(4, "little"))
        assert digest[28:] == bytes(4)
        ok = number(digest) <= target(header)
        print(path.name, height, nonce, "pass" if ok else "fails target", digest[::-1].hex())
        if ok:
            passed.append((height, nonce))
    return sorted(passed)


def verify(logs):
    hits = interval_proof()
    headers = load_headers()
    # One recorded endpoint per height acts as a positive control.
    nonces = (number(h[76:]) for h in headers[1:])
    count = sum(n - max(1, n & ~0x3FFFF) + 1 for n in nonces)
    assert count == 6546394554
    assert check_log(headers, logs / "intervals.txt", count, False) == [(18233, hits[0][0])]
    assert check_log(headers, logs / "all.txt", 2**32, True) == [(18233, n) for n, _ in hits]
    print("Header links, proof of work, coinbase, interval and saved candidate checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=Path, default=HERE)
    verify(parser.parse_args().logs)
