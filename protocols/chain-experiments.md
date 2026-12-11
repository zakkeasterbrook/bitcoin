# Two experiments with other chains

### AtomChain · April 2026

My local Python prototype used Ed25519 signatures and tracked balances and account nonces. On April 30 I recorded a transfer between two test wallets, produced block 1, finalized it, and checked the resulting state. Bob’s balance was 5,000 units and Alice’s nonce had advanced to 1. The public write-up preserves the run results. The implementation is private. [AtomChain project notes](https://github.com/zakkeasterbrook/portfolio/tree/main/projects/atomchain)

### Ecoin · May 2026

Ecoin was a separate proof-of-work experiment. I tried a two-minute block target and compared eight issuance schedules. Keeping Bitcoin’s 210,000-block interval at that speed would mean a halving about every **292 days**. A four-year interval in my model was **1,051,920 blocks**. That difference was easy to miss until I put both schedules on the same time axis.

I also compared six rules for choosing transactions when the queue was full. In one recorded run, reserving space by transaction type and limiting entries per sender still left 150,629 transactions waiting after 15,000 had been included. I kept the queue length alongside the inclusion counts because it shows what the limit cost. The figures come from the simulation. The project also included a Python/Tkinter visualizer for inspecting blocks and transaction types.
