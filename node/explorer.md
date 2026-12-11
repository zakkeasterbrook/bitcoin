# Building a local Bitcoin explorer

On August 17, 2025, I used Bitcoin Core to pull the genesis block as JSON and hex. I took its 80-byte header apart and decoded the only transaction in the block. With one transaction, the Merkle root in the header is the transaction ID itself. That answered a question I’d gotten wrong in a June draft. [Merkle example](../tools/merkle.py)

On August 18 I had a local Next.js explorer reading from the node. The genesis page displayed the coinbase headline. I also opened block 699,999. The page reported **292 transactions and 141,595 bytes** and showed two OP_RETURN outputs. The block view was working while the address lookup was still returning a server error.

To inspect the same blocks on a local node:

```sh
bitcoin-cli getblock "$(bitcoin-cli getblockhash 0)" 2
bitcoin-cli getblock "$(bitcoin-cli getblockhash 699999)" 2
```

### Block World

Later that day I started a separate design for exploring Bitcoin in 3D. I wanted to walk into a block, open one of its transactions like a room, and walk back out. The Next.js and React Three Fiber scaffold included block streaming and a height search so you could skip ahead. My August run records cover the local block explorer. Block World reached the scaffold stage.
