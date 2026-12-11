# Audit datasets

| Files | Contents |
|---|---|
| [First 500 blocks](first500.zip) | Raw blocks 0–499 plus block 500 and a Python verification script. |
| [Historical blocks](historical-blocks.zip) | 655 blocks and checks for reward-spend and overlap analysis. |
| [Patoshi timing](patoshi-timing.zip) | Headers 0–49,999, fixed labels, expected CSVs and offline Python reproduction. Extract into an empty directory and run `python3 reproduce.py` there. |
| [Exchange records](exchange/) | Published balances, matching outputs and historical proof records. A balance match by itself cannot identify a customer. |
| [2020 signed message](2020-signatures/) | Message text and tabulated signatures and reward spends. Key control and personal identity are separate questions. |

## The first 500 blocks

The [raw block packet](first500.zip) covers heights 0–499, with block 500 included as a boundary check. The verifier parses the raw transactions and looks up the outputs they spent. It checks proof of work, header links, Merkle roots, coinbase maturity, and all ten input signatures from the eight ordinary transactions. At height 496 it follows three inputs back to blocks 360, 187, and 248. Together they fund a single 61 BTC output.

From the repository root, in a Python environment with `cryptography` installed:

```sh
unzip -q datasets/first500.zip -d first500
python3 first500/verify_raw_chain.py --raw-dir first500/raw --output first500/result.json
```

## Methods and sources

The first-500 packet uses a snapshot from Mempool. The local explorer notes use my own Bitcoin Core runs. The timing study holds the published miner labels fixed. I used ChatGPT to help write some of the analysis and verification code. The input files and expected results are here so you can check the calculations yourself.

Run `sha256sum -c SHA256SUMS` in the repository root to check the imported files.
