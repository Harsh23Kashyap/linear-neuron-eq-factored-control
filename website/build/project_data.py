"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
MODELS = ("D", "T", "F", "I")
# Each projected cell names the claim whose display values carry its numbers.
CELLS = [
    {"id": "primary", "lr": "1e-4", "bs": "64", "summary": ("primary",), "mean_claims": ("C1", "C3"),
     "gaps": [("D", "F", "C1", ("D_minus_F", "diff")), ("D", "I", "C3", ("ordering_check", "D_minus_I")), ("T", "I", "C3", ("ordering_check", "T_minus_I"))],
     "paper": None},
    {"id": "secondary", "lr": "1e-3", "bs": "512", "summary": ("cells", 1), "mean_claims": ("C6",),
     "gaps": [("D", "F", "C6", ("D_minus_F", "diff"))],
     "paper": {"claim": "C7", "D": "0.90", "T": "0.90", "I": "0.70"}},
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def dig(obj, path):
    for key in path:
        obj = obj[key]
    return obj


def fmt(x):
    return f"{x:.4f}"


def project_cells(summary):
    out = []
    for spec in CELLS:
        rec = dig(summary, spec["summary"])
        cell = {"id": spec["id"], "lr": spec["lr"], "bs": spec["bs"], "mean_claims": list(spec["mean_claims"]),
                "mean": {m: fmt(rec["mean"][m]) for m in MODELS},
                "gaps": [{"a": a, "b": b, "claim": c, "value": fmt(dig(rec, p))} for a, b, c, p in spec["gaps"]],
                "paper": spec["paper"]}
        out.append(cell)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims],
            "cells": project_cells(summary)}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
