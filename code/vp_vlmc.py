"""
Vertical likelihood Monte Carlo (Polson and Scott, arXiv 1409.3601).

Implements every method the paper places under the vertical likelihood view:

  continuous case, Z = int L(x) dP(x)
    * naive Monte Carlo (importance sampling from the prior)
    * weighted slice sampler for a general weight w(u), W(u) = int_0^u w
        - w = 1            : slice sampling, harmonic mean estimator,
                             vertical density (Troutt) ordinate law
        - W(u) = u^a       : tempering / power posterior
        - c*delta_0 + ...  : bridge mixture of prior and (powered) posterior
        - W = 1/max(eta,Z) : the default vertical likelihood weight (Lemma 3)
    * nested sampling (Riemann and trapezoid rules)
    * Chib estimator (for the t example)

  discrete case, energy h(x), density of states N(s)
    * Wang Landau, multicanonical, 1/k ensemble      (see queens.py)

A problem supplies: L(x), an exact draw from the prior, the upper cumulant
Z(u) = P(L(X) > u), its inverse, and an exact draw from the prior restricted
to the slice {L(x) > u}.  Both examples of the paper have these in closed form.
"""
import math
import numpy as np
from scipy import stats, special


# ---------------------------------------------------------------- problems
class NormalExp:
    """Example 6.1: a ~ N(x, sigma^2), x ~ Exponential with mean tau."""

    def __init__(self, a=10.0, sigma=5.0, tau=100.0):
        self.a, self.sigma, self.tau = a, sigma, tau
        self.Lmax = 1.0 / math.sqrt(2 * math.pi * sigma ** 2)

    def L(self, x):
        return self.Lmax * np.exp(-(x - self.a) ** 2 / (2 * self.sigma ** 2))

    def prior_draw(self, rng, size=None):
        return rng.exponential(self.tau, size)

    def _delta(self, u):
        return math.sqrt(max(0.0, -2 * self.sigma ** 2 * math.log(u / self.Lmax)))

    def Zu(self, u):
        if u <= 0:
            return 1.0
        d = self._delta(u)
        return math.exp(-max(0.0, self.a - d) / self.tau) - math.exp(-(self.a + d) / self.tau)

    def Zinv(self, s):
        """Closed form inverse: the slice is (max(0, a - d), a + d)."""
        if s >= 1:
            return 0.0
        d = self.tau * math.asinh(0.5 * s * math.exp(self.a / self.tau))
        if d > self.a:
            d = -self.tau * math.log1p(-s) - self.a
        return self.Lmax * math.exp(-d ** 2 / (2 * self.sigma ** 2))

    def slice_draw(self, u, rng):
        if u <= 0:
            return rng.exponential(self.tau)
        d = self._delta(u)
        flo, fhi = math.exp(-max(0.0, self.a - d) / self.tau), math.exp(-(self.a + d) / self.tau)
        return -self.tau * math.log(flo - rng.random() * (flo - fhi))

    def logZ_true(self):
        a, s, t = self.a, self.sigma, self.tau
        return -math.log(t) - a / t + s ** 2 / (2 * t ** 2) + stats.norm.logcdf((a - s ** 2 / t) / s)


class TNormal:
    """Example 6.2: L(x) = (1 + x'x/nu)^(-(nu+d)/2), x ~ N(0, I/tau), x in R^d.
    The state is carried as r2 = x'x, which is all L depends on; given r2 the
    direction is uniform, so nothing is lost."""

    def __init__(self, d=50, nu=2.0, tau=1.0):
        self.d, self.nu, self.tau = d, nu, tau
        self.Lmax = 1.0

    def L(self, r2):
        return (1 + r2 / self.nu) ** (-(self.nu + self.d) / 2)

    def prior_draw(self, rng, size=None):
        return rng.chisquare(self.d, size) / self.tau

    def Zu(self, u):
        if u <= 0:
            return 1.0
        R2 = self.nu * (u ** (-2 / (self.nu + self.d)) - 1)
        return float(special.gammainc(self.d / 2, self.tau * R2 / 2))

    def Zinv(self, s):
        if s >= 1:
            return 0.0
        return float(self.L(2 * special.gammaincinv(self.d / 2, s) / self.tau))

    def slice_draw(self, u, rng):
        return 2 * float(special.gammaincinv(self.d / 2, rng.random() * self.Zu(u))) / self.tau

    def logZ_true(self):
        a, b, s = (self.nu + self.d) / 2, self.nu / 2 + 1, self.nu * self.tau / 2
        return a * math.log(s) + math.log(special.hyperu(a, b, s))


