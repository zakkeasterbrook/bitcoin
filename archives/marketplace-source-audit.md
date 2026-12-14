# What survived of Bitcoin's early marketplace code

**Zakk Easterbrook · December 14, 2026**

The November 2008 prototype and the archived January 2009 client both define product and table inventory types. The interesting change is in how the code uses them. The January source still contains code to sign and publish product summaries, but its message dispatcher has no corresponding product publication handler.

## What the two snapshots contain

| Check | November 2008 prototype | January 2009 archive, protocol 101 |
|---|---|---|
| Inventory enumeration | `node.h:270–287` defines `MSG_PRODUCT = 4` and `MSG_TABLE = 5` | `net.h:301–318` retains both values and names |
| Inventory lookup | `main.cpp:1335–1336` checks both `mapProducts` and `mapTables` | `main.cpp:1599` still checks `mapProducts`. The table lookup is absent from that switch. |
| Peer disconnection | `node.cpp:211–216` removes the peer as a source for table and product records | `net.cpp:355–357` still removes the peer as a source for products |
| Product editor | The recovered prototype archive contains only five source and readme files | `ui.cpp:2287–2325` saves the detailed product, strips and signs a summary, and calls `AdvertStartPublish` |

The January `AdvertStartPublish` template in `net.h:819–832` can emit a `publish` command. The product details dialog tries to send `getdetails` in `ui.cpp:2432–2451`. I found no inbound branch for either command in the archived January `ProcessMessage` dispatcher. The separate `review` branch does deserialize a review and can relay it when accepted. The `checkorder` and `submitorder` branches are also present.

These are static observations about the recovered source. They establish which definitions, call sites, and handlers were present. They leave the shipped binary's behavior, client reachability, and actual 2009 network use open. A log entry giving the length of an `inv` payload would supply a byte count. Identifying a product or table inventory entry would require parsing the payload's type field.

## Reproduce the comparison

Use the [preserved November archive](originals/bitcoin-nov08-current.tgz) and the [January source archive](https://cdn.nakamotoinstitute.org/code/bitcoin-0.1.0.tgz). The January filename carries the v0.1.0 label while `serialize.h` declares protocol 101. Expected SHA-256 digests:

- November TGZ — `ababfeb72cf82ede27fd86a0eb330f3738afd7c5c9595e44a43570f32fcba5d7`
- January TGZ — `ce9da46516e3042741224a7f9061e3181a5a4d17abba72b6e82922af3753d756`

From a directory containing both archives, the following reads the relevant members without running the client.

```sh
sha256sum bitcoin-nov08-current.tgz bitcoin-0.1.0.tgz
tar -xOzf bitcoin-nov08-current.tgz node.h | rg -n -A 5 'MSG_TX = 1'
tar -xOzf bitcoin-0.1.0.tgz bitcoin/src/net.h | rg -n 'MSG_TX = 1|MSG_(PRODUCT|TABLE)|"publish"'
tar -xOzf bitcoin-0.1.0.tgz bitcoin/src/ui.cpp | rg -n 'AdvertStartPublish|"getdetails"'
tar -xOzf bitcoin-0.1.0.tgz bitcoin/src/main.cpp | rg -n 'strCommand ==|MSG_PRODUCT|MSG_TABLE'
```

See the [source-archive audit](source-code-audit.md) for the provenance and completeness of the November copy.
