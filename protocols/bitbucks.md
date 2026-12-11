# BitBucks

In April 2025 I sketched a physical Bitcoin bearer note called a Bit Buck. The face value on the original design was **1,000 sats (0.00001000 BTC)**. The idea was to hand someone a note and let them tap it with an NFC reader.

The design raises a practical question. A recipient can check the funding output on their own node, but that check cannot tell them whether someone copied the redemption key before handing over the note. An NFC tag alone gives the recipient no assurance of exclusive control. Moving the funds to a fresh key controlled by the recipient would settle the transfer on-chain.

This entry documents the design stage. The denomination describes the sketch. Funding, issuance and a working redemption system are unverified.

— Zakk Easterbrook
