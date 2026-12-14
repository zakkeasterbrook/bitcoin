# What Hal's crash log says about block 12

**Zakk Easterbrook · December 13, 2026** · [Data](results.csv) · [Offline checks](audit.py) · [Nonce replay](replay.py)

The clearest evidence about block 12 sits in Hal Finney's crash log. His client learned about that block from a peer while its own block index held only genesis. There is also a measurable similarity between 12 and 278. The same pattern appears in miners' rewards we can associate with Hal, so it cannot identify an operator.

## The client that asked for block 12

The [January 10 log](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/hal-debug.log) records height 0, one key, an empty wallet and generation disabled at three starts. In the surviving inventory exchange the prefix **0000000027c2** occurs as a new block, a queued request and an outgoing request. Double hashing header 12 gives that prefix. All 49 prefixes match heights 1–49 in order at each stage. The [earlier log reconstruction](../../archives/finney-101/) documents the parsing and the limits of the surviving bytes.

Block 12's header reads January 9 at 04:21:28 UTC, **44 hours, 39 minutes and 26 seconds** before block 78, Hal's earliest visible reward. This establishes chain order and what the recorded installation knew. It cannot exclude another installation, deleted data or a different wallet. A peer forwarding inventory need not have mined a block.

## Dustin’s rejected blocks and the 100 BTC self-transfer

