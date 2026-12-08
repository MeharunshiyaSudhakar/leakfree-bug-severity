import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pytest
from ordtriage import ordinal as O


def test_corn_targets_shape_and_logic():
    t, m = O.corn_targets([0, 1, 2], 3)
    assert t.tolist() == [[0, 0], [1, 0], [1, 1]]
    assert m.tolist() == [[1, 0], [1, 1], [1, 1]]      # task1 only sees y>=1


def test_corn_decode_roundtrip_on_confident_logits():
    # logits that make each class near-certain
    big = 12.0
    logits = np.array([[-big, -big], [big, -big], [big, big]])
    assert O.corn_decode(logits).tolist() == [0, 1, 2]


def test_corn_class_probs_valid_distribution_and_monotone():
    rng = np.random.default_rng(0)
    L = rng.normal(size=(50, 4))                      # 5 classes
    p = O.corn_class_probs(L)
    assert p.shape == (50, 5) and np.allclose(p.sum(1), 1) and (p >= -1e-12).all()
    c = O.corn_cumprobs(L)
    assert (np.diff(c, axis=1) <= 1e-12).all()        # rank-consistent by construction


def test_corn_decode_is_threshold_consistent():
    """Decoded class d must satisfy P(y>d-1)>0.5 and P(y>d)<=0.5 (rank-consistent rule)."""
    rng = np.random.default_rng(1)
    L = rng.normal(size=(500, 3))
    c, d = O.corn_cumprobs(L), O.corn_decode(L)
    for i in range(len(d)):
        if d[i] > 0: assert c[i, d[i] - 1] > 0.5
        if d[i] < 3: assert c[i, d[i]] <= 0.5


def test_class_balanced_weights_favor_rare():
    w = O.class_balanced_weights([1000, 100, 10])
    assert w[2] > w[1] > w[0] and w.sum() == pytest.approx(3)


def test_bias_tuning_never_hurts_and_helps_under_majority_bias():
    from sklearn.metrics import f1_score
    rng = np.random.default_rng(0)
    y = rng.choice(3, 3000, p=[.05, .8, .15])
    logits = np.eye(3)[y] * 1.2 + rng.normal(0, 1.0, (3000, 3)) + np.array([0, 3.0, 0])   # strong majority bias
    probs = np.exp(logits) / np.exp(logits).sum(1, keepdims=True)
    base = f1_score(y, probs.argmax(1), average="macro")
    b = O.tune_class_bias(probs, y, rounds=2)
    tuned = f1_score(y, O.apply_class_bias(probs, b), average="macro")
    assert tuned >= base            # coordinate ascent starts at the untuned solution
    assert tuned > base + 0.05      # and recovers the minority classes here


def test_logit_prior_sums_to_one():
    assert np.exp(O.log_prior([5, 3, 2])).sum() == pytest.approx(1)


def test_threshold_and_score_bias_tuning_never_hurt_and_help():
    from ordtriage.metrics import fast_metrics
    rng = np.random.default_rng(3)
    y = rng.choice(3, 4000, p=[.05, .8, .15])
    S = np.c_[(y > 0) * 1.0 + rng.normal(0, 1, 4000) - 1.6, (y > 1) * 1.0 + rng.normal(0, 1, 4000) - 1.6]
    base = fast_metrics(y, O.decode_thresholds(S, np.zeros(2)))["macro_f1"]
    t = O.tune_thresholds(S, y)
    tuned = fast_metrics(y, O.decode_thresholds(S, t))["macro_f1"]
    assert tuned >= base and tuned > base + 0.05
    S3 = np.eye(3)[y] + rng.normal(0, 1, (4000, 3)) + np.array([0, 2.0, 0])
    b = O.tune_score_bias(S3, y)
    assert fast_metrics(y, (S3 + b).argmax(1))["macro_f1"] > fast_metrics(y, S3.argmax(1))["macro_f1"] + 0.03


def test_decode_thresholds_counts_exceeded():
    S = np.array([[-1, -1], [1, -1], [1, 1]])
    assert O.decode_thresholds(S, [0, 0]).tolist() == [0, 1, 2]
