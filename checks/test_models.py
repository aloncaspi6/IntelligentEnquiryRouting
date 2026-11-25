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
    cfg = tmp_path / "config.json"
    cfg.write_text(CONFIG.read_text(encoding="utf-8"), encoding="utf-8")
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


@pytest.fixture(scope="module")
def fresh_run(tmp_path_factory):
    """Run Stage 2 in an isolated root holding only fit/selection data (no
    calibration or test file), with every file open recorded."""
    if not (PROCESSED_PRESENT and STAGE2_PRESENT):
        pytest.skip("needs processed data and saved Stage 2 artifacts")
    root = tmp_path_factory.mktemp("stage2_root")
    (root / "data" / "processed").mkdir(parents=True)
    for rel in ("data/intents.json", "data/processed/fit.csv", "data/processed/selection.csv",
                "data/processed/split_manifest.json", "config.json"):
        (root / rel).write_bytes((ROOT / rel).read_bytes())
    opened: list[str] = []
    real_open = builtins.open

    def spy(file, *a, **k):
        opened.append(str(file))
        return real_open(file, *a, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(builtins, "open", spy)
        mp.setattr(io, "open", spy)
        out = T.run_stage2(root / "config.json", root=root, update_config=True, verbose=False)
    return {"root": root, "out": out, "opened": opened}


@needs_processed
@needs_stage2
def test_stage2_never_opens_calibration_or_test(fresh_run) -> None:
    root = fresh_run["root"].resolve()
    opened = [Path(p).resolve() for p in fresh_run["opened"]]
    allowed_inputs = {root / "config.json", root / "data" / "intents.json",
                      root / "data" / "processed" / "fit.csv", root / "data" / "processed" / "selection.csv",
                      root / "data" / "processed" / "split_manifest.json"}
    for p in opened:
        if p.is_relative_to(root):  # isolated project: only allowed inputs and Stage 2 outputs
            assert p in allowed_inputs or p.parent in {root / "models", root / "results"}, p
        assert not p.is_relative_to(ROOT / "data"), p  # never the real data folder
        if p.suffix == ".csv":  # no calibration or test data file anywhere
            assert "calibration" not in p.name and "test" not in p.name, p
    assert {root / "data" / "processed" / "fit.csv", root / "data" / "processed" / "selection.csv"} <= set(opened)
    assert fresh_run["out"]["registry"]["training_data"]["subsets_read"] == ["fit", "selection"]


@needs_processed
@needs_stage2
def test_fresh_run_reproduces_saved_results(fresh_run) -> None:
    root = fresh_run["root"]
    saved = pd.read_csv(RESULTS / T.SELECTION_SCORES_FILE)
    fresh = pd.read_csv(root / "results" / T.SELECTION_SCORES_FILE)
    assert saved[["method", "model_id", "C", "best_C_for_method", "route_classifier"]].equals(
        fresh[["method", "model_id", "C", "best_C_for_method", "route_classifier"]])
    np.testing.assert_allclose(fresh["mean_log_loss"], saved["mean_log_loss"], rtol=0, atol=LOSS_ATOL)
    saved_det = D.load_config(CONFIG)["determined"]["classification"]
    fresh_det = D.load_config(root / "config.json")["determined"]["classification"]
    assert fresh_det["selected_C"] == saved_det["selected_C"]
    assert fresh_det["route_classifier"]["method"] == saved_det["route_classifier"]["method"]
    reg = T.load_registry(MODELS)
    same_env = reg["library_versions"] == T.library_versions() and reg["platform"] == f"{platform.system()} {platform.machine()}"
    if same_env:  # reference platform: byte-identical outputs
        for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):
            assert (root / "models" / name).read_bytes() == (MODELS / name).read_bytes(), name
        for name in (T.SELECTION_SCORES_FILE, T.BASELINE_SCORES_FILE):
            assert (root / "results" / name).read_bytes() == (RESULTS / name).read_bytes(), name
        assert fresh_det == saved_det


@needs_processed
@needs_stage2
def test_selection_scores_file_and_decisions_are_consistent() -> None:
    scores = pd.read_csv(RESULTS / T.SELECTION_SCORES_FILE)
    assert len(scores) == 6 and sorted(scores["C"].unique().tolist()) == [0.1, 1.0, 10.0]
    assert set(scores["method"]) == {"tfidf", "minilm"} and scores["converged"].all()
    assert (scores["n_selection"] == 230).all() and (scores["n_fit"] == 1071).all()
    det = D.load_config(CONFIG)["determined"]["classification"]
    retained = {}
    for m in ("tfidf", "minilm"):
        sub = scores[scores["method"] == m]
        best = M.select_c(dict(zip(sub["C"], sub["mean_log_loss"])))
        assert sub.loc[sub["best_C_for_method"], "C"].tolist() == [best]
        assert float(det["selected_C"][m]) == best
        retained[m] = float(sub.loc[sub["C"] == best, "mean_log_loss"].iloc[0])
        assert det["retained_models"][m]["selection_mean_log_loss"] == retained[m]
    route = M.select_route_method(retained)
    assert det["route_classifier"]["method"] == route
    assert scores.loc[scores["route_classifier"], "method"].tolist() == [route]
    assert det["route_classifier"]["temperature"] is None  # Stage 3 not started
    assert det["category_order"] == ORDER
    base = pd.read_csv(RESULTS / T.BASELINE_SCORES_FILE)
    assert len(base) == 1 and base.loc[0, "n"] == 230 and base.loc[0, "n_clipped"] == 0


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
