"""Stage 4 checks: shared PCA, 18 clustering runs, representatives, ARI stability,
entropy / mutual information, the label-shuffle test, saved artifacts, leakage guards
(fit only, no labels in fitting, no test access) and unchanged Stage 1-3 artifacts.

Synthetic tests always run. Real-data tests need the Stage 4 outputs
(``python train_evaluate.py --config config.json --stage 4``); the isolated-rerun
fixture also needs the pinned MiniLM revision.
"""

from __future__ import annotations

import builtins
import hashlib
import inspect
import io
import json
import math
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from scipy.stats import entropy as scipy_entropy
from sklearn.metrics import adjusted_rand_score, mutual_info_score

import crossplatform as XP
import data as D
import models as M
import train_evaluate as T
from conftest import nonfrozen_config_text

ROOT = D.REPO_ROOT
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
RESULTS = ROOT / "results"
CLUSTER_DIR = MODELS / T.CLUSTER_DIR
CONFIG = ROOT / "config.json"
ORDER = json.loads((ROOT / "data" / "intents.json").read_text(encoding="utf-8"))["category_order"]
METHODS, KS, SEEDS = ["kmeans", "gaussian_mixture"], [6, 12, 18], [0, 1, 2]
N_FIT = 1071

STAGE4_PRESENT = all((RESULTS / f).exists() for f in T.STAGE4_OUTPUT_FILES) and (CLUSTER_DIR / T.CLUSTER_REGISTRY_FILE).exists()
needs_stage4 = pytest.mark.skipif(not STAGE4_PRESENT, reason="run `python train_evaluate.py --config config.json --stage 4` first")

