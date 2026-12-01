import json
import os
import subprocess
import sys

import pytest
import torch

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import eqtask  # noqa: E402

class Const(torch.nn.Module):
    def __init__(self, v):
        super().__init__()
        self.v = v

    def forward(self, _x):
        return self.v


TT, FF = torch.tensor([[1.0, 0.0]]), torch.tensor([[0.0, 1.0]])


def test_model_d_computes_eq_on_basis_vectors():
    m = eqtask.ModelD()
    for xv, yv, want in [(TT, TT, 0), (TT, FF, 1), (FF, TT, 1), (FF, FF, 0)]:
        m.f, m.g = Const(xv), Const(yv)
        out = m(torch.zeros(1, 784), torch.zeros(1, 784))
        assert int(out[0, 0] < out[0, 1]) == want


def test_weight_counts_match_paper():
    def w(model):
        return sum(p.numel() for n, p in model.named_parameters() if n.endswith("weight") or n == "w")
    assert w(eqtask.ModelD()) == 628800
    assert w(eqtask.ModelT()) == 628808
    assert w(eqtask.ModelI()) == 628000


def test_pair_targets_are_parity_mismatch():
    labels = torch.tensor([0, 1, 2, 3])
    a, b, t = eqtask.make_pairs(labels, torch.arange(4), 200, torch.Generator().manual_seed(0))
    assert torch.equal(t, ((labels[a] % 2) != (labels[b] % 2)).long())


def test_extension_runner_refuses_without_valid_seal(tmp_path):
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "run_extension.py"), "--package", str(pkg),
                        "--out", str(pkg / "results" / "ext")], capture_output=True, text=True)
    assert r.returncode != 0
    assert "seal" in (r.stdout + r.stderr).lower()
    assert not (pkg / "results" / "ext").exists()


def test_extension_runner_refuses_existing_output(tmp_path):
    out = tmp_path / "ext"
    out.mkdir()
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import run_extension
    with pytest.raises(FileExistsError):
        run_extension.prepare_out(str(out))
