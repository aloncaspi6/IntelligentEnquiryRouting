"""G-FREEZE checks: freeze record and manifest (hash verification, tampering), refusal of
overwrites after the freeze, the frozen official test evaluation (artifact schemas, counts,
consistency, reproducibility), SW-02 (changing test labels changes nothing that is frozen)
and the documentation-only clustering wording update (DEC-38).

Needs the frozen state (``python train_evaluate.py --config config.json --stage freeze``
then ``--stage test``); the isolated evaluation checks also need the raw BANKING77 files
and the pinned MiniLM revision.
"""

from __future__ import annotations

import builtins
import hashlib
import io
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import crossplatform as XP
import data as D
import models as M
import train_evaluate as T
from conftest import nonfrozen_config_text

ROOT = D.REPO_ROOT
CONFIG = ROOT / "config.json"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
MODELS = ROOT / "models"
ORDER = json.loads((ROOT / "data" / "intents.json").read_text(encoding="utf-8"))["category_order"]
DEV = {"fit", "selection", "calibration"}
N_TEST = 480

FROZEN = T.FREEZE_KEY in D.load_config(CONFIG)["determined"]
TESTED = FROZEN and (PROCESSED / T.TEST_FILE).exists()
RAW = (ROOT / "data" / "raw" / "test.csv").exists()
needs_freeze = pytest.mark.skipif(not FROZEN, reason="run `python train_evaluate.py --stage freeze` first")
needs_test = pytest.mark.skipif(not TESTED, reason="run `python train_evaluate.py --stage test` first")
needs_raw = pytest.mark.skipif(not RAW, reason="raw BANKING77 files needed (`python data.py download`)")


def _manifest() -> dict:
    return json.loads((ROOT / D.load_config(CONFIG)["determined"][T.FREEZE_KEY]["manifest"]).read_text(encoding="utf-8"))


def _copy_frozen_project(dst: Path, with_test_outputs: bool = True, with_raw: bool = False) -> Path:
    """Temporary copy of the frozen project: config, manifest, every frozen file and the
    development results (optionally truncated to the frozen development prefix)."""
    m = _manifest()
    rels = {"config.json", D.load_config(CONFIG)["determined"][T.FREEZE_KEY]["manifest"], *m["files"]}
    for rel in rels:
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        (dst / rel).write_bytes((ROOT / rel).read_bytes())
    for rel, info in m["development_result_prefixes"].items():
        data = (ROOT / rel).read_bytes()
        (dst / rel).write_bytes(data if with_test_outputs else data[: info["bytes"]])
    if with_test_outputs:
        for rel in (f"data/processed/{T.TEST_FILE}", f"data/processed/{T.TEST_MANIFEST_FILE}",
                    *(f"results/{n}" for n in T.TEST_OUTPUT_RESULT_FILES)):
            (dst / rel).write_bytes((ROOT / rel).read_bytes())
    if with_raw:
        shutil.copytree(ROOT / "data" / "raw", dst / "data" / "raw")
    return dst


# ===================================================================== freeze record and manifest
@needs_freeze
def test_freeze_record_manifest_and_decisions_verify() -> None:
    cfg = D.load_config(CONFIG)
    rec = cfg["determined"][T.FREEZE_KEY]
    m = T.verify_freeze(CONFIG)
    assert rec["manifest"] == "models/freeze_manifest.json" and rec["hashed_payload"] == T.FREEZE_PAYLOAD_DEFINITION
    assert rec["manifest_sha256"] == hashlib.sha256((ROOT / rec["manifest"]).read_bytes()).hexdigest()
    assert rec["config_payload_sha256"] == m["config_payload"]["sha256"] == T.config_payload_sha256(cfg)
    assert rec["inputs_sha256"] == "b9856a9a9fec45d3271860926e26cea420ae919e8a439dda8b6953f6264154a3"
    assert sorted(m["files"]) == T.frozen_files(cfg, ROOT) and len(m["files"]) == 45
    assert set(m["development_result_prefixes"]) == {f"results/{n}" for n in T.DEV_RESULT_FILES}
    assert {k: v["rows"] for k, v in m["development_result_prefixes"].items()} == {
        "results/metrics.csv": 1884, "results/predictions.csv": 6120, "results/calibration.csv": 78}
    d = m["decisions"]
    assert d["category_order"] == ORDER and d["split"]["seed"] == 42
    assert d["selected_C"] == {"tfidf": 10, "minilm": 10}
    assert d["route_classifier"] == {"method": "minilm", "base_model_id": "minilm_lr_C10",
                                     "route_model_id": "route_minilm_lr_C10_T0.7652", "temperature": 0.7651891597215025}
    assert d["review_rule"] == {"type": "threshold", "threshold": 0.7, "min_accepted": 20, "max_error": 0.05}
    assert (d["clustering"]["default"]["method"], d["clustering"]["default"]["k"], d["clustering"]["default"]["seed"]) == ("kmeans", 12, 0)
    for f in ("models/minilm_lr.joblib", "models/tfidf_lr.joblib", "models/baseline_freq.joblib", "models/route_classifier.json",
              "models/clustering/pca.joblib", "models/clustering/kmeans_k12_s0.joblib", "data/processed/fit.csv"):
        assert f in m["files"]


