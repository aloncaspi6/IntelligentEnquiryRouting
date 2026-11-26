"""Stage 2 checks: classifiers, stable log-loss, selection/tie rules, persistence,
reproducibility, leakage guards and unchanged Stage 1 artifacts.

Synthetic tests always run. Real-data tests need ``data/processed/`` and the saved
Stage 2 artifacts (``python train_evaluate.py --config config.json --stage 2``); the
encoder tests also need the pinned MiniLM revision (downloaded on first use).

Numerical tolerances (documented in PROJECT_STATUS.md):
  * probability rows sum to 1 within 1e-9;
  * embeddings unit length within 1e-5 (float32 encoder output);
  * a fresh Stage 2 run reproduces the saved selection losses within 1e-6 absolute
    on any platform, and byte-identically on the reference platform/library versions.
"""

from __future__ import annotations

import builtins
import hashlib
import io
import json
import math
import pickle
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.special import softmax
from sklearn.feature_extraction.text import TfidfVectorizer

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

LOSS_ATOL = 1e-6
PROCESSED_PRESENT = (PROCESSED / "split_manifest.json").exists()
STAGE2_PRESENT = (MODELS / T.REGISTRY_FILE).exists() and (RESULTS / T.SELECTION_SCORES_FILE).exists()
needs_processed = pytest.mark.skipif(not PROCESSED_PRESENT, reason="run `python data.py prepare` first")
needs_stage2 = pytest.mark.skipif(not STAGE2_PRESENT, reason="run `python train_evaluate.py --stage 2` first")

# Stage 1 artifacts frozen before Stage 2 (SHA-256 recorded at the start of Stage 2,
# identical to the Stage 1B / handoff values).
STAGE1_SHA256 = {
    "data/processed/calibration.csv": "a95858eb79d297273b167e6b8166a88fe668960dabf4b8f97de251c6b2368345",
    "data/processed/excluded_conflicts.csv": "16b73fd77e60d45912d30d048bada5a35a93c96cc5872c636c8c812af26a3c6b",
    "data/processed/exclusion_impact.csv": "443cf785b395f92a837989738970f689f6d7489898d8255e0d73f37294edf9d9",
    "data/processed/fit.csv": "458f8e8abf6b507230a63a38562538aaf3afba558bc0b88088914b802d25c538",
    "data/processed/selection.csv": "47ee3f00189eac19e954a4ad4746049614192ecbf38a9ff385de926f501cd104",
    "data/processed/split_counts.csv": "bf867d9fd416298911f1d11da741c6a6f5ce30f9d2cd7d72dd91aa69967d48bb",
    "data/processed/split_manifest.json": "e9e5d916b056bf79f9ce43e81014d510e92ce6bdcd4e41aabb96ed29d41c1cca",
    "data/intents.json": "28b22c7e5b8642c3b583811b2871892a11b7b29d34d863fc8f08625b712381b3",
    "data/raw_manifest.json": "2806170d0683ac7a9348b67a26e67bc435d185647f3e4895686106109ba64115",
    "results/stage1a/train_category_summary.csv": "e7ac4b3dc10d4d0681049e18f3fa719c1efa8f4ae70a7b1119378857412ebd7e",
    "results/stage1a/train_conflict_groups.csv": "fafefc99367debade941798c739db512815e80af610c6c7ab85759ebc222d485",
    "results/stage1a/train_duplicate_rows.csv": "4c0aa3c48ccf95452b5cdb958f5c461f3767e227603cecc6c94c37a44f6df3b7",
    "results/stage1a/train_overview.json": "3011ac909f294e8d86819e0adb8691a0aee279cbc9e8e119211b6a3ddbf77db8",
}
# sha256(json.dumps(config["inputs"], sort_keys=True)) — the approved inputs section.
CONFIG_INPUTS_SHA256 = "b9856a9a9fec45d3271860926e26cea420ae919e8a439dda8b6953f6264154a3"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ===================================================================== synthetic
SYN_ORDER = ["alpha", "beta", "gamma"]
SYN_FIT = (
    [("my alpha card arrived late", "alpha"), ("alpha card arrival when", "alpha"), ("where is alpha", "alpha")]
    + [("beta payment declined today", "beta"), ("why beta declined", "beta"), ("beta refused payment", "beta")]
    + [("gamma pin blocked", "gamma"), ("unblock gamma pin", "gamma"), ("gamma pin locked out", "gamma"),
       ("gamma pin again", "gamma")]
)


def _syn():
    texts = [t for t, _ in SYN_FIT]
    y = M.encode_labels([c for _, c in SYN_FIT], SYN_ORDER)
    return texts, y


def test_encode_labels_follows_frozen_order_and_rejects_unknown() -> None:
    assert M.encode_labels(["gamma", "alpha", "beta"], SYN_ORDER).tolist() == [2, 0, 1]
    with pytest.raises(M.ModelError):
        M.encode_labels(["delta"], SYN_ORDER)


