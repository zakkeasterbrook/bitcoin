# Verification tools

[merkle.py](merkle.py) demonstrates Bitcoin's Merkle root algorithm, including the single-transaction genesis block case. A single leaf is returned unchanged; duplication applies only to odd-sized levels with more than one leaf. This corrects the premise of the June 2, 2025 Invalid Root draft.

Run `python3 tools/merkle.py`.
