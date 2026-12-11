# Read-only Bitcoin Core inspection

New examples added December 2026; not a historical mining log.

```sh
bitcoin-cli getblockchaininfo
bitcoin-cli getnetworkinfo
bitcoin-cli getchaintips
bitcoin-cli getblockheader "$(bitcoin-cli getblockhash 0)"
bitcoin-cli getblock "$(bitcoin-cli getblockhash 30178)" 2
```

Check `pruned`, `initialblockdownload`, `blocks` and `headers` before interpreting coverage. Use local cookie authentication; never expose RPC to the public internet or commit credentials. Block timestamps are miner-supplied, not exact observation times. The raw block parser reads unencrypted mainnet files; recent Core versions may XOR block files and require local decoding. File order is not chain order.
