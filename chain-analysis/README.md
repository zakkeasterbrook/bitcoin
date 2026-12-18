# Chain analysis

[Block 78](block-78/) has two earlier proof-of-work solutions at different timestamps. Together they rule out a narrow range of constant mining speeds under the January 2009 search model. Includes a standalone Python proof and a full replay.

[Four early rewards](four-rewards/) tests blocks 12, 64, 127 and 131 against the January wallet selector and searches every nonce for each recorded header.

[Block 18,233](block-18233/) has two valid nonces in one timestamp interval. The standalone Python proof checks all 262,144 values in that interval. The full replay covers heights 1–49,999.

[Eight rewards at Bitcoin’s first difficulty increase](eight-rewards/) follows the [1,039 ExtraNonce study](extranonce-1039/) with a height-only search, archive comparisons and a separate [2008 prototype replay](eight-rewards/preview/).

December 5, 2026 audit: 182 original rewards (9,100 BTC) in a spending series through block 978894. 145 compact signatures verified in the 2020 statement; 65 signing keys overlap the 182-key series. Shared message text does not establish common ownership.

Blocks 30163, 30178 and 30255 share height minus extraNonce = 30055. Counter matches are evidence for candidate mining sessions, not proof of identity.

An October 4, 2010 transaction in block 83490 combines two inputs examined in the [NewLibertyStandard study](new-liberty-standard.md) and rewards from blocks 27552 and 28635. All four input signatures were verified in the audit. Custody or shared signing remain possible.
