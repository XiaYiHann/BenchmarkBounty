"""Reconstruct the nine affected gold values from their underlying mathematics.

This is a post-hoc human-authored check of the final values, not an independent
model evaluation or a proof about every step in the original answers.
"""

import json
from fractions import Fraction as F
from math import comb, isqrt

from bounty.math500 import vsr


def sqrt_exact(n):
    a, b = isqrt(n.numerator), isqrt(n.denominator)
    if a * a != n.numerator or b * b != n.denominator:
        raise ValueError("Expected an exact square")
    return F(a, b)


def derive():
    population = range(1, 101)
    # For M230, Cauchy gives (8-e)^2 <= 4(16-e^2), hence e<=16/5.
    e = F(16, 5)
    witness = [(8 - e) / 4] * 4 + [e]
    if sum(witness) != 8 or sum(x * x for x in witness) != 16:
        raise ValueError("Not a feasible maximum")
    return {
        "M033": (
            F(125, 9) * F(3, 5) ** 7,
            "Geometric sequence with ratio 3/5 and seven transitions.",
        ),
        "M092": (
            comb(7, 4) * F(1, 5) ** 4 * F(4, 5) ** 3,
            "Choose four islands. Assume independent finds as in the binomial model.",
        ),
        "M162": (
            F(sum(i % 2 == 0 and i % 3 != 0 for i in population), 100),
            "Count even, non-multiples of three in the inclusive range.",
        ),
        "M230": (
            e,
            "Cauchy gives (8-e)^2 <= 4(16-e^2). Equality holds with four other entries of 6/5.",
        ),
        "M266": (
            F(sum(i % 3 == 0 for i in population), 100),
            "Count the 33 multiples of three among 100 integers.",
        ),
        "M326": (
            F(1, 2) ** 2 - F(2, 5) ** 2,
            "sin(B+A) sin(B-A) = sin(B)^2 - sin(A)^2.",
        ),
        "M331": (
            sqrt_exact(
                F(5, sqrt_exact(80 * 5))
                + sqrt_exact(F(845, 5)) / 9
                + sqrt_exact(F(45, 5))
            ),
            "Divide the three terms by sqrt(5). Their sum is 1/4 + 13/9 + 3. Take the positive square root.",
        ),
        "M388": (
            F(8**2 - 3**2, 2 * (8 - 3)),
            "The radicand is (8-3)(2x-11). Its first nonnegative point is 11/2.",
        ),
        "M496": (
            sqrt_exact(F(4**2 + 3**2, 12**2 + 5**2)),
            "For z=1+i the ratio of moduli is abs(4+3i)/abs(12+5i).",
        ),
    }


def check_examples():
    spec = vsr.contract()
    rows = vsr.inspect(spec, "v1")
    groups = vsr.summary(spec)["affected"]
    derivations = derive()
    out = {}
    for pid, keys in groups.items():
        idx = keys[0].split(".")[0]
        value, method = derivations[idx]
        group = [rows[k] for k in keys]
        if not all(
            vsr.fraction_value(r["reference"])
            == value
            == vsr.fraction_value(r["answer"])
            for r in group
        ):
            raise ValueError(f"Value does not agree for {idx}")
        out[idx] = dict(
            problem_id=pid, value=str(value), rows=len(group), method=method
        )
    if set(out) != set(derivations):
        raise ValueError("Unmatched question")
    return out


def main():
    print(json.dumps(check_examples(), indent=2))


if __name__ == "__main__":
    main()
