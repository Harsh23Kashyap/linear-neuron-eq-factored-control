"""Independent validator for results/extension-run-1 (PROTOCOL.md, Validation scope).

Reads raw outputs only (final.json, per_pair.npz, progress.jsonl) plus the reported
summary, and recomputes every accuracy, the D minus F Welch interval, R, its bootstrap
interval, the outcome category, the ordering and probe checks and the McNemar counts.
Does not import the producer code. Usage, from the package root:
    environment/.venv/bin/python validate/validate_extension.py [--run results/extension-run-1]
"""
import argparse
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MODELS = ["D", "T", "I", "F"]
SEEDS = [0, 1, 2, 3, 4]
CELLS = [(0.0001, 64), (0.001, 512)]
N_PAIRS = 5000
PAIR_SEED = 2026
PASSES = 5
PROBE_FLOOR = 0.90
ORDER_FLOOR = 0.05
DISCORDANT_FLOOR = 50
MARGIN = 0.02
MNIST = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}
# Same variable as src/eqtask.py; the default is the batch layout (projects/<pkg>/ beside cache/).
MNIST_DIR = os.environ.get("MNIST_DIR", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "cache", "datasets", "mnist"))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def t_cdf(x, df):
    """Student t CDF by Simpson integration of the density from 0 to x."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    n = 4000
    h = x / n
    s = 0.0
    for k in range(n + 1):
        w = 1 if k in (0, n) else (4 if k % 2 else 2)
        t = k * h
        s += w * c * (1 + t * t / df) ** (-(df + 1) / 2)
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
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    q = t_quantile(0.975, df)
    d = a.mean() - b.mean()
    return {"diff": d, "se": se, "df": df, "t975": q, "lo": d - q * se, "hi": d + q * se}


def boot_r(d, f, i, n=10000):
    rng = np.random.default_rng(0)
    d, f, i = (np.asarray(x, float) for x in (d, f, i))
    out = np.empty(n)
    for k in range(n):
        md = rng.choice(d, len(d)).mean()
        mf = rng.choice(f, len(f)).mean()
        mi = rng.choice(i, len(i)).mean()
        out[k] = (mf - mi) / (md - mi)
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def category(ci, r):
    if ci["lo"] > 0 and r >= 0.5:
        return "support"
    if ci["lo"] >= -MARGIN and ci["hi"] <= MARGIN:
        return "tie"
    if r < 0.5:
        return "program-dominant"
    return "inconclusive"


def mcnemar_p(b, c):
    n, k = b + c, min(b, c)
    p = sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def key(m, lr, bs, s):
    return f"{m}_lr{lr}_bs{bs}_s{s}"


def close(a, b, tol):
    return abs(float(a) - float(b)) <= tol


def validate(final, per_pair, summary, progress, full=True):
    checks = []

    def ok(name, cond, detail=""):
        checks.append({"name": name, "ok": bool(cond), "detail": detail})

    runs = final["runs"]
    ok("header", final.get("test_pair_seed") == PAIR_SEED and final.get("passes") == PASSES
       and final.get("n_train") == 30000, f"seed {final.get('test_pair_seed')}, passes {final.get('passes')}")
    ids = [(r["model"], r["lr"], r["bs"], r["seed"]) for r in runs]
    want = [(m, lr, bs, s) for lr, bs in CELLS for m in MODELS for s in SEEDS]
    ok("run membership", sorted(ids) == sorted(want) and len(set(ids)) == len(ids),
       f"{len(ids)} runs, {len(set(ids))} distinct, expected {len(want)}")
    want_keys = {key(*w[:1], w[1], w[2], w[3]) for w in want}
    ok("per_pair key set", set(per_pair) == want_keys, f"{len(per_pair)} keys of {len(want_keys)}")
    shapes = all(np.asarray(v).shape == (N_PAIRS,) and set(np.unique(v)) <= {0, 1} for v in per_pair.values())
    ok("per_pair shape and values", shapes, f"{N_PAIRS} binary entries each")
    ok("summary n_test_pairs", summary.get("n_test_pairs") == N_PAIRS, str(summary.get("n_test_pairs")))

    by = {(r["model"], r["lr"], r["bs"], r["seed"]): r for r in runs}
    acc_mismatch = []
    for (m, lr, bs, s), r in by.items():
        k = key(m, lr, bs, s)
        if k in per_pair and not close(np.asarray(per_pair[k]).mean(), r["test_acc"], 1e-6):
            acc_mismatch.append(k)
    ok("test_acc equals per-pair mean", not acc_mismatch, f"{len(acc_mismatch)} of {len(by)} mismatched")

    last = {}
    count = {}
    for rec in progress:
        if "final" in rec:
            continue
        kk = (rec["model"], rec["lr"], rec["bs"], rec["seed"])
        count[kk] = count.get(kk, 0) + 1
        if rec["pass"] == PASSES:
            last[kk] = rec["test_acc"]
    bad_prog = [kk for kk in by if count.get(kk) != PASSES or not close(last.get(kk, -1), by[kk]["test_acc"], 1e-6)]
    ok("progress.jsonl last pass matches final", not bad_prog, f"{len(bad_prog)} of {len(by)} runs differ")

    recomputed = {}
    for ci_idx, (lr, bs) in enumerate(CELLS):
        cell = summary["cells"][ci_idx]
        tag = f"lr{lr}_bs{bs}"
        try:
            acc = {m: [by[(m, lr, bs, s)]["test_acc"] for s in SEEDS] for m in MODELS}
        except KeyError:
            ok(f"{tag} cell complete", False, "missing run")
            continue
        ok(f"{tag} cell identity", cell["lr"] == lr and cell["bs"] == bs, f"{cell['lr']}, {cell['bs']}")
        ok(f"{tag} per-seed accuracies", all(np.allclose(cell["acc"][m], acc[m], atol=1e-9) for m in MODELS),
           "summary lists in seed order 0 to 4")
        mean = {m: float(np.mean(acc[m])) for m in MODELS}
        ok(f"{tag} means", all(close(cell["mean"][m], mean[m], 1e-9) for m in MODELS), json.dumps(mean))
        sd = {m: float(np.std(acc[m], ddof=1)) for m in MODELS}
        ok(f"{tag} sds", all(close(cell["sd"][m], sd[m], 1e-9) for m in MODELS))
        for name, a in (("D_minus_F", "D"), ("T_minus_F", "T")):
            w = welch(acc[a], acc["F"])
            ok(f"{tag} {name} Welch", all(close(cell[name][f], w[f], 1e-5) for f in w),
               f"diff {w['diff']:.4f} [{w['lo']:.4f}, {w['hi']:.4f}], df {w['df']:.3f}, t {w['t975']:.4f}")
            if name == "D_minus_F":
                dmf = w
        r = (mean["F"] - mean["I"]) / (mean["D"] - mean["I"])
        ok(f"{tag} R", close(cell["R"], r, 1e-9), f"{r:.4f}")
        cat = category(dmf, r)
        ok(f"{tag} category", cell["category"] == cat, cat)
        oc = {"D_minus_I": mean["D"] - mean["I"], "T_minus_I": mean["T"] - mean["I"]}
        passed = oc["D_minus_I"] >= ORDER_FLOOR and oc["T_minus_I"] >= ORDER_FLOOR
        ok(f"{tag} ordering check", close(cell["ordering_check"]["D_minus_I"], oc["D_minus_I"], 1e-9)
           and close(cell["ordering_check"]["T_minus_I"], oc["T_minus_I"], 1e-9)
           and cell["ordering_check"]["passed"] == passed, f"{oc['D_minus_I']:.4f}, {oc['T_minus_I']:.4f}")
        pmin = {m: min(min(by[(m, lr, bs, s)]["probe"].values()) for s in SEEDS) for m in ("D", "F")}
        ok(f"{tag} probe min and pass", all(close(cell["probe_min"][m], pmin[m], 1e-9)
           and cell["probe_passed"][m] == (pmin[m] >= PROBE_FLOOR) for m in pmin),
           f"D {pmin['D']:.4f}, F {pmin['F']:.4f}, floor {PROBE_FLOOR}")
        mc_ok = True
        for s in SEEDS:
            dv = np.asarray(per_pair[key("D", lr, bs, s)]).astype(int)
            fv = np.asarray(per_pair[key("F", lr, bs, s)]).astype(int)
            b, c = int(((dv == 1) & (fv == 0)).sum()), int(((dv == 0) & (fv == 1)).sum())
            rep = cell["mcnemar_D_vs_F"][s]
            p = mcnemar_p(b, c)
            mc_ok &= (rep["D_only_correct"] == b and rep["F_only_correct"] == c and rep["discordant"] == b + c
                      and rep["informative"] == (b + c >= DISCORDANT_FLOOR)
                      and abs(rep["p_exact"] - p) <= 1e-6 * max(p, 1e-300) + 1e-300)
        ok(f"{tag} McNemar D vs F", mc_ok, "counts and exact p for 5 seeds")
        if full:
            br = boot_r(acc["D"], acc["F"], acc["I"])
            ok(f"{tag} R bootstrap interval", all(close(a, b, 1e-9) for a, b in zip(cell["R_ci95_bootstrap"], br)),
               f"[{br[0]:.4f}, {br[1]:.4f}]")
        recomputed[tag] = {"mean": mean, "D_minus_F": dmf, "R": r, "category": cat}
    prim = summary.get("primary", {})
    ok("primary is the lr 1e-4 bs 64 cell", prim.get("lr") == 0.0001 and prim.get("bs") == 64
       and prim.get("category") == summary["cells"][0]["category"])
    return checks, recomputed


def load(run):
    final = json.load(open(os.path.join(run, "final.json")))
    z = np.load(os.path.join(run, "per_pair.npz"))
    per_pair = {k: z[k] for k in z.files}
    progress = [json.loads(line) for line in open(os.path.join(run, "progress.jsonl"))]
    return final, per_pair, progress


def corruptions(final, per_pair, summary, progress):
    out = []

    def run_one(name, f, p, s, g=progress):
        checks, _ = validate(f, p, s, g, full=False)
        out.append({"name": name, "rejected": not all(c["ok"] for c in checks),
                    "failed_checks": [c["name"] for c in checks if not c["ok"]]})

    s = copy.deepcopy(summary)
    a = s["cells"][0]["acc"]["F"]
    a[0], a[3] = a[3], a[0]
    run_one("reorder: swap F seeds 0 and 3 in the summary", final, per_pair, s)

    p = dict(per_pair)
    k = key("D", 0.0001, 64, 0)
    p[k] = np.roll(p[k], 7)
    run_one("reorder: shift D seed 0 per-pair vector by 7 positions", final, p, summary)

    f = copy.deepcopy(final)
    f["runs"][0]["test_acc"] += 0.001
    run_one("score change: D seed 0 test_acc plus 0.001", f, per_pair, summary)

    s = copy.deepcopy(summary)
    s["cells"][0]["R"] += 0.01
    run_one("score change: reported R plus 0.01", final, per_pair, s)

    f = copy.deepcopy(final)
    f["runs"] = [r for r in f["runs"] if not (r["model"] == "F" and r["seed"] == 3 and r["bs"] == 64)]
    run_one("membership change: drop F seed 3 at the primary cell", f, per_pair, summary)

    f = copy.deepcopy(final)
    for r in f["runs"]:
        if r["model"] == "I" and r["seed"] == 4 and r["bs"] == 64:
            r["seed"] = 5
    run_one("membership change: relabel I seed 4 as seed 5", f, per_pair, summary)

    p = dict(per_pair)
    k = key("F", 0.0001, 64, 2)
    v = p[k].copy()
    v[100] = 1 - v[100]
    p[k] = v
    run_one("label flip: one per-pair outcome of F seed 2", final, p, summary)

    f = copy.deepcopy(final)
    for r in f["runs"]:
        if r["bs"] == 64 and r["seed"] == 0 and r["model"] in ("D", "F"):
            r["model"] = "F" if r["model"] == "D" else "D"
    run_one("label flip: swap model labels D and F for seed 0", f, per_pair, summary)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results/extension-run-1")
    ap.add_argument("--out", default="results/extension-validation.json")
    a = ap.parse_args()
    run = os.path.join(PKG, a.run)
    summary_path = os.path.join(PKG, "results", "extension-summary.json")
    final, per_pair, progress = load(run)
    summary = json.load(open(summary_path))
    checks, recomputed = validate(final, per_pair, summary, progress)

    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    bad = [p for p, h in freeze["files"].items() if sha(os.path.join(PKG, p)) != h]
    checks.append({"name": "seal hashes (freeze.json)", "ok": not bad,
                   "detail": f"{len(freeze['files']) - len(bad)} of {len(freeze['files'])} files match"})
    badm = [n for n, h in MNIST.items() if sha(os.path.join(MNIST_DIR, n)) != h]
    checks.append({"name": "MNIST hashes (FEASIBILITY.md)", "ok": not badm,
                   "detail": f"{4 - len(badm)} of 4 match; test cohort drawn from t10k files only"})
    rec = os.path.join(PKG, "results", "receipts", "extension-run-1.json.gz")
    checks.append({"name": "receipt present", "ok": os.path.exists(rec), "detail": "results/receipts/extension-run-1.json.gz"})

    corr = corruptions(final, per_pair, summary, progress)
    inputs = {os.path.relpath(p, PKG): sha(p) for p in
              [os.path.join(run, "final.json"), os.path.join(run, "per_pair.npz"),
               os.path.join(run, "progress.jsonl"), summary_path]}
    prim = recomputed.get("lr0.0001_bs64", {})
    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corr)
    report = {
        "validator": "validate/validate_extension.py",
        "inputs": inputs,
        "passed": passed,
        "checks": checks,
        "corruption_tests": corr,
        "recomputed": {
            "primary_endpoint": prim.get("D_minus_F", {}).get("diff"),
            "primary_interval": [prim.get("D_minus_F", {}).get("lo"), prim.get("D_minus_F", {}).get("hi")],
            "R": prim.get("R"),
            "category": prim.get("category"),
            "cells": recomputed,
        },
        "not_checked": ["test pair indices are not saved, so the 5,000-pair draw and its disjointness from the "
                        "train split are checked only through the seed, the count and the t10k file hashes"],
    }
    out = os.path.join(PKG, a.out)
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {a.out}")
    with open(out, "x") as f:
        json.dump(report, f, indent=1)
    print(json.dumps({"passed": passed, "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "corruptions_rejected": sum(c["rejected"] for c in corr), "corruptions": len(corr),
                      "primary": report["recomputed"]["primary_endpoint"]}))
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    for c in corr:
        if not c["rejected"]:
            print("NOT REJECTED", c["name"])


if __name__ == "__main__":
    main()
