"""Independent check of the worked examples. Does not import the package."""

import itertools
import math
import sys

OPEN = {
    "P1": {"apple": "fruit", "banana": "fruit", "carrot": "veg", "daikon": "veg"},
    "P2": {"apple": "fruit", "banana": "fruit", "carrot": "vegetables", "daikon": "vegetables"},
    "P3": {"apple": "fruit", "banana": "fruit", "carrot": "fruit", "daikon": "other"},
    "P4": {"apple": "misc", "banana": "veg", "carrot": "veg", "daikon": "veg"},
}
CARDS = ["apple", "banana", "carrot", "daikon"]
failures: list[str] = []


def check(name: str, got: float, want: float, tol: float) -> None:
    if abs(got - want) > tol:
        failures.append(f"{name}: got {got}, want {want}")


pairs = list(itertools.combinations(CARDS, 2))
count = {p: sum(1 for m in OPEN.values() if m[p[0]] == m[p[1]]) for p in pairs}
dist = {p: 1 - count[p] / 4 for p in pairs}
for p, want in zip(pairs, [3, 1, 0, 2, 1, 3]):
    check(f"count {p}", count[p], want, 0)
check("mean similarity", sum(count.values()) / 24, 10 / 24, 1e-9)


def d(a: set[str], b: set[str]) -> float:
    return sum(dist[tuple(sorted((x, y)))] for x in a for y in b) / (len(a) * len(b))


clusters = [{c} for c in CARDS]
heights: list[float] = []
height_of: dict[tuple[str, str], float] = {}
while len(clusters) > 1:
    best = min(
        ((d(a, b), min(a), min(b), i, j)
         for (i, a), (j, b) in itertools.combinations(enumerate(clusters), 2)),
    )
    h, _, _, i, j = best
    for x in clusters[i]:
        for y in clusters[j]:
            height_of[tuple(sorted((x, y)))] = h
    heights.append(h)
    merged = clusters[i] | clusters[j]
    clusters = [c for k, c in enumerate(clusters) if k not in (i, j)] + [merged]
for got, want in zip(heights, [0.25, 0.25, 0.75]):
    check("average height", got, want, 1e-9)

xs = [dist[p] for p in pairs]
ys = [height_of[p] for p in pairs]
mx, my = sum(xs) / 6, sum(ys) / 6
sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
r = sxy / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
check("cophenetic r", r, (1 / 3) / math.sqrt(11 / 72), 1e-9)

consensus = {p: count[p] / 4 >= 0.5 for p in pairs}
for name, want in zip(OPEN, [5 / 6, 5 / 6, 4 / 6, 4 / 6]):
    agree = sum((OPEN[name][a] == OPEN[name][b]) == consensus[(a, b)] for a, b in pairs)
    check(f"agreement {name}", agree / 6, want, 1e-9)


def wilson(k: int, n: int) -> tuple[float, float]:
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, centre - half), min(1.0, centre + half)


for k, n, want in [(3, 4, (0.3006, 0.9544)), (4, 5, (0.3756, 0.9638)), (5, 5, (0.5655, 1.0))]:
    lo, hi = wilson(k, n)
    check(f"wilson {k}/{n} low", lo, want[0], 1e-3)
    check(f"wilson {k}/{n} high", hi, want[1], 1e-3)

CLOSED = ["ffvv", "ffvv", "fvvv", "fffv", "vfvv"]
expected = "ffvv"
ok = sum(1 for row in CLOSED for a, b in zip(row, expected) if a == b)
check("closed overall", ok / 20, 0.85, 1e-9)

if failures:
    print("MISMATCH")
    for line in failures:
        print(" ", line)
    sys.exit(1)
print("independent check: all examples match")
