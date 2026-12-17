"""Exact variance of the number h of diagonal attacks of a uniform random
permutation of N, by exact counting with rational arithmetic, and its closed
form by interpolation.  Var(h) N(N-1)(N-2)(N-3) is a polynomial in N of degree
at most 6 (the counts are Ehrhart polynomials of integral polytopes), so seven
values determine it; the rest are checks.  Writes vp_variance_exact.json."""
import json
from fractions import Fraction as F
from itertools import combinations
import sympy as sp

def var_h(N):
    pairs = {d: [(a, b) for a in range(N) for b in range(N) if abs(a - b) == d] for d in range(1, N)}
    T = {}; S = {}
    for d1 in range(1, N):
        for d2 in range(d1, N):
            t = sum(1 for (a, b) in pairs[d1] for (a2, c) in pairs[d2] if a2 == a and c != b)
            sdis = sum(1 for (a, b) in pairs[d1] for (c, d) in pairs[d2] if len({a, b, c, d}) == 4)
            T[d1, d2] = T[d2, d1] = t
            S[d1, d2] = S[d2, d1] = sdis
    rp = list(combinations(range(N), 2))
    Eh = sum(F(len(pairs[j - i]), N * (N - 1)) for i, j in rp)
    Eh2 = Eh                                   # p = q
    d3 = N * (N - 1) * (N - 2); d4 = d3 * (N - 3)
    for (i, j) in rp:
        for (k, l) in rp:
            if (i, j) == (k, l):
                continue
            common = {i, j} & {k, l}
            if common:
                Eh2 += F(T[j - i, l - k], d3)
            else:
                Eh2 += F(S[j - i, l - k], d4)
    return Eh, Eh2 - Eh * Eh

vals = {}
for N in range(4, 31):
    m, v = var_h(N)
    assert m == F(2 * N - 1, 3)
    vals[N] = v
    print(N, v, float(v) / N, flush=True)
n = sp.symbols('N')
res = {}
for par in (0, 1):
    pts = [(N, sp.Rational(vals[N].numerator, vals[N].denominator) * N * (N - 1) * (N - 2) * (N - 3)) for N in sorted(vals) if N % 2 == par and N >= 6]
    poly = sp.interpolate(pts[:7], n)
    ok = all(sp.simplify(poly.subs(n, N) - y) == 0 for N, y in pts)
    closed = sp.factor(poly / (n * (n - 1) * (n - 2) * (n - 3)))
    print("parity", par, "points", len(pts), "fits all:", ok, "degree", sp.degree(poly, n))
    print("  numerator:", sp.factor(poly))
    print("  Var/N expansion:", sp.series(sp.cancel(poly / (n * (n - 1) * (n - 2) * (n - 3))) / n, n, sp.oo, 3))
    res[par] = {"numerator": str(sp.factor(poly)), "fits_all": bool(ok), "points": len(pts)}
json.dump({"values": {str(N): str(v) for N, v in vals.items()}, "by_parity": res}, open("vp_variance_exact.json", "w"), indent=1)