def test_payload_hash_excludes_only_the_freeze_key() -> None:
    cfg = {"inputs": {"a": 1}, "determined": {"_note": "n", "calibration": {"temperature": 0.7651891597215025}}}
    h = T.config_payload_sha256(cfg)
    assert T.config_payload_sha256({**cfg, "determined": {**cfg["determined"], T.FREEZE_KEY: {"x": 1}}}) == h
    assert T.config_payload_sha256({**cfg, "determined": {**cfg["determined"], "calibration": {"temperature": 0.77}}}) != h
    assert T.config_payload_sha256({**cfg, "inputs": {"a": 2}}) != h


@needs_freeze
@pytest.mark.parametrize("tamper, message", [
    ("temperature", "frozen payload"), ("threshold", "frozen payload"), ("inputs", "inputs changed"),
    ("model", "minilm_lr.joblib changed"), ("clustering", "kmeans_k12_s0.joblib changed"),
    ("dev_row", "development rows changed"), ("manifest", "manifest"), ("no_freeze", "no G-FREEZE record"),
])
def test_tampering_is_detected(tmp_path, tamper, message) -> None:
    root = _copy_frozen_project(tmp_path / "proj")
    T.verify_freeze(root / "config.json", root)
    cfgp = root / "config.json"
    text = cfgp.read_text(encoding="utf-8")
    if tamper == "temperature":
        cfgp.write_text(text.replace("0.7651891597215025", "0.7651891597215026"), encoding="utf-8")
    elif tamper == "threshold":
        cfgp.write_text(text.replace('"threshold": 0.7,', '"threshold": 0.8,', 1), encoding="utf-8")
    elif tamper == "inputs":
        cfgp.write_text(text.replace('"reliability_bins": 10', '"reliability_bins": 11'), encoding="utf-8")
    elif tamper in ("model", "clustering"):
        p = root / ("models/minilm_lr.joblib" if tamper == "model" else "models/clustering/kmeans_k12_s0.joblib")
        b = bytearray(p.read_bytes())
        b[-10] ^= 1
        p.write_bytes(bytes(b))
    elif tamper == "dev_row":
        p = root / "results/metrics.csv"
        b = p.read_bytes()
        i = b.index(b"baseline_freq")  # first data row: a development row
        assert i < _manifest()["development_result_prefixes"]["results/metrics.csv"]["bytes"]
        p.write_bytes(b[:i] + b"baseline_freX" + b[i + len(b"baseline_freq"):])
    elif tamper == "manifest":
        p = root / "models/freeze_manifest.json"
        p.write_text(p.read_text(encoding="utf-8").replace('"schema": 1', '"schema": 2'), encoding="utf-8")
    elif tamper == "no_freeze":
        cfgp.write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")
    with pytest.raises(T.FreezeError, match=message):
        T.verify_freeze(cfgp, root)


@needs_freeze
def test_frozen_state_refuses_overwrites_and_refreezing(tmp_path) -> None:
    cfg = D.load_config(CONFIG)
    with pytest.raises(T.FreezeError, match="already recorded"):
        T.run_freeze(CONFIG)
    root = _copy_frozen_project(tmp_path / "proj")
    before = (root / "config.json").read_bytes()
    with pytest.raises(T.OverwriteError, match="frozen"):
        T.write_determined(root / "config.json", {"_note": "attempted change"})
    assert (root / "config.json").read_bytes() == before
    for check in (lambda: T.check_stage2_writable(CONFIG, cfg, ROOT, MODELS, RESULTS, True),
                  lambda: T.check_stage3_writable(CONFIG, cfg, ROOT, RESULTS, MODELS, True),
                  lambda: T.check_stage4_writable(CONFIG, cfg, ROOT, RESULTS, MODELS / T.CLUSTER_DIR, True),
                  lambda: T.run_stage2(root / "config.json", root=root, verbose=False),
                  lambda: T.run_stage3(root / "config.json", root=root, verbose=False),
                  lambda: T.run_stage4(root / "config.json", root=root, verbose=False)):
        with pytest.raises(T.OverwriteError, match="G-FREEZE"):
            check()
    T.verify_freeze(root / "config.json", root)  # refusals wrote nothing


