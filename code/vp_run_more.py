"""NOTE: vp_run_more.json holds the authors' outputs. The entries t50_eta are used in the chapters. The entries queens_nested, mixing_N16 and profile came from a version of nested_queens other than the one in vp_queens.py and are superseded by vp_run_mix.json, which runs the shipped sampler. vp_run_more_hopper.json is a rerun on Hopper with the same seeds; it agrees with vp_run_more.json on t50_eta, which comes before the first call of nested_queens, and differs from the first call on.
Second round: tuned eta and N queens up to N = 20."""
import json, math, time
import numpy as np
from vp_vlmc import NormalExp, TNormal, Default, naive_mc, weighted_slice, nested
from vp_queens import nested_queens
rng = np.random.default_rng(7)
out = {}
def summ(v, truth):
    v = np.array(v); return {"mean": float(v.mean()), "rel_rmse": float(np.sqrt(np.mean((v-truth)**2))/truth)}
p2 = TNormal(); Z2 = math.exp(p2.logZ_true())
out["t50_eta"] = {f"{eta:g}": summ([weighted_slice(p2, Default(p2, eta), 10000, 1000, rng)[0] for _ in range(50)], Z2)
                  for eta in (1e-8, 1e-12, 1e-16, 1e-20)}
print(out, flush=True)
# A far tail version of Example 1 (a = 1000) needs the ordinate u on the log scale:
# L underflows in double precision.  Not implemented here.
exact = {8: 92, 10: 724, 12: 14200, 14: 365596, 16: 14772512, 18: 666090624, 20: 39029188884}
q = {}
for N, Q in exact.items():
    t = time.time(); runs = [nested_queens(N, 500, rng, mcmc=60) for _ in range(8)]
    lq = np.array([r[0] for r in runs]); H = math.lgamma(N+1) - math.log(Q)
    q[N] = {"H": H, "H_over_N": H/N, "mean_logQ": float(lq.mean()), "true_logQ": math.log(Q), "sd_logQ": float(lq.std(ddof=1)),
            "pred_sd": math.sqrt(H/500), "mean_ratio": float(np.mean(np.exp(lq))/Q), "steps": float(np.mean([r[1] for r in runs])),
            "sec": round(time.time()-t, 1)}
    print(N, q[N], flush=True)
out["queens_nested"] = q
mix = {}
for m in (2, 5, 20, 60):
    lq = np.array([nested_queens(16, 500, rng, mcmc=m)[0] for _ in range(6)])
    mix[m] = {"bias_logQ": float(lq.mean() - math.log(exact[16])), "sd": float(lq.std(ddof=1))}
    print(m, mix[m], flush=True)
out["mixing_N16"] = mix
prof = {}
for N in (12, 16, 20):
    _, _, lev = nested_queens(N, 500, rng, mcmc=60, path=True)
    prof[N] = {str(s): v for s, v in sorted(lev.items())}
out["profile"] = prof
json.dump(out, open("vp_run_more.json", "w"), indent=1)
