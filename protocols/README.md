# Protocol drafts

- [BitBucks](bitbucks.md). In April 2025 I sketched a 1,000-sat bearer note you could tap with an NFC reader.
- [SatScroll](../papers/SatScrolls-public.pdf). My 2025 draft explored signing records, linking them by hash, and anchoring them to Bitcoin. It also asked how much weight to give a record when someone has put money behind it.
- **BESIGN**. My August 2025 design started with a local hash of a document. A wallet would sign a standard message using BIP-322, and a `.besign.json` receipt would carry the information needed to verify it. I also sketched an OpenTimestamps step for dating the receipt.
- [Scroll](../papers/Scroll-Whitepaper-Renderer.pdf). The May 4, 2026 draft describes how to reconstruct a document from structured records. The [source text](scroll/content_full_detailed.jsonl) credits Solomon as the displayed author and Zakk Easterbrook as the originator.

[Scroll](https://github.com/zakkeasterbrook/scroll-preservation) explores how to recover a signed document after its publisher disappears. The offline demo lets you disconnect a simulated host and verify the recovered text.
