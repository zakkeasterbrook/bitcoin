"""Offline proof of the information in two early Bitcoin reward choices.

Python 3.9+. No private wallet or network access. Restricted to the short
legacy transactions and 50 BTC coinbases in the specified historical sample.
"""
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / 'datasets' / 'first500.zip'
TARGETS = (12, 64, 127, 131)
BTC = 100_000_000
if not __debug__:
    raise RuntimeError('Run with assertions enabled')


def digest(data):
    return sha256(sha256(data).digest()).digest()


def number(data):
    return int.from_bytes(data, 'little')


def split_transactions(raw):
    """Parse the one-byte lengths in these particular pre-SegWit blocks."""
    pos = 80

    def take(size):
        nonlocal pos
        item = raw[pos:pos + size]
        assert len(item) == size
        pos += size
        return item

    def count():
        n = take(1)[0]
        assert n < 253
        return n

    for _ in range(count()):
        start = pos
        assert number(take(4)) == 1
        inputs = []
        for _ in range(count()):
            inputs.append((take(32), number(take(4))))
            take(count())
            take(4)
        outputs = [(number(take(8)), take(count())) for _ in range(count())]
        assert number(take(4)) == 0
        yield digest(raw[start:pos]), inputs, outputs
    assert pos == len(raw)


def blocks():
    headers = (HERE / 'headers.bin').read_bytes()
    with ZipFile(ARCHIVE) as archive:
        for h in range(501):
            yield bytes.fromhex(archive.read(f'raw/{h:06}.hex').decode())
    payment = bytes.fromhex((HERE / '524payment.hex').read_text())
    for h, row in enumerate(csv.reader((HERE / '501-524.csv').read_text().splitlines()), 501):
        assert h == int(row[0])
        yield (headers[h*80:h*80+80] + bytes([1 + (h == 524)]) +
               bytes.fromhex(row[1]) + (payment if h == 524 else b''))


def ledger():
    rewards, spent, transactions, outputs = {}, {}, {}, {}
    previous = bytes(32)
    for height, raw in enumerate(blocks()):
        header = raw[:80]
        assert header[4:36] == previous and number(header[72:76]) == 0x1d00ffff
        previous = digest(header)
        assert number(previous) <= 65535 << 208
        rows = list(split_transactions(raw))
        assert len(rows) in (1, 2)
        hashes = [row[0] for row in rows]
        root = hashes[0] if len(rows) == 1 else digest(b''.join(hashes))
        assert root == header[36:68]
        for index, (txid, inputs, outs) in enumerate(rows):
            if index == 0:
                assert inputs == [(bytes(32), 0xffffffff)]
                assert len(outs) == 1 and outs[0][0] == 50 * BTC
                rewards[height] = txid
            else:
                assert sum(outputs[ref][0] for ref in inputs) == sum(v for v, _ in outs)
                for ref in inputs:
                    assert ref not in spent
                    spent[ref] = height
                transactions[height] = (txid, inputs, outs)
            for j, out in enumerate(outs):
                assert (txid, j) not in outputs
                outputs[txid, j] = out
    assert height == 524 and previous[::-1].hex() == (
        '00000000309014d78fc7440362c8ae0599e79557fe7bd0c94172dbc8c050ba5e')
    for h, source, amount in [(170, 9, 10), (524, 286, 25)]:
        _, inputs, outs = transactions[h]
        assert inputs == [(rewards[source], 0)]
        assert [v for v, _ in outs] == [amount * BTC, (50-amount) * BTC]
        assert outs[1][1] == outputs[rewards[source], 0][1]
    # Zero-based height 0 is excluded from the available reward universe.
    return rewards, {h: spent[key, 0] for h, key in rewards.items() if (key, 0) in spent}


def audit():
    rewards, spent = ledger()
    assert spent == {9: 170, 360: 496, 286: 524}

    def eligible(tip, depth=120):
        return sorted((h for h in range(1, tip-depth+2) if spent.get(h, 525) > tip),
                      key=lambda h: number(rewards[h]))

    # A transaction's inclusion height is an upper bound on construction time.
    # Test every possible prior tip satisfying maturity of its observed input.
    for selected, payment, ahead in [(9, 170, []), (286, 524, [278])]:
        for tip in range(selected+119, payment):
            order = eligible(tip)
            assert order[:order.index(selected)] == ahead
        print(f'Payment {payment}: tips {selected+119}–{payment-1}, '
              f'{len(order)} available at last tip, ahead of {selected}: {ahead}')

    order = eligible(523)
    assert len(order) == 402 and order[:2] == [278, 286]
    # Also check the outcome under the shorter protocol maturity convention.
    for h, payment, ahead in [(9, 170, []), (286, 524, [278])]:
        order100 = eligible(payment-1, 100)
        assert order100[:order100.index(h)] == ahead
    free = set(order[2:])
    assert len(free) == 400 and set(TARGETS) <= free
    print('Ranks at tip 523:', {h: order.index(h)+1 for h in TARGETS})
    # Exhaustive comparison on the four bits, first alone, then with every
    # non-target free position populated. Intermediate choices are monotone.
    cases = 0
    for size in range(5):
        for group in combinations(TARGETS, size):
            for other in [set(), free.difference(TARGETS)]:
                pool = {286, *group} | other
                assert min(pool, key=lambda h: number(rewards[h])) == 286
                assert min(pool | {278}, key=lambda h: number(rewards[h])) == 278
            cases += 1
    print(f'{cases} four-reward cases, each with 2^{len(free)-4} subsets of other rewards.')
    print('Total subsets compatible with the second tie-break at tip 523: 2^400.')
    return order


if __name__ == '__main__':
    audit()
