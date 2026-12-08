import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pytest
from ordtriage import ordinal as O
torch = pytest.importorskip("torch")   # skipped where torch is absent (run on Kaggle/Colab)


def test_torch_corn_matches_numpy():
    from ordtriage.model import corn_loss, corn_decode_torch
    L = torch.randn(32, 2); y = torch.randint(0, 3, (32,))
    assert corn_decode_torch(L).numpy().tolist() == O.corn_decode(L.numpy()).tolist()
    t, m = O.corn_targets(y.numpy(), 3)
    p = 1 / (1 + np.exp(-L.numpy()))
    bce = -(t * np.log(p) + (1 - t) * np.log(1 - p))
    expect = ((bce * m).sum(0) / m.sum(0)).mean()
    assert float(corn_loss(L, y, 3)) == pytest.approx(expect, rel=1e-4)


def test_model_forward_with_stub_encoder():
    import torch.nn as nn
    from ordtriage.model import build_model
    class Stub(nn.Module):
        def __init__(s): super().__init__(); s.emb = nn.Embedding(100, 16)
        def forward(s, input_ids, attention_mask): return (s.emb(input_ids),)
    m = build_model(None, num_comp=5, encoder=Stub(), hidden=16)
    ids = torch.randint(0, 100, (4, 10)); am = torch.ones(4, 10, dtype=torch.long)
    out = m(ids, am)
    assert out["severity"].shape == (4, 2) and out["component"].shape == (4, 5)
