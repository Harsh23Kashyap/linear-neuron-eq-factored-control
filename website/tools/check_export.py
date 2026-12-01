"""Check a comparison record exported from the site against the bundled data.json. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def load_data():
    for path in DATA_CANDIDATES:
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json next to this checker")


def check(record, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own sha256")
    if record.get("schema") != 1 or record.get("kind") != "model-comparison":
        problems.append("not a model-comparison record, schema 1")
    if record.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the bundled data")
    if record.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    claims = {c["id"]: c for c in data["claims"]}
    for cid in record.get("claim_ids", []):
        if cid not in claims:
            problems.append(f"unknown claim {cid}")
    cells = {c["id"]: c for c in data["cells"]}
    cell = cells.get(record.get("setting", {}).get("id"))
    if not cell:
        return problems + ["unknown setting"]
    if record["setting"].get("lr") != cell["lr"] or record["setting"].get("bs") != cell["bs"]:
        problems.append("setting lr or batch size differs")
    a, b = record.get("model_a"), record.get("model_b")
    if a == b or a not in cell["mean"] or b not in cell["mean"]:
        problems.append("models must be two different ones of D, T, F, I")
        return problems
    if record.get("mean_accuracy") != {a: cell["mean"][a], b: cell["mean"][b]}:
        problems.append("mean accuracies differ from the bundled data")
    gap = next((g for g in cell["gaps"] if {g["a"], g["b"]} == {a, b}), None)
    if record.get("claimed_gap") != gap:
        problems.append("claimed_gap differs from the bundled data")
    needed = set(cell["mean_claims"]) | ({gap["claim"]} if gap else set())
    if not needed <= set(record.get("claim_ids", [])):
        problems.append(f"claim_ids must include {sorted(needed)}")
    return problems


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 tools/check_export.py <export.json>")
    problems = check(json.load(open(sys.argv[1])), load_data())
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
