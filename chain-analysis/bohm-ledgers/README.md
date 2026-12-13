# Two sides of the 19 BTC exchange

**Zakk Easterbrook · December 13, 2026**

Block **12** would have changed Satoshi's 19.01 BTC reply under the original wallet rules. It would have left Nicholas Bohm's 19 BTC payment unchanged. Block **278** would have changed both, as well as the earlier payment to Dustin Trammell. The useful new comparison is the sender's side of the exchange.

## Recovering a wallet view from an email

In the [February 3 correspondence](https://bitcoin-institute.pages.dev/entries/threads/correspondence/nicholas-bohm/), Bohm described a generated reward dated February 2 at 19:23, with depth 97 and 23 blocks left before maturity. The time matches **block 2760**. Depth counts the reward itself, so the implied chain tip is 2760 + 97 − 1 = **2856**. The 23 remaining blocks agree with the client's 120-confirmation rule. That last number follows from the depth and is not independent evidence.

| UTC | Record |
|---|---|
| Feb 2, 19:23:56 | Block 2760 |
| Feb 3, 11:42:21 | Block 2856, implied tip of the wallet view |
| 11:52:44 | Block 2857 |
| 11:55 | Bohm's email |
| 16:17:53 | Block 2879, when 2760 reaches depth 120 |
| 22:51 | Bohm reports sending |
| 22:55:58 | [2914](https://mempool.space/tx/d85a3b216f8d8fb27c83d340649966e0b1ae3124bcd8373ffb6284dd775c49e8) spends the January 21 reward from **1285** to pay 19 BTC |
| 23:04:52 | [2915](https://mempool.space/tx/66ac54c1a3196e839c32c7700fbd91ee37b1ed4a53332e491bf5ddcd3901d0b1) pays back 19.01 BTC from the output created at 2754 |

Block header times are miner supplied. The implied view predates the email by roughly 13 minutes on those clocks. A block can reach a wallet later than its header time. The single February minute is a candidate match, weaker than the later groups. The address, amount and acknowledgement evidence for the exchange is in the [signature study](../bohm-return/).

## Checking the clock against 69 later entries

The [January client](../four-rewards/methods.md) could display the median of eleven block times centered on the reward. See CWalletTx::GetTxTime in main.cpp and CBlockIndex::GetMedianTime in main.h. For rows deeper than five blocks this rule can produce a different minute from the block header. I converted the wallet minutes using UK civil time, then searched heights 0–20,000. Each matching height plus its displayed depth minus one votes for a chain tip. No email sending time was used to select a tip.

| Email | Inferred tip | Median matches | Header matches at same tip | Next best median count |
|---|---:|---:|---:|---:|
| Feb 3 | 2,856 | 1/1 | 1/1 | 0 |
| May 17 | 14,777 | 1/1 | 1/1 | 0 |
| May 20 | 15,138 | 18/18 | 17/18 | 2 |
| June 2 | 16,352 | 51/51 | 44/51 | 4 |

The May 20 and June 2 lists repeat ten rewards. Each repeated depth increases by exactly **1,214**, the difference between the inferred tips. The two lists contain 59 distinct rewards. Including the February row and May 17 fee row brings the total to **61 distinct generated entries**.

Two checks use data outside the time fit.

- The May 17 entry reports 50.10 BTC. The reconstructed coinbase at **14047** pays exactly that amount.
- The June 2 list also contains a 0.01 BTC receipt at depth 127. Omitting that row from the fit predicts **16226**. The block contains [one ordinary transaction](https://mempool.space/tx/5f5f50aa278cd47cd610f772be7b22ac89715e1b54b05244df8a489bf67f6d4c) with a 0.01 BTC output. Its sender remains unidentified. The offline check verifies its ID, not its value.

Adding the actual funding reward 1285 gives 62 candidate reward heights. None occur in the [145-signature set](../extranonce-1039/data/signatures.csv). That checks shared heights only. Distinct keys can have the same owner.

## A controlled test of both payments

I fixed the pool at the [401 competing mature rewards from tip 523](../four-rewards/) and added one 50 BTC credit at a time. This keeps the population identical across the three tests. It does not assume those rewards all remained spendable. Each run also has one baseline case.

| Payment | Baseline credits in BTC | Displacements out of 401 | Among 12, 64, 127, 131 and 278 |
|---|---|---:|---|
| Trammell, 25 | 50 from 286 | 1 | 278 |
| Bohm sends 19 | 50 each from 1285 and 2760, 100 from 2616 | 3 | 278 |
| Satoshi replies 19.01 | 50 from 2754, incoming 19 from 2914 | 131 | 12, 127, 278 |

Bohm's three displacements are **162, 163 and 278**. His actual input ID starts with `0346da`, ahead of the reconstructed 2760 credit at `c142a7`. Removing 2760 and the 100 BTC credit would leave the same winner. The cross-check is compatible with the wallet entry but cannot authenticate it.

The three lists are nested because all apply the same ascending transaction ID rule. The January result alone already fixes the only possible three-way intersection. No combined probability follows. Assumptions include the archived automatic selector, zero fees, final available credits and the specified wallet contents. The known change control in the [February analysis](../bohm-return/) shows how a coin linked to Satoshi can also be unavailable. These observations cannot resolve who operated the miner at height 12 or establish a participant before Hal Finney.

## Reproduce

Run from the repository root with Python 3.9+, cryptography and a C++17 compiler.

```sh
python3 chain-analysis/bohm-return/check.py
python3 chain-analysis/bohm-ledgers/reconstruct.py
```

[Observations](observations.csv) are numerical transcriptions of the four dated emails in the linked thread, excluding rejected blocks. [Coinbase data](commitments.csv) are reconstructed from public chain fields with sibling transaction IDs for the two nonempty blocks. The script verifies those commitments against linked proof-of-work headers, compares the two clock models, checks the height intersection and runs the original selector via the existing fixture. Signatures establish key control for the actual spends. No signature accompanies the emailed wallet rows. No priority claim.
