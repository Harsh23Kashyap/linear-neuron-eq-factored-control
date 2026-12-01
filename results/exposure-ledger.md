# Exposure ledger

Every look at data before and after the seal.

| Date | Data | Split and slice | What was looked at | Models |
|---|---|---|---|---|
| 2026-12-01 | MNIST | train images 0 to 49,999 (training pairs), 50,000 to 59,999 (5,000 dev pairs, seed 12345) | final and per-pass dev accuracy, parity probe on dev images | D, T, I, F; seeds 0, 1, 2; lr 1e-4, bs 64, 5 passes |
| 2026-12-01 | MNIST | same dev slice | seed standard deviations for the power check (results/power-check.json) | D, F |

The MNIST test split (t10k files) has not been loaded by any script in this package as of the seal.
The hypothesis in IDEAS.md was written after the F pilot above, so its direction is dev-informed.