# Stage 3 outputs as approved and committed (493c912); Stage 4 must not change them.
# (Stage 1 and Stage 2 hashes are checked in test_models.py / test_calibration.py.)
STAGE3_SHA256 = {
    "models/route_classifier.json": "d67f9e1f52667b7907953f712687f69264b0c673682f00a026ed8f8481dc90db",
    "results/metrics.csv": "760c6ce6d31766659fd709f3b25952e65e4e6e6e552884e7f8c828f6f202458d",
    "results/predictions.csv": "ba74ec8e8f962c01d4789cc2186f9613e8bef6682c18b437666ebcb78527cb05",
    "results/calibration.csv": "195376b1b32d4259fa6994272abfeab487b1223d7644d33b47e06246c8b4984f",
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ===================================================================== entropy / MI (synthetic)
def test_entropy_hand_calculated_and_zero_terms_omitted() -> None:
    assert T.entropy_nats(np.array([0, 0, 1, 1]), 2) == pytest.approx(math.log(2), abs=1e-15)
    h = -(0.75 * math.log(0.75) + 0.25 * math.log(0.25))
    assert T.entropy_nats(np.array([0, 0, 0, 1]), 2) == pytest.approx(h, abs=1e-15)
    assert T.entropy_nats(np.array([0, 0, 0, 1]), 12) == pytest.approx(h, abs=1e-15)  # 10 absent categories: no NaN
    assert T.entropy_nats(np.zeros(5, dtype=int), 3) == 0.0
    y = np.random.default_rng(0).integers(0, 12, size=500)
    assert T.entropy_nats(y, 12) == pytest.approx(scipy_entropy(np.bincount(y, minlength=12)), abs=1e-12)


def test_mutual_information_hand_calculated_and_zero_cells() -> None:
    assert T.mutual_information_nats(np.array([0, 0, 1, 1]), np.array([0, 0, 1, 1]), 2, 2) == pytest.approx(math.log(2))
    assert T.mutual_information_nats(np.array([0, 0, 1, 1]), np.array([0, 1, 0, 1]), 2, 2) == pytest.approx(0.0, abs=1e-15)
    # table [[2, 0], [1, 1]] (n = 4): zero cell omitted
    g, y = np.array([0, 0, 1, 1]), np.array([0, 0, 0, 1])
    expected = 0.5 * math.log(0.5 / (0.5 * 0.75)) + 0.25 * math.log(0.25 / (0.5 * 0.75)) + 0.25 * math.log(0.25 / (0.5 * 0.25))
    mi = T.mutual_information_nats(g, y, 2, 2)
    assert mi == pytest.approx(expected, abs=1e-15)
    np.testing.assert_array_equal(T.contingency_table(g, y, 2, 2), [[2, 0], [1, 1]])
    # an empty group (k = 4) and absent categories change nothing and give no NaN
    assert T.mutual_information_nats(g, y, 4, 12) == pytest.approx(expected, abs=1e-15)
    rng = np.random.default_rng(1)
    gg, yy = rng.integers(0, 18, size=1000), rng.integers(0, 12, size=1000)
    assert T.mutual_information_nats(gg, yy, 18, 12) == pytest.approx(mutual_info_score(yy, gg), abs=1e-12)
    assert 0 <= T.mutual_information_nats(gg, yy, 18, 12) <= T.entropy_nats(yy, 12)
    with pytest.raises(M.ModelError):
        T.contingency_table(np.array([0, 5]), np.array([0, 1]), 2, 2)


def test_ari_is_invariant_to_cluster_id_permutations() -> None:
    rng = np.random.default_rng(2)
    a = rng.integers(0, 6, size=300)
    perm = rng.permutation(6)
    assert adjusted_rand_score(a, perm[a]) == 1.0
    b = a.copy()
    b[:40] = rng.integers(0, 6, size=40)
    res = T.stability_ari({0: a, 1: perm[a], 2: b})
    assert res["ari_s0_s1"] == 1.0 and res["ari_s0_s2"] == pytest.approx(res["ari_s1_s2"], abs=1e-15)
    assert res["ari_mean"] == pytest.approx((1.0 + 2 * res["ari_s0_s2"]) / 3, abs=1e-15)
    assert set(res) == {"ari_s0_s1", "ari_s0_s2", "ari_s1_s2", "ari_mean"}
    with pytest.raises(M.ModelError):
        T.stability_ari({0: a, 1: a[:10], 2: a})


def test_shuffle_test_reproducible_preserves_counts_and_keeps_groups() -> None:
    rng = np.random.default_rng(3)
    g = rng.integers(0, 6, size=400)
    y = (g + (rng.random(400) < 0.3) * rng.integers(0, 12, size=400)) % 12
    g_before, y_before = g.copy(), y.copy()
    s1 = T.shuffled_mutual_information(g, y, 6, 12, 100, 42)
    s2 = T.shuffled_mutual_information(g, y, 6, 12, 100, 42)
    assert len(s1) == 100 and np.array_equal(s1, s2)  # exactly 100, reproducible with seed 42
    assert not np.array_equal(s1, T.shuffled_mutual_information(g, y, 6, 12, 100, 43))
    assert np.array_equal(g, g_before) and np.array_equal(y, y_before)  # inputs (groups) untouched
    ref_rng = np.random.default_rng(42)  # documented procedure: 100 x rng.permutation(labels)
    for i in range(100):
        perm = ref_rng.permutation(y)
        assert np.array_equal(np.bincount(perm, minlength=12), np.bincount(y, minlength=12))  # counts preserved
        assert s1[i] == pytest.approx(T.mutual_information_nats(g, perm, 6, 12), abs=0)
    lo, hi = np.percentile(s1, [2.5, 97.5])
    srt = np.sort(s1)  # numpy linear interpolation: position (100 - 1) * p
    assert lo == pytest.approx(srt[2] + 0.475 * (srt[3] - srt[2]), abs=1e-15)
    assert hi == pytest.approx(srt[96] + 0.525 * (srt[97] - srt[96]), abs=1e-15)
    assert T.mutual_information_nats(g, y, 6, 12) > hi  # real association beats the shuffled reference


# ===================================================================== representatives (synthetic)
def test_representatives_ranking_ties_small_and_empty_groups() -> None:
    labels = np.array([0, 0, 0, 0, 0, 0, 0, 1, 1, 0])
    ids = [f"train-{i:05d}" for i in [9, 3, 7, 1, 5, 2, 8, 6, 4, 0]]
    dist = np.array([0.5, 0.1, 0.3, 0.3, 0.9, 0.2, 0.4, 0.7, 0.7, 0.3])
    reps = M.select_representatives(labels, dist, ids, k=3, higher_is_better=False)
    assert set(reps) == {0, 1, 2} and reps[2] == []  # every group present; empty group explicit
    # group 0: 0.1 (train-00003), 0.2 (train-00002), then three ties at 0.3 broken by source ID
    assert [ids[i] for i in reps[0]] == ["train-00003", "train-00002", "train-00000", "train-00001", "train-00007"]
    assert [ids[i] for i in reps[1]] == ["train-00004", "train-00006"]  # fewer than five: all, tie by ID
    prob = np.array([0.6, 1.0, 0.9, 1.0, 0.2, 0.95, 0.99, 0.8, 0.8, 1.0])
    reps_g = M.select_representatives(labels, prob, ids, k=3, higher_is_better=True)
    assert [ids[i] for i in reps_g[0]] == ["train-00000", "train-00001", "train-00003", "train-00008", "train-00002"]
    with pytest.raises(M.ModelError):
        M.select_representatives(np.array([0, 3]), np.array([0.1, 0.2]), ["a", "b"], k=3, higher_is_better=False)


# ===================================================================== fitting (synthetic)
def _blobs(n=300, d=20, k=4, seed=0):
    rng = np.random.default_rng(seed)
    centres = rng.normal(scale=5, size=(k, d))
    return centres[rng.integers(0, k, size=n)] + rng.normal(size=(n, d))


def test_fitting_functions_take_no_labels() -> None:
    for fn in (M.fit_pca, M.fit_kmeans, M.fit_gmm, M.fit_clustering):
        params = set(inspect.signature(fn).parameters)
        assert not params & {"y", "labels", "categories", "target"}, (fn.__name__, params)


def test_kmeans_assigns_nearest_centre_and_is_deterministic() -> None:
    Z = _blobs()
    km = M.fit_kmeans(Z, 4, 0)
    a = M.cluster_assignments("kmeans", km, Z)
    brute = np.argmin(((Z[:, None, :] - km.cluster_centers_[None]) ** 2).sum(-1), axis=1)
    assert np.array_equal(a["labels"], brute) and np.array_equal(a["labels"], km.labels_)
    np.testing.assert_allclose(a["distance"], np.linalg.norm(Z - km.cluster_centers_[brute], axis=1), rtol=0, atol=1e-12)
    assert km.n_iter_ < M.KMEANS_SETTINGS["max_iter"] and km.get_params()["n_init"] == 10
    km2 = M.fit_kmeans(Z, 4, 0)  # single-threaded: bit-identical refit
    assert np.array_equal(km.cluster_centers_, km2.cluster_centers_) and km.inertia_ == km2.inertia_


def test_gmm_diagonal_regularised_probabilities_valid() -> None:
    Z = _blobs(seed=1)
    gm = M.fit_gmm(Z, 4, 0)
    p = gm.get_params()
    assert p["covariance_type"] == "diag" and p["reg_covar"] == 1e-6 > 0 and p["n_init"] == 5
    assert gm.converged_ and gm.covariances_.shape == (4, 20) and np.all(gm.covariances_ >= p["reg_covar"])
    a = M.cluster_assignments("gaussian_mixture", gm, Z)
    proba = a["membership"]
    assert np.all(np.isfinite(proba)) and np.all(proba >= 0)
    np.testing.assert_allclose(proba.sum(axis=1), 1.0, rtol=0, atol=1e-12)
    assert np.array_equal(a["labels"], gm.predict(Z)) and np.array_equal(a["membership_assigned"], proba.max(axis=1))


def test_non_convergence_and_warnings_are_errors(monkeypatch) -> None:
    Z = _blobs(seed=2)
    monkeypatch.setitem(M.KMEANS_SETTINGS, "max_iter", 1)
    with pytest.raises(M.ModelError):
        M.fit_kmeans(Z, 4, 0)
    monkeypatch.setitem(M.GMM_SETTINGS, "max_iter", 1)
    with pytest.raises(M.ModelError):
        M.fit_gmm(Z, 4, 0)
    with pytest.raises(M.ModelError):
        M.fit_clustering("dbscan", Z, 4, 0)


def test_run_ids_note_and_guards(tmp_path) -> None:
    assert M.cluster_run_id("kmeans", 12, 0) == "kmeans_k12_s0"
    assert M.cluster_run_id("gaussian_mixture", 6, 2) == "gaussian_mixture_k6_s2"
    note = T.determined_note({"classification": {}, "calibration": {}, "clustering": {}})
    assert "Stage 4 (clustering default)" in note.split("not yet")[0] and note.endswith("not yet determined: G-FREEZE.")
    cfg = D.load_config(CONFIG)
    frozen = {**cfg, "determined": {**cfg["determined"], T.FREEZE_KEY: {}}}
    with pytest.raises(T.OverwriteError, match="G-FREEZE"):
        T.check_stage4_writable(tmp_path / "config.json", frozen, tmp_path, tmp_path / "results",
                                tmp_path / "models" / "clustering", update_config=True)
    with pytest.raises(T.OverwriteError, match="canonical"):
        T.check_stage4_writable(tmp_path / "config.json", cfg, tmp_path, tmp_path / "r", tmp_path / "c", True)
    T.check_stage4_writable(tmp_path / "config.json", frozen, tmp_path, tmp_path / "o" / "r", tmp_path / "o" / "c", False)
    T._check_stage4_rerun(None, {"method": "kmeans"}, {})
    rec = {"default": {"method": "kmeans", "k": 12}, "assignments_sha256": {"a": "1"}}
    T._check_stage4_rerun(rec, {"method": "kmeans", "k": 12}, {"a": "1"})
    for d, s in (({"method": "kmeans", "k": 18}, {"a": "1"}), ({"method": "kmeans", "k": 12}, {"a": "2"})):
        with pytest.raises(T.OverwriteError):
            T._check_stage4_rerun(rec, d, s)


def test_stage4_rejects_non_fit_subsets_before_opening(monkeypatch) -> None:
    opened: list[str] = []
    real_open = builtins.open
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: (opened.append(str(f)), real_open(f, *a, **k))[1])
    monkeypatch.setattr(io, "open", builtins.open)
    assert T.STAGE4_SUBSETS == ("fit",)
    for name in ("selection", "calibration", "test", "../raw/test"):
        with pytest.raises(T.AccessError):
            T.load_subset(PROCESSED, name, T.STAGE4_SUBSETS, {"files": {}}, ROOT)
    assert opened == []


