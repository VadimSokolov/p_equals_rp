"""Large and moderate deviations of the number h of diagonal attacks of a
uniform random permutation.

  psi_N(beta) = (1/N) log E exp(-beta h)            (pressure, finite N)
  I_N(c)      = sup_{beta >= 0} [ -beta c - psi_N(beta) ]   (Chernoff rate)

Exact for N = 8, 9 by enumeration; by thermodynamic integration of E_beta[h]
from a Metropolis chain for larger N; cumulants of h by direct simulation.
Writes vp_ldp.json."""
import itertools, json, math
import numpy as np
from vp_queens import Board
from vp_ce import attacks

rng = np.random.default_rng(2026)
out = {}
exactQ = {8: 92, 9: 352, 12: 14200, 16: 14772512, 20: 39029188884, 24: 227514171973736}

# ---- exact, by enumeration
for N in (8, 9):
    hs = np.array([attacks(np.array(p)) for p in itertools.permutations(range(N))])
    cnt = np.bincount(hs).astype(float); pm = cnt / cnt.sum(); s = np.arange(len(pm))
    betas = np.concatenate((np.linspace(0, 12, 2401), [60.0]))
    psi = np.array([math.log(np.sum(pm * np.exp(-b * s))) / N for b in betas])
    rows = []
    for lev in range(0, 7):
        c = lev / N
        chern = float(np.max(-betas * c - psi))
        true = -math.log(pm[: lev + 1].sum()) / N
        rows.append({"s": lev, "c": c, "chernoff": chern, "true": true})
    out[f"exact_{N}"] = {"mean": float((pm * s).sum()), "var": float((pm * s * s).sum() - (pm * s).sum() ** 2),
                         "H_over_N": -math.log(pm[0]) / N, "rows": rows}
    print(N, out[f"exact_{N}"]["var"] / N, [(r["s"], round(r["chernoff"], 3), round(r["true"], 3)) for r in rows], flush=True)

# ---- cumulants of h by simulation
def sample_h(N, n):
    res = []
    for _ in range(0, n, 20000):
        p = np.argsort(rng.random((20000, N)), axis=1)
        i = np.arange(N)
        tot = np.zeros(20000)
        for arr in (p + i, p - i):
            a = np.sort(arr, axis=1)
            run = np.zeros(20000)
            for j in range(1, N):
                run = (run + 1) * (a[:, j] == a[:, j - 1])
                tot += run
        res.append(tot)
    return np.concatenate(res)
cum = {}
for N in (10, 20, 50, 100, 200, 400):
    h = sample_h(N, 200000 if N <= 200 else 100000)
    m, v = h.mean(), h.var()
    k3 = np.mean((h - m) ** 3)
    cum[N] = {"mean_over_N": m / N, "exact_mean_over_N": (2 * N - 1) / (3 * N), "var_over_N": v / N, "k3_over_N": k3 / N,
              "var_over_mean": v / m}
    print("cum", N, cum[N], flush=True)
out["cumulants"] = cum

# ---- thermodynamic integration
betas = np.linspace(0, 6, 31)
ti = {}
for N in (12, 16, 20, 24):
    b = Board(N, rng)
    means = []
    for beta in betas:
        tot = 0.0; n = 0
        for step in range(170000):
            i, j = b.pair(); h0 = b.h
            b.swap(i, j)
            d = b.h - h0
            if d > 0 and rng.random() >= math.exp(-beta * d):
                b.swap(i, j)
            if step >= 20000:
                tot += b.h; n += 1
        means.append(tot / n / N)
    means = np.array(means)
    psi = -np.concatenate(([0.0], np.cumsum(0.5 * (means[1:] + means[:-1]) * np.diff(betas))))
    H = (math.lgamma(N + 1) - math.log(exactQ[N])) / N
    # rate function: sup over the grid and the endpoint beta = infinity (value H at c = 0 only)
    cs = np.round(np.arange(0, 0.65, 0.05), 2)
    I = [float(max(np.max(-betas * c - psi), H if c == 0 else -np.inf)) for c in cs]
    ti[N] = {"betas": betas.tolist(), "mean_h_over_N": means.tolist(), "psi": psi.tolist(), "H_over_N": H,
             "psi_at_6": float(psi[-1]), "c": cs.tolist(), "I": I}
    print("ti", N, "H/N", round(H, 4), "-psi(6)", round(-psi[-1], 4), [round(x, 3) for x in I], flush=True)
out["ti"] = ti
json.dump(out, open("vp_ldp.json", "w"), indent=1)
