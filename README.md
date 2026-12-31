# Factored control for the MNIST EQ task of "Compiling to linear neurons"

This is a reimplementation of Experiment 2 of "Compiling to linear neurons" (Velez-Ginorio, Amin, Kording and Zdancewic, arXiv 2511.13769v1, CC BY 4.0), plus one new control and a small web application that shows the results.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/linear-neuron-eq-factored-control/)
- [GitHub repository](https://github.com/Harsh23Kashyap/linear-neuron-eq-factored-control)

## Question

The paper compiles a small program (eq: do two digits have the same parity) into linear neurons and links it to two MNIST digit networks (model D). D beats an indirect model I that learns the whole task from pixels. How much of that lead comes from splitting the input into two per-digit networks, and how much from the compiled program itself?

## Finding

At the primary setting (lr 1e-4, batch 64, 5 passes, 5 training seeds per model, the same 5,000 MNIST test pairs for every run):

- D 0.9476, our factored control F 0.9150, I 0.8280 mean test accuracy. T (type-preserving) 0.9469.
- D minus F: 0.0326, Welch 95% interval [0.0202, 0.0450] over 5 seeds per model.
- R = (F - I) / (D - I) = 0.727, bootstrap 95% interval [0.660, 0.792]. Sealed category: support.
- Main failure: the sealed parity probe for F failed in 2 of 5 seeds (0.507 and 0.702 against a 0.90 floor), so R is reported but not read as a clean factorization share. D passed in 5 of 5 seeds.

F keeps D's two digit networks and learns the join with a small trainable head instead of the compiled program. Full numbers, the secondary setting (lr 1e-3, batch 512) and the limits are in FINDINGS.md; each claim and its evidence file is in CLAIMS.md and claims.json.

## What was done

- Reproduced: models D, T and I on the EQ task at 2 of the paper's 16 learning-rate and batch-size settings. The paper's ordering (D and T above I by more than 0.05) holds at both. Model C was not built: the paper omits the Church encoding it needs.
- Extended and measured: control F, sealed in PROTOCOL.md before the run (results/freeze.json), 40 runs.
- Application: website/ shows the circuit, a D/F join toggle, one comparison view per setting and an export of the compared values with a checker.

## Install and run

Requires uv 0.11 or later and the four MNIST IDX gzip files (sha256 in FEASIBILITY.md; set `MNIST_DIR`). From this folder:

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py --out "$(mktemp -d)/validation.json"
environment/.venv/bin/python scripts/run_extension.py --out results/<new-dir>
environment/.venv/bin/python validate/compare_rerun.py --b results/<new-dir> --out "$(mktemp -d)/rerun.json"
```

The extension run takes about 3.5 minutes on a laptop CPU (207 s here). Runners refuse an existing output folder.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels

Actual local execution (results/extension-run-1), separately implemented local validation (validate/, 35 of 35 checks), clean rerun (results/rerun.json, 40 of 40 runs identical).

## Limits

One task and 2 of 16 settings; 5 seeds per model; the paper's numbers are read off a plot; details the paper leaves out are our choices (BASELINE_FIDELITY.md); F is one control design; test pair indices were not saved.

## Licenses and credits

Our code: MIT (LICENSE). Paper: CC BY 4.0. MNIST: no license stated on its original page. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This is an independent study. It is not affiliated with or endorsed by the paper's authors or their institutions.
