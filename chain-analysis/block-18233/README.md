# Block 18,233 has a lower winning nonce

**Zakk Easterbrook · 13 December 2026** · [One-page PDF](Bitcoin-18233.pdf) · [Standalone proof](proof.py) · [Full scan](scan.c) · [Technical note](Two-Valid-Nonces-in-Bitcoin-Block-18233.pdf) · [Verification archive](bitcoin-block-18233-verification.zip)

The public 2009 Bitcoin miner counted upward and stopped at the first valid hash. For [block 18,233](https://mempool.space/block/18233), that loop would have stopped **121,000 steps before the nonce recorded on the blockchain**.

![The two solutions, plotted to scale within one interval. The public loop would stop at 4,085,388,670. The chain records 4,085,509,670.](interval.svg)

## Check it in one command

From the repository root, run this with Python 3.9 or later. The [standalone file](proof.py) also works by itself, offline, with no packages to install.

```sh
python3 chain-analysis/block-18233/proof.py
```

The script keeps the first 76 bytes of the header fixed, tries all 262,144 nonce values in the interval and prints the solutions in ascending order.

| Nonce | Double SHA-256 in Bitcoin display order |
|---:|---|
| 4,085,388,670 | `00000000149c8ee35b0cccb1cb863ce9ad40477923c917129fad2691f59e67bd` |
| 4,085,509,670 | `00000000a01fab44cb0120ce1f4ae0348ddc77411b25d407453460d58d313094` |

Both hashes satisfy the target encoded by `0x1d00ffff`. Block 18,234 points to the second hash. The lower solution is a calculation anyone can reproduce today. We have no evidence that a miner found or broadcast it in 2009.

## Why the timestamp matters

A lower winning nonce alone tells us little. The miner could have tried it with a different timestamp, which changes the hash. The archived code gives us a way to rule that out for a single pass.

1. In the January snapshot, `main.cpp` lines 2293–2297 set the header fields and start the nonce at 1.
2. Lines 2311–2340 hash the header twice and leave the search on success. Even if submission fails, the miner has already changed the reward key.
3. Lines 2344–2355 increment the nonce. The code can refresh the timestamp only when the new nonce is divisible by `0x40000`, or 262,144.

Both nonces have the same integer quotient when divided by 262,144. They fall in interval 15,584, counting from zero, which runs from 4,085,252,096 through 4,085,514,239 inclusive. The public loop must encounter the lower solution first with the same timestamp and transaction commitment.

**The recorded header is incompatible with that unmodified loop under normal operation.** A different starting point, search order or division of work among several workers could explain it. This test cannot identify the miner or distinguish those alternatives.

## How far the result extends

I scanned heights 1 through 49,999. For each header I tried every earlier nonce in its final aligned interval, starting at 1 if the interval began at zero. This covered **6,546,344,555 earlier positions**. The recorded nonces supplied another 49,999 checks.

Only block 18,233 passed the full test. Height 44,671 illustrates why a prefix check alone is insufficient. Nonce 95,748,182 yielded a hash beginning with eight zeroes, but its value exceeded that block’s stricter target.

A separate scan of all 4,294,967,296 possible nonce values for the fixed header at 18,233 found exactly the two solutions above. The two searches overlap. The result says nothing about how many other miners used different code. Most headers cannot discriminate between search orders this way.

## Reproduce the scans

[verify.py](verify.py) checks the [archived headers](../../datasets/patoshi-timing.zip), their links and embedded targets, the [reconstructed coinbase transaction](coinbase.hex) against the Merkle root, and both [interval](intervals.txt) and [full-domain](all.txt) candidate lists. It repeats the small interval search. The C runs below are necessary to check that the saved lists are exhaustive.

```sh
cd chain-analysis/block-18233
python3 verify.py
```

For a fresh CPU replay on little-endian Linux, use Bash, GCC, OpenMP, unzip and OpenSSL development headers. Temporary files keep the saved results intact.

```bash
set -eo pipefail
work=$(mktemp -d)
gcc -O3 -fopenmp -Wno-deprecated-declarations scan.c -lcrypto -o "$work/scan"
for mode in intervals all; do
  unzip -p ../../datasets/patoshi-timing.zip data/headers_0_49999.bin |
    OMP_NUM_THREADS=4 "$work/scan" "$mode" | LC_ALL=C sort > "$work/$mode.txt"
  diff -u "$mode.txt" "$work/$mode.txt"
done
python3 verify.py --logs "$work"
```

Compare the header in [proof.py](proof.py) against a Bitcoin Core node with `bitcoin-cli getblockheader "$(bitcoin-cli getblockhash 18233)" false`.

## Sources and credit

- The [January archive](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/bitcoin-0.1.0.tgz) declares version 101 despite the filename. The [August 30 SourceForge revision 1](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/sourceforge-bitcoin-code-revisions.tgz) contains the same critical steps. These snapshots bracket June 27. Neither establishes which executable produced the block.
- The header bytes come from the [Electrum archive](https://download.electrum.org/blockchain_headers) preserved in the [timing study](../patoshi-timing.md). The historical Patoshi list in that study includes this height. The proof uses no miner labels.
- Sergio Demian Lerner described re-mining and timestamp intervals in [The Patoshi Mining Machine](https://bitslog.com/2020/08/22/the-patoshi-mining-machine/) in 2020. His [nonce ranges](https://bitslog.com/2019/04/16/the-return-of-the-deniers-and-the-revenge-of-patoshi/) include the recorded low byte of 38 and exclude the alternative’s 126. This note provides a specific test case and a reproducible scan. Publication priority for the pair remains open.
