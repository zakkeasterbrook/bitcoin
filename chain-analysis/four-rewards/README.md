# What two early Bitcoin payments can tell us about four rewards

**Zakk Easterbrook · December 13, 2026**

I wanted to know whether the rewards from blocks **12, 64, 127 and 131** could have been in the wallet that paid Hal Finney and Dustin Trammell. So I added them to a test wallet, one combination at a time, and ran the January client's coin selector.

**All 16 combinations produce the same two input choices.** Even a wallet containing all four rewards produces the same choices as a wallet containing none of them. The test does pick up a different reward, block 278.

## One reward out of 401

The January client went through its wallet in transaction ID order. If it chose one 50 BTC reward and encountered another one of equal value, it kept the first. That leaves a clue about what else the wallet could have spent.

| Payment | Prior tip | Mature, unspent rewards | Reward spent | Competitors that would win instead |
|---|---:|---:|---:|---|
| [10 BTC to Hal Finney](https://mempool.space/tx/f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16) | 169 | 50 | 9 | None of 49 |
| [25 BTC to Dustin Trammell](https://blog.dustintrammell.com/block-286-and-satoshis-coins/) | 523 | 402 | 286 | Only 278 out of 401 |

**The result holds even if the payments were prepared earlier.** I checked every possible chain tip from 128 through 169 for the first payment and 405 through 523 for the second, starting when each input passed the reference wallet's 120-confirmation rule.

At height 523, rewards 1 through 404 were mature under that rule. Two had already been spent, 9 and 360. In the remaining set, 278 sorts first and 286 second. The client could choose 286 only if 278 was unavailable to that selection. The other 400 entries could each be present or absent without changing the tie-break.

That leaves **2⁴⁰⁰ compatible subsets of mature reward outputs**, including 2³⁹⁶ for each of the 16 combinations of interest. This counts possible inputs to the tie-break under fixed assumptions. It assigns no probability to any wallet. An unavailable reward might belong to another wallet on the same computer.

| Reward | Rank among 402 at tip 523 | ExtraNonce | Valid nonces at the recorded timestamp |
|---|---:|---:|---:|
| 12 | 104 | 12 | 1 |
| 64 | 370 | 6 | 2 |
| 127 | 20 | 6 | 2 |
| 131 | 246 | 10 | 3 |

## What the mining data adds

The counters require **at least three worker invocations** if all four followed the reference code. A single worker cannot go from 12 down to 6, or win twice on distinct parents with 6. One computer can restart. The final pair, 127 and 131, fits a single uninterrupted counter.

Across 17,179,869,184 nonce trials, all four recorded winners were the lowest valid numerical answers for their fixed headers. At 131, reading the four nonce bytes in the opposite order would put another valid solution first. These results constrain search models. They cannot tell us who ran the program. The [full analysis](methods.md) covers clock assumptions, the wallet screenshot, alternative solutions and controls for coincidental timing matches.

## Reproduce from the repository root

~~~sh
python3 chain-analysis/four-rewards/proof.py
python3 chain-analysis/four-rewards/replay.py
python3 chain-analysis/four-rewards/joint.py
~~~

The first command uses only Python 3.9+ and the repository's [first 500 blocks archive](../../datasets/first500.zip) plus [reconstructed coinbases](501-524.csv) and the [payment bytes](524payment.hex). It parses blocks 0–524, checks their links, targets, Merkle roots, input references and amounts, then ranks the unspent rewards. It does not implement full consensus or verify signatures.

The second compiles the [archived SelectCoins body](select.inc) with a [C++17 fixture](replay.cpp) using g++. The fixture supplies final, mature, unspent 50 BTC rewards and tests all 450 individual competitors plus the subsets and control. The third runs the [timing and hash analysis](joint.py), regenerating the [wallet cases](wallet-cases.csv), [reward audit](audit.csv) and [nonce solutions](solutions.csv). It checks the listed hits. The [full C replay](methods.md#reproduction) independently checks that no solutions were missed.

## Scope and prior work

A [2020 BitcoinTalk analysis](https://bitcointalk.org/index.php?topic=5271612.0) already identified 278 ahead of 286. The contribution here is a reproducible count under the wallet's maturity rule, the test across all possible construction tips, and the four-reward counterfactual with a compiled control. No priority claim is made.

The [archived January code](selection.txt) uses 100 plus 20 confirmations for wallet availability. A 100-confirmation comparison at the two prior tips changes the eligible counts but leaves the same competitors ahead. These results assume the archived selection rule and ordinary forward spending. The historical wallet files and exact running binaries are unknown. Different policies or private wallet state could change the inference. Even under the reference rule, the two payments cannot separate a second machine run by Satoshi from an independent early participant.
