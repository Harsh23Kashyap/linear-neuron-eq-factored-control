# Protocol: does input factorization account for the compiled-program gain on EQ?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 after a development-slice baseline and pilot (results/exposure-ledger.md). The MNIST test split has not been loaded.

## Question

In Experiment 2 of arXiv 2511.13769v1, how much of the accuracy gain of the compiled model D over the indirect model I is recovered by a factored model F that keeps D's two per-image networks but learns the join instead of compiling it?

## Hypothesis

At lr 1e-4, bs 64, 5 passes: D minus F is above 0 (95% interval excludes 0), and R = (F - I) / (D - I) is at least 0.5. Direction informed by the dev pilot (D 0.9495, F 0.9185, I 0.8387, 3 seeds).

## Data

MNIST original IDX files, sha256 in FEASIBILITY.md. Training pairs: 30,000 uniform random pairs over all 60,000 train images, drawn per seed. Target: true iff both digits have the same parity.

## Evaluation cohort

Fixed now: 5,000 uniform random pairs from the 10,000 MNIST test images, generator seed 2026, the same pairs for every model and seed. Training seeds 0, 1, 2, 3, 4. The development slice (train images 50,000 to 59,999) was used before the seal and is not part of this cohort.

## Methods

`src/eqtask.py`, run by `scripts/run_extension.py`. Models: D (two 784-400-2 MLPs, raw outputs, fixed compiled bilinear eq map), T (same MLPs, He-initialized trainable 4 to 2 map on the tensor product), I (1568-400-2 MLP on the concatenated pair), F (same MLPs as D, trainable 4-16-2 ReLU head on the concatenated outputs). Adam, `CrossEntropyLoss` on the 2-vector output, prediction true iff y1 >= y2, 5 passes. Cells: (lr 1e-4, bs 64) primary, (lr 1e-3, bs 512) secondary. 2 x 4 x 5 = 40 runs.

Mechanism check: parity probe on all 10,000 test images. For D and F, the output order of each digit network must agree with digit parity (up to a label swap) on at least 0.90 of images in every seed. If F fails it in any seed, R is reported but not read as a factorization share.

## Control

I is the paper's indirect model with the same budget (628,000 weights versus D's 628,800). T is the paper's type-preserving control. F is the strongest equally informed factored control: same per-image networks and data, 96 extra head weights (114 with biases), no knowledge of the eq program.

## Primary endpoint

D minus F mean test accuracy over 5 seeds at lr 1e-4, bs 64, with a two-sided 95% t interval (Welch, unpaired over seeds). Numerical target: interval lower bound above 0, and R at least 0.5.

## Analysis plan

- Independent unit: the training seed (5 per model). Test pairs are shared across models, so per-pair results are clustered within seed; the primary analysis averages to one accuracy per run.
- Minimum detectable effect and sample size: from dev SDs (D 0.0051, F 0.0134, 3 seeds), 5 seeds give a 95% half-width of 0.0178 on D minus F, the smallest seed count at or under the 0.02 precision floor (4 seeds give 0.0228; results/power-check.json). The dev gap of 0.031 is resolvable; the paper's D minus I gap (dev 0.11) is resolved at any count tested. Per-run binomial SE at 5,000 pairs is 0.0036.
- Discordant-pair floor: for the secondary per-pair McNemar comparison of D and F (seed-matched), at least 50 discordant pairs per seed; fewer is reported as uninformative for that seed.
- Equivalence margin for a tie: D minus F interval inside plus or minus 0.02.
- R interval: percentile bootstrap over seeds (10,000 resamples, numpy seed 0), resampling each model's 5 runs independently.
- Outcomes: support if the D minus F interval excludes 0 and R is at least 0.5; tie if the interval lies inside plus or minus 0.02; program-dominant if R is below 0.5; inconclusive if none of these hold (for example the interval straddles 0 but exceeds the margin).
- Ordering check: D > I and T > I by at least 0.05 at the primary cell, as in BASELINE_FIDELITY.md.

## Secondary measures

- The same endpoints at lr 1e-3, bs 512 (paper: D and T about 0.90, I about 0.70).
- T minus F at both cells.
- Per-pass test accuracy curves from progress.jsonl.
- Per-pair McNemar D versus F within each seed.

## Costs

About 4 s per run on CPU, about 3 minutes for 40 runs; run through `prt heavy`. No GPU, no network.

## Rerun tolerance

A clean rerun with the same seeds and lockfile must reproduce every per-run test accuracy within 0.005 (CPU nondeterminism in thread scheduling) and the primary-endpoint conclusion category unchanged.

## Failure handling

A crash or a broken seal keeps the partial output directory and its log; the fix goes in AMENDMENT-1.md and runs into a new directory. If the ordering check fails, the run is kept and reported as a failed reproduction, and the F endpoint is reported as conditional on it.

## Validation scope

A separate validator, written without importing `eqtask` or the runners, recomputes every accuracy from `per_pair.npz`, recomputes D minus F, R and the intervals from `final.json`, and checks the 5,000-pair count and seed list. It does not retrain.

## Unrun

- The sealed evaluation itself (`cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py --out <pkg>/results/extension-run-1`).
- Model C (Church encoding omitted in the paper).
- The other 14 cells of the paper's grid, and the XOR, AND, OR variants.
- The validator in validate/ (later stage).