# ===================================================================== saved artifacts (real data)
@pytest.fixture(scope="module")
def saved():
    if not STAGE4_PRESENT:
        pytest.skip("needs Stage 4 outputs")
    return {
        "cfg": D.load_config(CONFIG),
        "registry": json.loads((CLUSTER_DIR / T.CLUSTER_REGISTRY_FILE).read_text(encoding="utf-8")),
        "clusters": pd.read_csv(RESULTS / T.CLUSTERS_FILE),
        "quality": pd.read_csv(RESULTS / T.CLUSTERING_RESULTS_FILE),
        "runs": pd.read_csv(RESULTS / T.CLUSTERING_RUNS_FILE),
        "shuffled": pd.read_csv(RESULTS / T.SHUFFLED_MI_FILE),
        "groups": pd.read_csv(RESULTS / T.CLUSTER_GROUPS_FILE),
        "fit": D.read_processed_csv(PROCESSED / "fit.csv"),
    }


def test_stage3_artifacts_unchanged_by_stage4() -> None:
    """route_classifier.json is byte-identical. The three result files must start with the
    exact Stage 3 bytes (identical to the whole file before G-FREEZE; afterwards only
    official test rows may follow, as recorded in the freeze manifest)."""
    cfg = D.load_config(CONFIG)
    prefixes = {}
    if T.FREEZE_KEY in cfg["determined"]:
        prefixes = json.loads((ROOT / cfg["determined"][T.FREEZE_KEY]["manifest"]).read_text(encoding="utf-8"))[
            "development_result_prefixes"]
    for rel, digest in STAGE3_SHA256.items():
        data = (ROOT / rel).read_bytes()
        if rel in prefixes:
            assert prefixes[rel]["sha256"] == digest, f"{rel}: frozen prefix is not the approved Stage 3 file"
            data = data[: prefixes[rel]["bytes"]]
        assert hashlib.sha256(data).hexdigest() == digest, f"{rel} changed"


