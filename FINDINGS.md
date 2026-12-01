# Findings

Paper: "Compiling to linear neurons", arXiv 2511.13769v1, Experiment 2 (MNIST EQ conditional classification: are two digits the same parity). The authors released no code, so every model here is our own PyTorch reimplementation from the text. Labels: actual local execution, separately implemented local validation, clean rerun.

## Primary result

At the sealed primary cell (lr 1e-4, batch 64, 5 passes, 5 training seeds, the same 5,000 MNIST test pairs for every run), the compiled model D beat our factored control F by 0.0326 in mean test accuracy (D 0.9476, F 0.9150). The Welch 95% interval is [0.0202, 0.0450] over 5 seeds per model, so it excludes 0. The share of D's gain over the indirect model I that F recovers is R = (F - I) / (D - I) = 0.727, bootstrap 95% interval [0.660, 0.792]. By the sealed rule this is the "support" category: the interval excludes 0 and R is at least 0.5.

F keeps D's two per-image digit networks and the same data, but learns the join with a small trainable head (96 extra weights, 114 with biases) instead of using the compiled eq program. In plain terms: in this setup, factoring the input into two per-digit networks accounts for about 73% of the compiled model's lead over I, and the compiled program adds a further 0.0326.

## The paper's own comparison beside it

At the same cell, over 5 seeds:

| Model | Mean test accuracy | Paper (read off the plot) |
|---|---|---|
| D, compiled | 0.9476 | about 0.94 |
| T, type-preserving | 0.9469 | about 0.94 |
| I, indirect | 0.8280 | about 0.79 |
| F, factored control (ours) | 0.9150 | not in the paper |

The paper's ordering holds: D minus I is 0.1196 and T minus I is 0.1189, both above the 0.05 floor set before the run. Per-pair McNemar tests of D against F, one per seed, had 176 to 339 discordant pairs (all 5 of 5 seeds above the 50-pair floor) and exact p below 0.0001 in every seed.

Secondary cell (lr 1e-3, batch 512): D 0.9607, T 0.9604, F 0.9392, I 0.8542. D minus F 0.0215, interval [0.0061, 0.0369]; R 0.798, bootstrap interval [0.697, 0.890]; also "support". Here our accuracies sit above the paper's plotted values (about 0.90 for D and T, about 0.70 for I). The ordering agrees; the levels do not. We read this as a difference in setup, not a contradiction. Our unstated choices (raw digit outputs with no softmax, uniform random pairs, 5 passes) are the first places to look; none of them was tested.

## What failed

The sealed mechanism check failed for F. It asks whether each digit network's output order tracks digit parity on at least 0.90 of the 10,000 test images, in every seed. F passed in 3 of 5 seeds (0.944 to 0.958) and failed in seeds 3 and 4: one network scored 0.507 in seed 3 and 0.702 in seed 4 at the primary cell, and 0.507 and 0.747 at the secondary cell. D passed in 5 of 5 seeds at both cells (minimum 0.971). Because of this, and as PROTOCOL.md set out before the run, R is reported but is not read as a clean factorization share: in 2 of 5 seeds, F's digit networks did not encode parity in their output order, and the head may have learned the join some other way. F seed 3 still had the highest F accuracy at the primary cell (0.9274) with a 0.507 probe.

Model C (the Church-encoded model) was not built, because the paper omits the encoding it needs.

## Checks

- A separate validator (validate/validate_extension.py, numpy and the standard library only, no import of our model or runner code) recomputed every accuracy from the saved per-pair outcomes and every interval, R, bootstrap and McNemar value: 35 of 35 checks passed, and 8 of 8 planted corruptions were rejected.
- A clean rerun of all 40 runs reproduced every test accuracy exactly (40 of 40, tolerance 0.005), every per-pair vector (40 of 40) and every probe value (40 of 40); the category stayed "support" in both cells.

## Limits

- One task (EQ) and 2 of the paper's 16 learning-rate and batch-size cells; 5 seeds per model.
- No released code: details the paper leaves out (softmax before linking, pair sampling, number of passes) are our choices, recorded in BASELINE_FIDELITY.md.
- The paper's numbers come from a plot, not a table, so the comparison is approximate.
- The 5,000 test pair indices were not saved; their draw is checked only through the seed (2026), the count and the MNIST test file hashes.
- The rerun used `python -B`, which stops writing bytecode but not reading it. A cached bytecode file for our model code existed before the rerun; its source matches the sealed hash. The rerun has no execution receipt.
- F is one control design. A head with a different size or a parity-shaped bottleneck could recover more or less of the gap.

## Unrun

- Model C: needs the Church encoding the paper omits.
- The other 14 cells of the paper's grid: `cd <workspace>/toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py --out <pkg>/results/<new-dir>` after extending the cell list in a new amendment.
- The XOR, AND and OR variants of the task.
- A softmax-before-linking variant, to test whether it explains the level gap at the secondary cell.
