"""Development-slice baseline: MNIST train images 0..49,999 for training pairs, 50,000..59,999 for 5,000 dev pairs.
Never touches the MNIST test split. Refuses to write into an existing output directory."""
import argparse
import json
import os
import sys
import time

import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import eqtask  # noqa: E402

DEV_PAIR_SEED = 12345


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--models", default="D,T,I")
    p.add_argument("--seeds", default="0,1,2")
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--bs", type=int, default=64)
    p.add_argument("--passes", type=int, default=5)
    p.add_argument("--n-train", type=int, default=30000)
    args = p.parse_args()
    os.makedirs(args.out)  # raises if it exists
    torch.set_num_threads(4)
    X, labels = eqtask.load_mnist("train")
    train_pool = torch.arange(0, 50000)
    dev = eqtask.make_pairs(labels, torch.arange(50000, 60000), 5000, torch.Generator().manual_seed(DEV_PAIR_SEED))
    prog = open(os.path.join(args.out, "progress.jsonl"), "x")

    def log(rec):
        prog.write(json.dumps(rec) + "\n")
        prog.flush()
        print(json.dumps(rec), flush=True)

    final = []
    for m in args.models.split(","):
        for seed in map(int, args.seeds.split(",")):
            t0 = time.time()
            model = eqtask.train_one(m, seed, args.lr, args.bs, args.passes, X, labels, train_pool, args.n_train,
                                     {"dev_acc": (X, *dev)}, log)
            final.append({"model": m, "seed": seed, "dev_acc": eqtask.accuracy(model, X, *dev),
                          "probe": eqtask.parity_probe(model, X, labels, torch.arange(50000, 60000)),
                          "seconds": round(time.time() - t0, 1)})
            log({"final": final[-1]})
    with open(os.path.join(args.out, "final.json"), "x") as f:
        json.dump({"args": vars(args), "dev_pair_seed": DEV_PAIR_SEED, "runs": final}, f, indent=1)


if __name__ == "__main__":
    main()
