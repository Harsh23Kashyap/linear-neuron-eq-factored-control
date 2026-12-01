# Environment

Requires uv (0.11 or later). From this folder:

```
uv sync            # installs the exact pins in uv.lock into .venv, Python 3.12
```

Data: the four MNIST IDX gzip files (see FEASIBILITY.md for sha256). Scripts read them from `MNIST_DIR`, which defaults to the shared cache path; set `MNIST_DIR=/path/to/mnist` on another machine.

Run from the package root:

```
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_baseline.py --out results/<new-dir>          # dev slice only
environment/.venv/bin/python scripts/run_extension.py --out results/<new-dir>         # refuses unless the seal is intact
```

Both runners refuse an output directory that already exists. No network access, GPU or credentials are needed.