@needs_stage4
def test_frozen_decisions_unchanged(saved) -> None:
    det = saved["cfg"]["determined"]
    assert det["classification"]["route_classifier"]["base_model_id"] == "minilm_lr_C10"
    assert det["calibration"]["temperature"] == 0.7651891597215025 == det["classification"]["route_classifier"]["temperature"]
    assert det["calibration"]["review_rule"]["type"] == "threshold" and det["calibration"]["review_rule"]["threshold"] == 0.7
    if T.FREEZE_KEY in det:  # G-FREEZE adaptation (7): once frozen, the frozen state must verify
        T.verify_freeze(CONFIG)
    assert det["clustering"]["default"]["run_id"] == "kmeans_k12_s0"
    assert hashlib.sha256(json.dumps(saved["cfg"]["inputs"], sort_keys=True).encode()).hexdigest() == \
        "b9856a9a9fec45d3271860926e26cea420ae919e8a439dda8b6953f6264154a3"


@needs_stage4
def test_registry_one_pca_18_runs_settings_and_hashes(saved) -> None:
    reg = saved["registry"]
    pca = reg["pca"]
    assert pca["input_shape"] == [N_FIT, 384] and pca["output_shape"] == [N_FIT, 20]
    assert pca["settings"]["n_components"] == 20 and pca["settings"]["svd_solver"] == "full"
    assert pca["sha256"] == _sha(ROOT / pca["artifact"]) and len(list(CLUSTER_DIR.glob("pca*.joblib"))) == 1
    evr = np.array(pca["explained_variance_ratio"])
    assert len(evr) == 20 and np.all(np.diff(evr) <= 0) and np.all(evr > 0)
    np.testing.assert_allclose(pca["cumulative_explained_variance_ratio"], np.cumsum(evr), rtol=0, atol=1e-15)
    assert reg["embeddings"]["shape"] == [N_FIT, 384] and reg["embeddings"]["identical_to_stage2"] is True
    stage2 = T.load_registry(MODELS)
    assert reg["embeddings"]["weights_sha256"] == stage2["models"]["minilm"]["encoder"]["weights_sha256"]
    assert reg["embeddings"]["sha256_float32"] == stage2["embeddings_sha256_float32"]["fit"]
    runs = reg["runs"]
    assert sorted((r["method"], r["k"], r["seed"]) for r in runs) == sorted((m, k, s) for m in METHODS for k in KS for s in SEEDS)
    assert len(list(CLUSTER_DIR.glob("*_k*_s*.joblib"))) == 18
    for r in runs:
        assert r["run_id"] == M.cluster_run_id(r["method"], r["k"], r["seed"]) and r["converged"] is True
        assert r["sha256"] == _sha(ROOT / r["artifact"])
        settings = json.loads(r["settings"])
        assert settings == (M.KMEANS_SETTINGS if r["method"] == "kmeans" else M.GMM_SETTINGS)
        assert r["n_iter"] < settings["max_iter"]
    assert M.GMM_SETTINGS["covariance_type"] == "diag" and M.GMM_SETTINGS["reg_covar"] > 0
    assert reg["shuffle"]["n_shuffles"] == 100 and reg["shuffle"]["seed"] == 42
    assert "never passed" in reg["labels_use"]


@needs_stage4
def test_clusters_file_one_valid_assignment_per_message_and_run(saved) -> None:
    c, fit = saved["clusters"], saved["fit"]
    assert len(c) == N_FIT * 18 and c["run_id"].nunique() == 18
    for rid, g in c.groupby("run_id", sort=False):
        k = int(g["k"].iloc[0])
        assert g["source_id"].tolist() == fit["source_id"].tolist()  # same messages, same order, once each
        assert g["cluster_id"].between(0, k - 1).all()
        assert rid == M.cluster_run_id(g["method"].iloc[0], k, int(g["seed"].iloc[0]))
        if g["method"].iloc[0] == "kmeans":
            assert g["distance_to_centre"].ge(0).all() and g["membership_probability"].isna().all()
        else:
            assert g["membership_probability"].between(0, 1).all() and g["distance_to_centre"].isna().all()
            assert (g["membership_probability"] >= 1 / k).all()  # the assigned component is the most probable
    sha = {rid: hashlib.sha256(np.ascontiguousarray(g["cluster_id"].to_numpy(), dtype=np.int64).tobytes()).hexdigest()
           for rid, g in c.groupby("run_id")}
    assert sha == saved["registry"]["assignments_sha256"] == saved["cfg"]["determined"]["clustering"]["assignments_sha256"]


