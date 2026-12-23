# Division with zeros in the quotient

Fixed in v1.6 (2026/12/23). The code of `\BIC@ProcessDiv` in v1.4 (2013)
and v1.5 (2019) has the bug.

## Symptom

`\bigintcalcDiv` returns a wrong quotient or raises TeX errors for some
operands with a zero in the quotient:

| Call                      | v1.5  | Correct |
|---------------------------|-------|---------|
| `303 / 3`                 | 103   | 101     |
| `1503 / 3`                | 503   | 501     |
| `3003 / 3`                | 1039  | 1001    |
| `10010 / 10`              | 1009  | 1001    |
| `306091215182124270 / 3`  | cascade of "Undefined control sequence" | 102030405060708090 |

`\bigintcalcMod` is affected too, because it computes `x - y * (x / y)`
with `\bigintcalcDiv` for divisors greater than 2.

The divisors 1, 2 and 4 are not affected. They are handled by shifting
(`\BIC@@Shr`) instead of long division.

## Background

`\BIC@ProcessDiv` does long division, one quotient digit per step. Its
first argument is the partial remainder `r`, which already includes the
current digit of the dividend `x`. Each step

1. determines the quotient digit by comparing `r` with `y`, `2y`, `4y`,
   `6y` and `8y`, subtracting one of the even multiples if needed, and
2. builds the next partial remainder from what is left and the next digit
   of `x`.

The comparisons use `\BIC@PosCmp`, which compares the **number of digits
first**. It therefore requires numbers without leading zeros.

## Cause

If `r` is an exact multiple of `y` (`1y` to `9y`), nothing is left. The
code then passes the next digit of `x` on alone as the new partial
remainder. This is correct, also if that digit is `0`.

The problem is the following step. If `r < y`, the branch "y > #1" appends
the next digit by writing `{#1#2}`. With `r = 0` this produces `0d`, a
number with a leading zero. As long as such a string has no more digits
than `y`, the comparison still gives the right answer. Once it has more
digits, `\BIC@PosCmp` considers it larger than `y`.

Partial remainders, taken from a `\tracingmacros` run:

| Call         | Partial remainders       | Result |
|--------------|--------------------------|--------|
| `303 / 3`    | `3`, `0`, `03`           | 103    |
| `1503 / 3`   | `1`, `15`, `0`, `03`     | 503    |
| `10010 / 10` | `10`, `0`, `01`, `010`   | 1009   |

- `303 / 3`: `03` counts as larger than `3`, the last digit becomes 3
  instead of 1.
- `10010 / 10`: `01` still compares correctly with `10`, because both have
  two digits. `010` has three digits and fails.

A wrong comparison does not always give a wrong result (`909 / 9` returns
101). It can also lead to subtracting a larger number from a smaller one.
The result of that is not a number, which explains the cascade of errors.

## Fix

A zero remainder is no longer prefixed to the next digit. In the branch
"y > #1" of `\BIC@ProcessDiv`:

```latex
\ifx0#1% remainder is zero: do not prefix it to #2
  \BIC@AfterFiFiFi{%
    \BIC@ProcessDiv#2#3!#40!#5!%
  }%
\else
  ... % as before with {#1#2}
\fi
```

- A partial remainder that starts with `0` is exactly `0`, so testing the
  first token is enough. If `#1` does not start with `0`, its digits are
  skipped as part of the false branch.
- Here the quotient `#4` is never empty, because a zero remainder only
  occurs after a quotient digit has been found. So `0` is always appended
  to the quotient.
- The additional conditional needs one more level of the helper macros:
  `\BIC@AfterFiFiFiFi`.

This is the only place that needs a change. Subtractions that are followed
by appending a digit to their result always leave a non-zero remainder.

## Tests

- `testfiles/bigintcalc-div.lvt`: regression test for `Div` and `Mod`, run
  by `l3build check`.
- `tools/stress.py`: runs `\bigintcalcDiv` with 11849 generated cases from
  `tools/testdiv.py`.

The official tests did not find the bug. In addition, `\TestDivBig` in
`bigintcalc-test2.lvt` never ran its check of `\BigIntCalcDiv`, because the
call of `\x` was missing. This is fixed too.
