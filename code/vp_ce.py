"""
Rubinstein's cross entropy method on N queens.

  ce_solve  : CE for optimisation.  Sample permutations row by row from a
              stochastic matrix P (without replacement), keep the elite
              fraction rho with the fewest attacking pairs, move P toward the
              elite frequencies.  Returns the iteration at which a solution
              first appears.
  sis_count : sequential importance sampling for Q(N) (Knuth's estimator when
              P is uniform): place queens row by row on squares that are not
              attacked, with probabilities proportional to P; the estimate is
              the product of inverse selection probabilities, or 0 at a dead end.
  ce_count  : CE for counting.  The zero variance importance density is the
              uniform law on solutions; P is updated to the importance weighted
              square frequencies of the solutions found, then sis_count is run
              with the learned P.
"""
import math
import numpy as np


def attacks(p):
    N = len(p)
    i = np.arange(N)
    a = np.bincount(i + p, minlength=2 * N)
    b = np.bincount(i - p + N, minlength=2 * N)
    return int(np.sum(a * (a - 1) // 2) + np.sum(b * (b - 1) // 2))


def ce_solve(N, rng, n=None, rho=0.1, alpha=0.7, max_iter=200):
    n = n or 10 * N * N
    P = np.full((N, N), 1.0 / N)
    for it in range(1, max_iter + 1):
        perms = np.empty((n, N), dtype=np.int64)
        for k in range(n):
            free = np.ones(N, dtype=bool)
            for i in range(N):
                w = P[i] * free
                tot = w.sum()
                j = rng.choice(N, p=w / tot) if tot > 0 else rng.choice(np.flatnonzero(free))
                perms[k, i] = j
                free[j] = False
        h = np.array([attacks(p) for p in perms])
        if h.min() == 0:
            return it, n * it
        elite = perms[np.argsort(h)[: max(1, int(rho * n))]]
        F = np.zeros((N, N))
        for i in range(N):
            F[i] = np.bincount(elite[:, i], minlength=N) / len(elite)
        P = alpha * F + (1 - alpha) * P
    return None, n * max_iter


def sis_count(N, P, n, rng, collect=False):
    """Returns log-free arrays: weights w_k (0 at dead ends) and, if collect,
    the completed placements."""
    w = np.zeros(n)
    sols = []
    idx = np.arange(N)
    for k in range(n):
        col = np.ones(N, dtype=bool)
        d1 = np.ones(2 * N, dtype=bool)
        d2 = np.ones(2 * N, dtype=bool)
        logw, p = 0.0, np.empty(N, dtype=np.int64)
        ok = True
        for i in range(N):
            q = P[i] * (col & d1[i + idx] & d2[i - idx + N])
            tot = q.sum()
            if tot <= 0:
                ok = False
                break
            j = rng.choice(N, p=q / tot)
            logw -= math.log(q[j] / tot)
            p[i] = j
            col[j] = False; d1[i + j] = False; d2[i - j + N] = False
        if ok:
            w[k] = math.exp(logw)
            if collect:
                sols.append(p.copy())
    return (w, sols) if collect else w


def ce_count(N, rng, n_pilot=2000, n_final=4000, rounds=3, alpha=0.7):
    P = np.full((N, N), 1.0 / N)
    for _ in range(rounds):
        w, sols = sis_count(N, P, n_pilot, rng, collect=True)
        ws = w[w > 0]
        if len(sols) < 10:
            break
        F = np.zeros((N, N))
        for wk, p in zip(ws, sols):
            F[np.arange(N), p] += wk
        F /= ws.sum()
        P = alpha * F + (1 - alpha) * P
    return sis_count(N, P, n_final, rng), P
