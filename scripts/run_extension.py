"""Sealed evaluation run (PROTOCOL.md). Checks the seal first and refuses to write into an existing directory.
Training pairs: all 60,000 MNIST train images. Evaluation: 5,000 pairs from the MNIST test split, pair seed 2026."""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG_DEFAULT = os.path.abspath(os.path.join(HERE, ".."))
TOOLKIT = "../../toolkit"
TEST_PAIR_SEED = 2026
CELLS = [(1e-4, 64), (1e-3, 512)]
MODELS = ["D", "T", "I", "F"]
SEEDS = [0, 1, 2, 3, 4]
PASSES = 5
N_TRAIN = 30000


def prepare_out(path):
    os.makedirs(path)
    return path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--package", default=PKG_DEFAULT)
    p.add_argument("--out", required=True)
    args = p.parse_args()
    sys.path.insert(0, TOOLKIT)
    from prt import integrity
    seal_path = os.path.join(args.package, "results", "freeze.json")
    if not os.path.exists(seal_path):
        sys.exit("refusing to run: no seal at results/freeze.json")
    broken = integrity.check_seal(args.package)
    if broken:
        sys.exit("refusing to run: seal check failed: " + "; ".join(broken))
    prepare_out(args.out)

    import numpy as np
    import torch
    sys.path.insert(0, os.path.join(args.package, "src"))
    import eqtask
    torch.set_num_threads(4)
    Xtr, ytr = eqtask.load_mnist("train")
    Xte, yte = eqtask.load_mnist("test")
    test = eqtask.make_pairs(yte, torch.arange(len(yte)), 5000, torch.Generator().manual_seed(TEST_PAIR_SEED))
    prog = open(os.path.join(args.out, "progress.jsonl"), "x")

    def log(rec):
        prog.write(json.dumps(rec) + "\n")
        prog.flush()

    final, per_pair = [], {}
    for lr, bs in CELLS:
        for m in MODELS:
            for seed in SEEDS:
                t0 = time.time()
                model = eqtask.train_one(m, seed, lr, bs, PASSES, Xtr, ytr, torch.arange(len(ytr)), N_TRAIN,
                                         {"test_acc": (Xte, *test)}, log)
                per_pair[f"{m}_lr{lr}_bs{bs}_s{seed}"] = eqtask.per_pair_correct(model, Xte, *test)
                final.append({"model": m, "seed": seed, "lr": lr, "bs": bs,
                              "test_acc": eqtask.accuracy(model, Xte, *test),
                              "probe": eqtask.parity_probe(model, Xte, yte, torch.arange(len(yte))),
                              "seconds": round(time.time() - t0, 1)})
                log({"final": final[-1]})
    np.savez_compressed(os.path.join(args.out, "per_pair.npz"), **per_pair)
    with open(os.path.join(args.out, "final.json"), "x") as f:
        json.dump({"test_pair_seed": TEST_PAIR_SEED, "passes": PASSES, "n_train": N_TRAIN, "runs": final}, f, indent=1)


if __name__ == "__main__":
    main()
