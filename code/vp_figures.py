"""Figures of the chapters on the VP versus VNP programme and the attack count.
fig_vp_profile.pdf: vertical profile of N queens from the nested sampling runs of vp_run_mix.py.
fig_vp_rate.pdf: rate function I_N(c) from vp_ldp_legendre.py, with the Poisson rate and the quadratic.
Reads vp_run_mix.json and vp_ldp_legendre.json."""
import json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

chk = json.load(open("vp_run_mix.json"))["profile"]
fig, ax = plt.subplots(figsize=(6, 3.4))
for N, col, mk in ((12, "#1f4e79", "o"), (16, "#c0392b", "s"), (20, "gray", "^")):
    pts = sorted((int(s), v) for s, v in chk[str(N)].items())
    xs = [s / N for s, v in pts if s / N <= 0.6]
    ys = [v / N for s, v in pts if s / N <= 0.6]
    ax.plot(xs, ys, marker=mk, ms=3, color=col, lw=1.2, label="$N = %d$" % N)
ax.set_xlabel("$s/N$"); ax.set_ylabel(r"$N^{-1}\log P\{h \leq s\}$"); ax.set_ylim(top=0.05)
ax.legend(fontsize=8, frameon=False, loc="lower right")
plt.tight_layout(); plt.savefig("fig_vp_profile.pdf"); plt.close()

L = json.load(open("vp_ldp_legendre.json"))
fig, ax = plt.subplots(figsize=(6, 3.4))
for N, col, mk in (("12", "#1f4e79", "o"), ("24", "#c0392b", "s")):
    ax.plot(L[N]["c"], L[N]["I"], marker=mk, ms=3, color=col, lw=1.2, label="$I_{%s}(c)$" % N)
c = np.linspace(0.001, 0.6, 120)
ax.plot(c, 2 / 3 - c + c * np.log(1.5 * c), "--", color="gray", lw=1.2, label="Poisson $I_0(c)$")
c2 = np.linspace(0.3, 0.6, 30)
ax.plot(c2, 45 * (c2 - 2 / 3) ** 2 / 61, ":", color="black", lw=1.2, label=r"$\frac{45}{61}(c-\frac{2}{3})^2$")
ax.set_xlim(0, 0.62); ax.set_xlabel("$c$"); ax.set_ylabel("rate")
ax.legend(fontsize=8, frameon=False, loc="upper right")
plt.tight_layout(); plt.savefig("fig_vp_rate.pdf"); plt.close()
