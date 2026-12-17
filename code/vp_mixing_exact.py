"""Exact structure of the level sets {h <= s} of N queens under transposition
moves, for small N: number of connected components and, where the level set is
connected, the spectral gap of the Metropolis chain that proposes a uniform
transposition and rejects moves that leave the level set."""
import itertools, json, math, sys
import numpy as np
from scipy.sparse import coo_matrix, identity
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import eigsh

def build(N):
    perms = np.array(list(itertools.permutations(range(N))), dtype=np.int64)
    M = len(perms)
    i = np.arange(N)
    h = np.zeros(M, dtype=np.int64)
    for arr in (perms + i, perms - i + N):
        srt = np.sort(arr, axis=1)
        # pairs on a common diagonal: for each row count equal pairs
        for a in range(N):
            for b in range(a + 1, N):
                h += (arr[:, a] == arr[:, b])
    fact = np.array([math.factorial(N - 1 - k) for k in range(N)])
    def rank(P):
        r = np.zeros(len(P), dtype=np.int64)
        for k in range(N):
            smaller = np.sum(P[:, k + 1:] < P[:, [k]], axis=1)
            r += smaller * fact[k]
        return r
    rows, cols = [], []
    for a in range(N):
        for b in range(a + 1, N):
            Q = perms.copy(); Q[:, [a, b]] = Q[:, [b, a]]
            rows.append(np.arange(M)); cols.append(rank(Q))
    return h, np.concatenate(rows), np.concatenate(cols), M

out = {}
for N in (int(x) for x in sys.argv[1:]):
    h, r, c, M = build(N)
    T = N * (N - 1) // 2
    res = {}
    for s in range(0, int(h.max()) + 1):
        keep = h <= s
        idx = -np.ones(M, dtype=np.int64); idx[keep] = np.arange(keep.sum())
        e = keep[r] & keep[c]
        n = int(keep.sum())
        A = coo_matrix((np.ones(e.sum()), (idx[r[e]], idx[c[e]])), shape=(n, n)).tocsr()
        ncomp, lab = connected_components(A, directed=False)
        big = int(np.bincount(lab).max())
        entry = {"size": n, "components": int(ncomp), "largest_frac": big / n}
        if ncomp == 1 and 2 < n <= 60000:
            deg = np.asarray(A.sum(axis=1)).ravel()
            from scipy.sparse import diags
            Pm = A / T + diags(1 - deg / T)
            vals = eigsh(Pm, k=2, which="LA", return_eigenvectors=False, tol=1e-9)
            entry["gap"] = float(1 - np.sort(vals)[0])
        res[s] = entry
        if ncomp == 1 and s >= 12 and s < h.max():
            continue
    out[N] = res
    conn = min(s for s in res if res[s]["components"] == 1)
    print(N, "first connected level", conn, "of max", int(h.max()), flush=True)
    for s in sorted(res)[: conn + 4]:
        print("  ", s, res[s], flush=True)
    print("   top", res[max(res)], "2/N =", 2 / N, flush=True)
json.dump(out, open("vp_mixing_exact_%s.json" % "".join(sys.argv[1:]), "w"), indent=1)
