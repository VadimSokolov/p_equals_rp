"""NOTE: vp_run_all.json holds the authors' outputs, from which the numbers in the chapters are taken, except for the nested_queens entries (nested_mean, nested_sd), which are not used in the chapters. vp_run_all_hopper.json is a rerun on Hopper with the same seeds; it agrees on every part that comes before the first call of nested_queens in the generator stream (the density of states, Wang Landau, multicanonical, the 1/k ensemble, the half and half fraction) and differs from the first call of nested_queens on, because the authors' nested_queens entries were produced by a version of nested_queens other than the one in vp_queens.py.
Reproduce the two examples of the vertical likelihood paper and run the
energy level methods on N queens.  Writes vp_run_all.json."""
import json, math, sys, time
import numpy as np
from vp_vlmc import (NormalExp, TNormal, Flat, Power, Bridge, Default, naive_mc,
                  weighted_slice, harmonic_mean, nested, chib_t)
from vp_queens import wang_landau, multicanonical, one_over_k, nested_queens

rng = np.random.default_rng(20261124)
out = {}


def summarise(vals, truth):
    v = np.array(vals)
    return {"mean": float(v.mean()), "rmse": float(np.sqrt(np.mean((v - truth) ** 2))),
            "rel_rmse": float(np.sqrt(np.mean((v - truth) ** 2)) / truth)}


# ---- Example 6.1
p1 = NormalExp(a=10.0, sigma=5.0, tau=100.0)
Z1 = math.exp(p1.logZ_true())
reps, n, burn = 100, 10000, 500
ex1 = {"logZ_true": p1.logZ_true()}
ex1["naive"] = summarise([naive_mc(p1, n, rng) for _ in range(reps)], Z1)
for eta in (1e-1, 1e-2, 1e-4):
    ex1[f"default_eta_{eta:g}"] = summarise(
        [weighted_slice(p1, Default(p1, eta), n, burn, rng)[0] for _ in range(reps)], Z1)
ex1["power_0.5"] = summarise([weighted_slice(p1, Power(0.5), n, burn, rng)[0] for _ in range(reps)], Z1)
ex1["bridge_0.5_flat"] = summarise(
    [weighted_slice(p1, Bridge(0.5 * p1.Lmax, Flat()), n, burn, rng)[0] for _ in range(reps)], Z1)
ex1["harmonic"] = summarise([harmonic_mean(p1, n, burn, rng) for _ in range(reps)], Z1)
ex1["nested_K20"] = summarise([nested(p1, 20, 400, rng) for _ in range(reps)], Z1)
out["example_6_1"] = ex1
print('6.1', json.dumps(ex1), flush=True)

# ---- Example 6.2
p2 = TNormal(d=50, nu=2.0, tau=1.0)
Z2 = math.exp(p2.logZ_true())
reps, n, burn = 50, 10000, 1000
ex2 = {"Z_true": Z2}
ex2["harmonic"] = summarise([harmonic_mean(p2, n, burn, rng) for _ in range(reps)], Z2)
ex2["chib"] = summarise([chib_t(p2, n, burn, rng) for _ in range(reps)], Z2)
ex2["nested_K50_n10000"] = summarise([nested(p2, 50, 10000, rng) for _ in range(reps)], Z2)
ex2["weighted_slice_eta_0.01"] = summarise(
    [weighted_slice(p2, Default(p2, 0.01), n, burn, rng)[0] for _ in range(reps)], Z2)
ex2["weighted_slice_eta_1e-30"] = summarise(
    [weighted_slice(p2, Default(p2, 1e-30), n, burn, rng)[0] for _ in range(reps)], Z2)
ex2["power_0.5"] = summarise([weighted_slice(p2, Power(0.5), n, burn, rng)[0] for _ in range(reps)], Z2)
# Corollary 5: with W = 1/Z the ordinate chain moves up or down with probability 1/2
_, ys = weighted_slice(p2, Default(p2, 1e-300), 20000, 1000, rng)
ex2["corollary5_frac_up"] = float(np.mean(np.diff(ys) > 0))
out["example_6_2"] = ex2
print('6.2', json.dumps(ex2), flush=True)

# ---- N queens
exact = {6: 4, 8: 92, 10: 724, 12: 14200}
q = {}
for N in (8, 10, 12):
    t = time.time()
    logg, vis = wang_landau(N, rng, f_final=1e-5)
    wl = math.exp(logg[0])
    mc, seen = multicanonical(N, logg, vis, 400000, rng)
    ok, seen2 = one_over_k(N, logg, vis, 400000, rng)
    ns = [math.exp(nested_queens(N, 300, rng)[0]) for _ in range(5)]
    q[N] = {"exact": exact[N], "wang_landau": wl,
            "multicanonical": math.exp(mc[0]) if seen[0] else None,
            "one_over_k": math.exp(ok[0]) if seen2[0] else None,
            "nested_mean": float(np.mean(ns)), "nested_sd": float(np.std(ns)),
            "H_nats": math.lgamma(N + 1) - math.log(exact[N]),
            "seconds": round(time.time() - t, 1)}
    print('queens', N, q[N], flush=True)
out["queens"] = q

json.dump(out, open("vp_run_all.json", "w"), indent=1)
print(json.dumps(out, indent=1))
