# Two earlier solutions constrain a replay of Bitcoin block 78

Zakk Easterbrook · December 17, 2026

A miner following the January 2009 sequential search would stop at the first valid proof. Two earlier solutions for the block 78 template rule out every starting clock phase across a narrow continuous range of constant speeds. At 200,000 trials per second only 54.4 milliseconds of the final refresh second remain compatible. Both statements depend on the timing assumptions below.

## Check the result

Run [proof.py](proof.py) on its own with Python 3.9 or newer. It checks the [recorded header](https://mempool.space/block/78), both alternative solutions, the neighboring timestamps and the exact speed interval. It uses only the standard library. The full scan below checks whether any other earlier solution rules out the remaining phases.

From a checkout of this repository, run the following commands.

```sh
cd chain-analysis/block-78
python3 proof.py
sha256sum -c SHA256SUMS
python3 verify.py
python3 control.py
```

[Full scan instructions](#reproduce-offline) · [Saved verification output](verification.txt) · [Control results](control.txt)

## What was held fixed

Keep the historical version, parent, Merkle root and target. The recorded header has timestamp 1231635654 and nonce 483699940. The table gives alternative header solutions. Each fails if its time moves one second either way. These are reconstructed proofs of work. Neither implies that a block was actually mined, transmitted or orphaned.

| Nonce | Timestamp | Displayed double SHA-256 |
|---:|---:|---|
| 310537107 | 1231634788 | `00000000eb430442b5e29e53e514ef2eb1b9adcce244702ee5a8a136381e5ee9` |
| 348649101 | 1231634977 | `00000000aedc6c4e7f1ac5109734b2c04170df9032a5180c09e92158ad90ec38` |

## Clock proof

Assume one unchanged template, ascending from nonce 1 without skips or restarts, constant effective rate r, a steady clock truncated to seconds, no time adjustments or binding median-time floor, and a timestamp refresh immediately before every multiple of 262144. Let p in [0,1) be the fractional second at the last refresh, whose whole second is the recorded timestamp T. It is distinct from the moment the winner was found.

For an earlier refresh D trials back, its timestamp is T + floor(p − D/r). For a solution stamped T − k the necessary and sufficient clock condition is D/r − k ≤ p < D/r − k + 1. Use the distance between refresh boundaries, not the distance between the winning nonces.

| Earlier nonce | D | k | Phases with that hit at 200000 H/s |
|---:|---:|---:|---|
| 348649101 | 135266304 | 677 | [0, 0.33152) |
| 310537107 | 173277184 | 866 | [0.38592, 1) |

Only [0.33152, 0.38592) remains. Its width is 34/625 of a second. This is a length, with no probability assigned. Two exhaustive scans cover every candidate time at this rate, because a floor over one second takes at most two values. The first chunk begins at 1, reducing its elapsed distance by one trial. The verifier checks that this does not change its two candidate seconds. No other earlier hits were found in either scan. Searching beyond an earlier proof is a diagnostic procedure. A real worker would stop.

For a continuous exclusion, write A = 135266304/r − 677 and B = 173277184/r − 866. Where −1 ≤ A ≤ 0, 0 ≤ B ≤ 1 and B ≤ A+1, the intervals [A,A+1) and [B,B+1) cover [0,1). All these inequalities hold on the closed interval

**3801088/19 ≤ r ≤ 86638592/433 H/s** (approximately 200057.263158 through 200089.127021).

The lower endpoint solves B = A+1. The upper solves B = 0. Each inequality is affine in 1/r so checking both endpoints suffices. The verifier uses exact fractions and separately enumerates phase cells at 32 whole rates and two neighboring controls. This is a sufficient exclusion interval. Other hits may exclude additional speeds. Even small pauses or clock corrections can invalidate this idealized relationship. No hardware or operator count follows.

## Comparison runs

All rows use the recorded final refresh second with p = 0 unless otherwise stated. Each winning template was searched from 1 through the historical nonce, retaining the historical target. The sample was selected retrospectively from previous investigations plus block 265 as a short control.

| Block | Trials/s | Recorded nonce | Earlier hit |
|---:|---:|---:|---|
| 12 | 400000 | 208296255 | None |
| 64 | 400000 | 82803279 | None |
| 78 | 196000 | 483699940 | None |
| 78 | 200000 | 483699940 | 348649101 |
| 127 | 400000 | 397110364 | None |
| 131 | 400000 | 237559704 | None |
| 265 | 400000 | 9678169 | None |
| 278 | 400000 | 297380049 | 65922185 at 1231815346 |

The 278 hit reproduces an earlier exploratory scan. Its hash is in control.txt. The five extra winning templates used 1,150,024,541 trials. The main pass totals 2,205,208,417 attempts including short losing jobs. The upper pass adds 483,699,940. Totals include repeated candidates. With difficulty-one work, occasional additional hits are expected. No statistical significance or historical priority is claimed.

As a separate positive control we reproduced both winners in the same 262144-nonce interval of block 18233. That result needs fewer timing assumptions because both nonces use the same timestamp.

## Historical limits of the 64 and 78 reconstruction

The source initializes extraNonce per worker, increments on template construction and checks for changes every 262144 trials. For heights 65–78 the longest header gap was 2470 seconds. Even 400000 trials/s would not exhaust 4294967295 trials in that time if the gaps bound mining time. A normally validated spend funded by these still-immature rewards cannot explain a pool update that early. The update count also changes during best-chain processing.

The C++ guard test deliberately puts a tip publication and update increment between two separate reads. The parent then stays unchanged while the count looks stale. The check continues at 60 elapsed seconds and rebuilds at 61. This is a mock interleaving, with no evidence it occurred or that a particular Windows binary scheduled it.

The 571483936-trial result was reproduced with two worker sessions. A builds at 59–64, B builds twice at 65 then once at 66–78. For each losing job, try 1–262143 at parent time +2 seconds (second 65 at +65), then pause before the checkpoint until the prescribed event. Winning jobs use the fitted clocks. At 65 the first checkpoint is delayed to 61 elapsed seconds. These pauses are imposed. Sessions can overlap at publication of 64. The 196000 rate was chosen after a failed fit. Public reward keys are supplied. This tests hash paths and guards separately, without wallet generation, actual network traffic, a complete client run or a comparison between physical hosts.

## Related work

- [Sergio Demian Lerner, 2014](https://bitslog.com/2014/04/03/chain-archeology/) described re-mining early blocks, nonce direction and timestamp boundaries.
- [Lerner, 2020](https://bitslog.com/2020/08/22/the-patoshi-mining-machine/) developed comparisons within timestamp slots and studied nonce search order.
- [Block 18233](https://github.com/zakkeasterbrook/bitcoin/tree/main/chain-analysis/block-18233) and [four early rewards](https://github.com/zakkeasterbrook/bitcoin/tree/main/chain-analysis/four-rewards) provide context for the controls.

The focus here is a two-hit, cross-timestamp exclusion for a specified block. Searches of indexed web pages, GitHub code, forum results and academic search results found no exact match for these block 78 solutions or this interval. Index coverage is incomplete. Re-mining itself is established prior work.

## Reproduce offline

Python 3.9+ with assertions enabled. Run in this directory.

    python3 verify.py
    python3 control.py
    g++ -Wall guard.cpp -o guard && ./guard
    g++ -std=c++11 -O2 -fno-strict-aliasing sha.cpp original.cpp -o original
    python3 compare.py

The last test compares the archived Bitcoin SHA routines with hashlib for 18234 linked headers and nine reconstructed candidates including ±1-second controls. For optional source comparison run python3 source_check.py with the original [0.1.0 archive](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/bitcoin-0.1.0.tgz) path as argument. SHA-256 ce9da46516e3042741224a7f9061e3181a5a4d17abba72b6e82922af3753d756. See main.cpp 1134–1136, 2138–2181 and 2183–2361. Original license included.

For independent search completeness use bash redo.sh on little-endian Linux with GCC, OpenMP and OpenSSL development headers supporting SHA256_Transform. The C scanners flag zero high words. Python checks full targets, exact stamps and winners. The upper pass uses floor instead of ceiling for elapsed seconds. Stored logs alone cannot prove completeness.

headers.bin and extension.bin are consecutive 80-byte headers from the research archive, heights 0–11111 and 11112–18233. The first portion checks against [Bitcoin Core v0.21.0 checkpoint 11111](https://github.com/bitcoin/bitcoin/blob/v0.21.0/src/chainparams.cpp). The extension checks links, work and the recorded 18233 hash. data.csv contains two reward serializations checked against the corresponding roots. These checks do not independently validate all transactions with a full node.