def test_check_probabilities_rejects_invalid_vectors() -> None:
    M.check_probabilities(np.full((2, 12), 1 / 12))
    for bad in (np.full((2, 11), 1 / 11), np.full((2, 12), 0.1), np.r_[[-0.1, 1.1], np.zeros(10)][None, :],
                np.r_[[np.nan], np.full(11, 1 / 11)][None, :]):
        with pytest.raises(M.ModelError):
            M.check_probabilities(bad)


def test_baseline_returns_fit_proportions_for_every_message() -> None:
    texts, y = _syn()
    b = M.FrequencyBaseline(SYN_ORDER).fit(y)
    assert b.counts.tolist() == [3, 3, 4]
    np.testing.assert_array_equal(b.proportions, np.array([3, 3, 4]) / 10)
    p = b.predict_proba(["anything", "", "gamma pin blocked"])
    assert (p == p[0]).all()  # same vector for every message, text ignored
    M.check_probabilities(p, n_categories=3)
    assert b.predict(["x", "y"]).tolist() == [2, 2]  # most frequent category


def test_hand_calculated_log_loss_examples() -> None:
    """PDF p.6: p_true 0.80 -> 0.223, 0.20 -> 1.609 (natural log)."""
    probs = np.array([[0.80, 0.15, 0.05], [0.20, 0.70, 0.10]])
    y = np.array([0, 0])
    loss1, clipped = M.mean_log_loss_from_probs(probs[:1], y[:1])
    loss2, _ = M.mean_log_loss_from_probs(probs[1:], y[1:])
    assert round(loss1, 3) == 0.223 and round(loss2, 3) == 1.609
    assert loss1 == pytest.approx(-math.log(0.8), abs=1e-15) and clipped == 0
    mean, _ = M.mean_log_loss_from_probs(probs, y)
    assert mean == pytest.approx((-math.log(0.8) - math.log(0.2)) / 2, abs=1e-15)
    # logits whose softmax equals those probabilities give the same loss
    assert M.mean_log_loss_from_logits(np.log(probs), y) == pytest.approx(mean, abs=1e-12)


def test_log_loss_from_logits_is_numerically_stable() -> None:
    logits = np.array([[1000.0, 0.0, -1000.0], [-1000.0, 0.0, 1000.0]])
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        loss = M.mean_log_loss_from_logits(logits, np.array([0, 0]))
    assert loss == pytest.approx((0.0 + 2000.0) / 2, rel=1e-12)  # naive exp/log would overflow / give inf
    # shift invariance: adding a constant per row does not change the loss
    z = np.random.default_rng(0).normal(size=(5, 12))
    yy = np.arange(5)
    assert M.mean_log_loss_from_logits(z + 500.0, yy) == pytest.approx(M.mean_log_loss_from_logits(z, yy), abs=1e-12)


def test_probability_clipping_is_documented_and_counted() -> None:
    loss, n_clipped = M.mean_log_loss_from_probs(np.array([[0.0, 1.0], [0.5, 0.5]]), np.array([0, 0]))
    assert n_clipped == 1
    assert loss == pytest.approx((-math.log(M.PROB_CLIP_MIN) - math.log(0.5)) / 2)
    assert M.PROB_CLIP_MIN == 1e-15


def test_select_c_lowest_loss_and_ties_prefer_smaller_c() -> None:
    assert M.select_c({0.1: 0.82, 1: 0.65, 10: 0.70}) == 1
    assert M.select_c({0.1: 0.5, 1: 0.5, 10: 0.5}) == 0.1
    assert M.select_c({0.1: 0.9, 1: 0.4, 10: 0.4}) == 1
    # full precision: a one-ulp-lower loss wins even at larger C (no rounding)
    assert M.select_c({1: np.nextafter(0.4, 1.0), 10: 0.4}) == 10
    with pytest.raises(M.ModelError):
        M.select_c({1: float("nan")})
    with pytest.raises(M.ModelError):
        M.select_c({})


def test_select_route_method_and_tie_prefers_tfidf() -> None:
    assert M.select_route_method({"tfidf": 0.65, "minilm": 0.61}) == "minilm"  # PDF p.6 illustration
    assert M.select_route_method({"tfidf": 0.60, "minilm": 0.61}) == "tfidf"
    assert M.select_route_method({"tfidf": 0.5, "minilm": 0.5}) == "tfidf"
    assert M.select_route_method({"tfidf": 0.4, "minilm": np.nextafter(0.4, 0.0)}) == "minilm"
    with pytest.raises(M.ModelError):
        M.select_route_method({"tfidf": 0.5})


def test_tfidf_vocabulary_learned_from_fit_texts_only() -> None:
    texts, _ = _syn()
    vec = M.fit_tfidf(texts)
    analyzer = vec.build_analyzer()
    fit_terms = {term for t in texts for term in analyzer(t)}
    assert set(vec.vocabulary_) == fit_terms
    assert "pin blocked" in vec.vocabulary_  # bigrams included
    before = dict(vec.vocabulary_)
    vec.transform(["completely unseen selection words zebra"])
    assert vec.vocabulary_ == before and "zebra" not in vec.vocabulary_