def _check_quality(saved: dict, reference: bool) -> None:
    """CQ-02..04 recomputed from the saved integer assignments. Reference environment: the
    original strict comparisons (abs 1e-15, shuffled MI exactly equal). Elsewhere (DEC-47):
    continuous values within TOLERANCE["information"]; counts, seeds, shapes and the default
    flag stay exact on both paths."""
    tol = 1e-15 if reference else XP.TOLERANCE["information"]
    q, c, sh, fit = saved["quality"], saved["clusters"], saved["shuffled"], saved["fit"]
    y = M.encode_labels(fit["category"], ORDER)
    assert len(q) == 6 and sorted(zip(q["method"], q["k"])) == sorted((m, k) for m in METHODS for k in KS)
    assert len(sh) == 600 and (sh.groupby("run_id").size() == 100).all()
    H = T.entropy_nats(y, 12)
    for _, row in q.iterrows():
        m, k = row["method"], int(row["k"])
        lab = {s: c.loc[c["run_id"] == M.cluster_run_id(m, k, s), "cluster_id"].to_numpy() for s in SEEDS}
        for a, b in T.SEED_PAIRS:
            assert row[f"ari_s{a}_s{b}"] == pytest.approx(adjusted_rand_score(lab[a], lab[b]), abs=tol), f"ARI {m} k={k}"
        assert row["ari_mean"] == pytest.approx(np.mean([row[f"ari_s{a}_s{b}"] for a, b in T.SEED_PAIRS]), abs=tol)
        assert row["entropy_y"] == pytest.approx(H, abs=tol) and row["n"] == N_FIT
        mi = T.mutual_information_nats(lab[0], y, k, 12)
        assert row["mi_observed"] == pytest.approx(mi, abs=tol), f"MI {m} k={k}"
        assert row["mi_observed"] == pytest.approx(mutual_info_score(y, lab[0]), abs=1e-12)
        vals = sh.loc[sh["run_id"] == M.cluster_run_id(m, k, 0)].sort_values("shuffle_index")
        assert vals["shuffle_index"].tolist() == list(range(100)) and (vals["shuffle_seed"] == 42).all()
        XP.assert_arrays(vals["mi_shuffled"].to_numpy(), T.shuffled_mutual_information(lab[0], y, k, 12, 100, 42),
                         reference=reference, atol=XP.TOLERANCE["information"], what=f"shuffled MI {m} k={k}")
        lo, hi = np.percentile(vals["mi_shuffled"], [2.5, 97.5])
        assert row["mi_shuffled_mean"] == pytest.approx(vals["mi_shuffled"].mean(), abs=tol)
        assert (row["mi_shuffled_p2_5"], row["mi_shuffled_p97_5"]) == (pytest.approx(lo, abs=tol), pytest.approx(hi, abs=tol))
        assert row["n_shuffled_ge_observed"] == int((vals["mi_shuffled"] >= mi).sum())  # a count: exact on both paths
    default = saved["cfg"]["determined"]["clustering"]["default"]
    flagged = q[q["default"]]
    assert len(flagged) == 1 and (flagged["method"].iloc[0], int(flagged["k"].iloc[0])) == (default["method"], default["k"])


def _copy_saved(saved: dict) -> dict:
    return {k: (v.copy(deep=True) if isinstance(v, pd.DataFrame) else v) for k, v in saved.items()}


def _locally_recomputed_quality(saved: dict) -> dict:
    """Controlled input (DEC-47): a copy of the saved Stage 4 results whose continuous quality
    values (ARI, entropy, MI, shuffled MI and their summaries, and the count derived from them)
    are recomputed on THIS machine from the saved integer assignments, with the same functions
    and in the same order as ``_check_quality``. The strict path must accept it on every platform,
    so the strict comparison is exercised everywhere without asserting that the saved
    floating-point values reproduce bit-for-bit outside the reference environment."""
    s = _copy_saved(saved)
    q, c, sh, fit = s["quality"], s["clusters"], s["shuffled"], s["fit"]
    y = M.encode_labels(fit["category"], ORDER)
    H = T.entropy_nats(y, 12)
    for i, row in q.iterrows():
        m, k = row["method"], int(row["k"])
        lab = {sd: c.loc[c["run_id"] == M.cluster_run_id(m, k, sd), "cluster_id"].to_numpy() for sd in SEEDS}
        aris = [adjusted_rand_score(lab[a], lab[b]) for a, b in T.SEED_PAIRS]
        for (a, b), v in zip(T.SEED_PAIRS, aris):
            q.loc[i, f"ari_s{a}_s{b}"] = v
        q.loc[i, "ari_mean"] = np.mean([q.loc[i, f"ari_s{a}_s{b}"] for a, b in T.SEED_PAIRS])
        q.loc[i, "entropy_y"] = H
        mi = T.mutual_information_nats(lab[0], y, k, 12)
        q.loc[i, "mi_observed"] = mi
        idx = sh.index[sh["run_id"] == M.cluster_run_id(m, k, 0)]
        order = sh.loc[idx].sort_values("shuffle_index").index
        sh.loc[order, "mi_shuffled"] = T.shuffled_mutual_information(lab[0], y, k, 12, 100, 42)
        vals = sh.loc[order, "mi_shuffled"]
        lo, hi = np.percentile(vals, [2.5, 97.5])
        q.loc[i, "mi_shuffled_mean"] = vals.mean()
        q.loc[i, "mi_shuffled_p2_5"], q.loc[i, "mi_shuffled_p97_5"] = lo, hi
        q.loc[i, "n_shuffled_ge_observed"] = int((vals >= mi).sum())
    return s


@pytest.fixture(scope="module")
def quality_baseline(saved) -> dict:
    return _locally_recomputed_quality(saved)


@needs_stage4
def test_quality_results_recomputed_from_saved_assignments(saved) -> None:
    _check_quality(saved, reference=XP.is_reference_environment())


@needs_stage4
@pytest.mark.parametrize("reference", [True, False], ids=["reference", "non_reference"])
def test_quality_check_both_comparison_paths(saved, quality_baseline, reference) -> None:
    """DEC-47: both comparison paths run on every machine, with no skip. On the controlled,
    locally recomputed input both paths must pass everywhere. The saved results themselves are
    compared on the path that applies here (strict only on the reference environment, where the
    controlled input must also equal the saved results exactly)."""
    _check_quality(quality_baseline, reference=reference)
    if reference and XP.is_reference_environment():
        _check_quality(saved, reference=True)
        for key in ("quality", "shuffled"):
            pd.testing.assert_frame_equal(quality_baseline[key], saved[key], check_exact=True)
    elif not reference:
        _check_quality(saved, reference=False)