def test_cli_all_runs_only_verification_after_freeze(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(T, "D", T.D)
    monkeypatch.setattr(T.D, "load_config", lambda p: {"determined": {T.FREEZE_KEY: {}}})
    for name in ("run_stage2", "run_stage3", "run_stage4", "run_freeze", "run_test_evaluation"):
        monkeypatch.setattr(T, name, lambda *a, _n=name, **k: calls.append(_n))
    monkeypatch.setattr(T, "verify_frozen_reproducibility", lambda *a, **k: calls.append("verify"))
    T.main(["--config", "config.json"])
    assert calls == ["verify"]  # no training or decision step runs after G-FREEZE


# ===================================================================== official test artifacts
@needs_test
def test_official_test_subset_and_audit() -> None:
    test = D.read_processed_csv(PROCESSED / T.TEST_FILE)
    man = json.loads((PROCESSED / T.TEST_MANIFEST_FILE).read_text(encoding="utf-8"))
    assert len(test) == N_TEST == man["n_test"] and man["n_raw_rows"] == 3080 and man["label_override"] is False
    assert list(test.columns) == ["source_id", "source_file", "source_row", "category", "text", "subset"]
    assert test["source_id"].is_unique and test["source_id"].str.startswith("test-").all() and (test["subset"] == "test").all()
    assert test["category"].value_counts().reindex(ORDER).tolist() == [man["per_category"][c] for c in ORDER]
    assert man["test_csv_sha256"] == hashlib.sha256((PROCESSED / T.TEST_FILE).read_bytes()).hexdigest()
    assert man["freeze_manifest_sha256"] == D.load_config(CONFIG)["determined"][T.FREEZE_KEY]["manifest_sha256"]
    if RAW:  # texts and labels are the raw rows, unchanged; exactly the 12-category filter
        raw = D.load_raw_csv(ROOT / "data" / "raw" / "test.csv", "test")
        kept = raw[raw["category"].isin(ORDER)].reset_index(drop=True)
        assert kept[["source_id", "category", "text"]].equals(test[["source_id", "category", "text"]])
    audit = pd.read_csv(RESULTS / T.TEST_AUDIT_FILE, keep_default_na=False)
    s = man["duplicate_audit"]
    assert s["within_test_duplicate_messages"] == int((audit["within_test_group_size"].astype(int) > 1).sum())
    assert s["test_messages_matching_train_csv"] == int((audit["train_matches"].astype(int) > 0).sum())
    assert set(audit["source_id"]) <= set(test["source_id"])


@needs_test
def test_test_rows_schema_counts_and_consistency() -> None:
    met, pred, cal = (pd.read_csv(RESULTS / n) for n in T.DEV_RESULT_FILES)
    test = D.read_processed_csv(PROCESSED / T.TEST_FILE)
    mt, pt, ct = met[met["subset"] == "test"], pred[pred["subset"] == "test"], cal[cal["subset"] == "test"]
    assert len(mt) == 4 * 157 and len(pt) == 4 * N_TEST and len(ct) == 26
    assert mt["independent_held_out"].all() and set(mt["subset_role"]) == {T.TEST_SUBSET_ROLE}
    assert pt["run_id"].nunique() == mt["run_id"].nunique() == ct["run_id"].nunique() == 1
    run_id = pt["run_id"].iloc[0]
    assert run_id.startswith("test-") and run_id == json.loads((PROCESSED / T.TEST_MANIFEST_FILE).read_text(encoding="utf-8"))["run_id"]
    dev_ids = dict(zip(met[met["subset"].isin(DEV)]["model_entry"], met[met["subset"].isin(DEV)]["model_id"]))
    probs_cols = [f"p_{c}" for c in ORDER]
    for entry, g in pt.groupby("model_entry", sort=False):
        assert g["model_id"].iloc[0] == dev_ids[entry]  # same four model IDs as development
        assert g["source_id"].tolist() == test["source_id"].tolist() and g["recorded_category"].tolist() == test["category"].tolist()
        p = g[probs_cols].to_numpy()
        M.check_probabilities(p)
        assert np.array_equal(g["confidence"].to_numpy(), p.max(axis=1))
        assert (g["predicted_category"].to_numpy() == np.array(ORDER)[p.argmax(axis=1)]).all()
        s = mt[mt["model_entry"] == entry]
        summ = s[s["row_type"] == "summary"].iloc[0]
        cm = s[s["row_type"] == "confusion"]["count"].to_numpy().reshape(12, 12)
        assert cm.sum() == N_TEST and np.trace(cm) == summ["n_correct"] == int(g["correct"].sum())
        sc = T.classification_scores(M.encode_labels(g["recorded_category"], ORDER), M.encode_labels(g["predicted_category"], ORDER))
        np.testing.assert_array_equal(cm, sc["confusion"])
        assert summ["macro_f1"] == pytest.approx(sc["macro_f1"], abs=1e-15)
    enc, rte = pt[pt["model_entry"] == "encoder"], pt[pt["model_entry"] == "route"]
    assert (enc["predicted_category"].to_numpy() == rte["predicted_category"].to_numpy()).all()  # T keeps classes
    assert (rte["review_status"].to_numpy() == M.apply_review_rule(rte["confidence"].to_numpy(), {"type": "threshold", "threshold": 0.7})).all()
    for v in ("original", "adjusted"):
        b = ct[(ct["probability_version"] == v) & (ct["row_type"] == "bin")]
        assert b["bin_index"].tolist() == list(range(10)) and b["count"].sum() == N_TEST
        assert b.loc[b["count"] == 0, ["mean_confidence", "fraction_correct"]].isna().all().all()
    thr = ct[ct["row_type"] == "threshold"]
    assert thr["threshold"].tolist() == [0.5, 0.6, 0.7, 0.8, 0.9] and thr["qualifies"].isna().all()  # no re-selection on test
    assert (thr["saved_rule"] == (thr["threshold"] == 0.7)).all()


@needs_test
def test_review_outcomes_bootstrap_and_mistakes() -> None:
    rv = pd.read_csv(RESULTS / T.REVIEW_OUTCOMES_FILE)
    assert rv["subset"].tolist() == ["fit", "selection", "calibration", "test"] and (rv["threshold"] == 0.7).all()
    cal = rv[rv["subset"] == "calibration"].iloc[0]
    assert (cal["n"], cal["n_auto_routed"], cal["n_wrong_auto"], cal["n_review_required"]) == (229, 211, 8, 18)
    pred = pd.read_csv(RESULTS / T.PREDICTIONS_FILE)
    rte = pred[(pred["subset"] == "test") & (pred["model_entry"] == "route")]
    acc, cor = (rte["review_status"] == "automatic_route").to_numpy(), rte["correct"].to_numpy(bool)
    t = rv[rv["subset"] == "test"].iloc[0]
    assert (t["n"], t["n_auto_routed"], t["n_wrong_auto"], t["n_correct_auto"], t["n_mistakes_caught_by_review"],
            t["n_correct_sent_to_review"]) == (N_TEST, acc.sum(), (acc & ~cor).sum(), (acc & cor).sum(), (~acc & ~cor).sum(), (~acc & cor).sum())
    assert t["error_auto"] == pytest.approx((acc & ~cor).sum() / acc.sum(), abs=1e-15)
    assert bool(t["error_auto_le_max_error"]) == ((acc & ~cor).sum() / acc.sum() <= 0.05)
    b = pd.read_csv(RESULTS / T.BOOTSTRAP_FILE).iloc[0]
    res = pd.read_csv(RESULTS / T.BOOTSTRAP_RESAMPLES_FILE)
    assert (b["model_id_tfidf"], b["C_tfidf"], b["model_id_encoder"], b["C_encoder"]) == ("tfidf_lr_C10", 10, "minilm_lr_C10", 10)
    assert (b["n"], b["resamples"], b["seed"], b["percentile_lower"], b["percentile_upper"]) == (N_TEST, 1000, 42, 2.5, 97.5)
    assert b["sign_convention"] == "TF-IDF loss minus encoder loss" and "original" in b["probabilities"]
    y = M.encode_labels(rte["recorded_category"], ORDER)
    pcols = [f"p_{c}" for c in ORDER]
    la = -np.log(pred[(pred["subset"] == "test") & (pred["model_entry"] == "tfidf")][pcols].to_numpy()[np.arange(N_TEST), y])
    lb = -np.log(pred[(pred["subset"] == "test") & (pred["model_entry"] == "encoder")][pcols].to_numpy()[np.arange(N_TEST), y])
    assert b["delta"] == pytest.approx((la - lb).mean(), abs=1e-12) and b["mean_loss_tfidf"] == pytest.approx(la.mean(), abs=1e-12)
    idx = np.random.default_rng(42).integers(0, N_TEST, size=(1000, N_TEST))
    np.testing.assert_allclose(res["mean_difference"], (la - lb)[idx].mean(axis=1), rtol=0, atol=1e-12)
    assert b["interval_lower"] == pytest.approx(np.percentile(res["mean_difference"], 2.5), abs=1e-15)
    assert b["interval_upper"] == pytest.approx(np.percentile(res["mean_difference"], 97.5), abs=1e-15)
    assert b["direction"] == T.bootstrap_direction(b["interval_lower"], b["interval_upper"])
    mk = pd.read_csv(RESULTS / T.TEST_MISTAKES_FILE)
    wrong = rte[~rte["correct"]]
    assert len(mk) == min(10, len(wrong)) and mk["rank"].tolist() == list(range(1, len(mk) + 1))
    assert (mk["recorded_category"] != mk["predicted_category"]).all() and (mk["model_id"] == "route_minilm_lr_C10_T0.7652").all()
    expected = wrong.sort_values(["confidence", "source_id"], ascending=[False, True], kind="mergesort").head(10)
    assert mk["source_id"].tolist() == expected["source_id"].tolist()
    test = D.read_processed_csv(PROCESSED / T.TEST_FILE).set_index("source_id")
    assert (mk["text"].to_numpy() == test.loc[mk["source_id"], "text"].to_numpy()).all()


# ===================================================================== evaluation reruns (isolated)
@pytest.fixture(scope="module")
def unpermuted_run(tmp_path_factory):
    """The frozen official evaluation rerun on THIS machine in an isolated copy without test
    outputs (the genuine test subset, prepared from the raw file). It is the same-machine
    baseline for the SW-02 label check and, outside the reference environment, the rerun
    compared with the saved outputs within the DEC-33 tolerances (DEC-47)."""
    if not (TESTED and RAW):
        pytest.skip("needs the frozen state, test outputs and raw files")
    root = _copy_frozen_project(tmp_path_factory.mktemp("rerun") / "proj", with_test_outputs=False, with_raw=True)
    out = T.run_test_evaluation(root / "config.json", root=root, verbose=False)
    assert out["status"] == "written"
    return {"root": root, "out": out}


TEST_OUTPUTS = (f"data/processed/{T.TEST_FILE}", f"data/processed/{T.TEST_MANIFEST_FILE}",
                *(f"results/{n}" for n in T.TEST_OUTPUT_RESULT_FILES))
STRUCTURAL_OUTPUTS = {f"data/processed/{T.TEST_FILE}", f"data/processed/{T.TEST_MANIFEST_FILE}",
                      f"results/{T.TEST_AUDIT_FILE}"}  # no model output: byte-identical on every platform


@pytest.fixture(scope="module")
def repeat_run(tmp_path_factory):
    """A second, independent rerun of the frozen official evaluation on THIS machine (DEC-47).
    It is the controlled input for the strict comparison path on every platform: two runs on
    the same machine must be byte-identical, without asserting that the saved outputs
    reproduce bit-for-bit outside the reference environment."""
    if not (TESTED and RAW):
        pytest.skip("needs the frozen state, test outputs and raw files")
    root = _copy_frozen_project(tmp_path_factory.mktemp("repeat") / "proj", with_test_outputs=False, with_raw=True)
    out = T.run_test_evaluation(root / "config.json", root=root, verbose=False)
    assert out["status"] == "written"
    return {"root": root, "out": out}


def _compare_test_outputs(root: Path, reference: bool, expected_root: Path = ROOT) -> None:
    """Official test outputs of a rerun in ``root`` against those in ``expected_root`` (by
    default the saved ones; DEC-24/DEC-47). Reference: every file and every appended
    development-file row byte-identical. Elsewhere: the structural files byte-identical; result
    CSVs with exact discrete columns and float columns within the DEC-33 tolerances."""
    for rel in TEST_OUTPUTS:
        a, b = (root / rel).read_bytes(), (expected_root / rel).read_bytes()
        if rel in STRUCTURAL_OUTPUTS:
            assert a == b, f"{rel}: not byte-identical"
        else:
            XP.assert_csv(a, b, reference=reference, what=rel)
    for rel, info in _manifest()["development_result_prefixes"].items():
        a, b = (root / rel).read_bytes(), (expected_root / rel).read_bytes()
        assert a[: info["bytes"]] == b[: info["bytes"]], f"{rel}: frozen development prefix changed"
        assert a[: info["bytes"]] == (ROOT / rel).read_bytes()[: info["bytes"]], f"{rel}: frozen development prefix changed"
        header = b.split(b"\n", 1)[0] + b"\n"
        XP.assert_csv_rows(a[info["bytes"]:], b[info["bytes"]:], header, reference=reference, what=f"{rel} (test rows)")


@needs_test
@needs_raw
def test_verify_mode_reproduces_without_writing(unpermuted_run) -> None:
    """DEC-24 reproduction. Reference environment: the production verify mode reproduces every
    output byte-for-byte without writing (unchanged strict check). Elsewhere (DEC-47): the
    canonical files are only read, and the same-machine isolated rerun matches the saved outputs
    within the documented tolerances (production verify mode stays byte-exact)."""
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in sorted(RESULTS.glob("*.csv")) + sorted(PROCESSED.glob("test*"))}
    if XP.is_reference_environment():
        out = T.run_test_evaluation(CONFIG, mode="verify", verbose=False)
        assert out["status"] == "reproduced"
    else:
        _compare_test_outputs(unpermuted_run["root"], reference=False)
    after = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before}
    assert after == before