def test_logistic_regression_alignment_with_category_order() -> None:
    texts, y = _syn()
    vec = M.fit_tfidf(texts)
    lr = M.fit_logistic_regression(vec.transform(texts), y, 10, n_categories=3)
    assert lr.classes_.tolist() == [0, 1, 2]
    clf = M.TfidfClassifier(SYN_ORDER, 10, vec, lr)
    probe = ["alpha card", "beta declined", "gamma pin"]
    p = clf.predict_proba(probe)
    M.check_probabilities(p, n_categories=3)
    assert clf.predict(probe).tolist() == [0, 1, 2]  # column j = SYN_ORDER[j]
    np.testing.assert_allclose(p, lr.predict_proba(vec.transform(probe)), atol=1e-12)
    np.testing.assert_allclose(p, softmax(clf.logits(probe), axis=1), atol=0)


def test_logistic_regression_rejects_missing_category_and_nonconvergence(monkeypatch) -> None:
    texts, y = _syn()
    X = M.fit_tfidf(texts).transform(texts)
    with pytest.raises(M.ModelError):
        M.fit_logistic_regression(X[:6], y[:6], 1, n_categories=3)  # gamma absent
    monkeypatch.setattr(M, "LR_MAX_ITER", 1)
    with pytest.raises(M.ModelError, match="converge"):
        M.fit_logistic_regression(X, y, 10, n_categories=3)


def test_effective_lr_settings_are_l2_multinomial_without_warnings() -> None:
    lr = M.make_logistic_regression(1)
    p = lr.get_params()
    assert p["l1_ratio"] == 0.0 and p["solver"] == "lbfgs" and p["penalty"] == "deprecated"
    assert M.lr_settings()["max_iter"] == M.LR_MAX_ITER


def test_model_ids_and_descriptions() -> None:
    assert M.model_id("baseline") == "baseline_freq"
    assert [M.model_id("tfidf", c) for c in (0.1, 1, 10)] == ["tfidf_lr_C0.1", "tfidf_lr_C1", "tfidf_lr_C10"]
    assert M.model_id("minilm", 10) == "minilm_lr_C10"
    assert "C=10" in M.model_description("minilm", 10) and M.model_description("baseline").startswith("Category-frequency")
    with pytest.raises(M.ModelError):
        M.model_id("bert")


def test_tfidf_pickle_is_deterministic_and_reload_preserves_predictions() -> None:
    texts, y = _syn()
    blobs, clfs = [], []
    for _ in range(2):
        vec = M.fit_tfidf(texts)
        vec.transform(texts)  # sets scikit-learn's id-based _stop_words_id cache
        clf = M.TfidfClassifier(SYN_ORDER, 1, vec, M.fit_logistic_regression(vec.transform(texts), y, 1, 3))
        blobs.append(pickle.dumps(clf))
        clfs.append(clf)
    assert blobs[0] == blobs[1]
    re = pickle.loads(blobs[0])
    np.testing.assert_array_equal(re.logits(texts), clfs[0].logits(texts))


_PICKLE_PROBE = r"""
import hashlib, pickle, sys
sys.path.insert(0, sys.argv[1])
import numpy as np
import models as M
mode, blob_path = sys.argv[2], sys.argv[3]
texts = ["alpha card arrived", "where is alpha", "beta declined", "beta refused", "gamma pin blocked", "gamma pin locked"]
y = np.array([0, 0, 1, 1, 2, 2])
order = ["alpha", "beta", "gamma"]

def make():
    vec = M.fit_tfidf(texts)
    tf = M.TfidfClassifier(order, 10, vec, M.fit_logistic_regression(vec.transform(texts), y, 10, 3))
    feats = np.random.default_rng(0).normal(size=(6, 4))
    enc = M.EncoderClassifier(order, 10, M.EncoderConfig("m", "r", dim=4), M.fit_logistic_regression(feats, y, 10, 3))
    return pickle.dumps((tf, enc), protocol=4)

if mode == "write":
    open(blob_path, "wb").write(make())
else:
    if mode == "polluted":  # the first estimators of this process are unpickled ones
        pickle.loads(open(blob_path, "rb").read())
    print(hashlib.sha256(make()).hexdigest())
"""


def test_pickles_do_not_depend_on_process_history(tmp_path) -> None:
    """Stage 3 finding (DEC-35): after a model is unpickled, newly fitted estimators
    reuse non-interned attribute-name keys; saved bytes must not depend on that.
    Fresh processes are needed because the effect depends on the first instances."""
    import subprocess
    import sys

    script, blob = tmp_path / "probe.py", tmp_path / "blob.pkl"
    script.write_text(_PICKLE_PROBE, encoding="utf-8")

    def run(mode: str) -> str:
        res = subprocess.run([sys.executable, str(script), str(ROOT), mode, str(blob)],
                             capture_output=True, text=True, check=True)
        return res.stdout.strip()

    run("write")
    assert run("clean") == run("polluted")