@needs_stage4
@pytest.mark.parametrize("reference", [True, False], ids=["reference", "non_reference"])
@pytest.mark.parametrize("mutation", ["mi_observed", "mi_shuffled", "ari", "assignment"])
def test_quality_check_detects_errors(quality_baseline, reference, mutation) -> None:
    """Negative checks on the controlled, locally recomputed input (which both paths accept on
    every platform, asserted first): a numerical error larger than the tolerance
    (1e-9 > 1e-12) and one changed cluster assignment are detected on both paths, by the
    assertion that concerns the mutated value."""
    _check_quality(quality_baseline, reference=reference)  # the unmutated input passes
    s = _copy_saved(quality_baseline)
    if mutation == "mi_observed":
        s["quality"].loc[s["quality"].index[0], "mi_observed"] += 1e-9
        match = r"^MI "
    elif mutation == "mi_shuffled":
        s["shuffled"].loc[s["shuffled"].index[5], "mi_shuffled"] += 1e-9
        match = r"shuffled MI "
    elif mutation == "ari":
        s["quality"].loc[s["quality"].index[0], "ari_s0_s1"] += 1e-9
        match = r"^ARI "
    else:  # move one message of the kmeans k=6 seed-1 run to another group
        c = s["clusters"]
        i = c.index[c["run_id"] == M.cluster_run_id("kmeans", 6, 1)][0]
        c.loc[i, "cluster_id"] = (int(c.loc[i, "cluster_id"]) + 1) % 6
        match = r"^ARI kmeans k=6"
    with pytest.raises(AssertionError, match=match):
        _check_quality(s, reference=reference)


@needs_stage4
def test_group_summaries_and_representatives(saved) -> None:
    g, c, fit = saved["groups"], saved["clusters"], saved["fit"]
    text_by_id = dict(zip(fit["source_id"], fit["category"]))
    cat_cols = [f"n_{x}" for x in ORDER]
    for rid, cg in c.groupby("run_id", sort=False):
        k, method = int(cg["k"].iloc[0]), cg["method"].iloc[0]
        groups = g[(g["run_id"] == rid) & (g["row_type"] == "group")]
        assert groups["cluster_id"].tolist() == list(range(k))
        sizes = np.bincount(cg["cluster_id"], minlength=k)
        assert groups["size"].tolist() == sizes.tolist() and (groups["empty"] == (sizes == 0)).all()
        y = M.encode_labels(fit["category"], ORDER)
        np.testing.assert_array_equal(groups[cat_cols].to_numpy(), T.contingency_table(cg["cluster_id"].to_numpy(), y, k, 12))
        reps = g[(g["run_id"] == rid) & (g["row_type"] == "representative")]
        score_col = "distance_to_centre" if method == "kmeans" else "membership_probability"
        for cid in range(k):
            r = reps[reps["cluster_id"] == cid].sort_values("rank")
            assert r["rank"].tolist() == list(range(1, min(5, sizes[cid]) + 1))  # all if fewer than five; none if empty
            members = cg[cg["cluster_id"] == cid]
            asc = method == "kmeans"
            expected = members.sort_values([score_col, "source_id"], ascending=[asc, True], kind="mergesort").head(5)
            assert r["source_id"].tolist() == expected["source_id"].tolist()
            np.testing.assert_array_equal(r[score_col].to_numpy(), expected[score_col].to_numpy())
            for sid, cat in zip(r["source_id"], r["recorded_category"]):  # traceable to fit messages
                assert text_by_id[sid] == cat


@needs_stage4
def test_clustering_decision_recorded(saved) -> None:
    det = saved["cfg"]["determined"]["clustering"]
    assert det["default"]["method"] == "kmeans" and det["default"]["k"] == 12 and det["default"]["seed"] == 0
    assert det["default"]["run_id"] == "kmeans_k12_s0" and len(det["default"]["justification"]) > 200
    # Approved wording (applied at G-FREEZE as a documentation-only update, DEC-38(c)).
    assert det["status"] == T.STAGE4_APPROVED_STATUS and det["default"]["justification"] == T.STAGE4_DEFAULT_JUSTIFICATION
    assert T.STAGE4_PENDING_JUSTIFICATION_PHRASE not in det["default"]["justification"]
    assert saved["registry"]["default"] == det["default"]
    assert det["kmeans"] == M.KMEANS_SETTINGS and det["gaussian_mixture"] == M.GMM_SETTINGS
    assert det["methods"] == METHODS and det["k_values"] == KS and det["seeds"] == SEEDS
    assert (T.STAGE4_DEFAULT[0], T.STAGE4_DEFAULT[1]) == ("kmeans", 12)


