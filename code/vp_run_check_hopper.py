"""Reproducibility check of the cross entropy numbers of vp_run_check.json (Table ce of the
chapter on the Monte Carlo programme for VP versus VNP).

vp_run_check.py draws everything from one stream, rng = default_rng(11), and the cross entropy
block comes after the nested sampling calls.  This script was written on the suspicion,
refuted by the replay run of 17 December 2026 (see the note in vp_run_check.py), that the nested entries of
vp_run_check.json were made by a version of nested_queens other than the one in vp_queens.py, so that the
stream reaching the cross entropy block would differ from the one that made the committed numbers.  It
settles what the shipped code gives, and how much of the spread is Monte Carlo noise over independent seeds.

Two parts.

  replay   vp_run_check.py rerun verbatim with the shipped vp_queens.py and vp_ce.py, same seed 11,
           same order of calls.  Its ce_count and ce_solve entries are what the shipped code now
           produces for vp_run_check.json.
  spread   the same cross entropy experiments repeated from independent seeds (one child of a numpy
           SeedSequence per run), which gives the sampling distribution of each table entry:
             count   R_COUNT runs per N of sis_count with uniform P (Knuth) and of ce_count with the
                     greedy settings of vp_run_check.py (three rounds, smoothing 0.7, 2000 pilot draws);
             gentle  R_COUNT runs per N of ce_count with two rounds, smoothing 0.3, 8000 pilot and
                     final draws, the "gentle" column of the table.  No script in code/ writes
                     vp_ce_gentle.json, so these settings are read off the table caption;
             solve   R_SOLVE runs per N of ce_solve with 500 draws a round, the "14 of 20 runs" sentence.

Writes vp_run_check_hopper.json.  Run on the cluster with 32 cores; about twenty minutes."""
import itertools, json, math, os, time
import numpy as np
from multiprocessing import Pool
from scipy import special
from vp_queens import nested_queens
from vp_ce import attacks, ce_solve, sis_count, ce_count

EXACT = {8: 92, 10: 724, 12: 14200, 14: 365596, 16: 14772512, 18: 666090624, 20: 39029188884}
N_COUNT = (8, 10, 12, 14, 16, 18, 20)
N_TABLE = (8, 12, 16, 20)
R_COUNT = 24
R_SOLVE = 20


def rel(w):
    return float(w.std(ddof=1) / w.mean())


def replay():
    """vp_run_check.py, verbatim, with the shipped code."""
    rng = np.random.default_rng(11)
    out = {}
    for N in (8, 9):
        hs = np.array([attacks(np.array(p)) for p in itertools.permutations(range(N))])
        cnt = np.bincount(hs)
        out[f"exact_N{N}"] = {"Q": int(cnt[0]), "mean_h": float(hs.mean()), "formula": (2 * N - 1) / 3,
                              "log_cum": [float(x) for x in np.log(np.cumsum(cnt) / len(hs))[:8]]}
        print("exact", N, out[f"exact_N{N}"]["Q"], flush=True)
    prof = np.mean([[nested_queens(8, 500, rng, 60, path=True)[2].get(s, np.nan) for s in range(8)] for _ in range(6)], axis=0)
    out["nested_profile_N8"] = [float(x) for x in prof]
    print("profile8", out["nested_profile_N8"], flush=True)
    r2 = 7.25
    out["t50_prior_mass_at_mode"] = float(special.gammainc(25, r2 / 2))
    P = {}
    for N in (12, 16, 20):
        lev = nested_queens(N, 500, rng, 60, path=True)[2]
        P[N] = {str(s): v for s, v in sorted(lev.items())}
    out["profile"] = P
    ce = {}
    for N, Q in EXACT.items():
        t = time.time()
        U = np.full((N, N), 1.0 / N)
        wk = sis_count(N, U, 10000, rng)
        wc, P_ = ce_count(N, rng)
        ce[N] = {"knuth_ratio": float(wk.mean() / Q), "knuth_cv": rel(wk), "knuth_success": float((wk > 0).mean()),
                 "ce_ratio": float(wc.mean() / Q), "ce_cv": rel(wc), "ce_success": float((wc > 0).mean()),
                 "sec": round(time.time() - t, 1)}
        print("ce", N, ce[N], flush=True)
    out["ce_count"] = ce
    sol = {}
    for N in N_TABLE:
        its = [ce_solve(N, rng, n=500)[0] for _ in range(5)]
        sol[N] = its
        print("solve", N, its, flush=True)
    out["ce_solve"] = sol
    return out


