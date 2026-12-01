"""Applies the PROTOCOL.md analysis plan to results/extension-run-1. Writes results/extension-summary.json (exclusive mode)."""
import json
import math
import os
import statistics as st

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RUN = os.path.join(PKG, "results", "extension-run-1")
CELLS = [(0.0001, 64), (0.001, 512)]
MARGIN = 0.02
PROBE_FLOOR = 0.90
DISCORDANT_FLOOR = 50


def t_pdf(x, df):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    return c * (1 + x * x / df) ** (-(df + 1) / 2)


def t_cdf(x, df, n=4000):
    # Simpson integration from 0 to x, plus 0.5.
    h = x / n
    s = t_pdf(0, df) + t_pdf(x, df)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * t_pdf(i * h, df)
    return 0.5 + s * h / 3


def t_quantile(p, df):
    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def welch(a, b):
    va, vb, na, nb = st.variance(a), st.variance(b), len(a), len(b)
    se = math.sqrt(va / na + vb / nb)
    df = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    q = t_quantile(0.975, df)
    d = st.mean(a) - st.mean(b)
    return {"diff": d, "se": se, "df": df, "t975": q, "lo": d - q * se, "hi": d + q * se}


def boot_r(d, f, i, n=10000):
    rng = np.random.default_rng(0)
    d, f, i = map(np.asarray, (d, f, i))
    rs = []
    for _ in range(n):
        md = rng.choice(d, len(d)).mean()
        mf = rng.choice(f, len(f)).mean()
        mi = rng.choice(i, len(i)).mean()
        rs.append((mf - mi) / (md - mi))
    return float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5))


def mcnemar(x, y):
    b = int(((x == 1) & (y == 0)).sum())
    c = int(((x == 0) & (y == 1)).sum())
    n = b + c
    k = min(b, c)
    p = min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n) if n else 1.0
    return {"D_only_correct": b, "F_only_correct": c, "discordant": n, "p_exact": p,
            "informative": n >= DISCORDANT_FLOOR}


def category(ci, r):
    if ci["lo"] > 0 and r >= 0.5:
        return "support"
    if ci["lo"] >= -MARGIN and ci["hi"] <= MARGIN:
        return "tie"
    if r < 0.5:
        return "program-dominant"
    return "inconclusive"


def main():
    runs = json.load(open(os.path.join(RUN, "final.json")))["runs"]
    pp = np.load(os.path.join(RUN, "per_pair.npz"))
    out = {"source": "results/extension-run-1/final.json", "n_test_pairs": int(pp[pp.files[0]].shape[0]), "cells": []}
    for lr, bs in CELLS:
        acc = {m: [r["test_acc"] for r in sorted(runs, key=lambda r: r["seed"])
                   if r["model"] == m and r["lr"] == lr and r["bs"] == bs] for m in "DTIF"}
        mean = {m: st.mean(v) for m, v in acc.items()}
        r = (mean["F"] - mean["I"]) / (mean["D"] - mean["I"])
        ci = welch(acc["D"], acc["F"])
        probes = {m: [r_["probe"] for r_ in runs if r_["model"] == m and r_["lr"] == lr and r_["bs"] == bs] for m in "DF"}
        probe_ok = {m: all(min(p["f"], p["g"]) >= PROBE_FLOOR for p in v) for m, v in probes.items()}
        probe_min = {m: min(min(p["f"], p["g"]) for p in v) for m, v in probes.items()}
        mc = [mcnemar(pp[f"D_lr{lr}_bs{bs}_s{s}"], pp[f"F_lr{lr}_bs{bs}_s{s}"]) for s in range(5)]
        out["cells"].append({
            "lr": lr, "bs": bs, "acc": acc, "mean": mean,
            "sd": {m: st.stdev(v) for m, v in acc.items()},
            "D_minus_F": ci, "T_minus_F": welch(acc["T"], acc["F"]),
            "R": r, "R_ci95_bootstrap": boot_r(acc["D"], acc["F"], acc["I"]),
            "category": category(ci, r),
            "ordering_check": {"D_minus_I": mean["D"] - mean["I"], "T_minus_I": mean["T"] - mean["I"],
                               "passed": mean["D"] - mean["I"] >= 0.05 and mean["T"] - mean["I"] >= 0.05},
            "probe_min": probe_min, "probe_passed": probe_ok,
            "mcnemar_D_vs_F": mc,
        })
    out["primary"] = out["cells"][0]
    with open(os.path.join(PKG, "results", "extension-summary.json"), "x") as f:
        json.dump(out, f, indent=1)
    p = out["primary"]
    print(json.dumps({k: p[k] for k in ("mean", "D_minus_F", "R", "R_ci95_bootstrap", "category",
                                         "ordering_check", "probe_min", "probe_passed")}, indent=1))
    s = out["cells"][1]
    print(json.dumps({k: s[k] for k in ("mean", "D_minus_F", "R", "category", "ordering_check", "probe_min")}, indent=1))
    print([m["discordant"] for m in p["mcnemar_D_vs_F"]], [round(m["p_exact"], 4) for m in p["mcnemar_D_vs_F"]])


if __name__ == "__main__":
    main()
