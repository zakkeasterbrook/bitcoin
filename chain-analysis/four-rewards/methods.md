# Four early Bitcoin rewards and the limits of attribution

13 December 2026 · Zakk Easterbrook research notes

## What the evidence says

A four-block nonce scan, a counter test, a timing test and a replay of two documented payments all leave the operator unidentified. They rule out one uninterrupted invocation of the archived public miner. They cannot distinguish one owner using several sessions from several owners. No publication priority is claimed.

### 1. Exhaustive proof of work

The scan holds the first 76 bytes of each header fixed, including its time, and tries all 4,294,967,296 possible nonces. The earlier block 12 run and three new runs cover 17,179,869,184 trials. SHA-256 is applied twice. Eight candidates meet the full difficulty-one target. Each following block names exactly one of them.

| Height | Recorded nonce | Other valid nonces at that exact time | All low bytes, recorded first |
|---|---:|---|---|
|12|208,296,255|None|63|
|64|82,803,279|1,073,324,264|79, 232|
|127|397,110,364|2,347,459,546|92, 218|
|131|237,559,704|2,223,474,423 and 4,189,267,598|152, 247, 142|

All recorded winners are numerical minima. The last solution at 131 precedes the recorded one when reading the nonce bytes in reverse order. A single fixed-time ascending byte-reversed search from zero stopping at its first win would therefore produce a different 131. A search with clock changes, a different start or parallel partitions need not do so. The January code updates time, so the fixed-time replays do not reconstruct all historical trials. The alternatives are mathematical solutions, with no evidence they were ever mined or transmitted.

No solution lies inside [Lerner's nonce bands](https://bitslog.com/2019/04/16/the-return-of-the-deniers-and-the-revenge-of-patoshi/) of 0–9 and 19–58. This excludes that restricted search for these templates. The recorded bytes already exclude it for the actual winners. The four blocks were selected because of their unusual bytes. There is no independent significance test here. A person can run other software.

### 2. Three reference sessions suffice for the counter sequence

The counters are 12, 6, 6 and 10. Each candidate build increments a local counter, even if the build loses. The non-increasing subsequence 12, 6, 6 requires three distinct worker invocations if every winner follows the archived semantics. There is a matching three-session construction. Start on genesis and build through parent 11. Restart on parent 58 and build through 63. Restart on 121 and build through 130, winning on parents 126 and 130. This demonstrates counter compatibility only. It works with one physical computer and with different owners. A release delay, skipped parent or repeated work changes inferred start points. Under this rule a start on genesis is optional.

### 3. The timing line breaks at 127

For the archived loop, pre-refresh work W is floor(nonce / 262144) × 262144 − 1 for the four targets. Let D be the printed parent gap, s seconds per trial and R = D − sW. A stable relative clock offset adds the same number to every R, leaving the range unchanged. Minimize max(R) − min(R) across all nonnegative s by checking every crossing of the lines and the boundaries. This calculation uses exact rational numbers.

The best range is 1.313 seconds for 12, 64 and 131, but 533.463 seconds for all four, even granting any constant relative offset. The unconstrained best rate can violate surrounding clock bounds. For a stronger test, assume normal forward construction and a stable shared adjusted clock among the surrounding parents and children. Grant all the time from parent timestamp to child timestamp plus one second to each target. The bound uses no target timestamp for that duration. The 661 seconds available for 12 alone require at least 208,142,335 / 661 trials per second. At that rate or higher, 127 must have over 959.84 seconds more residual time than 131 using the printed seconds. Allowing two seconds for rounding leaves over 957 seconds. This difference can represent parent timestamp age, waiting, pauses, clock variation or a failure of the constant-rate assumption. It does not establish a shutdown or the number of computers.

For context, 10 of 220 triples from the 12 visible wallet rewards fit as tightly as 12, 64 and 131 in the unrestricted comparison. Of 43,680 triples from 65 other positive-gap, positive-work, outside-band blocks through 707, 337 do too. The sets overlap and the triples reuse blocks. These descriptive counts are not ownership probabilities. See [wallet image](https://1stbitcoinminer.com/img/25_Hals_Wallet_Forbes.png). The extracted rows are reconciled with chain data. Several characters were hard to read so visible.csv uses address fragments. Wallet omission is not exclusion from every wallet Hal may have had.

### 4. A wallet selection experiment with a positive control

The payment at 170 spends block 9 to send 10 BTC. The payment at 524 spends block 286 to send 25 BTC. [Trammell's first-person account](https://blog.dustintrammell.com/block-286-and-satoshis-coins/) identifies the second transfer. In both cases change returns to the input key. The verifier checks both Merkle inclusions, input references, amounts and scripts. Attribution depends on historical accounts.

The archived code scans mapWallet in ascending numerical transaction ID order. Among identical eligible 50 BTC rewards larger than the target, only a strictly smaller amount replaces the first candidate. Conditional on choosing a single 50 BTC reward, the first eligible one thus wins. We replay this tie-break only. We do not reconstruct the private wallet or every subset in the general coin-selection algorithm.

At tip 169, only block 12 of the four would be mature. It sorts after 9. At tip 523 all four are mature and all sort after 286. Every one of the 16 possible subsets leaves both choices unchanged. These results hold for earlier construction whenever the actual reward was already mature. By contrast, 278 matures before 286 and its ID starts 004e, ahead of 00ff for 286. Inserting it as an eligible reward changes the second result in all 16 runs. This conditionally excludes 278 as an available spendable entry at that moment under the stated implementation. It cannot exclude a separate wallet of the same owner. The [output check](https://mempool.space/api/tx/004ed5d4e3dbb1100299798bac8be35aad6e67035b227fd913e963f4e08c7da4/outspend/0) reported it unspent. Historical client modifications, unavailable keys or a different input-selection policy can alter the inference.

### Reproduction

Run `python3 joint.py` with assertions enabled. It checks 708 linked headers, reward proofs, wallet rows and payments, recomputes the timing and wallet tables and validates all listed hash hits. To independently repeat the expensive exhaustive search on little-endian Linux with GCC, OpenMP and OpenSSL development headers, use the commands below. Output order may vary.

```sh
head -c 10560 headers.bin > first132
for name in scan12 scan
do
  gcc -O3 -fopenmp -Wno-deprecated-declarations "$name.c" -lcrypto -o "$name"
  OMP_NUM_THREADS=8 "./$name" all < first132 > "$name.run"
done
diff <(sort scan12.run) <(sort block12.txt)
diff <(sort scan.run) <(sort other.txt)
```

The scanner for the last three blocks uses unsigned 32-bit arithmetic to restart the nonce at zero after each 4,096 chunks of 1,048,576. The C stage filters 32 leading zero bits. Python checks the full threshold. Use Bash for the comparison commands.

[Raw data](https://github.com/zakkeasterbrook/bitcoin/tree/1ae7496b551354a2af51b3f29515f430eb99976d57a24e0a11d041b34263df02/datasets) · [January source, protocol 101](https://raw.githubusercontent.com/lugaxker/nakamoto-archive/8405b13482ae1a1bc55d6fe5bb3a5f2f46a58ffc/src/bitcoin-0.1.0.tgz) · [524 transaction](https://mempool.space/tx/d71fd2f64c0b34465b7518d240c00e83f6a5b10138a7079d1252858fe7e6b577) · [524 sibling](https://mempool.space/api/block/00000000309014d78fc7440362c8ae0599e79557fe7bd0c94172dbc8c050ba5e/txids) · [707 sibling](https://mempool.space/api/block/00000000bf9c7f7b8b72d82164a9328e331581e68885d1f5003da874f23fa474/txids)
