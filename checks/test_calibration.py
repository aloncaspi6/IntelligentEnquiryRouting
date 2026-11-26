"""Stage 3 checks: temperature scaling (DEC-10), the review rule (DEC-11),
classification scores (DEC-09), reliability bins and undefined statistics (DEC-25),
the paired bootstrap and test-mistake selection (synthetic data only), the saved
development artifacts, leakage guards and unchanged Stage 1/2 artifacts.

Synthetic tests always run. Real-data tests need ``data/processed/``, the Stage 2
artifacts and the Stage 3 outputs (``python train_evaluate.py --config config.json --stage 3``);
the isolated-run fixtures also need the pinned MiniLM revision.

Tolerances: probability rows sum to 1 within 1e-9; a fresh Stage 3 run reproduces the
saved T within a relative 1e-6 and losses within 1e-6 on any platform, and all outputs
byte-identically on the reference platform (DEC-33/35).
"""

from __future__ import annotations

import builtins
import hashlib
import io
import json
import math
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.special import softmax
from sklearn.metrics import f1_score, precision_recall_fscore_support

import data as D
import models as M
import train_evaluate as T
from conftest import nonfrozen_config_text

ROOT = D.REPO_ROOT
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
RESULTS = ROOT / "results"
CONFIG = ROOT / "config.json"
ORDER = json.loads((ROOT / "data" / "intents.json").read_text(encoding="utf-8"))["category_order"]
PROB_COLS = [f"p_{c}" for c in ORDER]
SUBSET_N = {"fit": 1071, "selection": 230, "calibration": 229}
ENTRIES = ["baseline", "tfidf", "encoder", "route"]

PROCESSED_PRESENT = (PROCESSED / "split_manifest.json").exists()
STAGE2_PRESENT = (MODELS / T.REGISTRY_FILE).exists()
STAGE3_PRESENT = all((RESULTS / f).exists() for f in T.STAGE3_OUTPUT_FILES) and (MODELS / T.ROUTE_FILE).exists()
needs_stage3 = pytest.mark.skipif(not (PROCESSED_PRESENT and STAGE2_PRESENT and STAGE3_PRESENT),
                                  reason="run `python train_evaluate.py --config config.json --stage 3` first")

