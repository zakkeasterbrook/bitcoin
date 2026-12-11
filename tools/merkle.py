from hashlib import sha256


def hash256(data):
    return sha256(sha256(data).digest()).digest()


def merkle_root(txids):
    level = [bytes.fromhex(txid)[::-1] for txid in txids]
    if not level or any(len(h) != 32 for h in level):
        raise ValueError('Expected nonempty list of 32-byte transaction IDs')
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hash256(level[i] + level[i+1]) for i in range(0, len(level), 2)]
    return level[0][::-1].hex()


if __name__ == '__main__':
    genesis = '4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b'
    assert merkle_root([genesis]) == genesis
    print(merkle_root([genesis]))
