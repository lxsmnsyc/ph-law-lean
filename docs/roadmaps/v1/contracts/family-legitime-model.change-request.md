# Change request: family-legitime-model

From: `family-legitime` worker. Contract version 1.

## Problem

The contract says `spurious_gains`: for every combination where the Civil model gives a spurious child something and makes no cut, Art. 176 gives that child exactly 5/4 of it. This is false when no legitimate child survives.

Without a legitimate child, Civil Code Arts. 894, 896, 899 and 901 give "the illegitimate children" a class total that is split equally per head. In the Civil model with only spurious children, each one gets total/k. Under Art. 176 each child is a natural child and also gets total/k. The two are equal, not 5/4. Example: no legitimate child, spouse, two illegitimate children: 1/6 against 1/6. A scan of up to 3 per class found 12 such cases (with legit 0 and 1 to 3 illegitimate children, every ascendants and spouse combination).

The 5/4 ratio holds when a legitimate child survives, because there the shares come from Art. 895 pars. 1 and 2 (1/2 against 4/5 of 1/2).

## What the worker did

- `spurious_gains` takes the hypothesis `s.legit ≠ 0`, and the hypothesis that Art. 176 makes no cut. Without the second the 5/4 claim fails when Art. 176's larger shares trigger the cut. The Civil model making no cut then follows.
- `spurious_same_without_legit` is added: with `s.legit = 0` and no cut, the shares are equal.
- Both are bounded: up to 10 legitimate and 10 illegitimate children, by `decide +kernel`, because the Civil model's definitions are private and cannot be unfolded from outside. The contract did not give a bound.
- `illegit_half_legit` takes the added hypothesis `s.illegit ≠ 0`, since with no illegitimate child the share is nil.

## Suggested contract text

Replace the `spurious_gains` bullet with the two theorems above and add `illegit_half_legit`'s hypothesis.