# Stage 2 artifacts as approved and committed (577f087); Stage 3 must not change them.
STAGE2_SHA256 = {
    "models/baseline_freq.joblib": "1dcdf81652fad61d7f7d63b2d6d1cdce3aead0ade697213eefb3b13ed0177e30",
    "models/minilm_lr.joblib": "d3b53162c41f8cc4a2fc3382bed669b36e98a9e0a4f1934121276e0fb88f608a",
    "models/model_registry.json": "56dc83736565f7b07ea25d7d36558b0ec419b4b69f73338aefde2c8c8917334f",
    "models/tfidf_lr.joblib": "4a133e89298a3df2e2bc5cd99026f059c10ebda79a64a99adcfca13f4af799f5",
    "results/baseline_selection_score.csv": "cc77cf0d7d3373bdc4dcdadc0fa56d8ae52f11ac957bd4e1ef59a7f945af6318",
    "results/selection_scores.csv": "e8b74472549ae9ff5f8efda1b982058bcd4e87d4d7dd7d4036f81296cb903107",
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ===================================================================== temperature (synthetic)
def test_pdf_softmax_example_with_12_categories() -> None:
    """PDF p.8: score 4 vs eleven scores of 0 -> 0.832 at T=1 and 0.402 at T=2."""
    z = np.zeros((1, 12))
    z[0, 0] = 4.0
    p1, p2 = M.temperature_softmax(z, 1.0), M.temperature_softmax(z, 2.0)
    assert round(p1[0, 0], 3) == 0.832 and round(p2[0, 0], 3) == 0.402
    assert p1[0, 0] == pytest.approx(math.exp(4) / (math.exp(4) + 11), abs=1e-15)
    assert p2[0, 0] == pytest.approx(math.exp(2) / (math.exp(2) + 11), abs=1e-15)
    assert np.argmax(p1) == np.argmax(p2) == 0  # still the most probable category
    M.check_probabilities(p1)
    M.check_probabilities(p2)


def test_temperature_softmax_is_stable_and_sums_to_one() -> None:
    z = np.array([[1000.0, 0.0, -1000.0] + [0.0] * 9, [-800.0] * 11 + [800.0]])
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        for t in (0.05, 0.5, 1.0, 20.0):
            p = M.temperature_softmax(z, t)
            logp = M.temperature_log_softmax(z, t)
            M.check_probabilities(p)
            assert np.all(np.isfinite(logp))
    rng = np.random.default_rng(0)
    zz = rng.normal(scale=5, size=(50, 12))
    np.testing.assert_array_equal(M.temperature_softmax(zz, 1.0), softmax(zz, axis=1))  # T=1 = original
    np.testing.assert_allclose(M.temperature_softmax(zz, 2.5), softmax(zz / 2.5, axis=1), rtol=0, atol=1e-15)
    np.testing.assert_allclose(M.temperature_softmax(zz + 300, 0.7), M.temperature_softmax(zz, 0.7), rtol=0, atol=1e-12)
    assert M.temperature_log_loss(zz, np.arange(50) % 12, 1.0) == M.mean_log_loss_from_logits(zz, np.arange(50) % 12)


def test_temperature_preserves_argmax() -> None:
    rng = np.random.default_rng(1)
    z = rng.normal(scale=3, size=(500, 12))
    pred = np.argmax(z, axis=1)
    for t in (0.05, 0.3, 0.7651, 1.0, 1.9, 7.0, 20.0):
        assert np.array_equal(np.argmax(M.temperature_softmax(z, t), axis=1), pred)


@pytest.mark.parametrize("bad", [0.0, -1.0, float("nan"), float("inf"), True, "1.5", None])
def test_temperature_must_be_positive_finite_number(bad) -> None:
    with pytest.raises(M.ModelError):
        M.temperature_softmax(np.zeros((1, 12)), bad)


def _synthetic_calibration(t_true: float, n: int = 20000, seed: int = 0):
    """Logits z and labels drawn from softmax(z / t_true): the optimum T is ~t_true."""
    rng = np.random.default_rng(seed)
    z = rng.normal(scale=3.0, size=(n, 12))
    p = softmax(z / t_true, axis=1)
    y = np.array([rng.choice(12, p=row) for row in p])
    return z, y


@pytest.mark.parametrize("t_true", [0.6, 2.0])
def test_fit_temperature_recovers_known_temperature_and_lowers_loss(t_true) -> None:
    z, y = _synthetic_calibration(t_true)
    fit = M.fit_temperature(z, y)
    assert math.isfinite(fit.temperature) and fit.temperature > 0
    assert fit.temperature == pytest.approx(t_true, rel=0.05)
    assert fit.temperature == pytest.approx(math.exp(fit.log_temperature), rel=1e-15)
    assert fit.success and fit.loss_at_optimum <= fit.loss_at_t1
    assert fit.loss_at_optimum == pytest.approx(M.temperature_log_loss(z, y, fit.temperature), abs=1e-15)
    # nearby temperatures are no better (local optimality on a fine scale)
    for f in (0.99, 1.01):
        assert M.temperature_log_loss(z, y, fit.temperature * f) >= fit.loss_at_optimum
    d = fit.as_dict()
    assert d["bounds_T"] == [0.05, 20.0] and d["at_boundary"] is False
    assert d["bounds_u"] == [math.log(0.05), math.log(20.0)]


def test_fit_temperature_rejects_lower_boundary_solution() -> None:
    """Perfectly separated, all-correct logits: loss keeps falling as T -> 0."""
    z = np.zeros((60, 12))
    y = np.arange(60) % 12
    z[np.arange(60), y] = 1.0
    with pytest.raises(M.TemperatureFitError, match="bound"):
        M.fit_temperature(z, y)


def test_fit_temperature_rejects_upper_boundary_solution() -> None:
    """Confident but always wrong: loss keeps falling as T grows (towards uniform)."""
    z = np.zeros((60, 12))
    y = np.arange(60) % 12
    z[np.arange(60), (y + 1) % 12] = 8.0
    with pytest.raises(M.TemperatureFitError, match="bound"):
        M.fit_temperature(z, y)


def test_fit_temperature_rejects_failed_or_non_finite_optimiser(monkeypatch) -> None:
    import scipy.optimize as so

    z, y = _synthetic_calibration(1.5, n=500)

    class Res:
        def __init__(self, x, fun, success):
            self.x, self.fun, self.success, self.status, self.message, self.nfev, self.nit = x, fun, success, 1, "fake", 3, 3

    monkeypatch.setattr(so, "minimize_scalar", lambda *a, **k: Res(0.3, 0.5, False))
    with pytest.raises(M.TemperatureFitError, match="converge"):
        M.fit_temperature(z, y)
    monkeypatch.setattr(so, "minimize_scalar", lambda *a, **k: Res(float("nan"), 0.5, True))
    with pytest.raises(M.TemperatureFitError, match="non-finite"):
        M.fit_temperature(z, y)
    monkeypatch.setattr(so, "minimize_scalar", lambda *a, **k: Res(2.5, 0.5, True))  # a bad interior "optimum"
    with pytest.raises(M.TemperatureFitError, match="grid|increases"):
        M.fit_temperature(z, y)


def test_fit_temperature_rejects_invalid_inputs() -> None:
    z, y = _synthetic_calibration(1.0, n=100)
    bad = z.copy()
    bad[0, 0] = np.nan
    for args in ((bad, y), (z[:10], y), (np.zeros((0, 12)), np.zeros(0, dtype=int))):
        with pytest.raises(M.TemperatureFitError):
            M.fit_temperature(*args)
    for bounds in ((0.0, 20.0), (1.5, 20.0), (0.05, 0.9), (0.05, float("inf"))):
        with pytest.raises(M.TemperatureFitError):
            M.fit_temperature(z, y, bounds=bounds)


# ===================================================================== review rule (synthetic)
PDF_THRESHOLD_TABLE = [  # PDF p.9 illustration (not a result)
    {"threshold": 0.5, "n_accepted": 100, "n_wrong": 10},
    {"threshold": 0.6, "n_accepted": 70, "n_wrong": 4},
    {"threshold": 0.7, "n_accepted": 50, "n_wrong": 2},
    {"threshold": 0.8, "n_accepted": 30, "n_wrong": 1},
    {"threshold": 0.9, "n_accepted": 10, "n_wrong": 0},
]


def test_pdf_illustrative_threshold_table_selects_0_7() -> None:
    assert M.select_review_threshold(PDF_THRESHOLD_TABLE, 20, 0.05) == 0.7
    assert M.select_review_threshold(list(reversed(PDF_THRESHOLD_TABLE)), 20, 0.05) == 0.7  # order-independent
    q = [M.threshold_qualifies(r["n_accepted"], r["n_wrong"], 20, 0.05) for r in PDF_THRESHOLD_TABLE]
    assert q == [False, False, True, True, False]


def test_all_failing_table_selects_review_every_enquiry() -> None:
    rows = [{"threshold": t, "n_accepted": n, "n_wrong": w}
            for t, n, w in ((0.5, 100, 20), (0.6, 80, 10), (0.7, 40, 3), (0.8, 19, 0), (0.9, 0, 0))]
    assert M.select_review_threshold(rows, 20, 0.05) is None
    rule = M.review_rule(None)
    assert rule == {"type": "review_every_enquiry", "threshold": None}
    status = M.apply_review_rule([0.99, 1.0, 0.2], rule)
    assert status.tolist() == ["needs_human_review"] * 3


def test_threshold_comparisons_are_inclusive() -> None:
    assert M.threshold_qualifies(20, 1, 20, 0.05)  # N_t = 20 and error exactly 5 %
    assert M.threshold_qualifies(60, 3, 20, 0.05)
    assert not M.threshold_qualifies(19, 0, 20, 0.05)  # fewer than 20
    assert not M.threshold_qualifies(20, 2, 20, 0.05)  # 10 %
    assert not M.threshold_qualifies(1000, 51, 20, 0.05)  # 5.1 %
    rows = M.threshold_outcomes(np.array([0.7, 0.69999, 0.9, 1.0]), np.array([1, 1, 0, 1]), [0.7])
    assert rows[0]["n_accepted"] == 3 and rows[0]["n_wrong"] == 1  # p == t is accepted
    rule = M.review_rule(0.7)
    assert M.apply_review_rule([0.7, np.nextafter(0.7, 0)], rule).tolist() == ["automatic_route", "needs_human_review"]


def test_zero_accepted_gives_undefined_error_not_zero() -> None:
    rows = M.threshold_outcomes(np.array([0.4, 0.55, 0.3]), np.array([1, 0, 1]), [0.5, 0.6, 0.9])
    r9 = rows[2]
    assert r9["n_accepted"] == 0 and r9["n_wrong"] == 0 and r9["coverage"] == 0.0 and r9["n_review"] == 3
    assert math.isnan(r9["error"])  # undefined (DEC-25), never 0
    assert rows[0]["n_accepted"] == 1 and rows[0]["error"] == 1.0
    assert not M.threshold_qualifies(0, 0, 0, 1.0)  # N_t = 0 never qualifies, even with lax limits
    assert M.select_review_threshold(rows, 0, 1.0) == 0.5


def test_threshold_outcomes_hand_calculated() -> None:
    """PDF p.13: accepting 40 of 100 with two wrong -> coverage 40 %, error 5 %."""
    conf = np.r_[np.full(40, 0.95), np.full(60, 0.3)]
    correct = np.ones(100, dtype=bool)
    correct[:2] = False
    r = M.threshold_outcomes(conf, correct, [0.9])[0]
    assert (r["n"], r["n_accepted"], r["n_wrong"], r["n_review"]) == (100, 40, 2, 60)
    assert r["coverage"] == 0.4 and r["error"] == 0.05
    with pytest.raises(M.ModelError):
        M.threshold_outcomes(np.array([1.2]), np.array([True]), [0.5])
    with pytest.raises(M.ModelError):
        M.review_rule(1.5)


# ===================================================================== reliability bins (synthetic)
def test_reliability_bin_boundaries() -> None:
    edges = T.reliability_bin_edges(10)
    assert edges[3] == 0.3 and edges[10] == 1.0 and len(edges) == 11
    conf = np.array([0.0, np.nextafter(0.1, 0), 0.1, 0.3, np.nextafter(0.3, 0), 0.5, 0.9, np.nextafter(1.0, 0), 1.0])
    expected = [0, 0, 1, 3, 2, 5, 9, 9, 9]
    for c, b in zip(conf, expected):
        rows = T.reliability_bins(np.array([c]), np.array([True]))
        assert [r["count"] for r in rows].index(1) == b, c
    rows = T.reliability_bins(conf, np.ones(len(conf), dtype=bool))
    assert [r["upper_inclusive"] for r in rows] == [False] * 9 + [True]  # only [0.9, 1.0] includes 1.0
    assert sum(r["count"] for r in rows) == len(conf)
    for bad in (np.array([-0.01]), np.array([1.0000001]), np.array([np.nan])):
        with pytest.raises(M.ModelError):
            T.reliability_bins(bad, np.array([True]))


def test_reliability_bins_pdf_figure_2_and_empty_bins() -> None:
    """PDF p.12: six invented messages; three occupied bins, seven empty ones."""
    conf = np.array([0.52, 0.58, 0.71, 0.79, 0.82, 0.88])
    correct = np.array([1, 0, 1, 1, 1, 0], dtype=bool)
    rows = T.reliability_bins(conf, correct)
    assert len(rows) == 10
    occupied = {r["bin_index"]: r for r in rows if r["count"]}
    assert set(occupied) == {5, 7, 8}
    for b, (mean, frac) in {5: (0.55, 0.5), 7: (0.75, 1.0), 8: (0.85, 0.5)}.items():
        assert occupied[b]["count"] == 2
        assert occupied[b]["mean_confidence"] == pytest.approx(mean, abs=1e-12)
        assert occupied[b]["fraction_correct"] == frac
    for r in rows:
        if r["count"] == 0:  # empty: count 0, undefined mean and fraction (not 0)
            assert r["n_correct"] == 0 and math.isnan(r["mean_confidence"]) and math.isnan(r["fraction_correct"])
    assert all(math.isnan(r["mean_confidence"]) for r in T.reliability_bins(np.array([]), np.array([], dtype=bool)))


# ===================================================================== classification scores (synthetic)
def test_hand_calculated_accuracy_precision_recall_f1_macro_f1() -> None:
    # 3 categories; recorded / predicted:
    y_true = np.array([0, 0, 0, 1, 1, 2])
    y_pred = np.array([0, 0, 1, 1, 2, 2])
    s = T.classification_scores(y_true, y_pred, 3)
    assert s["n"] == 6 and s["n_correct"] == 4 and s["accuracy"] == pytest.approx(4 / 6)
    np.testing.assert_array_equal(s["confusion"], [[2, 1, 0], [0, 1, 1], [0, 0, 1]])
    # category 0: P = 2/2, R = 2/3; category 1: P = 1/2, R = 1/2; category 2: P = 1/2, R = 1/1
    np.testing.assert_allclose(s["precision"], [1.0, 0.5, 0.5])
    np.testing.assert_allclose(s["recall"], [2 / 3, 0.5, 1.0])
    f1 = [2 * 1 * (2 / 3) / (1 + 2 / 3), 0.5, 2 * 0.5 * 1 / 1.5]
    np.testing.assert_allclose(s["f1"], f1)
    assert s["macro_f1"] == pytest.approx(np.mean(f1))
    assert s["macro_f1"] == pytest.approx(f1_score(y_true, y_pred, average="macro"))
    np.testing.assert_array_equal(s["support"], [3, 2, 1])
    np.testing.assert_array_equal(s["n_predicted"], [2, 2, 2])


def test_zero_denominator_convention_dec09() -> None:
    # category 2 is never predicted (precision denominator 0); category 3 has no
    # recorded messages (recall denominator 0) but is predicted once.
    y_true = np.array([0, 1, 2, 2, 0])
    y_pred = np.array([0, 1, 0, 3, 0])
    s = T.classification_scores(y_true, y_pred, 4)
    assert s["precision"][2] == 0.0 and bool(s["precision_zero_division"][2])
    assert s["recall"][3] == 0.0 and bool(s["recall_zero_division"][3])
    assert s["f1"][2] == 0.0 and s["f1"][3] == 0.0 and s["precision"][3] == 0.0  # P = 0/1 (defined)
    assert not s["precision_zero_division"][3]
    p, r, f, _ = precision_recall_fscore_support(y_true, y_pred, labels=range(4), zero_division=0)
    np.testing.assert_allclose(s["precision"], p)
    np.testing.assert_allclose(s["recall"], r)
    np.testing.assert_allclose(s["f1"], f)
    assert s["macro_f1"] == pytest.approx(np.mean(f))
    with pytest.raises(M.ModelError):
        T.classification_scores(np.array([0, 5]), np.array([0, 1]), 4)
    with pytest.raises(M.ModelError):
        T.classification_scores(np.array([], dtype=int), np.array([], dtype=int), 4)


# ===================================================================== bootstrap / mistakes (synthetic only)
def test_paired_bootstrap_reproducible_with_seed_42_and_paired() -> None:
    rng = np.random.default_rng(7)
    a = rng.gamma(2.0, 0.3, size=300)  # synthetic "TF-IDF" losses
    b = a - 0.1 + rng.normal(scale=0.2, size=300)  # synthetic "encoder" losses, correlated
    r1 = T.paired_bootstrap(a, b, resamples=1000, seed=42)
    r2 = T.paired_bootstrap(a, b, resamples=1000, seed=42)
    np.testing.assert_array_equal(r1["resampled_means"], r2["resampled_means"])
    assert (r1["interval_lower"], r1["interval_upper"]) == (r2["interval_lower"], r2["interval_upper"])
    assert r1["delta"] == pytest.approx(np.mean(a - b), abs=1e-15)
    assert r1["mean_loss_a"] - r1["mean_loss_b"] == pytest.approx(r1["delta"], abs=1e-12)
    assert r1["n"] == 300 and r1["resamples"] == 1000 and r1["seed"] == 42 and len(r1["resampled_means"]) == 1000
    # paired: identical to averaging a and b at the SAME drawn indices
    idx = np.random.default_rng(42).integers(0, 300, size=(1000, 300))
    np.testing.assert_allclose(r1["resampled_means"], a[idx].mean(axis=1) - b[idx].mean(axis=1), rtol=0, atol=1e-12)
    lo, hi = np.percentile(a[idx].mean(axis=1) - b[idx].mean(axis=1), [2.5, 97.5])
    assert r1["interval_lower"] == pytest.approx(lo, abs=1e-12) and r1["interval_upper"] == pytest.approx(hi, abs=1e-12)
    assert r1["interval_lower"] <= r1["delta"] <= r1["interval_upper"]
    r3 = T.paired_bootstrap(a, b, resamples=1000, seed=43)
    assert not np.array_equal(r3["resampled_means"], r1["resampled_means"])


def test_paired_bootstrap_edge_cases_and_direction() -> None:
    const = T.paired_bootstrap(np.full(20, 0.8), np.full(20, 0.5))  # PDF p.14: 0.8 - 0.5 = 0.3
    assert const["delta"] == pytest.approx(0.3) and const["interval_lower"] == pytest.approx(0.3)
    assert const["interval_upper"] == pytest.approx(0.3) and "encoder" in const["direction"]
    assert "TF-IDF" in T.bootstrap_direction(-0.2, -0.01)
    assert "uncertain" in T.bootstrap_direction(-0.1, 0.2) and "uncertain" in T.bootstrap_direction(0.0, 0.2)
    for a, b in ((np.ones(3), np.ones(4)), (np.array([]), np.array([])), (np.array([np.inf]), np.array([1.0]))):
        with pytest.raises(M.ModelError):
            T.paired_bootstrap(a, b)


def test_bootstrap_entry_point_uses_original_logits_and_required_settings() -> None:
    """Synthetic only. Original (T = 1) losses, 1,000 paired resamples, seed 42, 2.5/97.5."""
    rng = np.random.default_rng(11)
    zt, ze = rng.normal(scale=2, size=(150, 12)), rng.normal(scale=3, size=(150, 12))
    y = rng.integers(0, 12, size=150)
    inputs = D.load_config(CONFIG)["inputs"]
    res = T.bootstrap_text_models(zt, ze, y, inputs)
    a = -np.log(softmax(zt, axis=1)[np.arange(150), y])  # original probabilities, no temperature
    b = -np.log(softmax(ze, axis=1)[np.arange(150), y])
    ref = T.paired_bootstrap(a, b, resamples=1000, seed=42, percentiles=(2.5, 97.5))
    assert (res["resamples"], res["seed"], res["percentiles"]) == (1000, 42, [2.5, 97.5])
    np.testing.assert_allclose(res["resampled_means"], ref["resampled_means"], rtol=0, atol=1e-12)
    assert res["delta"] == pytest.approx(np.mean(a - b), abs=1e-12)
    assert res["mean_loss_a"] == pytest.approx(a.mean(), abs=1e-12) and res["mean_loss_b"] == pytest.approx(b.mean(), abs=1e-12)
    assert res["sign_convention"] == "TF-IDF loss minus encoder loss"
    scaled = T.bootstrap_text_models(zt, ze / 0.7652, y, inputs)  # adjusted logits would give a different result
    assert scaled["mean_loss_b"] != pytest.approx(res["mean_loss_b"], abs=1e-6)
    for path, value in ((("bootstrap", "resamples"), 999), (("seeds", "bootstrap"), 0),
                        (("bootstrap", "interval_percentiles"), [5, 95])):
        bad = json.loads(json.dumps(inputs))
        bad[path[0]][path[1]] = value
        with pytest.raises(M.ModelError):
            T.bootstrap_text_models(zt, ze, y, bad)


def test_per_message_log_loss_matches_mean() -> None:
    z = np.random.default_rng(3).normal(size=(40, 12))
    y = np.arange(40) % 12
    per = T.per_message_log_loss_from_logits(z, y)
    assert per.shape == (40,) and np.all(per > 0)
    assert per.mean() == pytest.approx(M.mean_log_loss_from_logits(z, y), abs=1e-14)


def test_misclassified_examples_synthetic() -> None:
    df = pd.DataFrame({
        "source_id": [f"test-{i:05d}" for i in range(14)],
        "recorded_category": ["a"] * 14,
        "predicted_category": ["a", "b"] * 7,
        "confidence": [0.9, 0.6, 0.8, 0.95, 0.7, 0.6, 0.5, 0.3, 0.4, 0.99, 0.2, 0.6, 0.1, 0.55],
    })
    out = T.misclassified_examples(df, limit=10)
    assert len(out) == 7 and (out["recorded_category"] != out["predicted_category"]).all()  # all if fewer than 10
    assert out["source_id"].tolist() == ["test-00009", "test-00003", "test-00001", "test-00005", "test-00011",
                                         "test-00013", "test-00007"]  # confidence desc, ties by source ID
    assert len(T.misclassified_examples(df, limit=3)) == 3
    assert T.misclassified_examples(df[df["predicted_category"] == "a"]).empty
    with pytest.raises(M.ModelError):
        T.misclassified_examples(df.drop(columns="confidence"))


def test_route_model_id_and_description() -> None:
    assert M.route_model_id("minilm", 10, 0.7651891597215025) == "route_minilm_lr_C10_T0.7652"
    assert M.route_model_id("tfidf", 1, 1.5) == "route_tfidf_lr_C1_T1.5"
    assert "coefficients unchanged" in M.route_model_description("minilm", 10, 0.77)


# ===================================================================== Stage 3 guards (synthetic)
def test_stage3_rerun_must_reproduce_recorded_decisions() -> None:
    T._check_stage3_rerun(None, 0.8, {"type": "threshold", "threshold": 0.7})
    existing = {"temperature": 0.8, "review_rule": {"type": "threshold", "threshold": 0.7}}
    T._check_stage3_rerun(existing, 0.8 * (1 + 1e-9), {"type": "threshold", "threshold": 0.7})
    with pytest.raises(T.OverwriteError):
        T._check_stage3_rerun(existing, 0.81, {"type": "threshold", "threshold": 0.7})
    with pytest.raises(T.OverwriteError):
        T._check_stage3_rerun(existing, 0.8, {"type": "threshold", "threshold": 0.8})
    with pytest.raises(T.OverwriteError):
        T._check_stage3_rerun(existing, 0.8, {"type": "review_every_enquiry", "threshold": None})


def test_stage3_refuses_canonical_writes_after_freeze(tmp_path) -> None:
    cfg = D.load_config(CONFIG)
    cfg["determined"] = {**cfg["determined"], T.FREEZE_KEY: {"_note": "simulated"}}
    canon_m, canon_r = tmp_path / "models", tmp_path / "results"
    for kwargs in ({"results_dir": canon_r, "out_models_dir": canon_m, "update_config": True},
                   {"results_dir": canon_r, "out_models_dir": tmp_path / "x", "update_config": False}):
        with pytest.raises(T.OverwriteError, match="G-FREEZE"):
            T.check_stage3_writable(tmp_path / "config.json", cfg, tmp_path, **kwargs)
    with pytest.raises(T.OverwriteError, match="canonical"):
        T.check_stage3_writable(tmp_path / "config.json", D.load_config(CONFIG), tmp_path,
                                tmp_path / "r", tmp_path / "m", update_config=True)
    # isolated reproducibility runs stay allowed, even after G-FREEZE
    T.check_stage3_writable(tmp_path / "config.json", cfg, tmp_path, tmp_path / "o" / "r", tmp_path / "o" / "m", False)
    assert not (tmp_path / "o").exists()


def test_stage3_rejects_test_subset_before_opening(monkeypatch) -> None:
    opened: list[str] = []
    real_open = builtins.open

    def spy(file, *a, **k):
        opened.append(str(file))
        return real_open(file, *a, **k)

    monkeypatch.setattr(builtins, "open", spy)
    monkeypatch.setattr(io, "open", spy)
    assert "test" not in T.STAGE3_SUBSETS and T.STAGE3_SUBSETS == ("fit", "selection", "calibration")
    for name in ("test", "official_test", "../raw/test"):
        with pytest.raises(T.AccessError):
            T.load_subset(PROCESSED, name, T.STAGE3_SUBSETS, {"files": {}}, ROOT)
    assert opened == []


def test_stage3_sources_have_no_absolute_paths() -> None:
    for mod in (M, T):
        src = Path(mod.__file__).read_text(encoding="utf-8")
        assert "/Users/" not in src and "C:\\" not in src and "/private/" not in src


# ===================================================================== saved artifacts (real data)
@pytest.fixture(scope="module")
def saved():
    if not (PROCESSED_PRESENT and STAGE2_PRESENT and STAGE3_PRESENT):
        pytest.skip("needs Stage 3 outputs")
    cfg = D.load_config(CONFIG)
    # After G-FREEZE the three result files also hold official test rows (appended after the
    # frozen development bytes). The Stage 3 checks below apply, unchanged, to the
    # development rows; test rows are checked in test_gfreeze.py.
    dev = lambda df: df[df["subset"].isin(SUBSET_N)].reset_index(drop=True)  # noqa: E731
    return {
        "cfg": cfg, "cal_det": cfg["determined"]["calibration"],
        "route": json.loads((MODELS / T.ROUTE_FILE).read_text(encoding="utf-8")),
        "registry": T.load_registry(MODELS),
        "metrics": dev(pd.read_csv(RESULTS / T.METRICS_FILE)),
        "predictions": dev(pd.read_csv(RESULTS / T.PREDICTIONS_FILE)),
        "calibration": dev(pd.read_csv(RESULTS / T.CALIBRATION_FILE)),
    }


@needs_stage3
def test_development_rows_precede_any_test_rows_unchanged() -> None:
    """The development rows are the exact frozen byte prefix of each result file; any
    later rows are official test rows only (appended at G-FREEZE)."""
    for name in T.STAGE3_OUTPUT_FILES:
        df = pd.read_csv(RESULTS / name)
        is_dev = df["subset"].isin(SUBSET_N).to_numpy()
        n_dev = int(is_dev.sum())
        assert is_dev[:n_dev].all() and not is_dev[n_dev:].any(), name  # development block first, contiguous
        assert set(df["subset"][n_dev:]) <= {"test"}, name
        if n_dev < len(df):
            assert T.FREEZE_KEY in D.load_config(CONFIG)["determined"], name  # test rows only after G-FREEZE


def test_stage1_and_stage2_artifacts_unchanged() -> None:
    for rel, digest in STAGE2_SHA256.items():
        assert _sha(ROOT / rel) == digest, f"{rel} changed"


@needs_stage3
def test_saved_temperature_and_rule_are_valid_and_consistent(saved) -> None:
    cal, route, cfg = saved["cal_det"], saved["route"], saved["cfg"]
    t = cal["temperature"]
    assert isinstance(t, float) and math.isfinite(t) and t > 0
    rc = cfg["determined"]["classification"]["route_classifier"]
    assert rc["temperature"] == t == route["temperature"]
    assert rc["route_model_id"] == cal["route_model_id"] == route["route_model_id"] == M.route_model_id("minilm", 10, t)
    fit = cal["temperature_fit"]
    lo, hi = fit["bounds_T"]
    assert (lo, hi) == (0.05, 20.0) and fit["success"] is True and fit["at_boundary"] is False
    assert fit["distance_to_lower_bound_u"] > M.TEMPERATURE_BOUNDARY_TOL < fit["distance_to_upper_bound_u"]
    assert fit["calibration_log_loss_T_hat"] <= fit["calibration_log_loss_T1"]
    assert t == pytest.approx(math.exp(fit["log_temperature"]), rel=1e-15)
    # the Route entry builds on the frozen Stage 2 classifier, unchanged
    reg = saved["registry"]
    assert route["base_model_id"] == reg["route_classifier"]["base_model_id"] == "minilm_lr_C10"
    assert route["base_sha256"] == reg["models"]["minilm"]["sha256"] == _sha(MODELS / "minilm_lr.joblib")
    assert route["category_order"] == ORDER and route["calibration_data"]["n"] == 229
    rule = cal["review_rule"]
    assert rule == route["review_rule"]
    assert rule["thresholds_tried"] == [0.5, 0.6, 0.7, 0.8, 0.9]
    assert (rule["min_accepted"], rule["max_error"]) == (20, 0.05)
    table = rule["calibration_table"]
    assert [r["threshold"] for r in table] == rule["thresholds_tried"] and all(r["n"] == 229 for r in table)
    expected = M.select_review_threshold(table, 20, 0.05)
    assert rule["threshold"] == expected
    assert rule["type"] == ("review_every_enquiry" if expected is None else "threshold")
    for r in table:
        assert r["qualifies"] == M.threshold_qualifies(r["n_accepted"], r["n_wrong"], 20, 0.05)
        assert (r["error"] is None) == (r["n_accepted"] == 0)  # undefined -> null, never 0


@needs_stage3
def test_predictions_file_structure_and_validity(saved) -> None:
    pred, cal = saved["predictions"], saved["cal_det"]
    assert len(pred) == 4 * 1530
    assert pred["run_id"].nunique() == 1 and pred["run_id"].iloc[0] == cal["evaluation"]["run_id"]
    assert list(pred.columns[-12:]) == PROB_COLS
    assert set(pred["subset"]) == set(SUBSET_N)  # development subsets only, no test rows
    ids = {"baseline": "baseline_freq", "tfidf": "tfidf_lr_C10", "encoder": "minilm_lr_C10", "route": cal["route_model_id"]}
    for entry, mid in ids.items():
        assert set(pred.loc[pred["model_entry"] == entry, "model_id"]) == {mid}
    p = pred[PROB_COLS].to_numpy()
    M.check_probabilities(p)
    np.testing.assert_array_equal(pred["confidence"].to_numpy(), p.max(axis=1))
    assert (pred["predicted_category"].to_numpy() == np.array(ORDER)[p.argmax(axis=1)]).all()
    assert (pred["correct"] == (pred["predicted_category"] == pred["recorded_category"])).all()
    for s, n in SUBSET_N.items():
        src = D.read_processed_csv(PROCESSED / f"{s}.csv")
        for entry in ENTRIES:  # EVAL-01: same messages, same order, for every model
            sub = pred[(pred["subset"] == s) & (pred["model_entry"] == entry)]
            assert len(sub) == n
            assert sub["source_id"].tolist() == src["source_id"].tolist()
            assert sub["recorded_category"].tolist() == src["category"].tolist()
    route = pred[pred["model_entry"] == "route"]
    others = pred[pred["model_entry"] != "route"]
    assert others["review_status"].isna().all()
    expected = M.apply_review_rule(route["confidence"].to_numpy(), cal["review_rule"])
    assert (route["review_status"].to_numpy() == expected).all()
    assert (route["temperature"] == cal["temperature"]).all()
    assert pred.loc[pred["model_entry"].isin(["tfidf", "encoder"]), "temperature"].eq(1.0).all()
    assert pred.loc[pred["model_entry"] == "baseline", "temperature"].isna().all()


@needs_stage3
def test_temperature_preserves_predictions_accuracy_and_confusion_in_saved_results(saved) -> None:
    pred, met = saved["predictions"], saved["metrics"]
    enc = pred[pred["model_entry"] == "encoder"].reset_index(drop=True)
    rte = pred[pred["model_entry"] == "route"].reset_index(drop=True)
    assert (enc["predicted_category"] == rte["predicted_category"]).all()
    assert (enc["source_id"] == rte["source_id"]).all()
    for s in SUBSET_N:
        a = met[(met["model_entry"] == "encoder") & (met["subset"] == s)]
        b = met[(met["model_entry"] == "route") & (met["subset"] == s)]
        sa, sb = a[a["row_type"] == "summary"].iloc[0], b[b["row_type"] == "summary"].iloc[0]
        assert sa["accuracy"] == sb["accuracy"] and sa["macro_f1"] == sb["macro_f1"]
        assert a.loc[a["row_type"] == "confusion", "count"].tolist() == b.loc[b["row_type"] == "confusion", "count"].tolist()
    cal_loss = met[(met["subset"] == "calibration") & (met["row_type"] == "summary")].set_index("model_entry")["mean_log_loss"]
    assert cal_loss["route"] <= cal_loss["encoder"]  # optimised on calibration: no worse in-sample


@needs_stage3
def test_metrics_file_structure_and_recomputation(saved) -> None:
    met, pred = saved["metrics"], saved["predictions"]
    assert len(met) == 4 * 3 * (1 + 12 + 144)
    assert set(met["row_type"]) == {"summary", "category", "confusion"}
    assert (~met["independent_held_out"]).all()  # no development subset is an independent held-out set
    assert dict(met[["subset", "subset_role"]].drop_duplicates().values) == T.SUBSET_ROLES
    for entry in ENTRIES:
        for s, n in SUBSET_N.items():
            g = met[(met["model_entry"] == entry) & (met["subset"] == s)]
            summ = g[g["row_type"] == "summary"].iloc[0]
            cats = g[g["row_type"] == "category"]
            conf = g[g["row_type"] == "confusion"]
            assert summ["n"] == n and cats["category"].tolist() == ORDER and len(conf) == 144
            assert conf["category"].tolist() == [c for c in ORDER for _ in ORDER]
            assert conf["predicted_category"].tolist() == ORDER * 12
            cm = conf["count"].to_numpy().reshape(12, 12)
            assert cm.sum() == n and np.trace(cm) == summ["n_correct"]
            assert summ["accuracy"] == summ["n_correct"] / n
            assert summ["macro_f1"] == pytest.approx(cats["f1"].mean(), abs=1e-15)
            # recompute everything from the saved predictions
            pg = pred[(pred["model_entry"] == entry) & (pred["subset"] == s)]
            yt = M.encode_labels(pg["recorded_category"], ORDER)
            yp = M.encode_labels(pg["predicted_category"], ORDER)
            sc = T.classification_scores(yt, yp)
            np.testing.assert_array_equal(cm, sc["confusion"])
            np.testing.assert_allclose(cats["precision"], sc["precision"], rtol=0, atol=1e-15)
            np.testing.assert_allclose(cats["recall"], sc["recall"], rtol=0, atol=1e-15)
            np.testing.assert_allclose(cats["f1"], sc["f1"], rtol=0, atol=1e-15)
            assert (cats["precision_zero_division"].to_numpy() == sc["precision_zero_division"]).all()
            loss, _ = M.mean_log_loss_from_probs(pg[PROB_COLS].to_numpy(), yt)
            assert summ["mean_log_loss"] == pytest.approx(loss, abs=1e-9)
    # recorded Stage 2 selection losses are reproduced by the saved models
    sel = met[(met["subset"] == "selection") & (met["row_type"] == "summary")].set_index("model_entry")["mean_log_loss"]
    reg = saved["registry"]
    assert sel["tfidf"] == pytest.approx(reg["models"]["tfidf"]["selection_mean_log_loss"], abs=1e-6)
    assert sel["encoder"] == pytest.approx(reg["models"]["minilm"]["selection_mean_log_loss"], abs=1e-6)
    assert sel["baseline"] == pytest.approx(saved["cfg"]["determined"]["classification"]["baseline"]["selection_mean_log_loss"], abs=1e-12)
    cal_route = met[(met["subset"] == "calibration") & (met["row_type"] == "summary") & (met["model_entry"] == "route")]
    assert cal_route["mean_log_loss"].iloc[0] == pytest.approx(
        saved["cal_det"]["temperature_fit"]["calibration_log_loss_T_hat"], abs=1e-12)


@needs_stage3
def test_calibration_file_bins_thresholds_and_saved_rule(saved) -> None:
    calf, pred, cal = saved["calibration"], saved["predictions"], saved["cal_det"]
    assert len(calf) == 3 * 2 * 10 + 3 * 5 + 3
    assert set(calf["row_type"]) == {"bin", "threshold", "saved_rule"}  # DEC-12 row_type
    assert set(calf["method"]) == {"minilm"}
    for s, n in SUBSET_N.items():
        for version, entry in (("original", "encoder"), ("adjusted", "route")):
            bins = calf[(calf["subset"] == s) & (calf["probability_version"] == version) & (calf["row_type"] == "bin")]
            assert bins["bin_index"].tolist() == list(range(10)) and bins["count"].sum() == n
            assert bins["upper_inclusive"].tolist() == [False] * 9 + [True]
            empty = bins[bins["count"] == 0]
            assert empty["mean_confidence"].isna().all() and empty["fraction_correct"].isna().all()
            assert bins.loc[bins["count"] > 0, "mean_confidence"].notna().all()
            # recompute from saved predictions (bin membership per probability version)
            pg = pred[(pred["subset"] == s) & (pred["model_entry"] == entry)]
            ref = T.reliability_bins(pg["confidence"].to_numpy(), pg["correct"].to_numpy())
            assert bins["count"].tolist() == [r["count"] for r in ref]
            np.testing.assert_allclose(bins["fraction_correct"], [r["fraction_correct"] for r in ref], rtol=0, atol=1e-15)
            np.testing.assert_allclose(bins["mean_confidence"], [r["mean_confidence"] for r in ref], rtol=0, atol=1e-12)
        thr = calf[(calf["subset"] == s) & (calf["row_type"] == "threshold")]
        assert thr["threshold"].tolist() == [0.5, 0.6, 0.7, 0.8, 0.9]
        assert set(thr["probability_version"]) == {"adjusted"}
        assert (thr["n_accepted"] + thr["n_review"] == n).all()
        assert (thr["n_accepted"].diff().dropna() <= 0).all()  # higher threshold accepts no more
        undefined = thr["n_accepted"] == 0
        assert thr.loc[undefined, "error"].isna().all() and thr.loc[~undefined, "error"].notna().all()
        rule_row = calf[(calf["subset"] == s) & (calf["row_type"] == "saved_rule")]
        assert len(rule_row) == 1 and rule_row["rule_type"].iloc[0] == cal["review_rule"]["type"]
        route_s = pred[(pred["subset"] == s) & (pred["model_entry"] == "route")]
        n_acc = int((route_s["review_status"] == "automatic_route").sum())
        assert rule_row["n_accepted"].iloc[0] == n_acc and rule_row["n_review"].iloc[0] == n - n_acc
        if cal["review_rule"]["threshold"] is not None:
            marked = thr[thr["saved_rule"] == True]  # noqa: E712
            assert marked["threshold"].tolist() == [cal["review_rule"]["threshold"]]
            assert marked["n_accepted"].iloc[0] == n_acc
    cal_thr = calf[(calf["subset"] == "calibration") & (calf["row_type"] == "threshold")]
    for row, ref in zip(cal_thr.to_dict("records"), cal["review_rule"]["calibration_table"]):
        for key in ("threshold", "n_accepted", "n_wrong", "n_review", "coverage", "qualifies"):
            assert row[key] == ref[key], key
    assert calf.loc[calf["subset"] != "calibration", "qualifies"].isna().all()


@needs_stage3
def test_config_inputs_and_stage2_view_unchanged_by_stage3(saved) -> None:
    cfg = saved["cfg"]
    assert hashlib.sha256(json.dumps(cfg["inputs"], sort_keys=True).encode()).hexdigest() == \
        "b9856a9a9fec45d3271860926e26cea420ae919e8a439dda8b6953f6264154a3"
    # G-FREEZE adaptation (4): 'freeze' absent before G-FREEZE; once present it must verify.
    keys = set(cfg["determined"])
    assert {"_note", "classification", "calibration"} <= keys <= {"_note", "classification", "calibration", "clustering", T.FREEZE_KEY}
    # The Stage 3 record itself is frozen and historical: it was written before any test evaluation.
    assert cfg["determined"]["calibration"]["evaluation"]["official_test"].startswith("not evaluated")
    if T.FREEZE_KEY in cfg["determined"]:
        T.verify_freeze(CONFIG)  # frozen payload, manifest, files and development prefixes unchanged
        manifest = json.loads((PROCESSED / "test_manifest.json").read_text(encoding="utf-8"))
        assert manifest["freeze_manifest_sha256"] == cfg["determined"][T.FREEZE_KEY]["manifest_sha256"]
    else:
        assert not (PROCESSED / "test.csv").exists()  # official test not prepared before G-FREEZE


# ===================================================================== isolated reruns (leakage + reproducibility)
def _isolated_root(base: Path) -> Path:
    """A project copy with only development data (no raw folder, no test file)."""
    root = base / "proj"
    (root / "data" / "processed").mkdir(parents=True)
    (root / "models").mkdir()
    for rel in ("data/intents.json", "data/processed/fit.csv", "data/processed/selection.csv",
                "data/processed/calibration.csv", "data/processed/split_manifest.json", "config.json"):
        (root / rel).write_bytes((ROOT / rel).read_bytes())
    (root / "config.json").write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")  # G-FREEZE adaptation (5)
    for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):
        (root / "models" / name).write_bytes((MODELS / name).read_bytes())
    return root


