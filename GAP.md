# Gap analysis: Compiling to linear neurons (arXiv 2511.13769v1)

## Demonstrated

- On MNIST pairs (30,000 training, 5,000 test), a network whose two digit MLPs are linked to the compiled soft-branching `eq` program (model D) reaches higher test accuracy within about 5 passes than one MLP on the concatenated pair (model I): about 0.94 versus 0.79 at lr 1e-4, bs 64, read off the Section 5.2 figure (5 seeds, no table).
- A model that keeps the type translation but replaces the program with a random trainable map on the tensor product (T) sits close to D, slightly below at some cells.
- The paper reads the ordering I < T < D = C as evidence that the learning benefit tracks the strength of the correctness theorem. Assumptions: Adam, cross entropy, one task family (EQ, plus XOR, AND, OR in appendix figures only), a 4 by 4 grid of learning rate and batch size.

## Reproducible here

- D, T and I at one cell (lr 1e-4, bs 64), 3 seeds, development slice from the MNIST train split: D 0.9495, T 0.9479, I 0.8387 mean dev accuracy over 5,000 pairs (BASELINE_FIDELITY.md). The ordering D, T above I reproduces; D and T are not separable.
- C is not reproducible here: the Church encoding is omitted from the paper.
- Each configuration trains in about 4 seconds on a laptop CPU, so the full 5-seed comparison is minutes.

## Weakness

- D, T and C differ from I in two ways at once: (1) the input is factored, each image passing through its own network with a 2-dimensional output, and (2) a fixed or typed combinator joins those outputs. The paper has no control that keeps the factorization and drops the type structure, so the share of the D over I gain that comes from the compiled program is not measured.
- T nearly matches D, which already suggests the specific correct program adds little beyond the typed tensor product at this task size.
- One task family, read off figures with no table, 5 seeds.

## Prior work

- Not searched (quick depth). The Experiment 1 text itself says an indirect model that solves the task likely exists, and the paper runs no factored untyped control. The closest work met in the reading is the paper's own model T, which removes the behavior but keeps the type translation.

## Outcomes

- Useful: a factored control F (two digit MLPs, trainable 4-16-2 ReLU head on the concatenated outputs) measured against D and I on the MNIST test split, giving the share of the D over I gain recovered by factorization alone, R = (F - I) / (D - I), with a 95% interval.
- Tie: D minus F within plus or minus 0.02, meaning factorization accounts for the gain at this task size.
- Failure: the paper's ordering D > I does not reproduce on the test split, or the seed spread leaves the D minus F interval wider than 0.02 on each side.