@needs_stage2
def test_serialization_fix_preserves_saved_models() -> None:
    """Re-saving the canonical models with the interning __getstate__ (DEC-35(i))
    keeps coefficients, transformations and logits exactly."""
    sel = _subset("selection")["text"].tolist()
    for key in ("tfidf", "minilm"):
        a = T.load_model(MODELS, key, ORDER)
        b = pickle.loads(pickle.dumps(a, protocol=4))
        for attr in ("coef_", "intercept_", "classes_"):
            np.testing.assert_array_equal(getattr(a.lr, attr), getattr(b.lr, attr))
        assert a.lr.get_params() == b.lr.get_params() and a.C == b.C and a.category_order == b.category_order
        if key == "tfidf":
            assert a.vectorizer.vocabulary_ == b.vectorizer.vocabulary_
            np.testing.assert_array_equal(a.vectorizer.idf_, b.vectorizer.idf_)
            np.testing.assert_array_equal(a.logits(sel), b.logits(sel))
        else:
            assert a.encoder_config == b.encoder_config and b._encoder is None
            feats = np.random.default_rng(0).normal(size=(50, 384))
            np.testing.assert_array_equal(a.logits_from_embeddings(feats), b.logits_from_embeddings(feats))


def test_load_subset_rejects_calibration_and_test_before_opening(monkeypatch) -> None:
    opened: list[str] = []
    real_open = builtins.open

    def spy(file, *a, **k):
        opened.append(str(file))
        return real_open(file, *a, **k)

    monkeypatch.setattr(builtins, "open", spy)
    monkeypatch.setattr(io, "open", spy)
    for name in ("calibration", "test", "../raw/test"):
        with pytest.raises(T.AccessError):
            T.load_subset(PROCESSED, name, T.STAGE2_SUBSETS, {"files": {}}, ROOT)
    assert opened == []


def test_write_determined_preserves_inputs_bytes(tmp_path) -> None:
    """G-FREEZE adaptation (1): operates on an explicitly non-frozen copy (the frozen
    canonical config is rejected by design; see test_frozen_config_cannot_be_rewritten)."""
    cfg = tmp_path / "config.json"
    cfg.write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")
    before = cfg.read_text(encoding="utf-8")
    T.write_determined(cfg, {"_note": "x", "classification": {"selected_C": {"tfidf": 1}}})
    after = cfg.read_text(encoding="utf-8")
    marker = '\n  "determined":'
    assert after[: after.index(marker)] == before[: before.index(marker)]
    assert json.loads(after)["determined"]["classification"]["selected_C"] == {"tfidf": 1}


# ===================================================================== real data
def _subset(name: str) -> pd.DataFrame:
    return D.read_processed_csv(PROCESSED / f"{name}.csv")


def test_stage1_artifacts_unchanged() -> None:
    for rel, digest in STAGE1_SHA256.items():
        assert _sha(ROOT / rel) == digest, f"{rel} changed"
    inputs = D.load_config(CONFIG)["inputs"]
    assert hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest() == CONFIG_INPUTS_SHA256


def _simulate_downstream(determined: dict, temperature: float = 1.5) -> dict:
    """A copy of ``determined`` as a later stage might populate it (simulated values,
    used only in temporary test configs — never written to the real config.json)."""
    det = json.loads(json.dumps(determined))
    det["classification"]["route_classifier"]["temperature"] = temperature
    det["calibration"] = {"_note": "simulated by checks/test_models.py", "temperature": temperature}
    return det


def _stage2_view(classification: dict) -> dict:
    """The Stage 2-owned part of ``determined.classification``: everything except
    fields that Stage 3 fills in on the Route classifier entry."""
    view = json.loads(json.dumps(classification))
    view["route_classifier"] = {k: v for k, v in view["route_classifier"].items()
                                if k in {"method", "C", "base_model_id", "selection_mean_log_loss"}}
    return view


def _check_temperature(determined: dict) -> None:
    """Temperature may be undefined (None) before calibration; once determined it
    must be a finite, strictly positive number, consistent wherever it is recorded."""
    found = []
    rc = determined["classification"]["route_classifier"]
    if "temperature" in rc:
        found.append(rc["temperature"])
    cal = determined.get("calibration")
    if isinstance(cal, dict) and "temperature" in cal:
        found.append(cal["temperature"])
    defined = [t for t in found if t is not None]
    for t in defined:
        assert isinstance(t, (int, float)) and not isinstance(t, bool), f"temperature {t!r} is not a number"
        assert math.isfinite(t) and t > 0, f"temperature {t!r} must be finite and > 0"
    assert len(set(defined)) <= 1, f"inconsistent temperatures {defined}"


