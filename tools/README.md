# Verification tools

[merkle.py](merkle.py) demonstrates Bitcoin's Merkle root algorithm, including the single-transaction genesis block case. A single leaf is returned unchanged; duplication applies only to odd-sized levels with more than one leaf. This corrects the premise of the June 2, 2025 Invalid Root draft.

Run `python3 tools/merkle.py`.

## Other tools

- `sha256_header.py`: genesis header and proof-of-work verification.
- `timestamp_audit.py`: arithmetic check of recorded archive timestamps.
- `extranonce.py`: candidate counter grouping using three recorded examples.
- `file_fingerprint.py`: SHA-256 of supplied files, e.g. `python3 tools/file_fingerprint.py artifact.pdf`.

## Raw block files

`python3 tools/block_headers.py /path/to/blk00000.dat` reads unencrypted mainnet block records and prints header hashes and timestamps. It does not validate transactions or reconstruct chain order. Run `python3 -m unittest discover -s tools -p 'test_*.py'` for framing tests.

- `chainwork.py`: compact target, difficulty and per-block work.
- `coinbase.py`: direct data-push decoding for historical coinbase scripts; does not infer ownership or decode arbitrary Script.
