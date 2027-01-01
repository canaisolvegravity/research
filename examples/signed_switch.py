"""Exact, synthetic teaching example. Not a gravity model or observation.

X: binary input, S: binary context, Y: binary outcome, all in {-1, +1}.
The signed switch sets Y = S * X. Enumerate weighted rows, not samples.
Python 3.9+; standard library only. No network, data files, or randomness.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Iterable, Optional, Tuple

SIGNS = (-1, 1)


@dataclass(frozen=True)
class Row:
    x: int
    s: int
    y: int
    weight: int = 1

    def __post_init__(self):
        if any(type(v) is not int or v not in SIGNS for v in (self.x, self.s, self.y)):
            raise ValueError("x, s and y must be integer signs (-1 or +1)")
        if type(self.weight) is not int or self.weight <= 0:
            raise ValueError("weight must be a positive integer")


@dataclass(frozen=True)
class Result:
    pooled: Fraction
    minus: Fraction
    plus: Fraction


def mean(rows: Iterable[Row], x: int, s: Optional[int] = None) -> Fraction:
    """E[Y | X=x] or E[Y | X=x, S=s], using positive integer weights."""
    if type(x) is not int or x not in SIGNS:
        raise ValueError("x must be an integer sign")
    if s is not None and (type(s) is not int or s not in SIGNS):
        raise ValueError("s must be an integer sign or None")
    selected = [r for r in rows if r.x == x and (s is None or r.s == s)]
    total = sum(r.weight for r in selected)
    if not total:
        raise ValueError("empty conditioning cell: cannot calculate mean")
    return Fraction(sum(r.y * r.weight for r in selected), total)


def contrast(rows: Iterable[Row], s: Optional[int] = None) -> Fraction:
    """Half of the conditional mean difference; equals delta P(Y=+1).

    With binary Y, E[Y] = 2 P(Y=+1) - 1, so this contrast lies in [-1,1].
    No causal interpretation is implied outside this constructed example.
    """
    data = tuple(rows)
    return (mean(data, 1, s) - mean(data, -1, s)) / 2


def summarize(rows: Iterable[Row]) -> Result:
    data = tuple(rows)
    return Result(contrast(data), contrast(data, -1), contrast(data, 1))


def signed_switch(plus_weight: int = 1, minus_weight: int = 1) -> Tuple[Row, ...]:
    """Y = S*X, with the same context weights for each input."""
    return tuple(Row(x, s, s * x, plus_weight if s == 1 else minus_weight)
                 for x, s in product(SIGNS, repeat=2))


def independent_outcome() -> Tuple[Row, ...]:
    """Negative control 1: all (X,S,Y) triples equally weighted."""
    return tuple(Row(x, s, y) for x, s, y in product(SIGNS, repeat=3))


def irrelevant_label() -> Tuple[Row, ...]:
    """Negative control 2: actual switch T retained only in constructing Y.

    Replace observed S by an independent fair label L; both labels contain
    both true contexts exactly. This preserves pooled (X,Y) counts up to a
    common factor but removes the relation to the observed label. It does
    NOT imply the true, unobserved T has no conditional dependence.
    """
    return tuple(Row(x, label, true_s * x)
                 for x, true_s, label in product(SIGNS, repeat=3))


def fixed_sign() -> Tuple[Row, ...]:
    """Positive comparison: Y=X in both contexts (no sign reversal)."""
    return tuple(Row(x, s, x) for x, s in product(SIGNS, repeat=2))


def cases():
    """Expected values are specified separately from the calculation."""
    f = Fraction
    return (
        ("balanced signed switch", signed_switch(), Result(f(0), f(-1), f(1))),
        ("negative: independent outcome", independent_outcome(), Result(f(0), f(0), f(0))),
        ("negative: irrelevant label", irrelevant_label(), Result(f(0), f(0), f(0))),
        ("positive: fixed sign", fixed_sign(), Result(f(1), f(1), f(1))),
        ("sensitivity: + context 3:1", signed_switch(3, 1), Result(f(1, 2), f(-1), f(1))),
    )


def check_case(name: str, rows: Iterable[Row], expected: Result) -> Result:
    actual = summarize(rows)
    if actual != expected:
        raise RuntimeError(f"{name}: expected {expected}, got {actual}")
    return actual


def fmt(value: Fraction) -> str:
    return ("+" if value > 0 else "") + str(value)


def main() -> int:
    print("SIGNED SWITCH | Synthetic teaching example (not gravity evidence)")
    print("D = P(Y=+1 | X=+1) - P(Y=+1 | X=-1)")
    print("Conditional D uses the indicated S. All arithmetic is exact.")
    print(f"{'Case':33} {'Pooled':>8} {'S=-1':>8} {'S=+1':>8}  Check")
    print("-" * 67)
    for name, rows, expected in cases():
        r = check_case(name, rows, expected)
        print(f"{name:33} {fmt(r.pooled):>8} {fmt(r.minus):>8} {fmt(r.plus):>8}  PASS")
    print("\nA zero pooled contrast does not rule out conditional dependence.")
    print("All five constructed cases matched their exact expected values.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
