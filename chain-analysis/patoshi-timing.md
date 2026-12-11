# Patoshi timing audit

Blocks 264 and 265 have header timestamps 71 seconds apart. The mining-analysis script linked from Jameson Lopp’s 2022 article *Was Satoshi a Greedy Miner?* reported 630 seconds. The subtraction started one block too early.

I ran three versions of the test against the same 50,000 headers and 21,953 labeled heights. First I ran the published calculation. Then I fixed the timestamp assignment. Finally I implemented the sequence rule as described in the article. That last change also affects which blocks qualify.

| Calculation | Qualifying events | Gaps under 300 seconds, including negative gaps |
|---|---:|---:|
| Published script | 1,881 | 5 |
| Timestamp assignment fixed | 400 | 144 |
| Sequence rule as written | 754 | 276 |

The [offline package](../datasets/patoshi-timing.zip) contains the headers, labels, Python code and expected CSVs. Unzip it and run `python3 reproduce.py`. It checks the header links, proof of work, median time past and 24 difficulty adjustments, then compares every result row with the saved PHP output.

The original dependency lockfile was unavailable. The October 2026 audit used PHP 8.3.6 for the comparison. All three versions take the miner labels as given, so the counts leave the question of identity open. [Full audit and release](https://github.com/zakkeasterbrook/-patoshi-timing-audit)
