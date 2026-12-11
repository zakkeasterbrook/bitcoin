# Timestamping research artifacts

For an original document, retain the exact bytes and compute SHA-256 before publication. OpenTimestamps can create a detached proof using `ots stamp file.pdf`, later upgraded with `ots upgrade file.pdf.ots` and verified with `ots verify file.pdf.ots`. Preserve the original and proof together. A confirmed timestamp establishes existence by an anchored time, not authorship or truth. No proof has yet been generated for these papers.
