# Feasibility

## Tools
- macOS 26 (Darwin 25.6.0), Apple silicon, CPU only, torch set to 4 threads.
- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- torch 2.15.0, numpy 2.3.5, pytest 8.4.2 (full pin set in `environment/uv.lock`, 37 packages).

## Install commands used
```
cd environment
uv lock
uv sync
.venv/bin/python -c "import torch, numpy; print(torch.__version__, numpy.__version__)"   # 2.15.0 2.3.5
```

## Pinned inputs
MNIST, original IDX files from the shared cache `cache/datasets/mnist/` (source http://yann.lecun.com/exdb/mnist/, license not stated):

| File | sha256 |
|---|---|
| train-images-idx3-ubyte.gz | 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609 |
| train-labels-idx1-ubyte.gz | 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c |
| t10k-images-idx3-ubyte.gz | 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6 |
| t10k-labels-idx1-ubyte.gz | f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6 |

Paper: arXiv 2511.13769v1, PDF sha256 afbcbdf99c77122ddb8e819250d8dcd50845c1972aa1fcdb0287051f6fcc7227.

## Preflight
- `pytest tests`: 5 of 5 passed (D computes eq on basis vectors; weight counts 628,800, 628,808 and 628,000 match the paper; pair targets; extension runner refuses a bad seal and an existing output directory).
- Dev baseline: 12 runs in 46.6 s wall clock, about 4 s each. The sealed run is 2 cells x 4 models x 5 seeds = 40 runs, about 3 minutes.
- Disk: environment .venv 708 MB of the 3 GB package budget; MNIST is in the shared cache (11 MB).
