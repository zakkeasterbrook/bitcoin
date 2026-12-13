# Eight rewards at Bitcoin’s first difficulty increase

**Zakk Easterbrook** · December 13, 2026 · [Interactive report](Eight-Rewards.html) · [Results](audit.txt) · [Controls](controls.txt) · [2008 preview](preview/)

The closest eight of 648 documented rewards fit inside **14 blocks**, from 32,247 through 32,260. They surround Bitcoin’s first difficulty increase at 32,256. Sorting by block height alone finds this cluster. Subtract the ExtraNonce from each height and two values remain, 30,311 and 31,350. Their difference is **1,039**, the gap in the [earlier study](../extranonce-1039/).

![Eight reward counters and their later records around block 32256](eight.svg)

Download [Eight-Rewards.html](https://github.com/zakkeasterbrook/bitcoin/raw/refs/heads/main/chain-analysis/eight-rewards/Eight-Rewards.html) and open it locally to change the number of rewards or drop a record list. The calculations run offline.

## Five rewards without the March payment

Remove all 380 inputs from the March 2010 transaction. The 2020 signing keys and December 2026 spends still give five heights advancing by three blocks each. The two spends in between the three signing heights fill both gaps.

| Height | Counter | Height − counter | Evidence |
|---:|---:|---:|---|
| 32,247 | 1,936 | 30,311 | March input 176 |
| **32,248** | 898 | 31,350 | 2020 signature and [December spend](https://mempool.space/tx/c3191b1fcf95b4690a135c8e0c87031c5306fc56807f193d4664be0b8799ff36) |
| 32,249 | 899 | 31,350 | March input 107 |
| **32,251** | 1,940 | 30,311 | [December spend](https://mempool.space/tx/46429197ea6bd5a759748675ac6c1bbe4236c0dbdff40dd221e4dda3c0635bb7) |
| 32,253 | 1,942 | 30,311 | March input 215 |
| **32,254** | 904 | 31,350 | 2020 signature and [December spend](https://mempool.space/tx/73d1aafa233c4032f948226127a42e488a135e38d3b589c13d1b3d288e783896) |
| **32,257** | 907 | 31,350 | [December spend](https://mempool.space/tx/0feca03aa0ee0c3f8f7c4a3157d02bc81b2705408b59c1c3acdd8411823b28b2) |
| **32,260** | 910 | 31,350 | 2020 signature |

The 145 signing heights and 188 spending records overlap by 65, leaving 268 distinct heights. Only two equally spaced sequences of at least five heights appear in those 268 when each sequence is extended as far as possible in both directions. The other starts at 30,880 and advances by 673. Three blocks apart means spacing in the chain, not equal elapsed time.

## What survives a different test?

Across heights 1–70,000, there are 69,987 overlapping 14-block windows. Ignoring the archive, **741** contain at least eight points across two distinct counter lines of any separation. Ignoring the counters, **one** contains eight archive heights. It follows that the 1,039 result describes a cluster that already stands out by height. The two searches share evidence.

| Archive used | Heights | Shortest span for eight by height | Shortest span on two lines | Gap |
|---|---:|---:|---:|---:|
| All three lists | 648 | 14 | 14 | 1,039 |
| Omit March | 268 | 36 | 41 | 3 |
| Omit signatures | 568 | 18 | 18 | 55 |
| Omit December | 525 | 18 | 18 | 55 |

Each row takes the union of the retained lists. The original pair wins with six, seven or eight hits using all lists. With nine, a pair 55 apart wins. The second-best eight-hit span is 18 blocks in the archive search. A different test holds the gap at 1,039 and searches all 70,000 heights, yielding a 32-block runner-up.

### Keeping nearby records together

A [prior analysis of a different December sample](https://gist.github.com/ohohoreilly/67c566ea847b667aa93e946a0ee649c9) explains why treating nearby rewards as independent draws can mislead. I rotated the March membership labels together, one height at a time, keeping their circular spacing. Later memberships and actual counters stayed fixed. Each trial counts once if any linear 14-block window contains eight or more distinct selected rewards on two represented lines, with no specified gap.

| Heights included | Rotations including the original | Eight on two lines anywhere | Also straddling 32,256 |
|---|---:|---:|---:|
| 31,248–33,263 | 2,016 | 1 | 1 |
| 30,240–34,271 | 4,032 | 1 | 1 |
| 28,224–36,287 | 8,064 | 9 | 2 |

Only the original placement qualifies in the middle interval. The wider interval has other matches. Rotating labels changes their relationship to the actual counters and can change overlap with later records. The interval, threshold and archive were selected after exploration. These are sensitivity tests, not probabilities of common control. No miner identity, deliberate timing or priority claim follows.

## History and verification

[Satoshi’s February 2010 post](https://bitcointalk.org/index.php?topic=43.msg376) dates the first increase to December 30, 2009. The [first sixteen calculations](audit.txt) from header times show the easiest allowed target constrained all fifteen earlier results. At 32,256 the encoded target changed from 1d00ffff to 1d00d86a. That block itself is outside both lines. The separate [preview replay](preview/) tests a different 2008 difficulty rule using synthetic headers.

The [March payment](https://mempool.space/tx/4681ae540cf953bf69ac890af6eba3647dcd3469b5f20052723a3ec3414ec2a6) uses zero-based input indexes. The [2020 statement](https://bitcointalk.org/index.php?topic=5250960.0) is represented by its digest and signatures. The December sample ends at 978,894 and includes six comparison spends. The checks verify transaction bytes, inclusion paths and keys against supplied evidence. Full chain validation and personal attribution remain outside their scope.

Clone the whole repository. From this directory use Python 3.11+, OpenSSL and g++ or clang++ with assertions enabled. The scripts reuse the [original counter data](../extranonce-1039/data/), [50,000 headers](../../datasets/patoshi-timing.zip) and [preview archives](../../archives/originals/).

```sh
python3 -m pip install -r ../extranonce-1039/requirements.txt
bash verify.sh
```

[Audit code](audit.py) · [Controls](controls.py) · [Diagram generator](figure.py) · [Report generator](render.py) · [Checksums](SHA256SUMS)
