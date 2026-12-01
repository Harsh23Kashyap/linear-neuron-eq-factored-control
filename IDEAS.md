# Extension ideas

## Candidates

1. Factorization control F: same two digit MLPs as D, with a trainable nonlinear head (4 to 16 to 2, ReLU) on the concatenated outputs. Separates "process each image separately" from "join the outputs with the compiled program". Cost: about 4 seconds per run.
2. Shared digit network: D with one MLP used for both images (parity is the same function of either digit). Tests whether weight sharing, which the type system permits, adds to D. Cost: same.
3. Data-limited regime: D, T, I at 3,000 training pairs instead of 30,000, testing the paper's "less data" claim directly; the reproduced figure only varies steps.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: the source paper itself (arXiv 2511.13769v1), whose model T is the nearest existing control; it keeps the tensor-product type and so does not isolate factorization.

## Chosen hypothesis

Candidate 1. Mechanism: D's advantage over I comes from two sources, input factorization (each digit network only has to learn parity of one image, a near-linear 2-way split) and the compiled XOR-shaped join. The factored control F keeps the first and learns the second from data with a small head.

Registered after a development-slice pilot (dev means D 0.9495, F 0.9185, I 0.8387 over 3 seeds; results/exposure-ledger.md), so the direction is informed by dev data:
- H: on the MNIST test split at lr 1e-4, bs 64, D minus F is above 0 (95% interval excludes 0) and R = (F - I) / (D - I) is at least 0.5. Factorization carries most of the gain; the compiled program adds a smaller, nonzero part.
- Told apart from: (a) tie, D minus F interval inside plus or minus 0.02, meaning factorization explains the gain; (b) program-dominant, R below 0.5, meaning the compiled join carries most of it.
- Mechanism check: in D and F, each digit network's output order agrees with digit parity (up to a label swap) on at least 0.90 of MNIST test images; if F's networks do not encode parity, F's accuracy is reached some other way and R is not read as a factorization share.
