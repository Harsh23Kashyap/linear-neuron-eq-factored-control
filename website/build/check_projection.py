"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, project_cells  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"] or src["label"] != c["label"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    if data["cells"] != project_cells(summary):
        problems.append("cells differ from results/extension-summary.json")
    for cell in data["cells"]:
        shown = set()
        for cid in cell["mean_claims"]:
            shown |= set(claims[cid]["display_values"])
        for m, v in cell["mean"].items():
            if v not in shown:
                problems.append(f"{cell['id']} mean {m} {v} not in the display values of {cell['mean_claims']}")
        for g in cell["gaps"]:
            if g["value"] not in claims[g["claim"]]["display_values"]:
                problems.append(f"{cell['id']} gap {g['a']}-{g['b']} {g['value']} not in {g['claim']}")
        if cell["paper"]:
            for m in ("D", "T", "I"):
                if cell["paper"][m] not in claims[cell["paper"]["claim"]]["display_values"]:
                    problems.append(f"{cell['id']} paper {m} not in {cell['paper']['claim']}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
