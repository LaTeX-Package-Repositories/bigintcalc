#!/usr/bin/env python3
"""Write testdiv.tex with test cases for \\bigintcalcDiv.

Each line \\TestDiv{x}{y}{q} expects q = x / y, truncated toward zero
(as TeX's \\divide does).
"""

import argparse
import random

TEX_MAX = 2**31 - 1


def div_trunc(x, y):
    """Integer division truncated toward zero (Python's // floors)."""
    q = abs(x) // abs(y)
    return -q if (x < 0) != (y < 0) else q


def number(rng, length):
    """Random positive integer with exactly `length` digits."""
    return rng.randint(10**(length - 1), 10**length - 1)


def sparse_number(rng, length):
    """Positive integer with `length` digits, most of them zero."""
    digits = [str(rng.randint(1, 9))]
    digits += [str(rng.choice((0, 0, 0, rng.randint(1, 9))))
               for _ in range(length - 1)]
    return int("".join(digits))


# Each generator yields pairs (x, y) with x >= 0 and y > 0.

def cases_small(rng):
    """All small operands."""
    for y in range(1, 13):
        for x in range(0, 121):
            yield x, y


def divisors(rng):
    """Divisors: the special cases 1, 2, 4, then all lengths."""
    yield from range(1, 26)
    yield from (99, 100, 101, 125, 999, 1000, 1001, 12345, 99999, 100000)
    for length in (3, 5, 9, 10, 11, 20):
        yield number(rng, length)
        yield sparse_number(rng, length)


def cases_quotient_digits(rng):
    """x = q*y + r for every quotient digit (branches y, 2y, ..., 8y)
    and remainders at the edges."""
    for y in divisors(rng):
        for q in list(range(0, 11)) + [1234567890, 9876543210]:
            for r in (0, 1, y - 1):
                if 0 <= r < y:
                    yield q * y + r, y


def cases_zeros(rng):
    """Zeros in the quotient and zero partial remainders."""
    quotients = [101, 1001, 10001, 201, 2001, 105, 1005, 109, 1009,
                 100, 1000, 10**12, 10**12 + 1, 102030405060708090]
    for y in divisors(rng):
        for q in quotients + [sparse_number(rng, 15)]:
            for r in (0, 1, y - 1):
                if 0 <= r < y:
                    yield q * y + r, y


def cases_concatenated(rng):
    """x = y, k zeros, then more digits: the remainder becomes zero
    and zeros follow in the dividend."""
    for y in divisors(rng):
        for k in (1, 2, 3, 8):
            for tail in (0, 1, y - 1, y, y + 1):
                if tail >= 0:
                    yield int(f"{y}{'0' * k}{tail}"), y


def cases_boundaries(rng):
    """Powers of ten, all nines and TeX's number limit."""
    values = [TEX_MAX - 1, TEX_MAX, TEX_MAX + 1, 2**32, 2**63, 2**64]
    for n in (1, 2, 4, 8, 9, 10, 16, 30):
        values += [10**n - 1, 10**n, 10**n + 1, int("1" * n)]
    for x in values:
        for y in values + [1, 2, 3, 4, 5, 7, 9]:
            yield x, y


def cases_random(rng, count):
    """Random operands of random length."""
    for _ in range(count):
        x = number(rng, rng.randint(1, 40))
        y = number(rng, rng.randint(1, 20))
        yield x, y
        yield sparse_number(rng, rng.randint(1, 40)), y


def with_signs(rng, pairs):
    """Every pair as is; every seventh one also with negative signs."""
    for i, (x, y) in enumerate(pairs):
        yield x, y
        if i % 7 == 0:
            yield -x, y
            yield x, -y
            yield -x, -y


def generate(seed, count):
    rng = random.Random(seed)
    groups = (
        cases_small(rng),
        cases_quotient_digits(rng),
        cases_zeros(rng),
        cases_concatenated(rng),
        cases_boundaries(rng),
        cases_random(rng, count),
    )
    seen = set()
    for group in groups:
        for x, y in with_signs(rng, group):
            if (x, y) not in seen:
                seen.add((x, y))
                yield x, y, div_trunc(x, y)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-o", "--output", default="testdiv.tex",
                        help="output file (default: %(default)s)")
    parser.add_argument("--seed", type=int, default=1,
                        help="random seed (default: %(default)s)")
    parser.add_argument("--random", type=int, default=500, metavar="N",
                        help="rounds of random cases (default: %(default)s)")
    args = parser.parse_args()

    cases = list(generate(args.seed, args.random))
    with open(args.output, "w", encoding="ascii", newline="\n") as f:
        f.write("\\typeout{testdiv begin}\n")
        f.write("\\begin{qstest}{div}{div}\n")
        for x, y, q in cases:
            f.write(f"\\TestDiv{{{x}}}{{{y}}}{{{q}}}\n")
        f.write("\\end{qstest}\n")
        f.write("\\typeout{testdiv end}\n")
    print(f"{args.output}: {len(cases)} test cases")


if __name__ == "__main__":
    main()