jobs = []
for N in N_COUNT:
    for r in range(R_COUNT):
        jobs.append(("count", N, r))
for N in N_TABLE:
    for r in range(R_COUNT):
        jobs.append(("gentle", N, r))
for N in N_TABLE:
    for r in range(R_SOLVE):
        jobs.append(("solve", N, r))
ss = np.random.SeedSequence(20261217).spawn(len(jobs))


def run(a):
    idx, (tag, N, r) = a
    rng = np.random.default_rng(ss[idx])
    Q = EXACT[N]
    t = time.time()
    if tag == "count":
        U = np.full((N, N), 1.0 / N)
        wk = sis_count(N, U, 10000, rng)
        wc, _ = ce_count(N, rng)
        d = {"knuth_ratio": float(wk.mean() / Q), "knuth_cv": rel(wk), "knuth_success": float((wk > 0).mean()),
             "ce_ratio": float(wc.mean() / Q), "ce_cv": rel(wc), "ce_success": float((wc > 0).mean())}
    elif tag == "gentle":
        wc, P_ = ce_count(N, rng, n_pilot=8000, n_final=8000, rounds=2, alpha=0.3)
        d = {"ratio": float(wc.mean() / Q), "cv": rel(wc), "success": float((wc > 0).mean()),
             "P_min_times_N": float(P_.min() * N), "P_max_times_N": float(P_.max() * N)}
    else:
        it, draws = ce_solve(N, rng, n=500)
        d = {"iter": it, "draws": int(draws)}
    return tag, N, r, d, time.time() - t


def summary(vals):
    v = np.asarray(vals, dtype=float)
    return {"n": int(v.size), "mean": float(v.mean()), "sd": float(v.std(ddof=1)),
            "se_mean": float(v.std(ddof=1) / math.sqrt(v.size)),
            "min": float(v.min()), "max": float(v.max()),
            "q05_q50_q95": [float(x) for x in np.quantile(v, [0.05, 0.5, 0.95])],
            "runs": [float(x) for x in v]}


if __name__ == "__main__":
    t0 = time.time()
    out = {"R_COUNT": R_COUNT, "R_SOLVE": R_SOLVE, "seed_replay": 11, "seed_spread": 20261217}
    out["replay"] = replay()
    print("replay wall", round(time.time() - t0), "s", flush=True)
    ncpu = int(os.environ.get("SLURM_CPUS_PER_TASK", "8"))
    with Pool(ncpu) as pool:
        res = pool.map(run, list(enumerate(jobs)), chunksize=1)
    print("total wall", round(time.time() - t0), "s", flush=True)
    sp = {"count": {}, "gentle": {}, "solve": {}}
    for N in N_COUNT:
        sel = [x[3] for x in res if x[0] == "count" and x[1] == N]
        sp["count"][N] = {k: summary([d[k] for d in sel]) for k in sel[0]}
        print("count", N, {k: (round(v["mean"], 4), round(v["sd"], 4)) for k, v in sp["count"][N].items()}, flush=True)
    for N in N_TABLE:
        sel = [x[3] for x in res if x[0] == "gentle" and x[1] == N]
        sp["gentle"][N] = {k: summary([d[k] for d in sel]) for k in sel[0]}
        print("gentle", N, {k: (round(v["mean"], 4), round(v["sd"], 4)) for k, v in sp["gentle"][N].items()}, flush=True)
    for N in N_TABLE:
        sel = [x[3] for x in res if x[0] == "solve" and x[1] == N]
        its = [d["iter"] for d in sel]
        found = [i for i in its if i is not None]
        sp["solve"][N] = {"n": len(its), "found": len(found), "found_within_25": sum(1 for i in found if i <= 25),
                          "iters": its, "mean_iter_when_found": float(np.mean(found)) if found else None}
        print("solve", N, sp["solve"][N], flush=True)
    sp["solve"]["all_N"] = {"n": sum(sp["solve"][N]["n"] for N in N_TABLE),
                            "found": sum(sp["solve"][N]["found"] for N in N_TABLE),
                            "found_within_25": sum(sp["solve"][N]["found_within_25"] for N in N_TABLE)}
    out["spread"] = sp
    out["wall_sec"] = round(time.time() - t0)
    json.dump(out, open("vp_run_check_hopper.json", "w"), indent=1)
    print("done", out["wall_sec"], "s", flush=True)
