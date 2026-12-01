# Claims

Every sentence and number intended for the site or the email. Evidence pointers are relative to the package root; claims.json holds the same list with display values.

## C1

At lr 1e-4 and batch 64, over 5 seeds and 5,000 MNIST test pairs, the compiled model D beat the factored control F by 0.0326 in mean test accuracy (D 0.9476, F 0.9150), Welch 95% interval [0.0202, 0.0450].

- Label: actual local execution
- Evidence: results/extension-summary.json#/primary/D_minus_F, results/extension-summary.json#/primary/mean, results/extension-validation.json#/recomputed/primary_interval

## C2

F recovers R = 0.727 of D's gain over the indirect model I, bootstrap 95% interval [0.660, 0.792], which is the sealed support category.

- Label: actual local execution
- Evidence: results/extension-summary.json#/primary/R, results/extension-summary.json#/primary/R_ci95_bootstrap, results/extension-summary.json#/primary/category

## C3

The paper's ordering holds: D minus I is 0.1196 and T minus I is 0.1189, both above the 0.05 floor (D 0.9476, T 0.9469, I 0.8280).

- Label: actual local execution
- Evidence: results/extension-summary.json#/primary/ordering_check, results/extension-summary.json#/primary/mean

## C4

F failed the sealed parity probe in 2 of 5 seeds (0.507 in seed 3 and 0.702 in seed 4, floor 0.90), so R is reported but not read as a factorization share; D passed in 5 of 5 seeds (minimum 0.971).

- Label: actual local execution
- Evidence: results/extension-summary.json#/primary/probe_min, results/extension-summary.json#/primary/probe_passed, results/extension-run-1/final.json#/runs

## C5

Per-seed McNemar tests of D against F had 176 to 339 discordant pairs, exact p below 0.0001 in 5 of 5 seeds.

- Label: actual local execution
- Evidence: results/extension-summary.json#/primary/mcnemar_D_vs_F

## C6

At lr 1e-3 and batch 512: D 0.9607, T 0.9604, F 0.9392, I 0.8542; D minus F 0.0215, 95% interval [0.0061, 0.0369]; R 0.798.

- Label: actual local execution
- Evidence: results/extension-summary.json#/cells/1

## C7

At that cell our accuracies sit above the paper's plotted values (about 0.90 for D and T, about 0.70 for I), which we read as a difference in setup.

- Label: actual local execution
- Evidence: results/extension-summary.json#/cells/1/mean, BASELINE_FIDELITY.md, PROTOCOL.md

## C8

A separate validator recomputed every reported value: 35 of 35 checks passed and 8 of 8 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C9

A clean rerun reproduced all 40 of 40 test accuracies, per-pair vectors and probe values exactly, and the category in both cells.

- Label: clean rerun
- Evidence: results/rerun.json#/informational

## C10

F keeps D's two digit networks and learns the join with a head of 96 extra weights (114 with biases).

- Label: locally frozen
- Evidence: PROTOCOL.md, src/eqtask.py

## C11

Model C, the other 14 of 16 grid cells, and the XOR, AND and OR variants are unrun.

- Label: unrun
- Evidence: PROTOCOL.md

