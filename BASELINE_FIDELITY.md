# Baseline fidelity: Experiment 2 (EQ conditional classification)

Written 2026-12-01 before the baseline ran. Verdict appended after.

## Reported

Source: arXiv 2511.13769v1, Section 5.2 and the figure `figures/eq_acc_global.pdf` (16 panels, learning rate by batch size). No table exists; values are read off the plot and are approximate. The authors released no code, outputs, logs or checkpoints, so this is a smallest-run baseline, not a released-output replay.

Panel bs 64, lr 1e-4 (the one we reproduce), final test accuracy over 5,000 pairs, mean over 5 seeds:
- D about 0.94, T about 0.94, I about 0.79 (C about 0.94, not reproduced).
- Text claim: D and C comparable, T slightly worse than D and C but better than I, I generally struggles.

## Ours

- Reimplemented in PyTorch 2.15.0 from the text (`src/eqtask.py`); no third-party code.
- Models D, T, I only. C needs the Church encoding the paper omits: unrun.
- Linked digit networks return raw 2-vectors with no softmax. Reason: Section 4.3 (p. 14) discusses nonlinear-neuron outputs such as [1.3, 4.7] reaching the compiled program, which implies unnormalized outputs. The paper does not state this outright.
- Loss: `torch.nn.CrossEntropyLoss` with the 2-vector program output as logits; prediction true iff y1 >= y2.
- Pairs: uniform random over images (about half match by parity, no balancing). Not stated in the paper.
- Passes: 5 over 30,000 pairs (inferred from the figure's step axis; 2,345 steps at batch 64).
- Development slice only: training pairs from MNIST train images 0 to 49,999, 5,000 dev pairs from train images 50,000 to 59,999 (pair seed 12345). The MNIST test split is not touched.
- 3 seeds (0, 1, 2) instead of 5; one cell of the 16-cell grid (lr 1e-4, bs 64).
- Biases are included in every linear layer; the paper's weight counts match ours when biases are excluded (checked in `tests/test_eqtask.py`).

## Tolerance

Stated before running:
- Ordering: mean dev accuracy must satisfy D > I and T > I, each by at least 0.05 (the paper shows about 0.15).
- Level: D and T means within 0.04 of 0.94 (0.90 to 0.98); I mean within 0.08 of 0.79 (0.71 to 0.87). The wider band for I reflects that it has not converged at 5 passes in the paper's figure.
- D versus T: not tested as an ordering; the reported gap at this cell is under 0.01, below what 3 seeds resolve.
- If the ordering holds but a level misses, record the gap and keep the ordering as the reproduced claim.

## Verdict

Within tolerance. Run 2026-12-01 through `prt heavy`, 46.6 s wall clock for 12 runs (D, T, I and the pilot control F, 3 seeds each). Outputs: `results/baseline-dev/final.json`, `results/baseline-dev/progress.jsonl`, log `results/baseline-dev.log`. Label: actual local execution, development slice.

| Model | Dev accuracy, seeds 0, 1, 2 | Mean | SD | Paper (test, read off plot) |
|---|---|---|---|---|
| D | 0.9504, 0.9440, 0.9540 | 0.9495 | 0.0051 | about 0.94 |
| T | 0.9504, 0.9428, 0.9504 | 0.9479 | 0.0044 | about 0.94 |
| I | 0.8342, 0.8374, 0.8446 | 0.8387 | 0.0053 | about 0.79 |

- Ordering: D minus I = 0.1107 and T minus I = 0.1092, both above the 0.05 threshold.
- Levels: D and T inside 0.90 to 0.98; I at 0.8387 inside 0.71 to 0.87, about 0.05 above the plotted value. Possible causes (not tested): dev slice versus test split, raw outputs with no softmax, or our pair sampling.
- Parity probe on dev images: every D digit network agrees with parity on at least 0.972 of 10,000 images; T's networks range from 0.513 to 0.973, so T does not always route parity through the output order.
- The pilot control F (0.9328, 0.9164, 0.9062; mean 0.9185) is not part of the paper and is recorded in results/exposure-ledger.md.
