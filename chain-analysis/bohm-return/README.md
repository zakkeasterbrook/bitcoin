# The extra hundredth that tests block 12

**Zakk Easterbrook · December 13, 2026**

The [January tests](../four-rewards/) could not distinguish any of the 16 combinations of rewards 12, 64, 127 and 131. A payment on February 3 can. **Only four combinations reproduce the observed choice under the original selector.** They are the empty set, 64 alone, 131 alone and both 64 and 131. Adding block 278 rules out all four.

This constrains what the paying wallet could spend at that moment. A control using Satoshi's own January change shows why we cannot turn the result into a miner identification.

## The round trip

In the [correspondence with Nicholas Bohm](https://bitcoin-institute.pages.dev/entries/threads/correspondence/nicholas-bohm/), Satoshi gave Bohm the address `1GtkM4wviwohP192tec9g83hd9X5qtbk9j` and promised an extra 0.01 BTC in return. Bohm acknowledged 19.01 BTC at 23:04 UTC. See also [Bohm's witness statement](https://bitcoindefense.org/assets/documents/Witness-Statement-of-Nicholas-Bohm.pdf) for the initial 100 BTC.

| Block | What the transactions establish |
|---|---|
| [2616](https://mempool.space/tx/7d73200eac9b66ea105fe63378c69f5d68663f925297117ed178deaddb6fc3d5) | 100 BTC to Bohm's address, funded by rewards 2485 and 2459 |
| [2754](https://mempool.space/tx/4b96658d39f7fd4241442e6dc9877c8ee0fe0d82477e6014e1681d1efe052c8d) | Reward 688 moved intact to a new destination. The sender's identity is open. |
| [2914](https://mempool.space/tx/d85a3b216f8d8fb27c83d340649966e0b1ae3124bcd8373ffb6284dd775c49e8) | 19 BTC to the exact address Satoshi supplied, funded by reward 1285 |
| [2915](https://mempool.space/tx/66ac54c1a3196e839c32c7700fbd91ee37b1ed4a53332e491bf5ddcd3901d0b1) | The 50 BTC from 2754 paid 19.01 BTC to the same script as 2616 and 30.99 BTC back to the input key |

The extra hundredth matters. The incoming 19 could not cover the reply alone. The 50 BTC input had already moved once. Using the mining transaction's ID (`003080…`) would hide the finding. The wallet sorted the transaction that actually held the coin (`4b9665…`).

## Which 50 BTC coin wins?

The [archived selector](../four-rewards/select.inc) traverses transactions in ascending displayed ID order and keeps the first among equally good larger credits. Assume ordinary automatic selection, a zero fee, final transactions, positive spendable credit and only the indicated outputs owned. Each candidate was mature by February. Any exact match or better subset could also defeat the observed 50. Additional credits cannot rescue this specific 50 if an earlier eligible 50 already beats it.

| Source | ID prefix | Would displace the February input? |
|---|---|---|
| 278 | 004ed5 | Yes |
| 127 | 0a4820 | Yes |
| 12 | 3b96bb | Yes |
| 2754 output 0 | 4b9665 | Observed |
| 131 | 9a9699 | No |
| 64 | ebdb83 | No |

[Block 278](https://mempool.space/tx/004ed5d4e3dbb1100299798bac8be35aad6e67035b227fd913e963f4e08c7da4) has a single 50 BTC reward and no outgoing spend at review. It also beats 286 in January. The two tests share the same ordering, so do not multiply them as independent probabilities. The 2020 [BitcoinTalk discussion](https://bitcointalk.org/index.php?topic=5271612.0) already flagged 278. Its mining counter is 48, up ten across eleven heights from 267. A continuous counter advancing at least once per height cannot fit both without skipping work on at least one height. There is no evidence here that the two counters had to be continuous.

## A control that breaks the ownership inference

[Dustin Trammell documented the January payment](https://blog.dustintrammell.com/block-286-and-satoshis-coins/). Its [25 BTC change](https://mempool.space/api/tx/d71fd2f64c0b34465b7518d240c00e83f6a5b10138a7079d1252858fe7e6b577/outspend/1) went back to exactly the block 286 key and remained unspent at review. That 25 **always beats 50** for 19.01 under these rules. Even a known Satoshi-linked coin fails the February availability test.

There is a second conditional check. With only the incoming 19 and the 50 available, the client chooses 50. Add the [18 BTC left from block 9](https://mempool.space/api/tx/828ef3b079f9c23829c56fe86e85b4a69d9e06e5b54ea597eef5fb3ffef509fe/outspend/1) and it selects 37. This example assumes both smaller credits were available when the reply was built. Confirmation order alone cannot establish that.

Different wallets, an unavailable key, local wallet state or different software could explain the result. The record does not identify a second machine, another miner before Hal Finney, or the owner of block 12. Four of sixteen is a count of compatible cases, never a probability of ownership.

## Coverage and replication

[Fourteen transactions](panel.csv) cover the eight spends behind the 19 suggested rewards in the linked forum discussion, four spends of block 9 change, Bohm's return and the [32.51 BTC Hearn return](https://bitcoin-takeover.com/satoshi/email-hearn-t1-5/). There is no authoritative complete list of Satoshi payments. The three 2010 rows are speculative. A payment to a Satoshi-linked key does not establish who mined its input.

| Payment height | Result for the five candidates |
|---|---|
| 170, 524 | None, then 278 only. Immature candidates are ignored. |
| 181, 182, 183, 248 | Smaller change inputs win |
| 2616, 56173, 56180 | Multiple inputs, stochastic subset selection. Value check only. |
| 2754, 69714 | No displacement under the January rules |
| 2915 | 12, 127 and 278 displace |
| 11408 twice | Exact 32.51 return and a 50 from 5326. Neither changes. |

All twelve reward IDs in the two speculative multi-input 2010 rows end in ff and each group is ordered by reversed bytes. This descriptive observation cannot authenticate a sender.

Run from the repository root with Python 3.9+, cryptography and a C++17 compiler.

```sh
python3 chain-analysis/bohm-return/check.py
```

The check verifies header linkage and proof of work through 29097, selected Merkle commitments, five February input signatures, and January change scripts. It runs 352 wallet cases (11 single-input rows × 32 masks, with some masks identical before maturity) and three controls. The C++ fixture passes spendable credits to the original function. It does not simulate wallet synchronization. The block heights in the CSV denote rewards unless an output index follows a colon.

Data sources include the repository archives, [first-year index](https://github.com/satoshi-onchain/satoshi-onchain/blob/214689afd374ea77e2ff4b2613a23efd1c95e4cb/first_year_payments.csv) and mempool.space transaction and outspend records. The two April transaction IDs are checked against the header, their input details are transcribed. Later spend links and live unspent status are explorer observations outside the offline proof. For independent checking use Bitcoin Core with transaction indexing and pass each ID to `getrawtransaction` with verbosity 1. No priority claim.
