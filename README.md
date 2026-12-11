# bitcoin

[![Verify examples](https://github.com/zakkeasterbrook/bitcoin/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/zakkeasterbrook/bitcoin/actions/workflows/verify.yml)

Personal Bitcoin work, experiments, historical archives and technical notes.

I mine Bitcoin, operate my own full node and work directly with blockchain data. Interests include SHA-256, cryptography, early implementations, mining and protocol design.

## Selected work

| Work | Scope |
|---|---|
| [Patoshi timing audit](chain-analysis/patoshi-timing.md) | Reproduction of a published timing test; 50,000 historical headers |
| [Timestamp audit](archives/timestamp-audit.md) | Nine archive records with a uniform 420-second conversion error |
| [Pre-release source audit](archives/source-code-audit.md) | Four archive fingerprints; 954-line truncation comparison |
| [Whitepaper comparison](archives/whitepaper-comparison.md) | October 2008 and March 2009 editions |
| [Early mining](chain-analysis/README.md) | Coinbase counters, reward transactions and signature evidence |
| [NewLibertyStandard](chain-analysis/new-liberty-standard.md) | Early exchange transactions and mining keys |
| [BitBucks](protocols/bitbucks.md) | April 2025 design for a physical 1,000-sat NFC note |
| [Protocol experiments](protocols/README.md) | SatScroll, BESIGN and Scroll design notes |

## Verification

Python 3.12; standard library only.

```sh
python3 tools/merkle.py
python3 tools/sha256_header.py
python3 tools/timestamp_audit.py
python3 tools/extranonce.py
python3 tools/file_fingerprint.py README.md
```

[Tool documentation](tools/README.md) · [Successful five-tool run](https://github.com/zakkeasterbrook/bitcoin/actions/runs/48814995128)

The examples verify specific calculations and recorded inputs, not every claim in the historical audits. The Git repository itself uses SHA-256 object IDs.

## Archive

[Timeline](TIMELINE.md) · [Historical sources](archives/README.md) · [Original artifact index](archives/originals/README.md) · [Papers and notes](papers/README.md) · [Node and mining](node/README.md) · [Citation](CITATION.cff) · [Security](SECURITY.md)

Download the [archival files](archives/originals/README.md), [papers](papers/README.md) and [audit datasets](datasets/README.md). Verify the imported files with `sha256sum -c SHA256SUMS` from the repository root. Historical observations, hypotheses and protocol drafts are distinguished from verified results. Draft dates are not publication dates. Some analysis and code were prepared with AI assistance.

— Zakk Easterbrook