# ===================================================================== isolated rerun (leakage + reload + reproducibility)
@pytest.fixture(scope="module")
def stage4_rerun(tmp_path_factory):
    """Stage 4 rerun in a project copy containing only the fit subset (no selection,
    calibration or test file), with every file open and every PCA/clustering fit recorded."""
    if not STAGE4_PRESENT:
        pytest.skip("needs Stage 4 outputs")
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    from sklearn.mixture import GaussianMixture

    root = tmp_path_factory.mktemp("stage4") / "proj"
    (root / "data" / "processed").mkdir(parents=True)
    (root / "models").mkdir()
    for rel in ("data/intents.json", "data/processed/fit.csv", "data/processed/split_manifest.json", "config.json"):
        (root / rel).write_bytes((ROOT / rel).read_bytes())
    (root / "config.json").write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")  # G-FREEZE adaptation (6)
    for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):
        (root / "models" / name).write_bytes((MODELS / name).read_bytes())
    opened, fits = [], []
    real_open = builtins.open

    def spy(file, *a, **k):
        opened.append(str(file))
        return real_open(file, *a, **k)

    def fit_spy(cls):
        real = cls.fit

        def wrapped(self, X, y=None, *a, **k):
            fits.append((cls.__name__, np.shape(X), y))
            return real(self, X, y, *a, **k)
        return wrapped

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(builtins, "open", spy)
        mp.setattr(io, "open", spy)
        for cls in (PCA, KMeans, GaussianMixture):
            mp.setattr(cls, "fit", fit_spy(cls))
        out = T.run_stage4(root / "config.json", root=root, verbose=False)
    return {"root": root, "out": out, "opened": opened, "fits": fits}


@needs_stage4
def test_stage4_uses_only_fit_data_and_no_labels_in_fitting(stage4_rerun) -> None:
    root = stage4_rerun["root"].resolve()
    for p in map(lambda x: Path(x).resolve(), stage4_rerun["opened"]):
        assert not p.is_relative_to(ROOT / "data"), p
        assert not p.is_relative_to(RESULTS) and not p.is_relative_to(CLUSTER_DIR), p  # canonical outputs untouched
        if p.suffix in {".csv", ".json", ".jsonl", ".joblib", ".parquet", ".txt"}:
            assert "test" not in p.name.lower() and p.name not in {"selection.csv", "calibration.csv"}, p
    assert (root / "data" / "processed" / "fit.csv") in {Path(x).resolve() for x in stage4_rerun["opened"]}
    fits = stage4_rerun["fits"]
    assert all(y is None for _, _, y in fits)  # labels never passed to PCA or clustering
    pca_fits = [s for name, s, _ in fits if name == "PCA"]
    assert pca_fits == [(N_FIT, 384)]  # exactly one shared PCA, on the 1,071 x 384 fit embeddings
    assert all(s == (N_FIT, 20) for name, s, _ in fits if name != "PCA")
    assert sum(1 for name, _, _ in fits if name == "GaussianMixture") == 9


def _check_reloaded(X: np.ndarray, Z: np.ndarray, clusters: pd.DataFrame, reference: bool) -> None:
    """The saved PCA and 18 saved clustering models, applied to freshly computed fit
    embeddings X (and the fresh projection Z), reproduce the saved assignments. The PCA
    projection is exact on the reference environment and within TOLERANCE["embedding"]
    (DEC-33) elsewhere (DEC-47); cluster assignments are exact on both paths."""
    assert X.shape == (N_FIT, 384) and Z.shape == (N_FIT, 20)
    M.check_unit_norm(X)
    pca = joblib.load(CLUSTER_DIR / T.PCA_FILE)
    with M.single_threaded():
        XP.assert_arrays(pca.transform(X), Z, reference=reference, atol=XP.TOLERANCE["embedding"], what="PCA projection")
    for m in METHODS:
        for k in KS:
            for s in SEEDS:
                rid = M.cluster_run_id(m, k, s)
                model = joblib.load(CLUSTER_DIR / f"{rid}.joblib")
                a = M.cluster_assignments(m, model, Z)
                np.testing.assert_array_equal(a["labels"], clusters.loc[clusters["run_id"] == rid, "cluster_id"].to_numpy(),
                                              err_msg=f"assignments {rid}")
                if m == "gaussian_mixture":
                    p = a["membership"]
                    assert np.all(np.isfinite(p)) and np.all(p >= 0)
                    np.testing.assert_allclose(p.sum(axis=1), 1.0, rtol=0, atol=1e-12)
                    assert model.covariance_type == "diag" and model.covariances_.shape == (k, 20)
                    assert np.all(model.covariances_ >= model.reg_covar) and model.reg_covar > 0


@needs_stage4
def test_reloaded_models_reproduce_assignments(stage4_rerun, saved) -> None:
    out = stage4_rerun["out"]
    _check_reloaded(out["X"], out["Z"], saved["clusters"], reference=XP.is_reference_environment())


@needs_stage4
@pytest.mark.parametrize("reference", [True, False], ids=["reference", "non_reference"])
def test_reload_check_both_comparison_paths(stage4_rerun, saved, reload_baseline, reference) -> None:
    """DEC-47: both comparison paths run on every machine, with no skip. On the controlled,
    locally computed baseline both paths must pass everywhere. The rerun projection and the
    saved assignments are compared on the path that applies here (strict only on the reference
    environment, where the controlled baseline must also equal them exactly)."""
    X = stage4_rerun["out"]["X"]
    _check_reloaded(X, reload_baseline["Z"], reload_baseline["clusters"], reference=reference)
    if reference and XP.is_reference_environment():
        _check_reloaded(X, stage4_rerun["out"]["Z"], saved["clusters"], reference=True)
        np.testing.assert_array_equal(reload_baseline["Z"], stage4_rerun["out"]["Z"])
        assert reload_baseline["clusters"].equals(saved["clusters"])
    elif not reference:
        _check_reloaded(X, stage4_rerun["out"]["Z"], saved["clusters"], reference=False)


