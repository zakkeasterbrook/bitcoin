# Bitcoin Whitepaper: Verified October 2008 vs. March 2009 Comparison

Prepared from the two original PDF files supplied by Zakk Easterbrook. This comparison covers the **October 3, 2008 Bitcoin draft** and the **March 24, 2009 Bitcoin whitepaper**. It is **not** a comparison against the earlier, presently missing August 2008 `ecash.pdf` draft.

## Verification and provenance

| Property | October 3, 2008 | March 24, 2009 |
| --- | --- | --- |
| Source PDF | `2008-10-03-nakamoto-bitcoindraft.pdf` | `bitcoin(1).pdf` |
| Pages | 8 | 9 |
| Size | 183,697 bytes | 184,292 bytes |
| Creation timestamp (PDF metadata) | Oct. 3, 2008, 13:49:58 PDT | Mar. 24, 2009, 10:33:15 PDT |
| SHA-256 | `427c63b364c6db914cf23072a09ffd53ee078397b7c6ab2d604e12865a982faa` | `b1674191a88ec5cdd733e4240a81803105dc412d6c6708d53ab94fc248f4f553` |
| Email printed on first page | `satoshi@vistomail.com` | `satoshin@gmx.com` |

Both hashes match the recognized historical copies; the October PDF is also archived at <https://gwern.net/doc/bitcoin/2008-10-03-nakamoto-bitcoindraft.pdf> and the March copy at <https://bitcoin.org/bitcoin.pdf>. The PDF metadata *records* when the PDFs were exported; it is not, by itself, proof of the precise date on which any wording was composed.

## Complete list of substantive wording changes

The table below groups contiguous wording edits. It **excludes differences caused only by page breaks and the resulting movement of unchanged diagram text across adjacent section headings**. No changes were detected in the contents of the diagrams or equations using the extracted-text comparison, but their graphical placement should be checked visually in the original PDFs.

| No. | Location | October 2008 wording | March 2009 wording | Interpretation |
| --- | --- | --- | --- | --- |
| 1 | First page, contact | `satoshi@vistomail.com` | `satoshin@gmx.com` | Contact address changed. |
| 2 | Abstract, opening | `without the burdens of going through a financial institution` | `without going through a financial institution` | Removes three words. |
| 3 | Abstract, trust | `a trusted party is still required` | `a trusted third party is still required` | Makes the reference to a third party explicit. |
| 4 | Abstract, security assumption | `As long as honest nodes control the most CPU power on the network, they can generate the longest chain and outpace any attackers.` | `As long as a majority of CPU power is controlled by nodes that are not cooperating to attack the network, they'll generate the longest chain and outpace attackers.` | Substantive clarification of the attack/non-cooperation condition. |
| 5 | Abstract, message delivery | `Messages are broadcasted on a best effort basis` | `Messages are broadcast on a best effort basis` | Grammatical edit. |
| 6 | §4 Proof-of-Work and §6 Incentive | Difficulty-adjustment paragraph originally at the *end of §6* | Identical paragraph moved to *end of §4* | Structural relocation, not a change to the difficulty formula. |
| 7 | §5 Network, step 1 | `New transactions are broadcasted to all nodes.` | `New transactions are broadcast to all nodes.` | Grammatical edit. |
| 8 | §6 Incentive, fee model | No fee-transition paragraph at this position | Adds a paragraph defining transaction fees and explaining that they could replace coin issuance as the incentive | Most significant new substantive passage. |
| 9 | §6 Incentive, honesty sentence | `The incentive may also help encourage nodes to stay honest.` | `The incentive may help encourage nodes to stay honest.` | Removes `also`, consistent with the new preceding fee paragraph. |
| 10 | §8 Simplified Payment Verification | `While network nodes can verify transactions for themselves and are only vulnerable to reversal, the simplified method ...` | `While network nodes can verify transactions for themselves, the simplified method ...` | Removes an asserted vulnerability qualifier. |
| 11 | §8 Simplified Payment Verification | `full block and reported transactions` | `full block and alerted transactions` | Changes the description of the transactions involved in an alert. |