@pytest.fixture(scope="module")
def stage3_rerun(tmp_path_factory):
    """Stage 3 rerun in an isolated root (canonical layout, update_config=True), with
    every file open recorded and the temperature fitter's inputs captured."""
    if not (PROCESSED_PRESENT and STAGE2_PRESENT and STAGE3_PRESENT):
        pytest.skip("needs Stage 3 outputs")
    root = _isolated_root(tmp_path_factory.mktemp("stage3"))
    opened: list[str] = []
    captured: list[tuple[np.ndarray, np.ndarray]] = []
    real_open, real_fit = builtins.open, M.fit_temperature

    def spy(file, *a, **k):
        opened.append(str(file))
        return real_open(file, *a, **k)

    def fit_spy(logits, y, *a, **k):
        captured.append((np.array(logits), np.array(y)))
        return real_fit(logits, y, *a, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(builtins, "open", spy)
        mp.setattr(io, "open", spy)
        mp.setattr(M, "fit_temperature", fit_spy)
        out = T.run_stage3(root / "config.json", root=root, verbose=False)
    return {"root": root, "out": out, "opened": opened, "captured": captured}


@needs_stage3
def test_stage3_opens_only_development_data_and_never_test(stage3_rerun) -> None:
    root = stage3_rerun["root"].resolve()
    allowed_data = {root / "data" / "intents.json", root / "data" / "processed" / "split_manifest.json",
                    *(root / "data" / "processed" / f"{s}.csv" for s in SUBSET_N)}
    for p in map(lambda x: Path(x).resolve(), stage3_rerun["opened"]):
        assert not p.is_relative_to(ROOT / "data"), p  # never the real data folder
        assert not p.is_relative_to(MODELS) and not p.is_relative_to(RESULTS), p  # canonical outputs untouched
        if p.is_relative_to(root / "data"):
            assert p in allowed_data, p
        # no test data or result file anywhere (pytest's own .py/.pyc caches are not data)
        if p.suffix in {".csv", ".json", ".jsonl", ".joblib", ".parquet", ".txt"}:
            assert "test" not in p.name.lower(), p
    assert set(stage3_rerun["out"]["predictions"]["subset"]) == set(SUBSET_N)


@needs_stage3
def test_temperature_is_fitted_on_calibration_logits_only(stage3_rerun) -> None:
    (logits, y), = stage3_rerun["captured"]  # exactly one fit
    out = stage3_rerun["out"]
    np.testing.assert_array_equal(logits, out["logits"]["minilm"]["calibration"])
    np.testing.assert_array_equal(y, out["labels"]["calibration"])
    assert len(y) == 229
    cal_ids = D.read_processed_csv(PROCESSED / "calibration.csv")["category"]
    np.testing.assert_array_equal(y, M.encode_labels(cal_ids, ORDER))


@needs_stage3
def test_stage3_rerun_reproduces_saved_outputs(stage3_rerun, saved) -> None:
    root, out = stage3_rerun["root"], stage3_rerun["out"]
    assert out["temperature_fit"].temperature == pytest.approx(saved["cal_det"]["temperature"], rel=1e-6)
    assert out["rule"]["threshold"] == saved["cal_det"]["review_rule"]["threshold"]
    fresh = pd.read_csv(root / "results" / T.METRICS_FILE)
    s_fresh = fresh[fresh["row_type"] == "summary"]["mean_log_loss"].to_numpy()
    s_saved = saved["metrics"][saved["metrics"]["row_type"] == "summary"]["mean_log_loss"].to_numpy()
    np.testing.assert_allclose(s_fresh, s_saved, rtol=0, atol=1e-6)
    same_env = saved["route"]["library_versions"] == T.library_versions() and \
        saved["registry"]["platform"] == f"{platform.system()} {platform.machine()}"
    if same_env:  # reference platform: byte-identical outputs and config
        for name in T.STAGE3_OUTPUT_FILES:  # equals the frozen development block (test rows follow it after G-FREEZE)
            fresh_bytes, saved_bytes = (root / "results" / name).read_bytes(), (RESULTS / name).read_bytes()
            assert saved_bytes[: len(fresh_bytes)] == fresh_bytes, name
            if len(saved_bytes) > len(fresh_bytes):  # anything after the development block is official test rows
                cols = fresh_bytes.split(b"\n", 1)[0].decode("utf-8").split(",")
                tail = pd.read_csv(io.BytesIO(saved_bytes[len(fresh_bytes):]), header=None, names=cols)
                assert set(tail["subset"]) == {"test"}, name
        assert (root / "models" / T.ROUTE_FILE).read_bytes() == (MODELS / T.ROUTE_FILE).read_bytes()
        assert (root / "config.json").read_text(encoding="utf-8") == nonfrozen_config_text(CONFIG)
    for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):  # Stage 2 inputs untouched by the run
        assert (root / "models" / name).read_bytes() == (MODELS / name).read_bytes()


