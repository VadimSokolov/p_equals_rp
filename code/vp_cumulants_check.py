"""Evidence for the hypothesis of the conditional moderate deviation result:
|kappa_r(h)| <= r! C^r N.  Exact cumulants from the full distribution of h for
N = 8, 9, 10 (enumeration), and the tilted variance Var_beta(h)/N near beta = 0.
Writes vp_cumulants_check.json."""
import itertools, json, math
import numpy as np
from vp_ce import attacks
out = {}
def cumulants(pm, R=8):
    s = np.arange(len(pm), dtype=float)
    m = [float(np.sum(pm * s ** k)) for k in range(R + 1)]
    k = [0.0] * (R + 1)
    for n in range(1, R + 1):
        k[n] = m[n] - sum(math.comb(n - 1, j - 1) * k[j] * m[n - j] for j in range(1, n))
    return k
for N in (8, 9, 10):
    cnt = np.zeros(N * N, dtype=np.int64)
    i = np.arange(N)
    batch = []
    def flush():
        global cnt
        p = np.array(batch, dtype=np.int64)
        tot = np.zeros(len(p), dtype=np.int64)
        for arr in (p + i, p - i):
            a = np.sort(arr, axis=1); run = np.zeros(len(p), dtype=np.int64)
            for j in range(1, N):
                run = (run + 1) * (a[:, j] == a[:, j - 1]); tot += run
        cnt += np.bincount(tot, minlength=N * N)
    for p in itertools.permutations(range(N)):
        batch.append(p)
        if len(batch) == 200000:
            flush(); batch = []
    if batch: flush(); batch = []
    pm = cnt / cnt.sum()
    k = cumulants(pm)
    s = np.arange(len(pm))
    tv = {}
    for b in (0.0, 0.1, 0.2, 0.3, 0.5):
        w = pm * np.exp(-b * s); w /= w.sum()
        mu = np.sum(w * s); tv[b] = float(np.sum(w * (s - mu) ** 2) / N)
    out[N] = {"kappa_over_N": [k[r] / N for r in range(1, 9)],
              "kappa_over_N_rfact": [k[r] / N / math.factorial(r) for r in range(1, 9)], "tilted_var_over_N": tv}
    print(N, [round(x, 4) for x in out[N]["kappa_over_N_rfact"]], tv, flush=True)
json.dump(out, open("vp_cumulants_check.json", "w"), indent=1)