@pytest.fixture(scope="module")
def reload_baseline(stage4_rerun, saved) -> dict:
    """Controlled input (DEC-47): the saved PCA applied on THIS machine to the freshly computed
    fit embeddings (the computation ``_check_reloaded`` repeats), and the saved assignments
    table with every run's assignments replaced by the saved models' assignments of that
    projection. ``_check_reloaded`` must accept it on both paths on every platform, so each
    negative check below fails only because of its own controlled mutation, never because of
    floating-point differences between platforms."""
    pca = joblib.load(CLUSTER_DIR / T.PCA_FILE)
    with M.single_threaded():
        Z = pca.transform(stage4_rerun["out"]["X"])
    clusters = saved["clusters"].copy(deep=True)
    for m in METHODS:
        for k in KS:
            for s in SEEDS:
                rid = M.cluster_run_id(m, k, s)
                model = joblib.load(CLUSTER_DIR / f"{rid}.joblib")
                clusters.loc[clusters["run_id"] == rid, "cluster_id"] = M.cluster_assignments(m, model, Z)["labels"]
    return {"Z": Z, "clusters": clusters}


@needs_stage4
@pytest.mark.parametrize("reference", [True, False], ids=["reference", "non_reference"])
def test_reload_check_detects_projection_errors(stage4_rerun, reload_baseline, reference) -> None:
    """Numerical negative check on the controlled baseline (accepted first on both paths): a
    projection error above the tolerance (1e-4 > 1e-5) is detected on both paths; noise below
    the tolerance (1e-7) is rejected on the strict path and accepted on the tolerant one."""
    X, Z, c = stage4_rerun["out"]["X"], reload_baseline["Z"], reload_baseline["clusters"]
    _check_reloaded(X, Z, c, reference=reference)  # the unmutated baseline passes
    Z_bad = Z.copy()
    Z_bad[0, 0] += 1e-4
    with pytest.raises(AssertionError, match="PCA projection"):
        _check_reloaded(X, Z_bad, c, reference=reference)
    noisy = Z + 1e-7  # every element
    if reference:
        with pytest.raises(AssertionError, match="PCA projection"):
            _check_reloaded(X, noisy, c, reference=True)
    else:
        _check_reloaded(X, noisy, c, reference=False)


@needs_stage4
@pytest.mark.parametrize("reference", [True, False], ids=["reference", "non_reference"])
def test_reload_check_detects_assignment_errors(stage4_rerun, reload_baseline, reference) -> None:
    """Discrete negative check on the controlled baseline (accepted first on both paths): one
    changed assignment is detected on both paths, by the assignment comparison of that run."""
    X, Z = stage4_rerun["out"]["X"], reload_baseline["Z"]
    _check_reloaded(X, Z, reload_baseline["clusters"], reference=reference)  # the unmutated baseline passes
    c = reload_baseline["clusters"].copy(deep=True)
    i = c.index[c["run_id"] == M.cluster_run_id("gaussian_mixture", 12, 2)][3]
    c.loc[i, "cluster_id"] = (int(c.loc[i, "cluster_id"]) + 1) % 12
    with pytest.raises(AssertionError, match="assignments gaussian_mixture_k12_s2"):
        _check_reloaded(X, Z, c, reference=reference)


@needs_stage4
def test_stage4_rerun_reproduces_saved_outputs(stage4_rerun, saved) -> None:
    root = stage4_rerun["root"]
    same_env = saved["registry"]["library_versions"] == T.library_versions() and \
        saved["registry"]["platform"] == f"{platform.system()} {platform.machine()}"
    fresh = pd.read_csv(root / "results" / T.CLUSTERS_FILE)
    assert fresh["cluster_id"].equals(saved["clusters"]["cluster_id"])
    if same_env:  # reference platform: byte-identical outputs, models and config
        for name in T.STAGE4_OUTPUT_FILES:
            assert (root / "results" / name).read_bytes() == (RESULTS / name).read_bytes(), name
        for p in CLUSTER_DIR.iterdir():
            assert (root / "models" / T.CLUSTER_DIR / p.name).read_bytes() == p.read_bytes(), p.name
        assert (root / "config.json").read_text(encoding="utf-8") == nonfrozen_config_text(CONFIG)
    for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):  # Stage 2 inputs untouched
        assert (root / "models" / name).read_bytes() == (MODELS / name).read_bytes()


@needs_stage4
def test_canonical_rerun_with_changed_default_writes_nothing(tmp_path) -> None:
    """Stage 4 final-audit defect: the rerun guard must run before any file is written,
    so a canonical rerun that would change the recorded default leaves every file intact."""
    root = tmp_path / "proj"
    (root / "data" / "processed").mkdir(parents=True)
    (root / "results").mkdir()
    for rel in ("data/intents.json", "data/processed/fit.csv", "data/processed/split_manifest.json", "config.json"):
        (root / rel).write_bytes((ROOT / rel).read_bytes())
    (root / "config.json").write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")  # non-frozen copy: the rerun guard is tested here
    (root / "models" / T.CLUSTER_DIR).mkdir(parents=True)
    for name in (*T.ARTIFACT_FILES.values(), T.REGISTRY_FILE):
        (root / "models" / name).write_bytes((MODELS / name).read_bytes())
    for p in CLUSTER_DIR.iterdir():
        (root / "models" / T.CLUSTER_DIR / p.name).write_bytes(p.read_bytes())
    for name in T.STAGE4_OUTPUT_FILES:
        (root / "results" / name).write_bytes((RESULTS / name).read_bytes())
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in sorted(root.rglob("*")) if p.is_file()}
    with pytest.raises(T.OverwriteError, match="rerun would change"):
        T.run_stage4(root / "config.json", root=root, default=("kmeans", 18), verbose=False)
    after = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in sorted(root.rglob("*")) if p.is_file()}
    assert after == before  # nothing rewritten, nothing created
