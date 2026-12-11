# Change request: penalty-model (from isl)

## Problem

`lowerDegree` returns a block of three periods for a penalty of two periods. The block is `ofRungs n (n + 2)`. Art. 61 rules 4 and 5 give a penalty of two periods a next lower degree of two periods.

Effect on `isl` (see `PhLaw.Isl.two_period_lowerDegree_differs`):

- Estafa, Art. 315 first paragraph (prision correccional maximum to prision mayor minimum): the model's lower degree is prision correccional medium, minimum and arresto mayor maximum, so the minimum range starts at 4 months and 1 day. Settled practice (Corpuz v. People, 2014, en banc) takes prision correccional minimum and medium, starting at 6 months and 1 day.
- Theft, prision correccional minimum and medium: the model gives all of arresto mayor. Practice takes arresto mayor medium and maximum.

## Proposal

Make `lowerDegree` return a block as wide as the given penalty when it spans two periods (rungs `l + 1` to `l + 2`, as in Art. 61 rule 4 for two periods of different penalties and rule 5 by analogy for two periods of one penalty). Keep the three-period block for a whole divisible penalty and the one-rung step for indivisible ones. The lowered penalty may still be banishment (destierro), which `isl` treats as having no minimum.

`isl` adapts locally: it keeps the model's range, labels it so, and proves the difference.

## Decision

Accepted 2026-12-11. Node `penalty-two-period` makes the change and bumps the contract to v3. Affected: `isl` (drop the model label on two-period minimum ranges, restate `isl-two-period-lower-degree-gap`).
