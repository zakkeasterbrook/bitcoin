# Early Bitcoin research

**[Read the three research notes](papers/early-bitcoin.md)** · [Reproduce the results](papers/early-bitcoin.md#reproduce-the-results) · [Proposed follow-up study](papers/early-bitcoin.md#next-study)

Two different nonces solve Bitcoin block 18,233. Why did the chain record the higher one? I use archived software and raw blockchain data to test questions about early mining, wallet behavior and transaction history.

[Block 78](chain-analysis/block-78/) has two earlier proof-of-work solutions at different timestamps. Together they rule out a narrow range of constant mining speeds under the January 2009 search model. Includes a standalone Python proof and a full replay.

[One bitcoin, eleven remainders and 588 mining rewards](chain-analysis/one-bitcoin/) traces a 2011 payment that links the funding histories of two 10,000 BTC deposits. Includes an offline verifier.

I run my own Bitcoin Core node and keep the full chain on disk. In August 2025 I used it to decode the newspaper headline in the genesis block. The next day I had a local web explorer showing block 699,999, its coinbase, and a count of 292 transactions. [Explorer notes](node/explorer.md)

One timestamp sent me back through 50,000 headers. Blocks 264 and 265 are **71 seconds apart**, but a published mining script counted **630 seconds**. It started the clock one block too early. Fixing that line and implementing the rule described in the article gave two different results. You can run all three calculations on the same headers. [Patoshi timing audit](chain-analysis/patoshi-timing.md)

[Hal Finney’s crash log and 28 linked rewards](chain-analysis/finney-crosscheck/) show how block 12 reached his client and where the comparison with block 278 breaks down.

## Which early rewards would have changed the payment?

I tested 401 competing block rewards against the one used to pay Dustin Trammell. **Only block 278 would have changed the choice** under the January client’s 50 BTC tie-break. All 16 combinations of blocks 12, 64, 127 and 131 leave both early payments unchanged. [Read the four-reward study](chain-analysis/four-rewards/)

A [19.01 BTC return to Nicholas Bohm](chain-analysis/bohm-return/) narrows those 16 combinations to four for the February wallet. The same test also excludes known January change, which limits what we can infer about ownership.

[Reconstructing Bohm’s wallet](chain-analysis/bohm-ledgers/) matches 69 later mining entries to two chain tips and tests both sides of the 19 BTC exchange.

```sh
python3 chain-analysis/four-rewards/proof.py
```

## Block 18,233 has a lower winning nonce

The public 2009 miner would have stopped **121,000 steps before the answer recorded on the blockchain**. I scanned the first 49,999 blocks after genesis and found one case where both solutions fall between the same two timestamp updates. [Read the proof](chain-analysis/block-18233/) · [One-page PDF](chain-analysis/block-18233/Bitcoin-18233.pdf)

```sh
python3 chain-analysis/block-18233/proof.py
```

## Work you can check

| Project | What I checked |
|---|---|
| [Finney’s 101-byte request](archives/finney-101/) | I reconstructed a request from January 10, 2009 and found two apparent restarts in the middle of log lines. The last two runs share 263 identical ending bytes. |
| [Eight rewards at the first difficulty increase](chain-analysis/eight-rewards/) | Eight of 648 archived rewards fit into 14 blocks. Dropping the March payment leaves five rewards spaced three blocks apart. Includes an interactive comparison and reproducible tests. |
| [The 1,039 ExtraNonce anomaly](chain-analysis/extranonce-1039/) | I checked 69,998 three-block windows. Four show the same rise of 1,040 and fall of 1,038. Three connect separate March 2010 payments with keys from the 2020 signed message. |
| [The first 500 blocks](datasets/README.md#the-first-500-blocks) | Rebuilt the transaction history from raw blocks. Block 496 has three inputs, one 61 BTC output, and zero fee. |
| [The 2020 signed message](datasets/2020-signatures/README.md) | Matched 21 signatures copied into a forum archive to their public keys, then checked the 11 matching reward spends in the December dataset. |
| [Early marketplace code](archives/marketplace-source-audit.md) | Compared the November and January source to see which product features survived and which inbound handlers were missing. |
| [Early source code](archives/source-code-audit.md) | One archived copy of `main.cpp` stops 954 lines early. The missing section includes `BitcoinMiner()`. |
| [Email timestamps](archives/timestamp-audit.md) | Nine messages show the same seven-minute error when you compare the archive times with the original date strings. |
| [Whitepaper drafts](archives/whitepaper-comparison.md) | Compared the eight-page October 2008 draft with a nine-page March 2009 copy. Both PDFs are here. |
| [NewLibertyStandard](chain-analysis/new-liberty-standard.md) | Compared an early exchange’s published inventory figures with transaction outputs, then followed the 154.82 BTC output into a later spend. |

## Things I’ve built and sketched

[BitBucks](protocols/bitbucks.md) started as a drawing of a 1,000-sat NFC note. My [explorer and Block World notes](node/explorer.md) go back to the summer of 2025. [SatScroll, BESIGN, and Scroll](protocols/README.md) are my drafts on signed records and documents. I also kept notes on two separate chain experiments, [AtomChain and Ecoin](protocols/chain-experiments.md).

## Run it

This checks the genesis header and its proof of work using Python’s standard library.

```sh
python3 tools/sha256_header.py
```

The [tools](tools/README.md) also cover Merkle roots, coinbase data, chainwork, and raw block files. The [audit datasets](datasets/README.md) have their own verification instructions. Run `sha256sum -c SHA256SUMS` from the repository root to check the archived downloads.

[Original files](archives/originals/README.md) · [Papers](papers/README.md) · [Timeline](TIMELINE.md) · [Methods and sources](datasets/README.md#methods-and-sources) · [Citation](CITATION.cff) · [Security](SECURITY.md) · [Verification runs](https://github.com/zakkeasterbrook/bitcoin/actions/workflows/verify.yml)

> “I lost all my BTC in a tragic boating accident.”
>
> — [Tomatocage, BitcoinTalk, March 27, 2013](https://bitcointalk.org/index.php?topic=159447.0)