In a [January 12, 2009 email](https://bitcoin-institute.pages.dev/entries/threads/correspondence/dustin-trammell/), sent at **05:14:04 UTC** (January 11 in Central time), Dustin reported two generated entries with zero credit. The report came after the recorded header time of Hal’s block 78.

In a [January 13, 2009 email (UTC)](https://bitcoin-institute.pages.dev/entries/correspondence/dustin-trammell/2009-01-13-trammell-to-satoshi-upgrade-issues/), Dustin Trammell said four wallet entries showed *Generated (not accepted)* after he upgraded to v0.1.3. The archived January source, `ui.cpp:466–475`, distinguishes a zero-credit generation entry in the main chain from one the client cannot find in its main chain. The former displays a maturity countdown. The latter gets the *not accepted* label. This comparison uses the surviving January source as a reference for the label. In his [January 13 reply](https://bitcoin-institute.pages.dev/entries/correspondence/dustin-trammell/2009-01-13-satoshi-to-trammell-send-coins/), Satoshi attributed the rejection to a blocked communications thread. He explained that the client could neither broadcast blocks it found nor receive subsequent updates and said v0.1.3 fixed the bug. The correspondence supplies the developer’s diagnosis. It gives no block hashes or discovery times for the four entries.

A separate on-chain check shows that the rewards from heights **357** and **509** were spent as the two inputs of [transaction `6f7cf958…6168516` in block 728](https://mempool.space/tx/6f7cf9580f1c2dfb3c4d5d043cdbb128c640e3f20161245aa7372e9666168516). The inputs reference output zero of these coinbase transactions:

| Reward height | Coinbase transaction ID |
|---:|---|
| 357 | `2db69558056d0132d9848851fd20329be9cd590fa5ae2b3c55f58931f42e27f7` |
| 509 | `ff3dc8b461305acc5900d31602f2dafebfc406e5b050b14a352294f0965e0bf6` |

In a [January 18 email](https://bitcoin-institute.pages.dev/entries/threads/correspondence/dustin-trammell/), Dustin said he sent **100 BTC from his work wallet to his home wallet** and reported the receiving address as `12higDjoCCNXSA95xZMWUdPvXNmkAduhWv`. The linked transaction’s sole output pays exactly **100 BTC** to that address. The amount and destination match support Dustin’s account of controlling these rewards at spending time. Satoshi explained that the name shown by the wallet was drawn from the local address book. That label provides no independent evidence about the sender or miner.

The original miner, any connection between the two rewards and the four rejected entries, and the operator of the peer in Finney’s log remain unidentified. Dustin’s first mining time is still open.

## A new cross-check on the wallet image

The [later wallet screenshot](https://1stbitcoinminer.com/img/25_Hals_Wallet_Forbes.png) shows 12 mined credits of 50 BTC and one 10 BTC receipt. The [transcription](../four-rewards/visible.csv) uses date, minute and address fragments. All 12 mined minutes match in Pacific standard time. The raw header and centered median give the same minute in all 12 cases. The receipt shows 19:24 PST, while block 170 is stamped 19:30:25. A receipt can precede confirmation. There are no numeric confirmation depths to recover a unique viewing height from this image.

[Block 2518](https://mempool.space/tx/2ccc3f59d28c709770a8bc478b112e10feda4bf55197c2e48deaa0eb6bca0311) connects four visible rewards in one transaction. Its 20 signatures authorize spending these 50 BTC rewards together.

| Evidence | Heights |
|---|---|
| Image and signed spend | **419, 528, 651, 685** |
| Image only in this comparison | 78, 235, 361, 372, 413, 490, 567, 707 |
| Other inputs to that spend | 752, 803, 819, 842, 869, 966, 1042, 1063, 1153, 1195, 1233, 1316, 1376, 1471, 1525, 1614 |

That makes **28 distinct rewards**. A common signer or wallet is a reasonable inference for the 16 extra inputs. Joint signing or prior key transfers remain possible. The signatures authenticate spending authority, not the original miner. The 1,000 BTC output moved intact in [3510](https://mempool.space/tx/92f55c2c0b8317eafad83c73487fbeceb8279d0eb57e398763298e6cc983b356) and again in [100751](https://mempool.space/tx/82621223fccb83122edda411f941c729929507a21bed320d1a9af6caa12dc159). The last hop is an explorer observation. These transfers do not identify the recipient.

## Hal's maturity clue has two readings

In the [email quoted by Satoshi](https://bitcoin-institute.pages.dev/entries/correspondence/hal-finney/2009-01-12-satoshi-to-finney-incoming-connections/), Hal reported a reward from the previous day close to maturity. Only Satoshi's reply has a preserved time. Using PST and the [120-confirmation rule](../four-rewards/wallet.txt) gives two plausible readings.

* If Hal wrote Sunday night after the 0.1.3 message at 21:31 PST, Saturday's block 78 fits. From tip 179 through 192 it had 18 down to five blocks left. It matured at 197, Monday at 01:08 PST.
* If he wrote Monday morning, Sunday blocks 127 and 131 fit the day. At tip 232 shortly before the 08:41 PST reply, they still needed 14 and 18 blocks. Neither is visible between the displayed 78 and 170 entries. No evidence requires a hidden reward to explain the email.

The quoted message lacks an exact sending time. Header times are estimates of network chronology. The first reading explains the visible data without adding another key.

## The Satoshi side

Satoshi's [January 13 email](https://bitcoin-institute.pages.dev/entries/threads/correspondence/hal-finney/) mentions 375 blocks in the status bar. The [release source](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/bitcoin-0.1.0.tgz) in bitcoin/src/ui.cpp line 774 adds one to nBestHeight. With that display, **375 means tip 374**, which covers 278. Network progress says nothing about which rewards the wallet controlled.

The available payment evidence gives a partial spend history.

| Payment | Funding evidence |
|---|---|
| [Finney, 170](../four-rewards/) | Reward 9. The same key receives 40 BTC change. Further spends at 181, 182, 183 and 248 leave 18 BTC. |
| [Trammell, 524](https://blog.dustintrammell.com/block-286-and-satoshis-coins/) | Reward 286. The same key receives 25 BTC change. |
| [Bohm, 2616 and 2915](../bohm-return/) | Rewards 2485 and 2459 fund 100 BTC. Output 0 of 2754 funds the later 19.01 BTC reply. |
| [Hearn, 11408](https://bitcoin-takeover.com/satoshi/email-hearn-t1-5/) | The earlier panel records a 32.51 BTC return and a separate 50 BTC from 5326. This row is outside the four-reward reference set. |

The address beginning 1NSwy supplied to Hal matches none of the reward keys tested in the two samples or at 12 and 278. The four directly checked funding rewards are payment references. Satoshi could have received keys or funds and used multiple wallets. His January change also fails the [February availability test](../bohm-return/).

## How 12 and 278 compare

For both blocks, the surrounding mining counters advance by just one across a two-height gap. The middle counter differs from both. The surrounding nonce low bytes lie inside [Lerner's ranges](https://bitslog.com/2019/04/16/the-return-of-the-deniers-and-the-revenge-of-patoshi/) of 0–9 and 19–58 while the middle byte falls outside.

| Middle height | Counters before, at, after | Nonce low bytes | Conditional lower bound, trials/s |
|---|---|---|---:|
| 12 | 59, 12, 60 | 23, 63, 55 | 314,890 |
| 210 | 90, 18, 91 | 23, 122, 8 | 76,790 |
| 278 | 7, 48, 8 | 43, 209, 28 | 259,626 |

Among centers 2–278, six match the counter rule and three also match the byte rule. Through 707 the combined count reaches 13. Through 1614 it reaches 26, including **372, 419, 707 and 1233** in the Finney sample.

The timing calculation deliberately omits the middle timestamp. Under the January upward search, set work to the larger of zero and floor(nonce / 262144) × 262144 − 1. Divide by the time from parent to child plus one second. This grants the middle miner the entire interval. It assumes forward construction, no nonce jump and comparable surrounding clocks. See [assumptions](../four-rewards/methods.md). These are lower bounds, **not measured speeds or hardware limits**. A fast miner can produce a small bound.

The highest bound of the 28 Finney-linked rewards is 162,253 at 528. The lowest of the four payment rewards is 921,476 at 286. Among the three early matches, 12 and 278 fall between those sample endpoints. Extending the search through 1614 adds 334, 541, 915, 1227 and 1289. These exploratory filters were chosen after seeing the data. The match is nonunique and cannot support an identity probability.

A stronger negative result follows from the counters themselves. Between 12 and 278 the height increases by 266 but the counter only increases by 36. A single invocation of the archived worker would have had to skip building on at least **230 intervening parent heights**. This rules out one invocation building on every height. Restarts, missing work and separate machines all remain possible.

The [fixed-time scan](lower.txt) found no earlier valid numerical nonce for 12, 210, 278, 334 or 541. The real client refreshed time, so this test does not recover its full work history.

## Reproduction

From the repository root, use Python 3.9+, cryptography and a C++17 compiler. The optional nonce replay uses little-endian Linux, GCC, OpenMP and OpenSSL development headers.

```sh
python3 chain-analysis/finney-crosscheck/audit.py
python3 chain-analysis/finney-crosscheck/replay.py
```

The first command also runs the previous Bohm script. It checks the 20 signatures in 2518, the next spend, the four Satoshi payment inputs, selected reward commitments, log prefixes and the results table. The wider scan uses the [repository counter series](../extranonce-1039/data/coinbase.csv.gz). For raw source checks see [Finney's correspondence PDF](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/finneynakamotoemails.pdf) and the [payment index](https://github.com/satoshi-onchain/satoshi-onchain/blob/214689afd374ea77e2ff4b2613a23efd1c95e4cb/first_year_payments.csv). The raw transactions came from mempool.space. No claim of first publication or recovery of a private wallet.
