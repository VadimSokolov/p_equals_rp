"""NOTE: vp_run_check.json was replayed in full on Hopper on 17 December 2026 with the shipped vp_queens.py and vp_ce.py, the same seed 11 and the same order of calls (vp_run_check_hopper.py, part replay, job 4499612), and every entry reproduced to the last bit, the nested ones included. An earlier note here said that nested_profile_N8 and profile came from another version of nested_queens; that was carried over from vp_run_all.py and vp_run_more.py, where the disagreement is real, and it is wrong for this file. Figure profile, the last column of the rate table of the chapter on the attack count and the check at N = 8 are nevertheless taken from vp_run_mix.json, which averages many independent runs rather than one stream. The spread of the cross entropy entries over independent seeds is in vp_run_check_hopper.json.
Checks by exhaustive enumeration, the corrected vertical profile, and the
cross entropy experiments.  Writes vp_run_check.json."""
import itertools, json, math, time
import numpy as np
from scipy import special
from vp_queens import nested_queens
from vp_ce import attacks, ce_solve, sis_count, ce_count
rng = np.random.default_rng(11)
out = {}
# exact density of states by enumeration
for N in (8, 9):
    hs = np.array([attacks(np.array(p)) for p in itertools.permutations(range(N))])
    cnt = np.bincount(hs)
    out[f"exact_N{N}"] = {"Q": int(cnt[0]), "mean_h": float(hs.mean()), "formula": (2 * N - 1) / 3,
                          "log_cum": [float(x) for x in np.log(np.cumsum(cnt) / len(hs))[:8]]}
    print(N, out[f"exact_N{N}"], flush=True)
# nested profile against the exact one at N = 8
prof = np.mean([[nested_queens(8, 500, rng, 60, path=True)[2].get(s, np.nan) for s in range(8)] for _ in range(6)], axis=0)
out["nested_profile_N8"] = [float(x) for x in prof]
print("profile8", out["nested_profile_N8"], flush=True)
# posterior location in the t example
r2 = 7.25
out["t50_prior_mass_at_mode"] = float(special.gammainc(25, r2 / 2))
# profiles for the figure
P = {}
for N in (12, 16, 20):
    lev = nested_queens(N, 500, rng, 60, path=True)[2]
    P[N] = {str(s): v for s, v in sorted(lev.items())}
out["profile"] = P
# cross entropy
exact = {8: 92, 10: 724, 12: 14200, 14: 365596, 16: 14772512, 18: 666090624, 20: 39029188884}
ce = {}
for N, Q in exact.items():
    t = time.time()
    U = np.full((N, N), 1.0 / N)
    wk = sis_count(N, U, 10000, rng)
    wc, P_ = ce_count(N, rng)
    rel = lambda w: float(w.std(ddof=1) / w.mean())            # relative sd of one draw
    ce[N] = {"knuth_ratio": float(wk.mean() / Q), "knuth_cv": rel(wk), "knuth_success": float((wk > 0).mean()),
             "ce_ratio": float(wc.mean() / Q), "ce_cv": rel(wc), "ce_success": float((wc > 0).mean()),
             "sec": round(time.time() - t, 1)}
    print(N, ce[N], flush=True)
out["ce_count"] = ce
sol = {}
for N in (8, 12, 16, 20):
    its = [ce_solve(N, rng, n=500)[0] for _ in range(5)]
    sol[N] = its
    print("solve", N, its, flush=True)
out["ce_solve"] = sol
json.dump(out, open("vp_run_check.json", "w"), indent=1)
