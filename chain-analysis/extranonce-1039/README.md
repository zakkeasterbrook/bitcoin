# The 1,039 ExtraNonce Anomaly
### An empirical study of early Bitcoin mining
**Zakk Easterbrook** · December 13, 2026 · [Data](scan.csv) · [Verification](verify.py) · [Release notes](RELEASE.md)

[Follow-up study](../eight-rewards/) · Eight rewards around Bitcoin’s first difficulty increase

Four times in ten calendar days, the mining counter rose by **1,040** and fell by **1,038** across three consecutive Bitcoin blocks. I found no other examples of this exact sequence in heights 1 through 70,000.

![Four three-block sequences of coinbase counters](windows.svg)

Download the repository and open [explore.html](explore.html) locally to filter all 2,501 qualifying windows. The chart and filters run offline.

## Where the rewards went

Three sequences contain both a reward spent in March 2010 and a different reward whose public key verifies the [2020 signed statement](https://bitcointalk.org/index.php?topic=5250960.0). Each March payment is different. Times are UTC. Input indexes start at zero.

| Original mining date | Heights | Counters | March input, zero based | 2020 key at height |
|---|---|---|---|---|
| 2009-12-25 | 31520–31522 | 272, 1312, 274 | 31520 → [March 17, 1,000 BTC](https://mempool.space/tx/a10b6cb33b3840f9ce4a0f755e98c08e85da0406542f03e0b2429321fa396452), input 5 | 31522 |
| 2009-12-27 | 31747–31749 | 465, 1505, 467 | 31748 → [March 4, 19,000 BTC](https://mempool.space/tx/4681ae540cf953bf69ac890af6eba3647dcd3469b5f20052723a3ec3414ec2a6), input 173 | 31747 |
| 2010-01-02 | 32672–32674 | 1254, 2294, 1256 | No match to the three payments | No match |
| 2010-01-03 | 32897–32899 | 1456, 2496, 1458 | 32898 → [March 23, 2,000 BTC](https://mempool.space/tx/17417f61d4c386e8409eba95c0b2348142de6388a934404e51866b54b928aea2), input 1 | 32897 |

The last two triples also have a later connection. [32673](https://mempool.space/tx/469a436c6a2abffbb6e1f42fed238af7d92438780aa559462579a23a2c0d3efa) and [32899](https://mempool.space/tx/3a2f7be78d16b899cea45d5a64268ea8e65c9ed1e684d904a85e8544f206682a) were spent separately at zero-based positions 4 and 8 of [block 978792](https://mempool.space/block/00000000000000000000fde1054c5cea9514457c0589444f952a1f62704e64d4). This was a busy group of spends. Co-inclusion does not establish common control.

## The exact test

Decode E from the second data push of each coinbase script. The header nonce is a different field. For all 69,998 windows, keep the 2,501 where E(right) = E(left) + 2. Compare E(middle) to E(left) + 1. Of 808 distinct positive differences, 1,039 is the largest to occur at least four times. Larger differences do occur less often. For example, 1,835 occurs three times. The opposite sign, −1,039, occurs once at center 32513. We used the prior investigation's 70,000-height archive. No claim is made beyond that range.

## Sensitivity to the cutoff

Minimum occurrences | Largest positive gap
---|---:
3 | 1,835
4 | 1,039
5 | 70

I selected the pattern after observing two examples. The count is descriptive. Overlapping windows, the date range and the choice of four repeats all limit statistical interpretation. These results establish neither shared ownership nor the identity of a miner.

## Reproduce the results

Use Python 3.11 or newer. The first command requires only the standard library. The cryptographic checks also require OpenSSL on PATH and Python with secp256k1 and RIPEMD-160 support. Start at the repository root with assertions enabled.

```sh
cd chain-analysis/extranonce-1039
python scan.py
python -m pip install -r requirements.txt
python verify.py
```

Compare [expected output](verification.txt). The scanner reads the second data push of each coinbase input script. The header nonce is a different field. The verifier checks 591 selected coinbases against supplied headers, including all 12 target blocks, the March payment inputs, 145 public message signatures and two later spends. Input indexes and block positions are zero-based.

## Evidence and limits

- [Coinbase scripts](data/coinbase.csv.gz) come from an earlier historical blockchain export. The file contains every height in the interval. Independently check coverage by reading each block's first transaction input script from a fully validating node. The included headers alone cannot establish best-chain membership or prove completeness.
- [Original blocks](data/blocks.json) store header hex, coinbase hex and other transaction IDs in block order. The payment records use Bitcoin transaction and inclusion data from [Blockstream](https://blockstream.info/) and [mempool.space](https://mempool.space/). Supplemental inputs in the two later transactions are verified against the supplied keys without fetching every funding transaction.
- [Message signatures](data/signatures.csv) are checked directly against the original reward keys using the Bitcoin signed-message digest in verify.py. The digest fixes the exact statement bytes without reproducing the statement here. Compact recovery IDs are range-checked. Verification uses the supplied original keys directly.
- Earlier [coverage of Kairos Research](https://www.binance.com/en-BH/square/post/396165018336013) connected mining patterns to the 2020 signatures. This study reports the exact three-block condition and its matches in a fixed sample. I make no claim of publication priority.

## Citation

Zakk Easterbrook (2026). *The 1,039 ExtraNonce Anomaly — An Empirical Study of Early Bitcoin Mining*, v1.0.
