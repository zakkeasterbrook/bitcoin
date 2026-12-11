# Patoshi timing audit

Research note dated October 29, 2026; handoff October 30.

Project: https://github.com/zakkeasterbrook/-patoshi-timing-audit

The audit examines a timestamp-assignment error in the script linked from Jameson Lopp's 2022 article Was Satoshi a Greedy Miner? It distinguishes the published implementation, a one-assignment repair and direct implementation of the stated sequence rule, holding labels fixed.

The earlier report records validation of 50,000 raw headers (4,000,000 bytes), previous-hash links, proof of work, 24 retarget boundaries and median-time-past. Native PHP 8.3.6 and a separate Python implementation were compared. The original dependency lockfile was unavailable. The handoff independently records 21,953 unique labels and 1,881 legacy candidate child heights; the [offline reproduction](../datasets/README.md) returned the following counts.

| Implementation | Candidate events | Header deltas below 300 seconds (including negatives) |
|---|---:|---:|
| Published script | 1,881 | 5 |
| Timestamp assignment repaired | 400 | 144 |
| Stated sequence rule | 754 | 276 |

This does not identify Satoshi or invalidate the entire Patoshi hypothesis. The full release package is not reproduced in this index.