# ----------------------------------------------------------------- weights
class Weight:
    """A weight function through W(u) and a sampler for u | x, with density
    w(u) 1{0 <= u <= L(x)} / W(L(x))."""


class Flat(Weight):                      # slice sampling, harmonic mean
    def W(self, y): return y
    def draw_u(self, Lx, rng): return rng.random() * Lx


class Power(Weight):                     # tempering, W(u) = u^a
    def __init__(self, a): self.a = a
    def W(self, y): return y ** self.a
    def draw_u(self, Lx, rng): return Lx * rng.random() ** (1 / self.a)


class Bridge(Weight):                    # c delta_0 + (1 - c) w*
    def __init__(self, c, base): self.c, self.base = c, base
    def W(self, y): return self.c + (1 - self.c) * self.base.W(y)
    def draw_u(self, Lx, rng):
        if rng.random() * self.W(Lx) < self.c:
            return 0.0
        return self.base.draw_u(Lx, rng)


class Default(Weight):                   # W(u) = 1 / max(eta, Z(u)), Lemma 3
    def __init__(self, prob, eta): self.p, self.eta = prob, eta
    def W(self, y): return 1.0 / max(self.eta, self.p.Zu(y))
    def draw_u(self, Lx, rng):
        T = rng.random() * self.W(Lx)
        return 0.0 if T <= 1 else self.p.Zinv(1.0 / T)


# -------------------------------------------------------------- estimators
def naive_mc(prob, n, rng):
    return np.mean(prob.L(prob.prior_draw(rng, n)))


def weighted_slice(prob, weight, n, burn, rng):
    """Gibbs sampler on pi_w(x, u) ~ w(u) 1{0 < u < L(x)} p(x).
    Returns the self normalised importance estimate of Z with weights
    q ~ 1 / W(L(x)), and the chain of likelihood ordinates."""
    x = prob.prior_draw(rng)
    ys, qs = np.empty(n), np.empty(n)
    for i in range(n + burn):
        Lx = prob.L(x)
        u = weight.draw_u(Lx, rng)
        x = prob.slice_draw(u, rng)
        if i >= burn:
            y = prob.L(x)
            ys[i - burn], qs[i - burn] = y, 1.0 / weight.W(y)
    return np.sum(qs * ys) / np.sum(qs), ys


def harmonic_mean(prob, n, burn, rng):
    """Flat weight; q ~ 1/L, so Z_hat = n / sum(1/L)."""
    _, ys = weighted_slice(prob, Flat(), n, burn, rng)
    return len(ys) / np.sum(1.0 / ys)


def nested(prob, K, n, rng, rule="trapezoid"):
    """Skilling's nested sampling with K live points and n iterations,
    exact draws from the constrained prior, grid s_i = exp(-i/K)."""
    live = np.array([prob.prior_draw(rng) for _ in range(K)])
    Ls = prob.L(live)
    y = np.empty(n)
    for i in range(n):
        j = np.argmin(Ls)
        y[i] = Ls[j]
        live[j] = prob.slice_draw(y[i], rng)
        Ls[j] = prob.L(live[j])
    s = np.exp(-np.arange(0, n + 1) / K)
    rest = s[-1] * np.mean(Ls)                      # mass left in the live set
    if rule == "riemann":
        return np.sum(y * (s[:-1] - s[1:])) + rest
    yy = np.concatenate(([0.0], y))
    return np.sum(0.5 * (yy[:-1] + yy[1:]) * (s[:-1] - s[1:])) + rest


def chib_t(prob, n, burn, rng):
    """Chib estimator at x* = 0 for the t example, by the scale mixture
    Gibbs sampler: lam | x ~ Gamma(a, 1 + r2/nu), x | lam ~ N(0, I/(tau + 2 lam/nu))."""
    d, nu, tau = prob.d, prob.nu, prob.tau
    a = (nu + d) / 2
    r2 = prob.prior_draw(rng)
    logs = np.empty(n)
    for i in range(n + burn):
        lam = rng.gamma(a, 1.0 / (1 + r2 / nu))
        prec = tau + 2 * lam / nu
        r2 = rng.chisquare(d) / prec
        if i >= burn:
            logs[i - burn] = 0.5 * d * np.log(prec / (2 * np.pi))
    log_post0 = special.logsumexp(logs) - np.log(n)
    log_prior0 = 0.5 * d * np.log(tau / (2 * np.pi))
    return np.exp(log_prior0 - log_post0)          # L(0) = 1
