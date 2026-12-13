# The November 9 cutoff in Bitcoin’s 2008 preview

Research note • December 13, 2026 • Zakk Easterbrook

A fresh chain using the archived September genesis and honest November 15 timestamps could never extend past height 2,880 under the published preview rules. This is a conditional property of a partial source snapshot. It does not show that anybody ran that chain or hit the conflict.

## How to verify

On Linux with Python 3.10+ and g++ or clang++, clone the repository, enter chain-analysis/eight-rewards/preview and run the following with assertions enabled.

    python3 replay.py | diff - replay.txt
    python3 check.py | diff - results.txt

The script reads the two fixed-hash archives without unpacking them. It compiles the original GetNextWorkRequired and two relevant checks, with in-memory block reads and single-threaded locking stubs. Each test starts a new process to isolate the pointer cache. The test uses synthetic increasing timestamps and specified difficulty values. It does not mine a chain, run old binaries or compile the full client. The 21-bit case is an isolated control, not a possible first window with this genesis.

## Derivation

1. The October draft, section 6, describes adjusting difficulty for changing participation. It leaves the numerical thresholds unspecified. [Draft and comparison](https://github.com/zakkeasterbrook/bitcoin/tree/main/archives)
2. In main.h line 38 the active minimum is 20. In main.cpp lines 1038–40 the preview genesis has time 1221069728 (September 10, 2008 at 18:02:08 UTC) and 20 bits. The preview uses a count of zero bits. Modern compact targets have a different meaning.
3. Lines 660–706 walk 30 days / 15 minutes = 2,880 parent links starting at the previous block. Through height 2,880 the function returns 20 because it runs out of ancestors. For candidate 2,881 it first compares genesis and height 2,880. Their bit counts are equal.
4. At 5,184,000 seconds the result stays 20. At 5,184,001 seconds the inclusive minimum guard allows a decrement from 20 to 19. CheckBlock rejects 19 (1172–73). AcceptBlock requires exactly 19 (1217–18). ProcessBlock uses both (1266 and 1286). Even a better hash cannot satisfy contradictory field requirements. Changing the candidate time cannot alter the parent interval. A different history, genesis or rules could avoid this.
5. The latest permitted timestamp for height 2,880 to avoid the conflict is November 9 at 18:02:08 UTC. Each timestamp must exceed its parent (1213). Subtract 2,879 seconds to obtain November 9 at 17:14:09 UTC for height 1. This is a mathematical upper bound with one-second increments. Actual timestamps may differ from wall time. The preview miner uses adjusted time or parent time plus one, whichever is later (2007).
6. The comparable v0.1.3 source uses compact targets, a two-week window and an explicit cap (main-013.cpp lines 685–720). This establishes a later design difference. No evidence here dates the change precisely or establishes intent.

## Archival trail

- [Satoshi Nakamoto Institute](https://satoshi.nakamotoinstitute.org/code/) dates the preview November 15. The complete TGZ matches its MD5 232aaa88ca9874583adcfdbf226c2be7.
- [Cryddit’s forum thread](https://bitcointalk.org/index.php?topic=382374.0), posts 1, 3 and 4, dates the material November 16. The short copy ends at ProcessBlock just where the 2013 forum paste splits. After normalizing CRLF it matches the first 1,307 lines. This is consistent with a missed post, but cannot establish how the copy was made. Both contain the tested rules.
- [November 17 email](https://www.metzdowd.com/pipermail/cryptography/2008-November/014863.html) confirms Satoshi reported sending files. It does not authenticate these bytes or specify a launch date.
- [Archive checksums and provenance](https://github.com/zakkeasterbrook/bitcoin/blob/main/archives/source-code-audit.md) and [v0.1.3 comparison](https://github.com/trottier/original-bitcoin/blob/92ee8d9a994391d148733da77e2bbc2f4acc43cd/src/main.cpp). Copyright notices are preserved.
- Prior work includes [preview genesis reconstruction](https://gist.github.com/ohohoreilly/f6f701ced4d66b62fea574d61b6e57f0) and [code comparison](https://bitcoin-takeover.com/how-much-of-bitcoins-code-did-satoshi-actually-write/). Searches for the 19/20 conflict, 60-day rule and height 2,881 did not turn up this exact deadline. Publication priority remains open.

## Control using the 1,039 study

The archived Electrum headers from datasets/patoshi-timing.zip cover heights 0–49,999. The script checks linkage and proof of work against each header’s own target, without full consensus validation. The longest of 47,120 endpoint spans is 4,773,242 seconds, ending at height 22,381. None exceed 60 days. Four spans ending at the middle heights of the [1,039 triples](https://github.com/zakkeasterbrook/bitcoin/tree/main/chain-analysis/extranonce-1039) also fall below the threshold. This measures timing only. The preview uses a randomized coinbase nonce (1883–85), whereas v0.1.3 increments a counter (2190–2212). No causal link to the triples, private test run or identity is established.
