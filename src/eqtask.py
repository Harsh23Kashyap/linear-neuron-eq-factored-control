"""Experiment 2 of "Compiling to linear neurons" (arXiv 2511.13769v1), reimplemented from the text.

Models: D (compiled soft-branching eq, fixed bilinear map), T (random trainable linear map on the
tensor product), I (one MLP on the concatenated pair), F (two digit networks with a trainable
nonlinear head on the concatenated outputs; our factorization control, not in the paper).
Model C needs the omitted Church encoding and is not implemented.
"""
import gzip
import os

import numpy as np
import torch
from torch import nn

MNIST_DIR = os.environ.get(
    "MNIST_DIR", "../../cache/datasets/mnist")


def load_idx(path):
    with gzip.open(path, "rb") as f:
        data = f.read()
    ndim = data[3]
    dims = [int.from_bytes(data[4 + 4 * i:8 + 4 * i], "big") for i in range(ndim)]
    return np.frombuffer(data, dtype=np.uint8, offset=4 + 4 * ndim).reshape(dims)


def load_mnist(split):
    prefix = "train" if split == "train" else "t10k"
    x = load_idx(os.path.join(MNIST_DIR, f"{prefix}-images-idx3-ubyte.gz"))
    y = load_idx(os.path.join(MNIST_DIR, f"{prefix}-labels-idx1-ubyte.gz"))
    return torch.tensor(x.reshape(len(x), -1), dtype=torch.float32) / 255.0, torch.tensor(y, dtype=torch.long)


def make_pairs(labels, idx_pool, n, gen):
    """Uniform random pairs from idx_pool. Target class 0 means 'true' (same parity), matching y1 >= y2."""
    pool = torch.as_tensor(idx_pool)
    a = pool[torch.randint(len(pool), (n,), generator=gen)]
    b = pool[torch.randint(len(pool), (n,), generator=gen)]
    same = (labels[a] % 2) == (labels[b] % 2)
    return a, b, (~same).long()


def digit_net(out=2):
    return nn.Sequential(nn.Linear(784, 400), nn.ReLU(), nn.Linear(400, out))


class ModelD(nn.Module):
    """if x then (if y then tt else ff) else (if y then ff else tt), tt=[1,0], ff=[0,1]."""
    def __init__(self):
        super().__init__()
        self.f, self.g = digit_net(), digit_net()

    def forward(self, xa, xb):
        x, y = self.f(xa), self.g(xb)
        return torch.stack([x[:, 0] * y[:, 0] + x[:, 1] * y[:, 1], x[:, 0] * y[:, 1] + x[:, 1] * y[:, 0]], 1)


class ModelT(nn.Module):
    def __init__(self):
        super().__init__()
        self.f, self.g = digit_net(), digit_net()
        self.w = nn.Parameter(torch.empty(2, 4))
        nn.init.kaiming_normal_(self.w)

    def forward(self, xa, xb):
        x, y = self.f(xa), self.g(xb)
        return torch.einsum("ni,nj->nij", x, y).reshape(len(x), 4) @ self.w.T


class ModelI(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(1568, 400), nn.ReLU(), nn.Linear(400, 2))

    def forward(self, xa, xb):
        return self.net(torch.cat([xa, xb], 1))


class ModelF(nn.Module):
    def __init__(self, hidden=16):
        super().__init__()
        self.f, self.g = digit_net(), digit_net()
        self.head = nn.Sequential(nn.Linear(4, hidden), nn.ReLU(), nn.Linear(hidden, 2))

    def forward(self, xa, xb):
        return self.head(torch.cat([self.f(xa), self.g(xb)], 1))


MODELS = {"D": ModelD, "T": ModelT, "I": ModelI, "F": ModelF}


def accuracy(model, X, a, b, t, chunk=2500):
    model.eval()
    correct = 0
    with torch.no_grad():
        for s in range(0, len(a), chunk):
            out = model(X[a[s:s + chunk]], X[b[s:s + chunk]])
            pred = (out[:, 0] < out[:, 1]).long()
            correct += (pred == t[s:s + chunk]).sum().item()
    model.train()
    return correct / len(a)


def per_pair_correct(model, X, a, b, t):
    model.eval()
    with torch.no_grad():
        out = model(X[a], X[b])
    model.train()
    return ((out[:, 0] < out[:, 1]).long() == t).numpy().astype(np.uint8)


def parity_probe(model, X, labels, idx):
    """Mechanism check: does each digit network's output order encode parity (up to a label swap)?"""
    if not hasattr(model, "f"):
        return None
    res = {}
    with torch.no_grad():
        for name in ("f", "g"):
            out = getattr(model, name)(X[idx])
            pred = (out[:, 0] < out[:, 1]).long()
            agree = (pred == (labels[idx] % 2)).float().mean().item()
            res[name] = max(agree, 1 - agree)
    return res


def train_one(model_name, seed, lr, bs, passes, X, labels, train_pool, n_train, eval_sets, log=None):
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    a, b, t = make_pairs(labels, train_pool, n_train, gen)
    model = MODELS[model_name]()
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    lossf = nn.CrossEntropyLoss()
    step = 0
    for ep in range(passes):
        perm = torch.randperm(n_train, generator=gen)
        for s in range(0, n_train, bs):
            i = perm[s:s + bs]
            loss = lossf(model(X[a[i]], X[b[i]]), t[i])
            opt.zero_grad()
            loss.backward()
            opt.step()
            step += 1
        if log is not None:
            log({"model": model_name, "seed": seed, "lr": lr, "bs": bs, "pass": ep + 1, "step": step,
                 **{k: accuracy(model, *v) for k, v in eval_sets.items()}})
    return model