### Full text of the new fee paragraph

Added to §6, **March 2009 only**:

> The incentive can also be funded with transaction fees. If the output value of a transaction is less than its input value, the difference is a transaction fee that is added to the incentive value of the block containing the transaction. Once a predetermined number of coins have entered circulation, the incentive can transition entirely to transaction fees and be completely inflation free.

### Full text of the relocated difficulty paragraph

The following wording is **identical** in the two PDFs. It moves from §6 in October to §4 in March:

> To compensate for increasing hardware speed and varying interest in running nodes over time, the proof-of-work difficulty is determined by a moving average targeting an average number of blocks per hour. If they're generated too fast, the difficulty increases.

## Section-by-section audit

| Section | Substantive text change? | Notes |
| --- | --- | --- |
| Title, author, abstract | Yes | Email and abstract changes detailed above. The title and author name are unchanged. |
| 1. Introduction | No | Identical extracted wording. |
| 2. Transactions | No | Identical extracted wording. |
| 3. Timestamp Server | No | Identical extracted wording. |
| 4. Proof-of-Work | Moved text in | Difficulty paragraph was placed here; no alteration to its words. |
| 5. Network | Yes | `broadcasted` → `broadcast`. Block diagram content is unchanged; its placement relative to the heading shifts with pagination. |
| 6. Incentive | Yes | Added transaction-fee paragraph; removed `also`; relocated unchanged difficulty paragraph to §4. |
| 7. Reclaiming Disk Space | No | Wording unchanged. Merkle-tree diagram appears adjacent to the §7/§8 boundary differently in extraction. |
| 8. Simplified Payment Verification | Yes | Two wording changes described above. |
| 9. Combining and Splitting Value | No | Wording unchanged; an adjacent illustration shifts position relative to section-heading extraction. |
| 10. Privacy | No | Wording unchanged. |
| 11. Calculations | No | Explanatory wording and mathematical text unchanged; an adjacent illustration shifts position relative to section-heading extraction. |
| 12. Conclusion | No | Identical extracted wording. |
| References | No | Identical extracted wording. |

## Research interpretation

1. **The March PDF adds a more explicit treatment of the fee-funded future of mining.** The October PDF already describes the generation of new coins and mining incentives, but not the later fee-transition paragraph. The wording change **does not establish** when Satoshi first implemented or understood fees.
2. **The revised abstract is more explicit about a non-cooperating honest majority.** This is a change in *phrasing*, not proof that the protocol itself changed between these two files.
3. **The difficulty paragraph moves into the Proof-of-Work section without changing wording.** This appears to be a structural/editorial improvement.
4. **No wording change was detected in §3 Timestamp Server.** These documents do not directly establish any particular miner's clock-setting strategy in the first 50,000 blocks; that question requires independent analysis of blockchain headers and mining attribution assumptions.
5. These edits are **historical, not new discoveries**. Any original claim should come from a new, independently reproducible observation—not from representing known edits or text-extraction artifacts as previously unknown.

## Audit method and limits

The PDFs were checked using `pdfinfo` and `sha256sum` on the original bytes. Text was extracted using Poppler's `pdftotext -raw`; page-number lines and ordinary line-wrapping/hyphenation were normalized. The text was separated by the 12 titled sections and References. Each section's whitespace-delimited token sequence was compared using Python's `difflib.SequenceMatcher(autojunk=False)`.

The initial raw token comparison flagged unchanged diagram labels as insertions/deletions at a few *section boundaries* where pagination had changed. Those were identified as extraction-placement artifacts because the same diagram tokens occur verbatim at the adjacent boundary. The move of the unchanged difficulty paragraph was likewise classified as a relocation, not two separate wording edits. The full substantive edit list above preserves every remaining word-level change found with this method.

The PDF-to-text approach may not reveal graphical differences, invisible PDF objects, font changes, or exact position changes. For those, render or visually overlay the actual pages. The October file's recorded creation date and recognized SHA-256 support its provenance, but should not be treated as independent cryptographic proof of authorship.