@pytest.fixture(scope="module")
def fresh_run(tmp_path_factory):
    """Reproducibility run of Stage 2 in an isolated root holding only fit/selection
    data (no calibration or test file), with every file open recorded. Its config
    simulates later-stage decisions, so the run must write to separate output
    directories with update_config=False (DEC-34) and leave that config unchanged."""
    if not (PROCESSED_PRESENT and STAGE2_PRESENT):
        pytest.skip("needs processed data and saved Stage 2 artifacts")
    root = tmp_path_factory.mktemp("stage2_root")
    out_dir = tmp_path_factory.mktemp("stage2_out")
    (root / "data" / "processed").mkdir(parents=True)
    for rel in ("data/intents.json", "data/processed/fit.csv", "data/processed/selection.csv",
                "data/processed/split_manifest.json", "config.json"):
        (root / rel).write_bytes((ROOT / rel).read_bytes())
    # G-FREEZE adaptation (2): start from an explicitly non-frozen copy, then simulate later decisions
    (root / "config.json").write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")
    T.write_determined(root / "config.json", _simulate_downstream(D.load_config(root / "config.json")["determined"]))
    config_before = (root / "config.json").read_bytes()
    opened: list[str] = []
    real_open = builtins.open

    def spy(file, *a, **k):
        opened.append(str(file))
        return real_open(file, *a, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(builtins, "open", spy)
        mp.setattr(io, "open", spy)
        out = T.run_stage2(root / "config.json", root=root, models_dir=out_dir / "models",
                           results_dir=out_dir / "results", update_config=False, verbose=False)
    return {"root": root, "out_dir": out_dir, "out": out, "opened": opened,
            "config_unchanged": (root / "config.json").read_bytes() == config_before}


@needs_processed
@needs_stage2
def test_stage2_never_opens_calibration_or_test(fresh_run) -> None:
    root = fresh_run["root"].resolve()
    out_dir = fresh_run["out_dir"].resolve()
    opened = [Path(p).resolve() for p in fresh_run["opened"]]
    allowed_inputs = {root / "config.json", root / "data" / "intents.json",
                      root / "data" / "processed" / "fit.csv", root / "data" / "processed" / "selection.csv",
                      root / "data" / "processed" / "split_manifest.json"}
    for p in opened:
        if p.is_relative_to(root):  # isolated project: only allowed inputs
            assert p in allowed_inputs, p
        if p.is_relative_to(out_dir):  # separate output directories: Stage 2 outputs only
            assert p.parent in {out_dir / "models", out_dir / "results"}, p
        assert not p.is_relative_to(MODELS) and not p.is_relative_to(RESULTS), p  # canonical outputs untouched
        assert not p.is_relative_to(ROOT / "data"), p  # never the real data folder
        if p.suffix == ".csv":  # no calibration or test data file anywhere
            assert "calibration" not in p.name and "test" not in p.name, p
    assert {root / "data" / "processed" / "fit.csv", root / "data" / "processed" / "selection.csv"} <= set(opened)
    assert fresh_run["out"]["registry"]["training_data"]["subsets_read"] == ["fit", "selection"]


@needs_processed
@needs_stage2
def test_fresh_run_reproduces_saved_results(fresh_run) -> None:
    """Valid in every later stage: compares only Stage 2-owned outputs and settings."""
    out_dir = fresh_run["out_dir"]
    assert fresh_run["config_unchanged"]  # reproducibility run did not write its config
    saved = pd.read_csv(RESULTS / T.SELECTION_SCORES_FILE)
    fresh = pd.read_csv(out_dir / "results" / T.SELECTION_SCORES_FILE)
    assert saved[["method", "model_id", "C", "best_C_for_method", "route_classifier"]].equals(
        fresh[["method", "model_id", "C", "best_C_for_method", "route_classifier"]])
    np.testing.assert_allclose(fresh["mean_log_loss"], saved["mean_log_loss"], rtol=0, atol=LOSS_ATOL)
    saved_det = _stage2_view(D.load_config(CONFIG)["determined"]["classification"])
    fresh_det = _stage2_view(fresh_run["out"]["determined"])
    assert fresh_det["selected_C"] == saved_det["selected_C"]
    assert fresh_det["route_classifier"]["method"] == saved_det["route_classifier"]["method"]
    reg = T.load_registry(MODELS)
    same_env = reg["library_versions"] == T.library_versions() and reg["platform"] == f"{platform.system()} {platform.machine()}"
    if same_env:  # reference platform: byte-identical outputs
        for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):
            assert (out_dir / "models" / name).read_bytes() == (MODELS / name).read_bytes(), name
        for name in (T.SELECTION_SCORES_FILE, T.BASELINE_SCORES_FILE):
            assert (out_dir / "results" / name).read_bytes() == (RESULTS / name).read_bytes(), name
        assert fresh_det == saved_det