@needs_test
@needs_raw
@pytest.mark.parametrize("reference", [True, False], ids=["reference", "non_reference"])
def test_test_output_comparison_both_paths(unpermuted_run, repeat_run, reference) -> None:
    """DEC-47: both comparison paths run on every machine, with no skip. Controlled input: two
    independent reruns on THIS machine, which both paths must accept everywhere. The saved
    outputs are compared on the path that applies here (strict only on the reference
    environment)."""
    _compare_test_outputs(repeat_run["root"], reference=reference, expected_root=unpermuted_run["root"])
    if reference and XP.is_reference_environment():
        _compare_test_outputs(unpermuted_run["root"], reference=True)
    elif not reference:
        _compare_test_outputs(unpermuted_run["root"], reference=False)


def _mutate_csv(data: bytes, column: str, row: int, fn) -> bytes:
    df = pd.read_csv(io.BytesIO(data))
    df.loc[row, column] = fn(df.loc[row, column])
    return df.to_csv(index=False, lineterminator="\n").encode("utf-8")


@needs_test
@pytest.mark.parametrize("reference", [True, False], ids=["reference", "non_reference"])
def test_test_output_comparison_detects_errors(reference) -> None:
    """Negative checks on the saved outputs: probability / loss errors above the tolerance, a
    changed predicted category, review status, rank and count are detected on both paths;
    noise below the tolerance is accepted only on the non-reference path."""
    pred = (RESULTS / T.PREDICTIONS_FILE).read_bytes()
    canon = XP.assert_csv  # (actual, expected, reference=, what=)
    cases = [
        (pred, "p_card_arrival", 0, lambda v: v + 1e-3, "probability +1e-3"),
        (pred, "confidence", 0, lambda v: v - 1e-4, "confidence -1e-4"),
        (pred, "predicted_category", 0, lambda v: "pin_blocked" if v != "pin_blocked" else "change_pin", "predicted category"),
        (pred, "review_status", 0, lambda v: "review_required" if v != "review_required" else "automatic_route", "review status"),
        ((RESULTS / T.BOOTSTRAP_FILE).read_bytes(), "delta", 0, lambda v: v + 1e-5, "bootstrap delta +1e-5"),
        ((RESULTS / T.REVIEW_OUTCOMES_FILE).read_bytes(), "n_review_required", 0, lambda v: v + 1, "review count"),
        ((RESULTS / T.TEST_MISTAKES_FILE).read_bytes(), "rank", 0, lambda v: v + 1, "mistake rank"),
    ]
    for data, col, row, fn, label in cases:
        canon(data, data, reference=reference, what=label)  # the unmutated input passes on both paths
        bad = _mutate_csv(data, col, row, fn)
        with pytest.raises(AssertionError):
            canon(bad, data, reference=reference, what=label)
    # sub-tolerance noise: accepted outside the reference environment, rejected on it
    noisy = _mutate_csv(pred, "p_card_arrival", 0, lambda v: v + 1e-9)
    same = _mutate_csv(pred, "p_card_arrival", 0, lambda v: v)
    if reference:
        with pytest.raises(AssertionError):
            canon(noisy, same, reference=True, what="sub-tolerance noise")
    else:
        canon(noisy, same, reference=False, what="sub-tolerance noise")


