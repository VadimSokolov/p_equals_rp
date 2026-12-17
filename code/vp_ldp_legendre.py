"""Legendre transform of the pressure on a fine grid in beta, from the mean
attack curves stored by ldp.py.  Writes vp_ldp_legendre.json."""
import json
import numpy as np
L = json.load(open("vp_ldp.json"))["ti"]
out = {}
for N, d in L.items():
    b = np.array(d["betas"]); m = np.array(d["mean_h_over_N"])
    m[0] = (2 * int(N) - 1) / (3 * int(N))                  # exact mean at beta = 0
    fb = np.linspace(0, b[-1], 6001)
    fm = np.interp(fb, b, m)
    psi = -np.concatenate(([0.0], np.cumsum(0.5 * (fm[1:] + fm[:-1]) * np.diff(fb))))
    cs = np.round(np.arange(0, 0.65, 0.05), 2)
    I = [float(max(np.max(-fb * c - psi), d["H_over_N"] if c == 0 else -1)) for c in cs]
    out[N] = {"c": cs.tolist(), "I": I}
    print(N, [round(x, 3) for x in I])
json.dump(out, open("vp_ldp_legendre.json", "w"), indent=1)
