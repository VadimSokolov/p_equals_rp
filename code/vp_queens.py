"""
Energy level methods of the vertical likelihood paper, applied to N queens.

State: a permutation sigma of {0..N-1} (one queen per row and column).
Energy: h(sigma) = number of pairs of queens attacking along a diagonal.
Density of states: N(s) = #{sigma : h = s};  Q(N) = N(0);  sum_s N(s) = N!.

  wang_landau     : adaptive estimate of log N(s)
  multicanonical  : fixed weights w(s) = 1/N_hat(s), reweighted counts
  one_over_k      : weights w(s) = 1/Zc_hat(s), Zc(s) = sum_{t<=s} N(t)
  nested_queens   : nested sampling with a uniform tie breaking label
"""
import math
import numpy as np


class Board:
    def __init__(self, N, rng):
        self.N, self.rng = N, rng
        self.p = rng.permutation(N)
        self.d1 = np.zeros(2 * N, dtype=np.int64)   # i + p[i]
        self.d2 = np.zeros(2 * N, dtype=np.int64)   # i - p[i] + N
        for i in range(N):
            self.d1[i + self.p[i]] += 1
            self.d2[i - self.p[i] + N] += 1
        self.h = int(np.sum(self.d1 * (self.d1 - 1) // 2) + np.sum(self.d2 * (self.d2 - 1) // 2))

    def _rm(self, i):
        a, b = i + self.p[i], i - self.p[i] + self.N
        self.d1[a] -= 1; self.d2[b] -= 1
        self.h -= self.d1[a] + self.d2[b]

    def _add(self, i):
        a, b = i + self.p[i], i - self.p[i] + self.N
        self.h += self.d1[a] + self.d2[b]
        self.d1[a] += 1; self.d2[b] += 1

    def swap(self, i, j):
        self._rm(i); self._rm(j)
        self.p[i], self.p[j] = self.p[j], self.p[i]
        self._add(i); self._add(j)

    def pair(self):
        i = self.rng.integers(self.N)
        j = self.rng.integers(self.N - 1)
        return i, j + (j >= i)


def _normalise(logg, visited, N):
    """Scale so that sum_s N(s) = N!."""
    lg = np.where(visited, logg, -np.inf)
    m = lg[visited].max()
    return lg - (m + math.log(np.sum(np.exp(lg[visited] - m)))) + math.lgamma(N + 1)


def wang_landau(N, rng, f_final=1e-6, flat=0.8, sweep=20000):
    b = Board(N, rng)
    S = N * (N - 1) + 1
    logg, H, visited = np.zeros(S), np.zeros(S), np.zeros(S, dtype=bool)
    f = 1.0
    while f > f_final:
        H[:] = 0
        while True:
            for _ in range(sweep):
                i, j = b.pair()
                h0 = b.h
                b.swap(i, j)
                if math.log(rng.random()) >= logg[h0] - logg[b.h]:
                    b.swap(i, j)
                logg[b.h] += f; H[b.h] += 1; visited[b.h] = True
            hv = H[visited]
            if hv.min() > flat * hv.mean():
                break
        f /= 2
    return _normalise(logg, visited, N), visited


def fixed_weight_run(N, logw, visited, steps, rng):
    """Metropolis chain with stationary law ~ w(h(sigma)); returns the
    reweighted estimate of log N(s) from visit counts."""
    b = Board(N, rng)
    while not visited[b.h]:
        i, j = b.pair(); b.swap(i, j)
    counts = np.zeros(len(logw))
    for _ in range(steps):
        i, j = b.pair()
        h0 = b.h
        b.swap(i, j)
        if (not visited[b.h]) or math.log(rng.random()) >= logw[b.h] - logw[h0]:
            b.swap(i, j)
        counts[b.h] += 1
    seen = counts > 0
    est = np.full(len(logw), -np.inf)
    est[seen] = np.log(counts[seen]) - logw[seen]
    return _normalise(est, seen, N), seen


def multicanonical(N, logg, visited, steps, rng):
    return fixed_weight_run(N, np.where(visited, -logg, 0.0), visited, steps, rng)


def one_over_k(N, logg, visited, steps, rng):
    lg = np.where(visited, logg, -np.inf)
    logZc = np.logaddexp.accumulate(lg)             # cumulative count from s = 0
    return fixed_weight_run(N, np.where(visited, -logZc, 0.0), visited, steps, rng)


def nested_queens(N, K, rng, mcmc=40, path=False):
    """Nested sampling for Q(N).  Likelihood ordering by key = h + label,
    label uniform on (0,1); lower key is higher likelihood.  Constrained draw:
    copy a survivor, then Metropolis moves (transposition, fresh label) kept
    below the current threshold.  Stop at the first discarded key m < 1.  The
    set {key < m} has prior mass m Q(N)/N! and nested mass exp(-(it+1)/K), so
    log Q(N) = log N! - (it+1)/K - log m.  With path=True also returns, for
    each energy level s reached, the estimated log prior mass of {h <= s}."""
    boards = [Board(N, rng) for _ in range(K)]
    keys = np.array([b.h + rng.random() for b in boards])
    it = 0
    levels = {}
    while True:
        j = int(np.argmax(keys))
        thr = keys[j]
        s = int(thr)
        if s not in levels:
            # The threshold has just dropped below s + 1, so the set {h <= s}
            # lies between the masses of the previous and the current discard.
            levels[s] = -(it + 0.5) / K
        if thr < 1.0:
            break
        it += 1
        src = int(rng.integers(K - 1)); src += (src >= j)
        b = boards[j]
        b.p[:] = boards[src].p; b.d1[:] = boards[src].d1; b.d2[:] = boards[src].d2; b.h = boards[src].h
        key = keys[src]
        for _ in range(mcmc):
            i, k = b.pair()
            b.swap(i, k)
            new = b.h + rng.random()
            if new < thr:
                key = new
            else:
                b.swap(i, k)
        keys[j] = key
    logQ = math.lgamma(N + 1) - (it + 1) / K - math.log(thr)
    return (logQ, it, levels) if path else (logQ, it)