def _assert_stage2_consistent(determined: dict, scores: pd.DataFrame, registry: dict) -> None:
    """Stage 2 decisions agree with the selection scores and registry, and any
    later-stage temperature is valid. Calibration must not change the selected
    classifier, coefficients (artifact hashes), selected C or selection scores."""
    assert len(scores) == 6 and sorted(scores["C"].unique().tolist()) == [0.1, 1.0, 10.0]
    assert set(scores["method"]) == {"tfidf", "minilm"} and scores["converged"].all()
    assert (scores["n_selection"] == 230).all() and (scores["n_fit"] == 1071).all()
    # selection scores are exactly those recorded at training time
    cand = {c["model_id"]: c["mean_log_loss"] for c in registry["candidates"]}
    assert dict(zip(scores["model_id"], scores["mean_log_loss"])) == cand
    det = determined["classification"]
    retained = {}
    for m in ("tfidf", "minilm"):
        sub = scores[scores["method"] == m]
        best = M.select_c(dict(zip(sub["C"], sub["mean_log_loss"])))
        assert sub.loc[sub["best_C_for_method"], "C"].tolist() == [best]
        assert float(det["selected_C"][m]) == best
        retained[m] = float(sub.loc[sub["C"] == best, "mean_log_loss"].iloc[0])
        assert det["retained_models"][m]["selection_mean_log_loss"] == retained[m]
        # the retained classifier (and so its coefficients) is the one saved at Stage 2
        assert det["retained_models"][m]["model_id"] == registry["models"][m]["model_id"] == M.model_id(m, best)
        assert det["retained_models"][m]["sha256"] == registry["models"][m]["sha256"]
        assert float(registry["models"][m]["C"]) == best
    route = M.select_route_method(retained)
    assert det["route_classifier"]["method"] == route
    assert det["route_classifier"]["base_model_id"] == registry["route_classifier"]["base_model_id"]
    assert float(det["route_classifier"]["C"]) == float(det["selected_C"][route])
    assert scores.loc[scores["route_classifier"], "method"].tolist() == [route]
    _check_temperature(determined)  # None before calibration; finite and > 0 afterwards
    assert det["category_order"] == ORDER


@needs_processed
@needs_stage2
def test_selection_scores_file_and_decisions_are_consistent() -> None:
    scores = pd.read_csv(RESULTS / T.SELECTION_SCORES_FILE)
    registry = T.load_registry(MODELS)
    _assert_stage2_consistent(D.load_config(CONFIG)["determined"], scores, registry)
    for m in ("tfidf", "minilm"):  # saved classifier files are unchanged since Stage 2
        assert _sha(MODELS / T.ARTIFACT_FILES[m]) == registry["models"][m]["sha256"]
    base = pd.read_csv(RESULTS / T.BASELINE_SCORES_FILE)
    assert len(base) == 1 and base.loc[0, "n"] == 230 and base.loc[0, "n_clipped"] == 0


@needs_stage2
def test_stage2_checks_remain_valid_after_later_stages_populate_config() -> None:
    """Simulate Stage 3 filling in a temperature (in memory only): the Stage 2
    consistency checks still pass and the Stage 2-owned view is unchanged."""
    det = D.load_config(CONFIG)["determined"]
    later = _simulate_downstream(det, temperature=1.7)
    _assert_stage2_consistent(later, pd.read_csv(RESULTS / T.SELECTION_SCORES_FILE), T.load_registry(MODELS))
    assert _stage2_view(later["classification"]) == _stage2_view(det["classification"])


@pytest.mark.parametrize("temperature, ok", [
    (None, True), (1.0, True), (0.37, True), (12, True),
    (0.0, False), (-1.0, False), (float("nan"), False), (float("inf"), False), (True, False), ("1.5", False),
])
def test_temperature_validation(temperature, ok) -> None:
    det = {"classification": {"route_classifier": {"temperature": temperature}}}
    if ok:
        _check_temperature(det)
    else:
        with pytest.raises(AssertionError):
            _check_temperature(det)
    with pytest.raises(AssertionError):  # recorded twice with different values
        _check_temperature({"classification": {"route_classifier": {"temperature": 1.2}}, "calibration": {"temperature": 1.3}})


@needs_processed
@needs_stage2
def test_saved_artifacts_hashes_and_category_order() -> None:
    reg = T.load_registry(MODELS)
    det = D.load_config(CONFIG)["determined"]["classification"]
    assert reg["category_order"] == ORDER
    for key, file in T.ARTIFACT_FILES.items():
        entry = reg["models"][key]
        assert entry["artifact"] == f"models/{file}" and entry["sha256"] == _sha(MODELS / file)
        assert entry["category_order"] == ORDER
        model = T.load_model(MODELS, key, ORDER)
        assert list(model.category_order) == ORDER
    for m in ("tfidf", "minilm"):
        assert det["retained_models"][m]["sha256"] == reg["models"][m]["sha256"]
    with pytest.raises(M.ModelError):
        T.load_model(MODELS, "tfidf", list(reversed(ORDER)))


