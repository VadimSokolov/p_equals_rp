"""Nested sampling for the N queens: Tables nestedq and mix, and the vertical profile.
Runs the sampler of vp_queens.py, unchanged, from independent seeds (one child of a numpy
SeedSequence per run) and writes vp_run_mix.json:
  mix_N16      sixty runs for each number of constrained moves (2, 5, 20, 60, 200) at N = 16, K = 500 (Table mix);
  nestedq_60   forty runs for each N at 60 moves (the sixty runs of mix_N16 for N = 16), with the mean number
               of steps and the mean of Qhat / Q (Table nestedq);
  nestedq_200  forty runs at 200 moves for N = 16 and 20;
  profile      one run each at N = 12, 16, 20 with path=True (Figure profile; last column of the rate table
               of the chapter on the attack count);
  profile_N8   six runs at N = 8 with path=True against the exact profile by enumeration of the 8! permutations.
For the entries of each table the script also reports the sampling distribution of the standard deviation of a
six run (eight run) sample, from random subsets of the runs.
The earlier versions of these tables and of the profile came from a version of nested_queens other than the one
in vp_queens.py; the outputs of this script supersede them.
Run on the cluster with 32 cores; about four minutes."""
import itertools, json, math, os, time
import numpy as np
from multiprocessing import Pool
from vp_queens import nested_queens

EXACT = {8: 92, 10: 724, 12: 14200, 14: 365596, 16: 14772512, 18: 666090624, 20: 39029188884}
K = 500
R_MIX = 60      # runs per move count at N = 16
R_Q = 40        # runs per N at 60 moves
jobs = []
for m in (2, 5, 20, 60, 200):
    for r in range(R_MIX):
        jobs.append(("mix", 16, m, r))
for N in (8, 10, 12, 14, 18, 20):
    for r in range(R_Q):
        jobs.append(("q", N, 60, r))
for N in (16, 20):
    for r in range(R_Q):
        jobs.append(("q200", N, 200, r))
# the profile runs come last, so that adding them leaves the seeds of the runs above unchanged
for N in (12, 16, 20):
    jobs.append(("prof", N, 60, 0))
for r in range(6):
    jobs.append(("p8", 8, 60, r))
ss = np.random.SeedSequence(20261217).spawn(len(jobs))


def run(a):
    idx, (tag, N, m, r) = a
    rng = np.random.default_rng(ss[idx])
    t = time.time()
    if tag in ("prof", "p8"):
        lq, it, lev = nested_queens(N, K, rng, mcmc=m, path=True)
    else:
        (lq, it), lev = nested_queens(N, K, rng, mcmc=m), None
    return tag, N, m, r, lq - math.log(EXACT[N]), it, time.time() - t, lev


def subset_stats(err, size, B, rng):
    err = np.asarray(err)
    sds, means = [], []
    for _ in range(B):
        s = rng.choice(err, size=size, replace=False)
        sds.append(s.std(ddof=1)); means.append(s.mean())
    sds = np.array(sds); means = np.array(means)
    return {"n_runs": len(err), "mean_err": float(err.mean()), "sd": float(err.std(ddof=1)),
            "se_mean": float(err.std(ddof=1) / math.sqrt(len(err))),
            f"sd_of_{size}run_sd": float(sds.std()),
            f"q05_q50_q95_{size}run_sd": [float(x) for x in np.quantile(sds, [0.05, 0.5, 0.95])],
            f"q05_q95_{size}run_mean": [float(x) for x in np.quantile(means, [0.05, 0.95])],
            "err": [float(x) for x in err]}


def exact_profile8():
    N = 8
    P = np.array(list(itertools.permutations(range(N))))
    h = np.zeros(len(P), dtype=int)
    for i in range(N):
        for j in range(i + 1, N):
            h += (np.abs(P[:, i] - P[:, j]) == j - i)
    return np.log(np.cumsum(np.bincount(h)) / len(P))


if __name__ == "__main__":
    ncpu = int(os.environ.get("SLURM_CPUS_PER_TASK", "8"))
    t0 = time.time()
    with Pool(ncpu) as pool:
        res = pool.map(run, list(enumerate(jobs)), chunksize=1)
    print("wall", round(time.time() - t0), "s", flush=True)
    rng = np.random.default_rng(1)
    out = {"K": K, "mix_N16": {}, "nestedq_60": {}, "nestedq_200": {}, "profile": {}, "profile_N8": {}}
    for m in (2, 5, 20, 60, 200):
        sel = [x for x in res if x[0] == "mix" and x[2] == m]
        d = subset_stats([x[4] for x in sel], 6, 20000, rng)
        d["steps_mean"] = float(np.mean([x[5] for x in sel]))
        d["sec_mean"] = float(np.mean([x[6] for x in sel]))
        out["mix_N16"][m] = d
        print("mix", m, {k: v for k, v in d.items() if k != "err"}, flush=True)
    for N in (8, 10, 12, 14, 16, 18, 20):
        sel = [x for x in res if x[0] == "mix" and x[2] == 60] if N == 16 else [x for x in res if x[0] == "q" and x[1] == N]
        e = [x[4] for x in sel]
        H = math.lgamma(N + 1) - math.log(EXACT[N])
        d = subset_stats(e, 8, 20000, rng)
        d["H"] = H
        d["pred_sd_sqrt(H/K+1/K^2)"] = math.sqrt(H / K + 1 / K ** 2)
        d["mean_ratio_Qhat_over_Q"] = float(np.mean(np.exp(e)))
        d["steps_mean"] = float(np.mean([x[5] for x in sel]))
        out["nestedq_60"][N] = d
        print("q60", N, {k: v for k, v in d.items() if k != "err"}, flush=True)
    for N in (16, 20):
        e = [x[4] for x in res if x[0] == "q200" and x[1] == N]
        H = math.lgamma(N + 1) - math.log(EXACT[N])
        d = subset_stats(e, 8, 20000, rng)
        d["pred_sd_sqrt(H/K+1/K^2)"] = math.sqrt(H / K + 1 / K ** 2)
        out["nestedq_200"][N] = d
        print("q200", N, {k: v for k, v in d.items() if k != "err"}, flush=True)
    for x in res:
        if x[0] == "prof":
            out["profile"][x[1]] = {str(s): v for s, v in sorted(x[7].items())}
    ex = exact_profile8()
    rows = []
    for s in range(8):
        v = [x[7][s] for x in res if x[0] == "p8" and s in x[7]]
        rows.append({"s": s, "runs_reaching": len(v), "nested_mean": float(np.mean(v)) if v else None,
                     "exact": float(ex[s]), "diff": float(np.mean(v) - ex[s]) if v else None})
    out["profile_N8"] = {"rows": rows, "max_abs_diff": float(max(abs(r["diff"]) for r in rows if r["diff"] is not None))}
    print("profile8", out["profile_N8"], flush=True)
    json.dump(out, open("vp_run_mix.json", "w"), indent=1)