@needs_test
@needs_raw
def test_mismatch_is_reported_not_overwritten(tmp_path) -> None:
    root = _copy_frozen_project(tmp_path / "proj", with_test_outputs=True, with_raw=True)
    p = root / "results" / T.BOOTSTRAP_FILE
    tampered = p.read_bytes().replace(b",42,", b",43,", 1)
    p.write_bytes(tampered)
    with pytest.raises(T.ReproducibilityError, match="bootstrap.csv"):
        T.run_test_evaluation(root / "config.json", root=root, verbose=False)
    assert p.read_bytes() == tampered  # reported, not silently overwritten


@needs_freeze
@needs_raw
def test_test_content_is_not_opened_without_a_valid_freeze(tmp_path, monkeypatch) -> None:
    root = _copy_frozen_project(tmp_path / "proj", with_test_outputs=False, with_raw=True)
    (root / "config.json").write_text(nonfrozen_config_text(CONFIG), encoding="utf-8")
    opened = []
    real_open = builtins.open
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: (opened.append(str(f)), real_open(f, *a, **k))[1])
    monkeypatch.setattr(io, "open", builtins.open)
    with pytest.raises(T.FreezeError, match="no G-FREEZE record"):
        T.run_test_evaluation(root / "config.json", root=root, verbose=False)
    assert not any(Path(f).name == "test.csv" for f in opened)
    assert not (root / "data" / "processed" / T.TEST_FILE).exists()