@needs_processed
@needs_stage2
def test_saved_baseline_equals_fit_proportions() -> None:
    b = T.load_model(MODELS, "baseline", ORDER)
    fit = _subset("fit")
    counts = fit["category"].value_counts().reindex(ORDER).to_numpy()
    np.testing.assert_array_equal(b.counts, counts)
    np.testing.assert_allclose(b.proportions, counts / 1071, rtol=0, atol=0)
    split_counts = pd.read_csv(PROCESSED / "split_counts.csv")
    fit_col = split_counts.set_index(split_counts.columns[0]).loc[ORDER, "fit"].to_numpy()
    np.testing.assert_array_equal(b.counts, fit_col)
    p = b.predict_proba(_subset("selection")["text"].tolist())
    M.check_probabilities(p)
    assert (p == b.proportions).all()


@needs_processed
@needs_stage2
def test_saved_tfidf_vocabulary_is_fit_only_and_reload_reproduces_loss() -> None:
    clf = T.load_model(MODELS, "tfidf", ORDER)
    fit, sel = _subset("fit"), _subset("selection")
    ref = TfidfVectorizer(ngram_range=(1, 2)).fit(fit["text"])
    assert clf.vectorizer.vocabulary_ == ref.vocabulary_
    np.testing.assert_array_equal(clf.vectorizer.idf_, ref.idf_)
    with_sel = TfidfVectorizer(ngram_range=(1, 2)).fit(pd.concat([fit["text"], sel["text"]]))
    assert len(with_sel.vocabulary_) > len(clf.vectorizer.vocabulary_)  # selection would add terms
    assert clf.lr.classes_.tolist() == list(range(12))
    logits = clf.logits(sel["text"].tolist())
    M.check_probabilities(clf.predict_proba(sel["text"].tolist()))
    y = M.encode_labels(sel["category"], ORDER)
    reg = T.load_registry(MODELS)
    assert M.mean_log_loss_from_logits(logits, y) == pytest.approx(
        reg["models"]["tfidf"]["selection_mean_log_loss"], abs=LOSS_ATOL)


@pytest.fixture(scope="module")
def saved_minilm():
    if not STAGE2_PRESENT:
        pytest.skip("needs saved Stage 2 artifacts")
    return T.load_model(MODELS, "minilm", ORDER)


@needs_processed
@needs_stage2
def test_encoder_frozen_unit_norm_384_and_reload_reproduces_loss(saved_minilm, fresh_run) -> None:
    enc = saved_minilm.encoder
    reg = T.load_registry(MODELS)
    assert enc.config.revision == D.load_config(CONFIG)["inputs"]["classifiers"]["encoder_revision"]
    assert not enc.model.training
    assert all(not p.requires_grad for p in enc.model.parameters())
    assert enc.weights_sha256 == reg["models"]["minilm"]["encoder"]["weights_sha256"]
    sel = _subset("selection")
    emb = enc.encode(sel["text"].tolist())
    assert emb.shape == (230, 384)
    M.check_unit_norm(emb)
    assert M.state_dict_sha256(enc.model) == enc.weights_sha256  # unchanged by encoding
    np.testing.assert_allclose(emb, fresh_run["out"]["embeddings"]["selection"], rtol=0, atol=1e-6)
    logits = saved_minilm.logits_from_embeddings(emb)
    M.check_probabilities(softmax(logits, axis=1))
    assert saved_minilm.lr.classes_.tolist() == list(range(12))
    y = M.encode_labels(sel["category"], ORDER)
    assert M.mean_log_loss_from_logits(logits, y) == pytest.approx(
        reg["models"]["minilm"]["selection_mean_log_loss"], abs=LOSS_ATOL)
    # End-to-end text path agrees with the embedding path. Encoding in a different
    # batch (5 vs 230 messages) changes padding and float32 rounding, so embeddings
    # differ at the ~1e-7 level; the documented tolerance is 1e-5.
    np.testing.assert_allclose(saved_minilm.predict_proba(sel["text"].tolist()[:5]), softmax(logits[:5], axis=1),
                               rtol=0, atol=1e-5)


@needs_stage2
def test_encoder_classifier_pickle_excludes_encoder_weights() -> None:
    assert (MODELS / "minilm_lr.joblib").stat().st_size < 1_000_000  # weights (~90 MB) not pickled
    clf = T.load_model(MODELS, "minilm", ORDER)
    assert clf._encoder is None


def test_stage2_sources_have_no_absolute_paths() -> None:
    for mod in (M, T):
        src = Path(mod.__file__).read_text(encoding="utf-8")
        assert "/Users/" not in src and "C:\\" not in src


