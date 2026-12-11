# From a signed message to a spent reward

In May 2020, forum users reposted signatures from a public Bitcoin message. This folder covers the **21 distinct address/signature pairs** recovered from those posts. Through Bitcoin block **978,929**, 11 of the corresponding original rewards had been spent in the December 2026 series examined here.

The verifier starts with the exact bytes in [Signed-message.txt](Signed-message.txt). For each row in the [forum table](Forum-signatures-and-reward-spends.csv), it recovers a public key and checks the message signature. For each of the 11 matches it also checks the original 50 BTC reward, the signature authorizing the later spend, and the Merkle paths into the supplied block headers. This links a signature and a spend to the same key. The person behind the key remains unknown.

From the repository root, in a Python environment with `cryptography` installed:

```sh
python3 datasets/2020-signatures/verify.py
```

Expected output:

```text
Verified 21 signed message entries, 11 December reward spends and 3 December 5 reward spends.
```

The December 5 count uses the date convention recorded in the CSV. The 21 rows are the forum subset of the larger 145-signature statement. [Contemporaneous BitcoinTalk thread](https://bitcointalk.org/index.php?topic=5250960.0)