@pytest.fixture(scope="module")
def permuted_label_run(tmp_path_factory):
    """SW-02: the frozen evaluation on an isolated copy whose official test labels are
    permuted. Everything frozen must be unaffected; only label-dependent scores change."""
    if not (TESTED and RAW):
        pytest.skip("needs the frozen state, test outputs and raw files")
    root = _copy_frozen_project(tmp_path_factory.mktemp("sw02") / "proj", with_test_outputs=False, with_raw=True)
    snapshot = {rel: (root / rel).read_bytes() for rel in ["config.json", *_manifest()["files"]]}
    test = D.read_processed_csv(PROCESSED / T.TEST_FILE)
    permuted = test.copy()
    permuted["category"] = np.random.default_rng(7).permutation(test["category"].to_numpy())
    out = T.run_test_evaluation(root / "config.json", root=root, test_frame=permuted, verbose=False)
    return {"root": root, "out": out, "snapshot": snapshot, "permuted": permuted}


@needs_test
@needs_raw
def test_changing_test_labels_changes_no_frozen_artifact_or_decision(permuted_label_run) -> None:
    root, out = permuted_label_run["root"], permuted_label_run["out"]
    assert out["status"] == "written" and out["test_manifest"]["label_override"] is True
    T.verify_freeze(root / "config.json", root)  # categories, splits, models, C, Route, T, rule, clustering, dev results
    for rel, data in permuted_label_run["snapshot"].items():
        assert (root / rel).read_bytes() == data, rel
    m = _manifest()
    for rel, info in m["development_result_prefixes"].items():  # development results unchanged
        assert (root / rel).read_bytes()[: info["bytes"]] == (ROOT / rel).read_bytes()[: info["bytes"]]
    cfg = D.load_config(root / "config.json")["determined"]
    assert cfg["calibration"]["temperature"] == 0.7651891597215025 and cfg["calibration"]["review_rule"]["threshold"] == 0.7
    assert cfg["clustering"]["default"]["run_id"] == "kmeans_k12_s0" and cfg["classification"]["selected_C"] == {"tfidf": 10, "minilm": 10}


