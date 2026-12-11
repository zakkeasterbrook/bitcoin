"""Check candidate height-minus-counter relationships; not miner attribution."""
from collections import defaultdict

def group(rows):
    groups = defaultdict(list)
    for height, counter in rows:
        groups[height-counter].append(height)
    return dict(groups)

if __name__ == '__main__':
    rows = [(30163,108),(30178,123),(30255,200)]
    assert group(rows) == {30055:[30163,30178,30255]}
    print(group(rows))