@needs_stage3
def test_review_every_enquiry_path_end_to_end(tmp_path) -> None:
    """With an unattainable rule (simulated inputs in a temporary copy only), Stage 3
    saves the explicit review-every-enquiry rule and its outcomes."""
    root = _isolated_root(tmp_path)
    cfg_path = root / "config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cfg["inputs"]["review_rule"]["min_accepted"] = 10 ** 6
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    out = T.run_stage3(cfg_path, root=root, results_dir=tmp_path / "r", out_models_dir=tmp_path / "m",
                       update_config=False, verbose=False)
    assert out["rule"] == {"type": "review_every_enquiry", "threshold": None}
    assert all(not r["qualifies"] for r in out["calibration_table"])  # five trial rows still saved
    calf = pd.read_csv(tmp_path / "r" / T.CALIBRATION_FILE)
    rules = calf[calf["row_type"] == "saved_rule"]
    assert len(rules) == 3 and (rules["rule_type"] == "review_every_enquiry").all()
    assert (rules["n_accepted"] == 0).all() and (rules["coverage"] == 0).all() and rules["error"].isna().all()
    assert (rules["n_review"] == rules["n"]).all() and rules["threshold"].isna().all()
    thr = calf[calf["row_type"] == "threshold"]
    assert len(thr) == 15 and (thr["saved_rule"] == False).all()  # noqa: E712  no threshold marked as saved
    pred = pd.read_csv(tmp_path / "r" / T.PREDICTIONS_FILE)
    assert (pred.loc[pred["model_entry"] == "route", "review_status"] == "needs_human_review").all()
    route = json.loads((tmp_path / "m" / T.ROUTE_FILE).read_text(encoding="utf-8"))
    assert route["review_rule"]["type"] == "review_every_enquiry" and route["review_rule"]["threshold"] is None
    assert cfg_path.read_text(encoding="utf-8") == json.dumps(cfg, indent=2)  # config not written
