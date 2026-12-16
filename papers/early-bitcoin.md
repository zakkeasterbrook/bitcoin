# What early Bitcoin software can tell us about the blockchain

**Zakk Easterbrook** · Research notes · 16 December 2026 · Version 1.0

The blockchain records which solution a miner submitted and which coins a wallet spent. It leaves out the alternatives. These three studies use historical Bitcoin code to ask when those alternatives would have changed the result.

[Mining](#two-solutions-for-block-18233) · [Wallets](#which-rewards-would-have-changed-the-payment) · [2011 transactions](#eleven-remainders-and-one-bitcoin) · [Next study](#next-study)

## Two solutions for block 18,233

The recorded nonce is **4,085,509,670**. Subtract 121,000, leave the other 76 header bytes alone, and the resulting hash also meets the target.

![Both winning nonces in one timestamp interval](../chain-analysis/block-18233/interval.svg)

Why does the distance matter? The public miner counted upward, stopping at the first valid hash. It could update the timestamp every 262,144 steps. A lower solution from an earlier interval could have been invisible to the miner because its clock read differently. Here both solutions occupy the same interval.

I tested all 262,144 positions in that interval. Exactly two pass. An uninterrupted pass through the interval using the archived loop would have stopped at the lower one. A different starting point or search order could explain the recorded result. Neither solution tells us who mined the block.

Sergio Demian Lerner [studied multiple solutions and nonce search order in 2020](https://bitslog.com/2020/08/22/the-patoshi-mining-machine/). This case lets anyone test a particular block without first assigning it to a miner.

[Technical paper](../chain-analysis/block-18233/Two-Valid-Nonces-in-Bitcoin-Block-18233.pdf) · [Sources and full scan](../chain-analysis/block-18233/) · [Standalone Python proof](../chain-analysis/block-18233/proof.py)

## Which rewards would have changed the payment?

In January 2009, the reference wallet broke ties between equal 50 BTC rewards by keeping the first one it encountered in transaction ID order. That gives us a way to test a proposed wallet balance. Add a competing reward, run the selector again, and see whether the recorded input still wins.

| Payment | Test | Result under the archived rules |
|---|---|---|
| 10 BTC to Hal Finney | Compare block 9 with 49 alternatives | None displaces block 9 |
| 25 BTC to Dustin Trammell | Compare block 286 with 401 alternatives | Only block 278 displaces block 286 |
| 19.01 BTC return to Nicholas Bohm | Test all subsets of rewards 12, 64, 127 and 131 | Four of 16 remain compatible |

All 16 subsets survive both January tests. For the February return, the surviving possibilities are neither reward, 64 alone, 131 alone, or both 64 and 131.

A control explains why the distinction matters. The February test also excludes known change from January. A person could have held the keys while the paying wallet lacked access to those coins. The test constrains spendable inputs at a particular moment.

[January replay and maturity assumptions](../chain-analysis/four-rewards/) · [February control](../chain-analysis/bohm-return/) · [Both sides of the exchange](../chain-analysis/bohm-ledgers/) · [Finney’s log](../chain-analysis/finney-crosscheck/)

## Eleven remainders and one bitcoin

On April 11, 2011, [a payment of 1 BTC](https://mempool.space/tx/f25b250eb4597adb961d43aa0e704245bc25755dcc9555b1b8c3b62cfa20e9ab) brought together eleven small outputs. Each had a larger companion output. Following those larger outputs connects two 10,000 BTC deposits, one on April 2 and one on May 4.

The eleven parent transactions drew on 588 distinct mining rewards worth 29,401.00709964 BTC, plus three whole-number inputs. Subtracting 588 subsidies of 50 BTC leaves **1.00709964 BTC**. The eleven small outputs sum to that exact amount. One bitcoin went to the recipient and 709,964 satoshis became the fee.

The key observation is that someone coordinated the spend of all eleven fractions. The arithmetic alone follows naturally from making round payments. The 1 BTC payment itself never entered either deposit.

Under Bitcoin v0.3.20, if these were the only candidates, all eleven were needed. The largest proper subset fell short at 0.99709964 BTC. The remainder fell below the client’s change threshold. This explains how the fee could arise automatically. The historical wallet file and the operator’s intent remain unknown.

The verifier checks 614 transaction IDs, 639 signatures and 24 inclusion proofs against individual headers. Reward heights come from explorer metadata. The sample was selected by following the deposits, so it cannot establish how common this behavior was.

[Transaction paths and client source](../chain-analysis/one-bitcoin/) · [Eleven parents](../chain-analysis/one-bitcoin/eleven.csv) · [588 rewards](../chain-analysis/one-bitcoin/rewards588.csv)

## Reproduce the results

From the repository root, run these checks with Python 3.12. The transaction verifier needs the Python `cryptography` package and regenerates three CSV files in its directory. Use a clean checkout. The first command alone tests the two solutions in the interval. The larger mining scan has [separate instructions](../chain-analysis/block-18233/#reproduce-the-scans).

```sh
python3 chain-analysis/block-18233/proof.py
python3 chain-analysis/four-rewards/proof.py
python3 chain-analysis/bohm-return/check.py
python3 chain-analysis/bohm-ledgers/reconstruct.py
(cd chain-analysis/one-bitcoin && python3 verify.py)
```

For a replication or correction, please include the commit, command, expected result and observed result. Cite the section title, author, version and commit you used.

## Next study

**How often can a block distinguish between mining algorithms?** I propose extending the interval search through height 100,000. Before scanning the additional blocks, the first step would be to publish the eligibility rules and test them on block 18,233 and the near miss at 44,671. A second implementation should check every candidate against its full target.

The deliverables are a numbered list of tested heights, header fingerprints, runnable code, compute costs and a report covering every match, including a zero-result outcome. The first 49,999 heights will be reported separately so readers can distinguish the original observations from the extension.

I welcome independent replications and inquiries about supporting the compute or verification work. [Open a public research inquiry on GitHub](https://github.com/zakkeasterbrook/bitcoin/issues/new?title=Early%20Bitcoin%20research%20inquiry). Please keep private details out of the issue.
