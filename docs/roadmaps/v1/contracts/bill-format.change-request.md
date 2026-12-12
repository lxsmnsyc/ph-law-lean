# Change request: bill-format (from `bills`)

Status: built locally as a reading of the contract. Needs a line in the contract.

## Problem

The contract says Broken references lists every mention "that points to an article that is repealed or missing after the bill". It also says a bill that replaces an article with its own text "reports no change and exits 0". Both cannot hold. The text of 2022-08-23 already cites repealed Art. 80 from Arts. 12, 13, 24 and 68, so the literal rule makes every bill exit 1.

## Built

A mention is reported only when its (citing article, cited article) pair was not already broken before the bill. The cited article is shown as "which the bill repeals" (it had text before), "which is repealed" (new text cites an article that was already repealed) or "which does not exist". Pairs broken before the bill are not listed and do not change the exit code.

## Proposed contract text

Replace "that points to an article that is repealed or missing after the bill" with "that points to an article that is repealed or missing after the bill, unless the same article already pointed to it when it was repealed or missing before the bill".

## Also stated, not changed

- A `repeal` or `insert` edit adds nothing to Changed penalties; the contract says "each article the bill replaces".
- `--lean` on a bill that does not apply writes no file and exits 1.
- An inserted article has no position in `PhLaw.rpc.articles`, so the Lean state has one empty slot at the end per inserted id.
