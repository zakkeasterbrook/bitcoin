# Bitcoin

I run my own unpruned Bitcoin Core node. This is where I keep my block parsers, notes on early miners, and copies of early Bitcoin files.

Blocks 264 and 265 are a good place to start. Their timestamps are 71 seconds apart. A published mining script reported 630 seconds for that pair. I traced the extra 559 seconds to the line that picked the starting timestamp. You can rerun the comparison on the first 50,000 headers. [Timing audit](chain-analysis/patoshi-timing.md)

## At the command line

From the root of the repo, run the genesis header through SHA-256 and check its proof of work.

```sh
python3 tools/sha256_header.py
```

The [other tools](tools/README.md) cover Merkle roots, raw block headers, coinbase data, chainwork, archive timestamps, and file hashes. They run on Python 3.12 with the standard library. For the commands I use to inspect my node, see the [Bitcoin Core RPC notes](node/rpc.md).

## In the archive

| Project | What’s here |
|---|---|
| [Early Bitcoin source](archives/source-code-audit.md) | Two copies of `main.cpp` differ by 954 lines. The shorter copy ends before `BitcoinMiner()`. |
| [Whitepaper drafts](archives/whitepaper-comparison.md) | The eight-page October 2008 draft and a nine-page March 2009 copy, with a comparison of the text. |
| [Email timestamps](archives/timestamp-audit.md) | Nine archive timestamps were seven minutes off. The original date strings make the conversion easy to check. |
| [Early mining](chain-analysis/README.md) | Block rewards, coinbase counters, and the keys behind the 2020 signed message. |
| [NewLibertyStandard](chain-analysis/new-liberty-standard.md) | An early exchange’s published balances and the transaction outputs that match them. |
| [BitBucks](protocols/bitbucks.md) | My April 2025 sketch for a physical Bitcoin note worth 1,000 sats. |
| [Protocol drafts](protocols/README.md) | SatScroll, BESIGN, and Scroll. |

The [original files](archives/originals/README.md), [papers](papers/README.md), and [datasets](datasets/README.md) are available here. Run `sha256sum -c SHA256SUMS` to check the downloads against the manifest. This repo also uses SHA-256 for its Git object IDs.

[Timeline](TIMELINE.md) · [Citation](CITATION.cff) · [Security](SECURITY.md) · [Verification runs](https://github.com/zakkeasterbrook/bitcoin/actions/workflows/verify.yml)

I used AI tools for parts of the analysis and code.

> “I lost all my BTC in a tragic boating accident.”
>
> — [Tomatocage, BitcoinTalk, March 27, 2013](https://bitcointalk.org/index.php?topic=159447.0)
