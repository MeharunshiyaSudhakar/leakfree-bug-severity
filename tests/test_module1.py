import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, pytest
from ordtriage import data as D, metrics as M, baselines as B
from ordtriage.synthetic import make_synthetic


@pytest.fixture(scope="module")
def clean():
    return D.prepare(make_synthetic(2000, seed=1))


def test_prepare_drops_enhancement_and_duplicates(clean):
    df, rep = clean
    assert rep["duplicates_removed"] > 0
    assert rep["dropped_non_defect_or_missing_severity"] > 0
    assert df["text_key"].is_unique
    assert set(df["severity"]) == {0, 1, 2}


def test_temporal_split_is_leak_free(clean):
    df, _ = clean
    tr, va, te = D.temporal_split(df)
    rep = D.assert_no_leakage(tr, va, te, mode="temporal")
    assert rep["verdict"] == "PASS" and len(tr) + len(va) + len(te) == len(df)


def test_cross_project_split_is_leak_free(clean):
    df, _ = clean
    tr, va, te = D.cross_project_split(df, ["delta"])
    assert set(te["project"]) == {"delta"}
    D.assert_no_leakage(tr, va, te, mode="cross_project", test_projects=["delta"])


def test_leak_detector_catches_duplicates(clean):
    df, _ = clean
    tr, va, te = D.temporal_split(df)
    te2 = pd.concat([te, tr.iloc[:3]])           # inject leak
    with pytest.raises(AssertionError):
        D.assert_no_leakage(tr, va, te2, mode="temporal")


def test_leak_detector_catches_time_violation(clean):
    df, _ = clean
    tr, va, te = D.temporal_split(df)
    with pytest.raises(AssertionError):
        D.assert_no_leakage(te, va, tr, mode="temporal")


def test_component_vocab_fit_on_train_only(clean):
    df, _ = clean
    tr, va, te = D.temporal_split(df)
    vocab = D.fit_component_vocab(tr, min_count=10_000)   # nothing qualifies
    assert vocab == [] and set(D.apply_component_vocab(te, vocab)["component_g"]) == {D.OTHER}


def test_metrics_known_values():
    y = np.array([0, 1, 2, 2]); p = np.array([0, 1, 2, 2])
    m = M.ordinal_metrics(y, p)
    assert m["accuracy"] == 1 and m["macro_f1"] == 1 and m["qwk"] == 1 and m["mae"] == 0
    p2 = np.array([0, 1, 2, 0])
    assert M.ordinal_metrics(y, p2)["mae"] == pytest.approx(0.5)


def test_bootstrap_and_paired_test():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 3, 400)
    good = np.where(rng.random(400) < 0.9, y, rng.integers(0, 3, 400))
    bad = rng.integers(0, 3, 400)
    f = lambda a, b: M.nominal_metrics(a, b)["macro_f1"]
    est, lo, hi = M.bootstrap_ci(y, good, f, n_boot=200)
    assert lo <= est <= hi
    r = M.paired_bootstrap_diff(y, good, bad, f, n_boot=300)
    assert r["diff"] > 0.3 and r["p"] < 0.05
    assert M.cliffs_delta([3, 4, 5], [0, 1, 2]) == 1.0


def test_baselines_beat_majority_on_macro_f1(clean):
    df, _ = clean
    tr, va, te = D.temporal_split(df)
    vocab = D.fit_component_vocab(tr, 10)
    tr, te = D.apply_component_vocab(tr, vocab), D.apply_component_vocab(te, vocab)
    for target in ["severity", "component_g"]:
        maj, _ = B.run_task(tr, te, target, "majority", n_boot=20)
        lr, preds = B.run_task(tr, te, target, "logreg", n_boot=20)
        assert lr["metrics"]["macro_f1"] > maj["metrics"]["macro_f1"] + 0.2
        assert len(preds) == len(te)


def test_fast_metrics_match_sklearn():
    rng = np.random.default_rng(0)
    y = rng.choice(3, 5000, p=[.1, .7, .2]); p = np.where(rng.random(5000) < .7, y, rng.integers(0, 3, 5000))
    f, s = M.fast_metrics(y, p), M.ordinal_metrics(y, p)
    for k in ["accuracy", "macro_f1", "qwk", "mae"]:
        assert f[k] == pytest.approx(s[k], abs=1e-9), k


def test_fast_bootstrap_and_paired():
    rng = np.random.default_rng(1)
    y = rng.integers(0, 3, 600); good = np.where(rng.random(600) < .9, y, rng.integers(0, 3, 600)); bad = rng.integers(0, 3, 600)
    ci = M.fast_bootstrap(y, good, 200)
    lo, hi = ci["macro_f1"]["ci95"]; assert lo <= ci["macro_f1"]["estimate"] <= hi
    d = M.fast_paired_diff(y, good, bad, 200)
    assert d["macro_f1"]["diff"] > 0.3 and d["macro_f1"]["p"] < 0.05 and d["mae"]["diff"] < 0