@needs_test
@needs_raw
def test_changing_test_labels_leaves_predictions_identical(permuted_label_run, unpermuted_run) -> None:
    """SW-02 / AC-07 (DEC-47): both runs are made on THIS machine, one with the genuine and
    one with permuted official test labels, so the predictions must be exactly identical on
    every platform. On the reference environment they must also equal the saved predictions."""
    root = permuted_label_run["root"]
    unpermuted_root = unpermuted_run["root"]
    cols = ["model_id", "source_id", "predicted_category", "confidence", "review_status", *[f"p_{c}" for c in ORDER]]

    def _test_rows(path: Path) -> pd.DataFrame:
        df = pd.read_csv(path)
        return df[df["subset"] == "test"].reset_index(drop=True)

    a = _test_rows(root / "results" / T.PREDICTIONS_FILE)
    b = _test_rows(unpermuted_root / "results" / T.PREDICTIONS_FILE)
    assert len(a) == N_TEST * 4 and a[cols].equals(b[cols])  # same machine: exactly identical
    assert not a["recorded_category"].equals(b["recorded_category"])  # the labels did change
    sa = permuted_label_run["out"]["scores"]["route"]["accuracy"]
    sb = unpermuted_run["out"]["scores"]["route"]["accuracy"]
    assert sa != sb  # only label-dependent scores change
    if XP.is_reference_environment():  # reference: also identical to the saved predictions (unchanged strict check)
        assert a[cols].equals(_test_rows(RESULTS / T.PREDICTIONS_FILE)[cols])