# ===================================================================== overwrite protection (DEC-34)
def _protected_root(tmp_path: Path, determined: dict | None) -> Path:
    """Temporary project with copies of the canonical Stage 2 artifacts and a config
    whose ``determined`` section is replaced (simulated values only)."""
    root = tmp_path / "proj"
    (root / "models").mkdir(parents=True)
    (root / "results").mkdir()
    (root / "config.json").write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")  # G-FREEZE adaptation (3)
    if determined is not None:
        T.write_determined(root / "config.json", determined)
    for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):
        (root / "models" / name).write_bytes((MODELS / name).read_bytes())
    for name in (T.SELECTION_SCORES_FILE, T.BASELINE_SCORES_FILE):
        (root / "results" / name).write_bytes((RESULTS / name).read_bytes())
    return root


def _snapshot(*dirs: Path) -> dict:
    return {p: (p.read_bytes(), p.stat().st_mtime_ns) for d in dirs for p in sorted(Path(d).rglob("*")) if p.is_file()}


def _later(kind: str) -> dict:
    det = json.loads(nonfrozen_config_text(CONFIG))["determined"]  # non-frozen base; 'freeze' is added explicitly below
    if kind == "calibration":
        return _simulate_downstream(det)
    if kind == "temperature_only":
        det = json.loads(json.dumps(det))
        det["classification"]["route_classifier"]["temperature"] = 1.4
        return det
    if kind == "clustering":
        return {**det, "clustering": {"_note": "simulated", "method": "kmeans", "k": 12}}
    if kind == "freeze":
        return {**_simulate_downstream(det), T.FREEZE_KEY: {"_note": "simulated", "frozen_sha256": "0" * 64}}
    raise ValueError(kind)


@needs_stage2
@pytest.mark.parametrize("kind", ["calibration", "temperature_only", "clustering", "freeze"])
def test_stage2_refuses_to_overwrite_canonical_artifacts_after_downstream(tmp_path, kind) -> None:
    root = _protected_root(tmp_path, _later(kind))
    before = _snapshot(root)
    match = "G-FREEZE" if kind == "freeze" else "downstream decisions"
    for kwargs in ({}, {"update_config": False},                                    # canonical dirs
                   {"models_dir": root / "models", "results_dir": tmp_path / "elsewhere", "update_config": False}):
        with pytest.raises(T.OverwriteError, match=match):
            T.run_stage2(root / "config.json", root=root, verbose=False, **kwargs)
    assert _snapshot(root) == before  # nothing written, nothing created
    assert not (tmp_path / "elsewhere").exists()


@needs_stage2
def test_frozen_config_cannot_be_rewritten(tmp_path) -> None:
    root = _protected_root(tmp_path, _later("freeze"))
    before = (root / "config.json").read_bytes()
    with pytest.raises(T.OverwriteError, match="G-FREEZE"):
        T.write_determined(root / "config.json", {"_note": "attempted change"})
    assert (root / "config.json").read_bytes() == before


@needs_stage2
def test_update_config_requires_canonical_output_dirs(tmp_path) -> None:
    root = _protected_root(tmp_path, None)  # no downstream decisions
    before = _snapshot(root)
    with pytest.raises(T.OverwriteError, match="canonical"):
        T.run_stage2(root / "config.json", root=root, models_dir=tmp_path / "m", results_dir=tmp_path / "r",
                     update_config=True, verbose=False)
    assert _snapshot(root) == before and not (tmp_path / "m").exists()


@needs_stage2
def test_real_repository_artifacts_protected_from_runs_with_another_root(tmp_path, monkeypatch) -> None:
    """A run whose own config is clean must still not write the repository's canonical
    models/results once the repository config has downstream decisions."""
    fake_repo = _protected_root(tmp_path / "repo", _later("calibration"))
    monkeypatch.setattr(T, "REPO_ROOT", fake_repo)
    other = _protected_root(tmp_path / "other", None)
    before = _snapshot(fake_repo, other)
    with pytest.raises(T.OverwriteError, match="downstream decisions"):
        T.run_stage2(other / "config.json", root=other, models_dir=fake_repo / "models",
                     results_dir=tmp_path / "r", update_config=False, verbose=False)
    assert _snapshot(fake_repo, other) == before


def test_check_allows_isolated_reproducibility_runs(tmp_path) -> None:
    """Separate output directories + update_config=False are allowed even after G-FREEZE."""
    cfg = D.load_config(CONFIG)
    cfg["determined"] = _later("freeze") if STAGE2_PRESENT else {T.FREEZE_KEY: {}}
    T.check_stage2_writable(tmp_path / "config.json", cfg, tmp_path, tmp_path / "out" / "models",
                            tmp_path / "out" / "results", update_config=False)
    assert not (tmp_path / "out").exists()


def test_downstream_decisions_detection() -> None:
    assert T.downstream_decisions({"_note": "", "classification": {"route_classifier": {"temperature": None}}}) == []
    assert T.downstream_decisions({"classification": {"route_classifier": {"temperature": 1.2}}}) == [
        "classification.route_classifier.temperature"]
    assert T.downstream_decisions({"classification": {}, "review_rule": {}, "freeze": {}}) == ["freeze", "review_rule"]
