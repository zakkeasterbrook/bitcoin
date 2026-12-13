# The 101-byte request in Hal Finney’s crash log

**Zakk Easterbrook** · December 13, 2026 · [Observations](observations.json) · [Test output](results.txt) · [Reproduce](#reproduce)

Hal Finney’s January 10, 2009 crash report preserves a moment when his Bitcoin client knew only the genesis block. Why did it apparently list two hashes when it asked a peer for more blocks?

I compared the November preview with the surviving January code. **The January implementation lists the same genesis hash twice.** That accounts for all 101 bytes of the reported request. The log preserves its length, so the duplicate is a reconstruction. A separate clue in the original file helps distinguish the request from two later startup attempts.

## Six version messages, three starts

The 27,660-byte [archived log](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/hal-debug.log) contains six entries for a 46-byte version message. Three follow a connection and precede address messages. Three others start the same sequence of events, including **exactly 20 blank lines** before the application announces initialization. The January source prints those 20 line breaks explicitly.

| Inferred run | Start byte | Initialization line | Version after connection | What survives |
|---|---:|---:|---:|---|
| 1 | 0 | 23 | 138 | Peer version, 101-byte request, 49 announcements and a request for all 49 |
| 2 | 14,814 | 320 | 408 | Connection, outgoing messages, unfinished IRC join |
| 3 | 21,230 | 435 | 523 | Connection, outgoing messages, unfinished IRC join |

Bytes count from zero and lines from one in the original CRLF copy. All three runs report a block index of size one and best height zero at startup. The first ends at the same kind of unfinished join as the other two. **Runs 2 and 3 share an exact 263-byte suffix.** That is the longest identical ending, including the final spaces. Only the first run records an incoming Bitcoin version message.

### Why two lines look misleading

The archived lines 298 and 413 each appear to show a version message directly after an IRC join. At the end of the file the same join format stops after two spaces. Splitting at the middle of those two earlier lines leaves three matching 29-byte unfinished join formats. After masking just the variable performance-data byte count, all three startup sequences through the initialization line have the same SHA-256 digest.

The following source details support the split. [Verify the source lines](sources.py) against the January archive.

| Source | What it explains |
|---|---|
| net.cpp 23 and net.h 473–493 | A global local-node object is constructed with an invalid socket. Its constructor queues a version message. |
| net.h 572, 599–602 | The send log is written while constructing the message. It does not confirm delivery. |
| util.cpp 41 and ui.cpp 2894–2895 | Initialization collects seed data and later prints 20 newlines before the application marker. |
| irc.cpp 216 and util.h 236–242 | The join prefix omits a newline. Debug output is appended, so a later startup can continue the same physical line. |

[Satoshi’s correspondence](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/doc/hal-finney/9.md) also points to IRC address handling. The [follow-up](https://github.com/lugaxker/nakamoto-archive/blob/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/doc/hal-finney/10.md) describes the changed build. The segmentation is consistent with that account. The last text written cannot establish where an exception occurred or why a process ended.

## One block, two references

The initial getblocks request contains a four-byte version, a one-byte count at these sizes, 32 bytes per block reference and a 32-byte stop field. The recorded size excludes the network header. Here is what each locator produces when genesis is the only indexed block.

| Model | Listed heights | Payload bytes |
|---|---|---:|
| [November 2008](november.h#L1052-L1075) | 0 | 4 + 1 + 32 + 32 = **69** |
| [January 2009](january.h#L1234-L1256) | 0, 0 | 4 + 1 + 64 + 32 = **101** |
| Finney log, line 145 | Unrecorded | **101** |

Both loops step backward through the chain. At tip height 12 the November loop first skips genesis by stepping from height 1 past zero. January always appends genesis after the loop. This covers a skip and creates a duplicate whenever the loop reaches zero on its own. Both implementations have a fallback for an unknown common block. The test establishes behavior, not the author’s reason for changing it.

A useful control is height 1. The November locator could produce 101 bytes there too. The height-zero startup record and the client marking block 1 as new are what distinguish the two explanations.

### What the surviving bytes verify

The test double-hashes the first 51 linked [block headers](headers.bin) and checks proof of work. All 49 post-genesis prefixes in the inventory match heights 1 through 49 in sequence. The queue and outgoing request lists repeat that order. These are three stages of one exchange. A one-byte count and 49 entries of 36 bytes give 1,765 bytes. The reconstructed inventory matches its logged 25-byte prefix. The incoming buffer sizes of 66 and 1,785 also agree with 20-byte framing.

The peer clock reads 19:01:20 UTC, between the header times of blocks 49 and 50. The log reports a four-second difference. These timestamps do not identify the peer, demonstrate delivery of all 49 blocks or tie the exchange to a mining wallet.

## Reproduce

From this directory on little-endian Linux, with Python 3.10+ and g++ or clang++, run the following. Keep assertions enabled.

```sh
sha256sum -c SHA256SUMS
python3 -B check.py | diff - results.txt
```

[check.py](check.py) compiles both archived locator methods against a mock index. It compares all tips 0–50. A second C++ test uses the January serialization macros, vector writer and locator, plus a small buffer and 32-byte wrapper. It substitutes standard C++ traits for Boost and makes a type adjustment to an unused reader. Its bytes match a Python calculation using version 100 and a zero stop hash. The code never runs a historical client or opens a network connection.

The default test relies on derived observations. To reproduce them from the two original files, download the [raw log](https://raw.githubusercontent.com/lugaxker/nakamoto-archive/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/hal-debug.log) and [January TGZ](https://raw.githubusercontent.com/lugaxker/nakamoto-archive/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/bitcoin-0.1.0.tgz) without converting line endings. In a clone of this repository, run the following with the actual paths.

```sh
python3 -B sources.py /path/to/hal-debug.log /path/to/bitcoin-0.1.0.tgz
```

[extract.py](extract.py) checks the source digest, retains only relevant fields and omits network identifiers. The first 51 headers are the first 4,080 bytes of the header stream in [the timing archive](../../datasets/patoshi-timing.zip). The original November source is [here](../originals/bitcoin-nov08-current.tgz).

## Attribution and limits

Finney described 0.1.0. The archive labelled 0.1.0 declares **101** in [serialize.h](serialize.h#L22), while the logged remote peer advertises **100**. The surviving client chooses the lower protocol version. Version 100 and 101 occupy the same four bytes. The source is comparative evidence, not a verified copy of Finney’s executable.

Earlier coverage identified the [49 blocks](https://1stbitcoinminer.com/) and [handshake time](https://bitcoin-takeover.com/satoshi-suspect-locations/). See also the [crash report](https://bitcoin-institute.pages.dev/entries/emails/bitcoin-list/2009-01-10-crash-in-bitcoin-0-1-0/), [release reconstruction](https://bitcointalk.org/index.php?topic=5597440.0) and [archive catalogue](https://satoshi.nakamotoinstitute.org/code/). This note tests the restart boundaries and competing request lengths. Publication priority is open.