# ===================================================================== documentation-only wording update
@needs_freeze
def test_clustering_wording_update_is_documentation_only(tmp_path) -> None:
    """Rebuild the pre-freeze wording on a non-frozen copy and apply the update: only the
    two approval texts in config.json and the registry justification change, and they end
    up byte-identical to the canonical files."""
    cfgp = tmp_path / "config.json"
    cdir = tmp_path / "models" / T.CLUSTER_DIR
    cdir.mkdir(parents=True)
    text = nonfrozen_config_text(CONFIG)
    pending = text.replace(T.STAGE4_APPROVED_STATUS, T.STAGE4_PENDING_STATUS).replace(
        T.STAGE4_APPROVED_JUSTIFICATION_PHRASE, T.STAGE4_PENDING_JUSTIFICATION_PHRASE)
    cfgp.write_text(pending, encoding="utf-8")
    reg = (MODELS / T.CLUSTER_DIR / T.CLUSTER_REGISTRY_FILE).read_text(encoding="utf-8")
    (cdir / T.CLUSTER_REGISTRY_FILE).write_text(reg.replace(T.STAGE4_APPROVED_JUSTIFICATION_PHRASE, T.STAGE4_PENDING_JUSTIFICATION_PHRASE), encoding="utf-8")
    changed = T._apply_clustering_approval_wording(cfgp, D.load_config(cfgp), cdir, tmp_path)
    assert len(changed) == 3
    assert cfgp.read_text(encoding="utf-8") == text
    assert (cdir / T.CLUSTER_REGISTRY_FILE).read_text(encoding="utf-8") == reg
    assert T._apply_clustering_approval_wording(cfgp, D.load_config(cfgp), cdir, tmp_path) == []  # idempotent
    cfg = D.load_config(cfgp)
    cfg["determined"]["clustering"]["default"]["k"] = 18  # any decision change is refused
    with pytest.raises(T.FreezeError):
        T._verify_prefreeze(cfg, ROOT)


# ===================================================================== Stage 6 restriction (DEC-39)
@needs_test
def test_test_derived_artifact_list_is_complete() -> None:
    """Every artifact the official test evaluation writes, plus the raw test file, is on the
    list the Stage 6 data-access layer must refuse; shared result files hold test rows only
    under subset == 'test'."""
    out = T.run_test_evaluation  # outputs are recomputed only in other checks; here the paths are checked
    produced = {f"data/processed/{T.TEST_FILE}", f"data/processed/{T.TEST_MANIFEST_FILE}",
                *(f"results/{n}" for n in T.TEST_OUTPUT_RESULT_FILES)}
    assert callable(out) and produced <= set(T.TEST_DERIVED_FILES) and "data/raw/test.csv" in T.TEST_DERIVED_FILES
    for rel in produced:
        assert (ROOT / rel).exists(), rel
    new_files = {p.relative_to(ROOT).as_posix() for d in (PROCESSED, RESULTS, MODELS) for p in d.rglob("*")
                 if p.is_file() and "test" in p.name and p.suffix != ".py"}
    assert new_files <= set(T.TEST_DERIVED_FILES), new_files - set(T.TEST_DERIVED_FILES)
    for rel in T.TEST_ROWS_IN_SHARED_FILES:
        df = pd.read_csv(ROOT / rel)
        assert "test" in set(df["subset"]) and set(df["subset"]) <= DEV | {"test"}, rel

