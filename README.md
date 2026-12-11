# bitcoin

Personal Bitcoin work, experiments, historical archives and technical notes.

I mine Bitcoin, operate my own full node and work directly with blockchain data. Interests include SHA-256, cryptography, early implementations, mining and protocol design.

## Work

- [Papers and technical notes](papers/README.md)
- [Original artifact index](archives/originals/README.md)
- [Timeline](TIMELINE.md)
- [Historical archives](archives/README.md)
  - [Whitepaper comparison](archives/whitepaper-comparison.md)
  - [Timestamp audit](archives/timestamp-audit.md)
  - [Pre-release source audit](archives/source-code-audit.md)
- [Blockchain analysis](chain-analysis/README.md)
  - [Patoshi timing audit](chain-analysis/patoshi-timing.md)
  - [NewLibertyStandard](chain-analysis/new-liberty-standard.md)
- [Protocol experiments](protocols/README.md)
- [Node and mining](node/README.md)
- [Verification tools](tools/README.md)

## Run

```sh
python3 tools/merkle.py
python3 tools/sha256_header.py
python3 tools/timestamp_audit.py
python3 tools/extranonce.py
```

These examples verify the genesis Merkle root, header hash and proof of work, and arithmetic of the recorded timestamp discrepancies. They do not independently recover every historical input. Historical observations, hypotheses and protocol drafts are distinguished from verified results. Original draft dates are not publication dates. Some analysis and code were prepared with AI assistance.

— Zakk Easterbrook
