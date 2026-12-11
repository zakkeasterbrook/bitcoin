# Audit datasets

| Files | Contents |
|---|---|
| [First 500 blocks](first500.zip) | Raw blocks 0–499 plus block 500 and a Python verification script. |
| [Historical blocks](historical-blocks.zip) | 655 blocks and checks for reward-spend and overlap analysis. |
| [Patoshi timing](patoshi-timing.zip) | Headers 0–49,999, fixed labels, expected CSVs and offline Python reproduction. Extract into an empty directory and run `python3 reproduce.py` there. |
| [Exchange records](exchange/) | Published balances, matching outputs and historical proof records. A balance match by itself cannot identify a customer. |
| [2020 signed message](2020-signatures/) | Message text and tabulated signatures and reward spends. Key control and personal identity are separate questions. |

Run `sha256sum -c SHA256SUMS` in the repository root to check the imported files.
