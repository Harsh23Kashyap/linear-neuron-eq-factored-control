# validate

Written separately from the model code (numpy and the standard library only, no import of src/ or scripts/).

- validate_extension.py: recomputes every accuracy, interval, R, bootstrap and McNemar value from a run folder; writes a validation JSON.
- compare_rerun.py: compares a rerun folder against results/extension-run-1.

validate_extension.py reads MNIST_DIR for its MNIST hash check; without it, it looks in cache/datasets/mnist beside the projects folder.
