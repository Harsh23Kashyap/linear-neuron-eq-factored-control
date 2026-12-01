"""Compare the clean rerun with the sealed run under PROTOCOL.md, Rerun tolerance.

Rule: every per-run test accuracy within 0.005, and the primary-endpoint category unchanged.
Also reports exact matches of test_acc, per-pair vectors and probe values (informational).
Usage, from the package root:
    environment/.venv/bin/python validate/compare_rerun.py --a results/extension-run-1 --b results/rerun-1
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402

TOL = 0.005


def cell_stats(final, lr, bs):
    by = {(r["model"], r["seed"]): r["test_acc"] for r in final["runs"] if r["lr"] == lr and r["bs"] == bs}
    acc = {m: [by[(m, s)] for s in v.SEEDS] for m in v.MODELS}
    mean = {m: float(np.mean(acc[m])) for m in v.MODELS}
    w = v.welch(acc["D"], acc["F"])
    r = (mean["F"] - mean["I"]) / (mean["D"] - mean["I"])
    return {"D_minus_F": w["diff"], "lo": w["lo"], "hi": w["hi"], "R": r, "category": v.category(w, r)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="results/extension-run-1")
    ap.add_argument("--b", default="results/rerun-1")
    ap.add_argument("--out", default="results/rerun.json")
    ap.add_argument("--command", default="")
    args = ap.parse_args()
    fa, pa, _ = v.load(os.path.join(v.PKG, args.a))
    fb, pb, _ = v.load(os.path.join(v.PKG, args.b))
    ka = {(r["model"], r["lr"], r["bs"], r["seed"]): r for r in fa["runs"]}
    kb = {(r["model"], r["lr"], r["bs"], r["seed"]): r for r in fb["runs"]}
    diffs = []
    if set(ka) != set(kb):
        diffs.append({"field": "runs membership", "a": len(ka), "b": len(kb)})
    exact_acc = exact_pairs = exact_probe = 0
    max_dev = 0.0
    for k in sorted(set(ka) & set(kb)):
        da, db = ka[k]["test_acc"], kb[k]["test_acc"]
        dev = abs(da - db)
        max_dev = max(max_dev, dev)
        exact_acc += da == db
        name = v.key(k[0], k[1], k[2], k[3])
        exact_pairs += bool(np.array_equal(pa[name], pb[name]))
        exact_probe += ka[k]["probe"] == kb[k]["probe"]
        if dev > TOL:
            diffs.append({"field": f"runs[{name}].test_acc", "a": da, "b": db, "abs_diff": dev})
    cats = {}
    for lr, bs in v.CELLS:
        sa, sb = cell_stats(fa, lr, bs), cell_stats(fb, lr, bs)
        cats[f"lr{lr}_bs{bs}"] = {"original": sa, "rerun": sb}
        if sa["category"] != sb["category"]:
            diffs.append({"field": f"category lr{lr}_bs{bs}", "a": sa["category"], "b": sb["category"]})
    for f in ("test_pair_seed", "passes", "n_train"):
        if fa[f] != fb[f]:
            diffs.append({"field": f, "a": fa[f], "b": fb[f]})
    n = len(ka)
    rep = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); PYTHONDONTWRITEBYTECODE=1, "
                       "python -B, PYTHONNOUSERSITE=1, XDG_CACHE_HOME set to a new empty temp directory",
        "commands": [args.command] if args.command else [],
        "compared": ["runs[*].test_acc", "category per cell (D minus F Welch interval and R)",
                     "test_pair_seed", "passes", "n_train", "runs membership"],
        "excluded_fields": ["runs[*].seconds", "progress.jsonl timings"],
        "tolerances": {"runs[*].test_acc": TOL, "category": "exact", "header fields": "exact"},
        "matched": not diffs,
        "differences": diffs,
        "informational": {
            "runs": n, "max_abs_test_acc_diff": max_dev, "test_acc_exact": f"{exact_acc} of {n}",
            "per_pair_vectors_exact": f"{exact_pairs} of {n}", "probe_values_exact": f"{exact_probe} of {n}",
            "cells": cats,
        },
        "inputs": {p: v.sha(os.path.join(v.PKG, p)) for p in
                   [f"{args.a}/final.json", f"{args.a}/per_pair.npz", f"{args.b}/final.json", f"{args.b}/per_pair.npz"]},
    }
    out = os.path.join(v.PKG, args.out)
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {args.out}")
    with open(out, "x") as f:
        json.dump(rep, f, indent=1)
    print(json.dumps({"matched": rep["matched"], "differences": len(diffs), **{k: rep["informational"][k] for k in
                      ("max_abs_test_acc_diff", "test_acc_exact", "per_pair_vectors_exact", "probe_values_exact")}}))


if __name__ == "__main__":
    main()
