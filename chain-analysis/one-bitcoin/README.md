# One bitcoin, eleven remainders and 588 mining rewards

Zakk Easterbrook · December 15, 2026

On April 11, 2011, [a transaction in block 117,840](https://mempool.space/tx/f25b250eb4597adb961d43aa0e704245bc25755dcc9555b1b8c3b62cfa20e9ab) spent eleven small outputs together. Each came from a transaction that also made a whole-number BTC payment. For all eleven, the smaller output equals the sum of the direct mining rewards above the 50 BTC subsidy, to the satoshi.

| Calculation | BTC |
|---|---:|
| 588 distinct reward outputs | 29,401.00709964 |
| Less 588 × 50 BTC | 29,400.00000000 |
| Combined remainder | 1.00709964 |
| Payment | 1.00000000 |
| Transaction fee | 0.00709964 |

Of the 588 rewards, 67 exceeded 50 BTC. The eleven transactions also spent three ordinary inputs of 40, 49 and 2,000 BTC. All three amounts are whole numbers. Each transaction paid zero fee and put the entire fraction into one output. That arithmetic follows naturally from paying round amounts. What connects the transactions is that all eleven remainders were later spent together.

## Where the larger outputs went

* The 2,500 BTC paired with input 9 went directly into [a 10,000 BTC deposit on April 2](https://mempool.space/tx/65e1ea14a01549dc38712f80a337f71672685fc0d6946c1ed08bde52ecf3a653).
* The 2,000, 499 and 1,500 BTC paired with inputs 4, 5 and 7 went into [a 9,999 BTC output](https://mempool.space/tx/14888abfb432d8028e0c7bd04c6ba3da8f66ac55ec707c05caf07fbfc62db139). That output went into [a different 10,000 BTC deposit on May 4](https://mempool.space/tx/af132b2dc5110e4b062e384daf0023878d8789cbc400a4134d66d3370c4f26a1).

Both deposits are among the [eight addresses discussed in July 2025](https://www.7495.org/igra/whale-watching.htm). The shared spend occurred between their funding dates. The bitcoin itself [moved intact on June 10](https://mempool.space/tx/3289673721b3f1e7b55d07401df24e101dbcb6a7efa0d2205c0c8610d3b73cdf). It never funded either deposit.

## Could the wallet have done this automatically?

Among these eleven inputs there are 2,048 possible subsets. Only the full set reaches 1 BTC. The largest smaller subset totals 0.99709964 BTC. With only these candidates and zero configured fee, [Bitcoin v0.3.20](https://github.com/bitcoin/bitcoin/blob/v0.3.20/main.cpp#L3723-L3936) could produce exactly this result. The 2,027-byte payment qualified for a [zero minimum fee](https://github.com/bitcoin/bitcoin/blob/v0.3.20/main.h#L577-L605). The client only created change of at least 0.01 BTC, leaving 709,964 satoshis as the fee.

The same code included every output it recognized as its own from each selected transaction. Six larger outputs totaling 15,990 BTC were still unspent. Under this code path, the spending wallet could not have recognized those six outputs as its own. Separate wallet files can belong to one person.

This is a conditional reconstruction. The chain establishes a coordinated spend of the fractions. It cannot establish which software was running, how many people mined the rewards, or who owned the deposits. I make no claim of priority.

## Verify offline

From this directory with Python 3.10 or newer and the cryptography package installed, run `python verify.py` with assertions enabled. It regenerates [the eleven inputs](eleven.csv), [588 rewards](rewards588.csv) and [paired output spends](other-outputs.csv). Input indexes start at zero. Compare with `git diff`.

The compressed JSON contains selected public Esplora records from Blockstream and mempool.space. The verifier recomputes 614 transaction IDs, checks 639 signatures and verifies 24 Merkle paths against individual proof-of-work headers. The spending inputs commit to the reward transaction IDs. Individual reward heights and address labels are explorer metadata. This does not validate the full header chain. The size and change tests model the source rules without running the original client. The sample was selected by tracing these deposits, so it gives no frequency estimate for other wallets.
