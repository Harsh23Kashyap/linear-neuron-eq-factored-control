"""Discriminating-power check from the development baseline (unpaired, conservative). Writes results/power-check.json."""
import json
import math
import os
import statistics as st

PKG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
T975 = {2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365}
FLOOR = 0.02

runs = json.load(open(os.path.join(PKG, "results", "baseline-dev", "final.json")))["runs"]
acc = {}
for r in runs:
    acc.setdefault(r["model"], []).append(r["dev_acc"])
sd = {m: st.stdev(v) for m, v in acc.items()}
mean = {m: st.mean(v) for m, v in acc.items()}
rows = []
for n in range(3, 9):
    se = math.sqrt(sd["D"] ** 2 + sd["F"] ** 2) / math.sqrt(n)
    rows.append({"seeds": n, "se_D_minus_F": round(se, 4), "ci95_half_width": round(T975[n - 1] * se, 4)})
smallest = next(r["seeds"] for r in rows if r["ci95_half_width"] <= FLOOR)
pp = 0.93
binom_se = math.sqrt(pp * (1 - pp) / 5000)
out = {"dev_mean": mean, "dev_sd": sd, "dev_seeds": len(acc["D"]), "precision_floor": FLOOR, "rows": rows,
       "smallest_seeds_clearing_floor": smallest, "binomial_se_one_run_5000_pairs": round(binom_se, 4),
       "paper_ordering_gap_D_minus_I_dev": round(mean["D"] - mean["I"], 4)}
with open(os.path.join(PKG, "results", "power-check.json"), "x") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
