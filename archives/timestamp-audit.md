# Seven-minute archive discrepancy

November 24, 2026. Nine P2P Research email records imported into SNI have a uniform +420-second UTC conversion error. Five are Satoshi messages. Forty Cryptography List records with original dates converted correctly; 23 records lacking original_date were excluded.

| ID | Date (2009) | Original CET | Correct UTC | Archived UTC |
|---|---|---|---|---|
|64|Feb 11|23:30:54|22:30:54|22:37:54|
|65|Feb 12|03:08:30|02:08:30|02:15:30|
|66|Feb 12|08:40:53|07:40:53|07:47:53|
|67|Feb 12|20:01:24|19:01:24|19:08:24|
|68|Feb 12|21:01:03|20:01:03|20:08:03|
|69|Feb 13|03:31:20|02:31:20|02:38:20|
|70|Feb 13|07:12:18|06:12:18|06:19:18|
|71|Feb 13|19:29:45|18:29:45|18:36:45|
|72|Feb 13|19:45:41|18:45:41|18:52:41|

The five raw Satoshi Date headers and hexadecimal Message-ID prefixes agree with corrected times. Import commit 9c5849c5aac85abf1891bc876567d129bf573eda (August 15, 2024). A pytz localization mistake reproduces the offset, but the original importer was not recovered. Bitcoin Years activity data inherited the five shifted timestamps. No identity or location follows. Prior searches found no explicit report of this exact discrepancy; worldwide priority is not established.
