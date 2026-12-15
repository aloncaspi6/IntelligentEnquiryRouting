"""Stage 5 checks: the Streamlit application and its data layer.

* Data layer (``app_data``): artifact loading, category order, Route inference agreeing
  with the frozen prediction path and saved predictions, empty input, threshold boundary,
  review-every-enquiry, every model x subset combination, every clustering setting,
  representative joins, empty/small groups, confusion orientation, ten-bin tables,
  undefined values, <= 10 mistakes, export bytes equal displayed tables, fixed bootstrap,
  no official test access from Data overview.
* Application (Streamlit ``AppTest``, automated, in-process): every screen renders without
  exceptions; displayed tables equal the data-layer tables that the downloads export;
  selectors do not change the Route model or the fixed bootstrap; a full walkthrough
  trains nothing and leaves every frozen artifact byte-identical.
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

import app_data as A
import data as D
import models as M
import train_evaluate as T

ROOT = D.REPO_ROOT
ORDER = json.loads((ROOT / "data" / "intents.json").read_text(encoding="utf-8"))["category_order"]
FROZEN = T.FREEZE_KEY in D.load_config(ROOT / "config.json")["determined"]
needs_frozen = pytest.mark.skipif(not (FROZEN and (ROOT / "data/processed/test.csv").exists()),
                                  reason="needs the frozen state and official test results")
KNOWN_TEXT = "I ordered a new card two weeks ago and it still hasn't arrived."


@pytest.fixture(scope="module")
def ctx():
    return A.load_context()


@pytest.fixture(scope="module")
def results():
    return A.load_results()


@pytest.fixture(scope="module")
def clustering():
    return A.load_clustering()


@pytest.fixture(scope="module")
def svc():
    return A.RouteService()


def _roundtrip(df: pd.DataFrame) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(A.to_csv_bytes(df)), keep_default_na=True)


def _assert_export_matches(df: pd.DataFrame) -> None:
    """The download bytes parse back to exactly the displayed table."""
    back = _roundtrip(df)
    assert list(back.columns) == [str(c) for c in df.columns]
    pd.testing.assert_frame_equal(back, df.reset_index(drop=True), check_dtype=False, check_exact=False, rtol=0, atol=0)


# ===================================================================== context and Data overview
def test_context_category_order_names_and_frozen_state(ctx) -> None:
    assert ctx["order"] == ORDER and len(ORDER) == 12
    assert ctx["names"]["card_arrival"] == "Card delivery"
    assert set(ctx["names"]) == set(ORDER)
    ok, msg = A.frozen_state()
    assert ok == FROZEN, msg


def test_data_overview_subsets_counts_and_lengths(ctx) -> None:
    sizes = {"fit": 1071, "selection": 230, "calibration": 229}
    for s, n in sizes.items():
        df = A.load_dev_subset(s)
        assert len(df) == n and set(df["subset"]) == {s}
        counts = A.category_counts(df, ORDER, ctx["names"])
        assert counts["category"].tolist() == ORDER and counts["messages"].sum() == n
        assert counts["messages"].tolist() == df["category"].value_counts().reindex(ORDER).tolist()
    allv = A.load_dev_subset(A.ALL_DEV)
    assert len(allv) == 1530 and allv["source_id"].is_unique and allv["source_id"].str.startswith("train-").all()
    ls = A.length_summary(allv)
    assert ls["unit"].tolist() == ["characters", "words"]
    assert ls.loc[0, "median"] == float(np.median(allv["text"].str.len()))
    assert ls.loc[1, "max"] == float(allv["text"].str.split().str.len().max())
    msgs = A.messages_table(allv, ctx["names"], "card_arrival")
    assert (msgs["category"] == "card_arrival").all() and len(msgs) == 153
    for df in (counts, ls, msgs):
        _assert_export_matches(df)
    dup = A.duplicate_summary()
    assert len(dup["groups"]) == 3 and len(dup["conflicts"]) == 0 and dup["impact"]["n_usable"].sum() == 1530


def test_data_overview_never_opens_official_test(monkeypatch) -> None:
    opened = []
    real_open = builtins.open
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: (opened.append(str(f)), real_open(f, *a, **k))[1])
    monkeypatch.setattr(io, "open", builtins.open)
    for bad in ("test", "official_test", "../raw/test"):
        with pytest.raises(A.AppDataError):
            A.load_dev_subset(bad)
    A.load_dev_subset(A.ALL_DEV)
    assert not any("test" in Path(f).name for f in opened)


# ===================================================================== Route an enquiry
def test_route_service_reads_saved_settings(svc, ctx) -> None:
    cal = ctx["calibration"]
    assert svc.temperature == cal["temperature"] == ctx["route"]["temperature"]
    assert svc.rule == {"type": cal["review_rule"]["type"], "threshold": cal["review_rule"]["threshold"]}
    assert svc.model_id == cal["route_model_id"] and svc.base_model_id == ctx["classification"]["route_classifier"]["base_model_id"]
    assert svc.method == ctx["classification"]["route_classifier"]["method"] and svc.C == ctx["classification"]["route_classifier"]["C"]


def test_known_text_inference_matches_frozen_prediction_path(svc) -> None:
    res = svc.route(KNOWN_TEXT)
    clf = T.load_model(ROOT / "models", svc.method, ORDER)
    ref = M.temperature_softmax(clf.logits([KNOWN_TEXT]), svc.temperature)[0]
    got = np.array([res["probabilities"][c] for c in ORDER])
    np.testing.assert_allclose(got, ref, rtol=0, atol=1e-12)
    assert abs(got.sum() - 1) < 1e-9 and np.all(got >= 0) and list(res["probabilities"]) == ORDER
    assert res["suggested_category"] == ORDER[int(np.argmax(ref))] == "card_arrival"
    assert res["confidence"] == got.max() and [t[0] for t in res["top3"]] == [ORDER[i] for i in np.argsort(-ref)[:3]]
    assert res["status"] == M.apply_review_rule(got.max(), svc.rule)[0]


def test_route_agrees_with_saved_predictions(svc, results) -> None:
    p = results["predictions"]
    saved = p[(p["model_entry"] == "route") & (p["subset"] == "calibration")].head(5)
    for _, row in saved.iterrows():
        res = svc.route(results["texts"][row["source_id"]])
        probs = np.array([res["probabilities"][c] for c in ORDER])
        np.testing.assert_allclose(probs, row[[f"p_{c}" for c in ORDER]].to_numpy(float), rtol=0, atol=1e-5)  # DEC-33 batch tolerance
        assert res["suggested_category"] == row["predicted_category"] and res["status"] == row["review_status"]


@pytest.mark.parametrize("text", ["", "   ", "\n\t ", None])
def test_empty_or_whitespace_enquiry_is_rejected(svc, text) -> None:
    with pytest.raises(A.EmptyEnquiryError):
        svc.route(text)


def test_threshold_boundary_and_review_every_enquiry(ctx) -> None:
    names = ctx["names"]
    p = np.full(12, 0.3 / 11)
    p[0] = 0.7
    assert A.route_decision(p, {"type": "threshold", "threshold": 0.7}, ORDER, names)["status"] == "automatic_route"  # p == t
    q = p.copy()
    q[0], q[1] = np.nextafter(0.7, 0), q[1] + (0.7 - np.nextafter(0.7, 0))
    assert A.route_decision(q, {"type": "threshold", "threshold": 0.7}, ORDER, names)["status"] == "needs_human_review"
    r = A.route_decision(np.eye(12)[3], {"type": "review_every_enquiry", "threshold": None}, ORDER, names)
    assert r["status"] == "needs_human_review" and r["confidence"] == 1.0


def test_review_every_enquiry_configuration_in_isolated_copy(tmp_path) -> None:
    """A copy whose saved rule is review-every-enquiry: Route always needs review."""
    root = tmp_path / "proj"
    for rel in ("config.json", "data/intents.json", "models/route_classifier.json", "models/model_registry.json", "models/minilm_lr.joblib"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, root / rel)
    cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
    cfg["determined"]["calibration"]["review_rule"].update({"type": "review_every_enquiry", "threshold": None})
    (root / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    route = json.loads((root / "models/route_classifier.json").read_text(encoding="utf-8"))
    route["review_rule"].update({"type": "review_every_enquiry", "threshold": None})
    (root / "models/route_classifier.json").write_text(json.dumps(route), encoding="utf-8")
    s = A.RouteService(root)
    res = s.route(KNOWN_TEXT)
    assert res["status"] == "needs_human_review" and res["confidence"] > 0.9 and "Review every enquiry" in s.rule_text()


def test_route_export_contains_text_and_all_fields(svc) -> None:
    res = svc.route(KNOWN_TEXT)
    ex = A.route_export_frame(res, ORDER)
    assert ex.loc[0, "text"] == KNOWN_TEXT and ex.loc[0, "model_id"] == svc.model_id
    assert ex.loc[0, "temperature"] == svc.temperature and ex.loc[0, "threshold"] == svc.rule["threshold"]
    assert [c for c in ex.columns if c.startswith("p_")] == [f"p_{c}" for c in ORDER]
    _assert_export_matches(ex)
    _assert_export_matches(A.probability_table(res, ORDER, svc.names))


# ===================================================================== Explore request groups
@pytest.mark.parametrize("method", ["kmeans", "gaussian_mixture"])
@pytest.mark.parametrize("k", [6, 12, 18])
def test_all_clustering_settings_groups_and_representatives(clustering, ctx, method, k) -> None:
    gl = A.group_list(clustering["groups"], method, k, ctx["names"])
    assert gl["group"].tolist() == list(range(k)) and gl["size"].sum() == 1071
    _assert_export_matches(gl)
    fit = D.read_processed_csv(ROOT / "data/processed/fit.csv").set_index("source_id")
    for g in range(k):
        det = A.group_detail(clustering["groups"], clustering["fit_text"], method, k, g, ORDER, ctx["names"])
        assert det["counts"]["messages"].sum() == det["size"] == gl.loc[g, "size"]
        reps = det["representatives"]
        assert len(reps) == min(5, det["size"]) and reps["rank"].tolist() == list(range(1, len(reps) + 1))
        assert (reps["text"].to_numpy() == fit.loc[reps["source_id"], "text"].to_numpy()).all()  # text/source-ID join
        assert (reps["recorded_category"].to_numpy() == fit.loc[reps["source_id"], "category"].to_numpy()).all()
    vals, obs = A.shuffled_mi(clustering["shuffled"], method, k)
    assert len(vals) == 100 and obs > vals.max()


def test_empty_and_small_groups_are_handled(ctx) -> None:
    """Synthetic saved groups: group 0 empty, group 1 with three members."""
    base = {"method": "kmeans", "k": 2, "seed": 0}
    counts = {f"n_{c}": 0 for c in ORDER}
    rows = [{**base, "row_type": "group", "cluster_id": 0, "size": 0, "empty": True, "top_category": np.nan, "top_category_share": np.nan, **counts},
            {**base, "row_type": "group", "cluster_id": 1, "size": 3, "empty": False, "top_category": "change_pin", "top_category_share": 1.0,
             **{**counts, "n_change_pin": 3}}]
    rows += [{**base, "row_type": "representative", "cluster_id": 1, "rank": i + 1, "source_id": f"train-0000{i}",
              "recorded_category": "change_pin", "distance_to_centre": 0.1 * i} for i in range(3)]
    groups = pd.DataFrame(rows)
    texts = pd.Series({f"train-0000{i}": f"message {i}" for i in range(3)})
    gl = A.group_list(groups, "kmeans", 2, ctx["names"])
    assert gl["empty"].tolist() == [True, False] and gl.loc[0, "largest_recorded_category"].startswith("—")
    e = A.group_detail(groups, texts, "kmeans", 2, 0, ORDER, ctx["names"])
    assert e["empty"] and e["size"] == 0 and e["representatives"].empty
    s = A.group_detail(groups, texts, "kmeans", 2, 1, ORDER, ctx["names"])
    assert len(s["representatives"]) == 3 and s["representatives"]["text"].tolist() == ["message 0", "message 1", "message 2"]
    with pytest.raises(A.AppDataError):
        A.group_list(groups, "kmeans", 6, ctx["names"])


def test_quality_table_six_rows_and_default(clustering, ctx) -> None:
    qt = A.quality_table(clustering["quality"])
    assert len(qt) == 6 and qt["default"].sum() == 1
    d = qt[qt["default"]].iloc[0]
    assert (d["method"], d["k"]) == ("K-means", ctx["clustering"]["default"]["k"])
    _assert_export_matches(qt)


# ===================================================================== Compare models
@needs_frozen
@pytest.mark.parametrize("subset", ["fit", "selection", "calibration", "test"])
@pytest.mark.parametrize("entry", ["baseline", "tfidf", "encoder", "route"])
def test_every_model_and_subset(results, ctx, entry, subset) -> None:
    s = A.score_summary(results["metrics"], entry, subset)
    p = results["predictions"]
    sel = p[(p["model_entry"] == entry) & (p["subset"] == subset)]
    assert s["n"] == len(sel) and s["accuracy"] == pytest.approx(sel["correct"].mean(), abs=1e-15)
    assert s["independent"] == (subset == "test")
    pc = A.per_category_table(results["metrics"], entry, subset, ctx["names"])
    assert pc["category"].tolist() == ORDER and s["macro_f1"] == pytest.approx(pc["f1"].mean(), abs=1e-15)
    cm = A.confusion_table(results["metrics"], entry, subset, ORDER, ctx["names"])
    assert cm.shape == (12, 12) and cm.to_numpy().sum() == s["n"]
    assert list(cm.index) == [ctx["names"][c] for c in ORDER] == list(cm.columns)
    rec = sel["recorded_category"].value_counts().reindex(ORDER, fill_value=0).to_numpy()
    pred = sel["predicted_category"].value_counts().reindex(ORDER, fill_value=0).to_numpy()
    np.testing.assert_array_equal(cm.to_numpy().sum(axis=1), rec)   # rows = recorded
    np.testing.assert_array_equal(cm.to_numpy().sum(axis=0), pred)  # columns = predicted
    mis = A.misclassified_table(results, entry, subset, ctx["names"])
    assert len(mis) == min(10, int((~sel["correct"]).sum()))
    assert (mis["recorded_category"] != mis["predicted_category"]).all() and (mis["text"] != "").all()
    assert mis["confidence"].is_monotonic_decreasing
    for df in (pc, cm.reset_index(), mis):
        _assert_export_matches(df)


@needs_frozen
def test_route_test_mistakes_match_saved_file(results, ctx) -> None:
    mis = A.misclassified_table(results, "route", "test", ctx["names"])
    saved = pd.read_csv(ROOT / "results" / T.TEST_MISTAKES_FILE)
    assert mis["source_id"].tolist() == saved["source_id"].tolist() and (mis["text"].to_numpy() == saved["text"].to_numpy()).all()


@needs_frozen
@pytest.mark.parametrize("subset", ["fit", "selection", "calibration", "test"])
def test_confidence_and_review_tables(results, subset) -> None:
    for v in ("original", "adjusted"):
        rt = A.reliability_table(results["calibration"], subset, v)
        assert len(rt) == 10 and rt["count"].sum() == A.score_summary(results["metrics"], "route", subset)["n"]
        assert rt["bin"].iloc[-1] == "[0.9, 1.0]" and rt["bin"].iloc[0] == "[0.0, 0.1)"
        empty = rt["count"] == 0
        assert rt.loc[empty, ["mean_confidence", "fraction_correct"]].isna().all().all()  # undefined, not 0
        _assert_export_matches(rt)
    thr = A.threshold_table(results["calibration"], subset)
    assert thr["threshold"].tolist() == [0.5, 0.6, 0.7, 0.8, 0.9] and thr["saved_rule"].tolist() == [False, False, True, False, False]
    assert ("qualifies" in thr.columns) == (subset == "calibration")
    assert thr.loc[thr["accepted"] == 0, "error"].isna().all()
    _assert_export_matches(thr)
    out = A.saved_rule_outcome(results["calibration"], subset)
    assert out["accepted"] == thr.loc[thr["threshold"] == 0.7, "accepted"].iloc[0]


@needs_frozen
def test_fixed_bootstrap_summary(results) -> None:
    b = A.bootstrap_summary(results)
    saved = pd.read_csv(ROOT / "results" / T.BOOTSTRAP_FILE).iloc[0]
    assert b["row"]["delta"] == saved["delta"] and len(b["resamples"]) == 1000
    assert b["row"]["interval_lower"] <= b["row"]["delta"] <= b["row"]["interval_upper"]
    _assert_export_matches(b["table"])


def test_selection_table_and_saved_settings(results, ctx) -> None:
    sel = A.selection_table(results["selection"])
    assert len(sel) == 6 and sel["retained_C_for_method"].sum() == 2 and sel["chosen_for_route"].sum() == 1
    assert sel.loc[sel["chosen_for_route"], "model_id"].iloc[0] == ctx["classification"]["route_classifier"]["base_model_id"]
    s = A.saved_settings(ctx)
    assert s["temperature"] == ctx["calibration"]["temperature"] and s["threshold"] == ctx["calibration"]["review_rule"]["threshold"]
    _assert_export_matches(sel)


# ===================================================================== application (Streamlit AppTest)
CANONICAL_GLOBS = ("config.json", "data/intents.json", "data/raw_manifest.json", "data/processed/*", "models/*", "models/clustering/*",
                   "results/*.csv", "results/stage1a/*")


def _hashes() -> dict:
    return {p: hashlib.sha256(p.read_bytes()).hexdigest() for g in CANONICAL_GLOBS for p in sorted(ROOT.glob(g)) if p.is_file()}


def _app():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=180)
    at.run()
    return at


PAGE_FILES = {"agent": "assistant"}  # Stage 6: the /agent page lives in views/assistant.py


def _goto(at, page: str):
    at.switch_page(f"views/{PAGE_FILES.get(page, page)}.py")
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    return at


def _find(frames: list, expected: pd.DataFrame) -> pd.DataFrame:
    """The displayed table whose columns (and row count) match the expected table."""
    for f in frames:
        if list(f.columns) == list(expected.columns) and len(f) == len(expected):
            return f.reset_index(drop=True)
    raise AssertionError(f"no displayed table with columns {list(expected.columns)}")


def _decision(at) -> str:
    """HTML of the Route decision card ('' if no enquiry has been routed)."""
    return next((m.value for m in at.markdown if 'class="ier-decision' in m.value and "<style>" not in m.value), "")


def _md(at) -> str:
    return "\n".join(m.value for m in at.markdown)


@pytest.fixture(scope="module")
def walkthrough():
    """Automated walkthrough of every screen and the main interactions, with spies on
    every fitting / calibration entry point and hashes of all canonical artifacts."""
    if not FROZEN:
        pytest.skip("needs the frozen state")
    import scipy.optimize as so
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.mixture import GaussianMixture

    before = _hashes()
    calls = []
    with pytest.MonkeyPatch.context() as mp:
        for cls in (LogisticRegression, KMeans, GaussianMixture, PCA, TfidfVectorizer):
            mp.setattr(cls, "fit", lambda self, *a, _n=cls.__name__, **k: calls.append(_n))
        mp.setattr(so, "minimize_scalar", lambda *a, **k: calls.append("minimize_scalar"))
        for name in ("run_stage2", "run_stage3", "run_stage4", "run_freeze", "run_test_evaluation", "fit_temperature"):
            mp.setattr(T if hasattr(T, name) else M, name, lambda *a, _n=name, **k: calls.append(_n))
        mp.setattr(M, "fit_temperature", lambda *a, **k: calls.append("fit_temperature"))
        at = _app()
        seen = {}
        _goto(at, "overview")
        seen["overview"] = {"dataframes": [d.value for d in at.dataframe], "selectboxes": [s.options for s in at.selectbox]}
        at.selectbox(key="ov_subset").set_value("selection").run()
        at.selectbox(key="ov_category").set_value("card_arrival").run()
        seen["overview_filtered"] = [d.value for d in at.dataframe]
        _goto(at, "route")
        at.text_area(key="enquiry").input("   ").run()
        at.button(key="route_button").click().run()
        seen["route_empty_warning"] = _md(at)
        at.text_area(key="enquiry").input(KNOWN_TEXT).run()
        at.button(key="route_button").click().run()
        seen["route"] = {"decision": _decision(at), "markdown": _md(at), "dataframes": [d.value for d in at.dataframe]}
        _goto(at, "groups")
        seen["groups_default"] = {"radio": at.radio(key="grp_method").value, "k": at.selectbox(key="grp_k").value,
                                  "dataframes": [d.value for d in at.dataframe]}
        at.radio(key="grp_method").set_value("gaussian_mixture").run()
        at.selectbox(key="grp_k").set_value(6).run()
        seen["groups_gmm6"] = [d.value for d in at.dataframe]
        _goto(at, "compare")
        seen["compare_default"] = {"metrics": {m.label: m.value for m in at.metric}, "dataframes": [d.value for d in at.dataframe]}
        at.selectbox(key="cmp_model").set_value("tfidf").run()
        at.selectbox(key="cmp_subset").set_value("calibration").run()
        seen["compare_tfidf_cal"] = {"metrics": {m.label: m.value for m in at.metric}, "dataframes": [d.value for d in at.dataframe]}
        _goto(at, "agent")
        seen["agent"] = _md(at)
        _goto(at, "route")  # Route after changing the comparison selectors
        at.text_area(key="enquiry").input(KNOWN_TEXT).run()
        at.button(key="route_button").click().run()
        seen["route_after_compare"] = _decision(at)
        seen["exceptions"] = [e.message for e in at.exception]
    return {"before": before, "after": _hashes(), "calls": calls, "seen": seen}


@needs_frozen
def test_walkthrough_trains_nothing_and_modifies_no_frozen_artifact(walkthrough) -> None:
    assert walkthrough["calls"] == []  # no fit, temperature fit, threshold/stage run during app execution
    assert walkthrough["after"] == walkthrough["before"]  # every canonical artifact byte-identical
    T.verify_freeze(ROOT / "config.json")
    assert walkthrough["seen"]["exceptions"] == []


@needs_frozen
def test_overview_screen_displays_the_data_layer_tables(walkthrough, ctx) -> None:
    ov = walkthrough["seen"]["overview"]
    assert ov["selectboxes"][0] == [A.SUBSET_LABELS[x] for x in ("fit", "selection", "calibration", A.ALL_DEV)]  # (AMB-06)
    assert A.SUBSET_LABELS["test"] not in ov["selectboxes"][0]  # no official test option on Data overview
    df = A.load_dev_subset(A.ALL_DEV)
    expected = [A.display_frame(A.category_counts(df, ORDER, ctx["names"]), A.FORMATS["counts"]), A.display_frame(A.length_summary(df), A.FORMATS["lengths"]), A.display_frame(A.messages_table(df, ctx["names"]), A.FORMATS["messages"])]
    for exp in expected:
        pd.testing.assert_frame_equal(_find(ov["dataframes"], exp), exp, check_dtype=False)
    sel = A.load_dev_subset("selection")
    exp = A.display_frame(A.messages_table(sel, ctx["names"], "card_arrival"), A.FORMATS["messages"])
    pd.testing.assert_frame_equal(_find(walkthrough["seen"]["overview_filtered"], exp),
                                  A.display_frame(A.messages_table(sel, ctx["names"], "card_arrival"), A.FORMATS["messages"]), check_dtype=False)


@needs_frozen
def test_route_screen_shows_saved_model_status_and_rejects_empty(walkthrough, svc) -> None:
    seen = walkthrough["seen"]
    assert "enter an enquiry" in seen["route_empty_warning"]
    r = seen["route"]
    res = svc.route(KNOWN_TEXT)
    import app_ui as U
    assert res["suggested_name"] == "Card delivery" and "Card delivery" in r["decision"] and "card_arrival" in r["decision"]
    assert "Automatic route" in r["decision"] and U.pct(res["confidence"]) in r["decision"]  # confidence as a percentage
    import html as _h
    assert _h.escape(KNOWN_TEXT) in r["markdown"]  # the routed text is shown with the result
    exp = A.display_frame(A.probability_table(res, ORDER, svc.names), A.FORMATS["probabilities"])
    pd.testing.assert_frame_equal(_find(r["dataframes"], exp), exp, check_dtype=False)
    assert seen["route_after_compare"] == r["decision"]  # Route unaffected by the Compare selectors


@needs_frozen
def test_groups_screen_default_and_tables(walkthrough, clustering, ctx) -> None:
    g = walkthrough["seen"]["groups_default"]
    assert (g["radio"], g["k"]) == (ctx["clustering"]["default"]["method"], ctx["clustering"]["default"]["k"])
    pd.testing.assert_frame_equal(_find(g["dataframes"], A.display_frame(A.group_list(clustering["groups"], "kmeans", 12, ctx["names"]), A.FORMATS["groups"])), A.display_frame(A.group_list(clustering["groups"], "kmeans", 12, ctx["names"]), A.FORMATS["groups"]), check_dtype=False)
    pd.testing.assert_frame_equal(_find(g["dataframes"], A.display_frame(A.quality_table(clustering["quality"]), A.FORMATS["quality"])), A.display_frame(A.quality_table(clustering["quality"]), A.FORMATS["quality"]), check_dtype=False)
    pd.testing.assert_frame_equal(_find(walkthrough["seen"]["groups_gmm6"], A.display_frame(A.group_list(clustering["groups"], "gaussian_mixture", 6, ctx["names"]), A.FORMATS["groups"])), A.display_frame(A.group_list(clustering["groups"], "gaussian_mixture", 6, ctx["names"]), A.FORMATS["groups"]), check_dtype=False)


@needs_frozen
def test_compare_screen_tables_and_fixed_panels(walkthrough, results, ctx) -> None:
    d, t = walkthrough["seen"]["compare_default"], walkthrough["seen"]["compare_tfidf_cal"]
    # default view: the production Route classifier on the official test set
    pd.testing.assert_frame_equal(_find(d["dataframes"], A.display_frame(A.per_category_table(results["metrics"], "route", "test", ctx["names"]), A.FORMATS["per_category"])), A.display_frame(A.per_category_table(results["metrics"], "route", "test", ctx["names"]), A.FORMATS["per_category"]), check_dtype=False)
    pd.testing.assert_frame_equal(_find(d["dataframes"], A.display_frame(A.misclassified_table(results, "route", "test", ctx["names"]), A.FORMATS["mistakes"])), A.display_frame(A.misclassified_table(results, "route", "test", ctx["names"]), A.FORMATS["mistakes"]), check_dtype=False)
    pd.testing.assert_frame_equal(_find(t["dataframes"], A.display_frame(A.per_category_table(results["metrics"], "tfidf", "calibration", ctx["names"]), A.FORMATS["per_category"])), A.display_frame(A.per_category_table(results["metrics"], "tfidf", "calibration", ctx["names"]), A.FORMATS["per_category"]), check_dtype=False)
    pd.testing.assert_frame_equal(_find(t["dataframes"], A.display_frame(A.misclassified_table(results, "tfidf", "calibration", ctx["names"]), A.FORMATS["mistakes"])), A.display_frame(A.misclassified_table(results, "tfidf", "calibration", ctx["names"]), A.FORMATS["mistakes"]), check_dtype=False)
    # The bootstrap panel and the saved settings do not depend on the selectors.
    for key in ("Δ = TF-IDF loss minus encoder loss", "2.5–97.5 % bootstrap interval", "Temperature T", "Review rule"):
        assert d["metrics"][key] == t["metrics"][key]
    boot = pd.read_csv(ROOT / "results" / T.BOOTSTRAP_FILE).iloc[0]
    assert d["metrics"]["Δ = TF-IDF loss minus encoder loss"] == f"{boot['delta']:.4f}"
    # Confidence panel always concerns the chosen classifier: identical tables for any model selection on the same subset.
    pd.testing.assert_frame_equal(_find(t["dataframes"], A.display_frame(A.reliability_table(results["calibration"], "calibration", "original"), A.FORMATS["bins"])), A.display_frame(A.reliability_table(results["calibration"], "calibration", "original"), A.FORMATS["bins"]), check_dtype=False)
    # Stage 6: the agent screen renders (without running the agent) and states its data boundary.
    agent_md = walkthrough["seen"]["agent"]
    assert "Ask the analysis agent" in agent_md and "development subsets only" in agent_md
    assert "No question asked yet" in agent_md  # nothing runs until Ask is pressed


def test_theme_hides_only_the_keyboard_shortcut_hint() -> None:
    """Streamlit's "Press ⌘+Enter / Ctrl+Enter to apply" hint (its InputInstructions element) is hidden
    by one global rule in the theme, which every screen loads; the text areas themselves are untouched."""
    import app_ui as U
    assert 'div[data-testid="InputInstructions"] { display: none; }' in U.CSS
    assert U.CSS.count("InputInstructions") == 1
    assert "U.apply_theme()" in (ROOT / "app.py").read_text(encoding="utf-8")


def test_app_modules_never_import_training_entry_points() -> None:
    """The application modules only load artifacts and run inference."""
    for f in ("app.py", "app_data.py", "app_charts.py", "app_ui.py", "app_guide.py", *(f"views/{v}" for v in ("route.py", "overview.py", "groups.py", "compare.py", "assistant.py"))):
        src = (ROOT / f).read_text(encoding="utf-8")
        for banned in ("run_stage2", "run_stage3", "run_stage4", "run_freeze", "run_test_evaluation", "fit_temperature",
                       ".fit(", "write_determined", "joblib.dump", "to_csv(results", "open(\"w", "write_text", "write_bytes"):
            assert banned not in src, (f, banned)
        assert "/Users/" not in src and "C:\\" not in src


# ===================================================================== Stage 5 refinements (student review)
def test_undefined_values_display_as_undefined_but_stay_missing() -> None:
    """The copy sent to the browser shows "Undefined" (the browser grid would otherwise show
    "None"); the exported data keeps a numeric NaN and an empty CSV cell."""
    df = pd.DataFrame({"bin": ["[0.0, 0.1)", "[0.9, 1.0]"], "count": [0, 5], "mean_confidence": [np.nan, 0.95],
                       "other": [np.nan, 1.5]})
    shown = A.display_frame(df, {"mean_confidence": "{:.3f}"})
    assert shown["mean_confidence"].tolist() == [A.UNDEFINED, "0.950"]
    assert shown["other"].tolist() == [A.UNDEFINED, 1.5]  # unformatted columns with missing values too
    assert shown["count"].tolist() == [0, 5] and shown["bin"].equals(df["bin"])
    assert np.isnan(df.loc[0, "mean_confidence"])  # the data itself is unchanged (numeric NaN)
    assert A.to_csv_bytes(df).decode().splitlines()[1] == '"[0.0, 0.1)",0,,'  # CSV keeps empty cells (label quoted: it has a comma)


@needs_frozen
def test_undefined_shown_for_saved_empty_bins(results) -> None:
    rt = A.reliability_table(results["calibration"], "test", "original")
    assert rt["count"].eq(0).any()
    shown = A.display_frame(rt, A.FORMATS["bins"])
    n_empty = int(rt["count"].eq(0).sum())
    assert (shown[["mean_confidence", "fraction_correct"]] == A.UNDEFINED).to_numpy().sum() == 2 * n_empty
    assert not shown.isna().any().any()  # nothing left that the browser would render as "None"
    for table, frame in (("thresholds", A.threshold_table(results["calibration"], "test")),
                         ("review", A.review_outcomes_table(results["review"])), ("bins", rt)):
        back = pd.read_csv(io.BytesIO(A.to_csv_bytes(frame)))  # display = formatted export
        pd.testing.assert_frame_equal(A.display_frame(back, A.FORMATS[table]), A.display_frame(frame, A.FORMATS[table]), check_dtype=False)


def test_readable_category_names_are_used_consistently(ctx, results, clustering) -> None:
    names = ctx["names"]
    assert names["card_arrival"] == "Card delivery"
    intents = json.loads((ROOT / "data" / "intents.json").read_text(encoding="utf-8"))
    assert names == {i["label"]: i["name"] for i in intents["intents"]}
    tables = [A.category_counts(A.load_dev_subset("fit"), ORDER, names),
              A.messages_table(A.load_dev_subset("fit"), names),
              A.per_category_table(results["metrics"], "route", "calibration", names),
              A.misclassified_table(results, "route", "calibration", names),
              A.group_detail(clustering["groups"], clustering["fit_text"], "kmeans", 12, 0, ORDER, names)["representatives"],
              A.group_detail(clustering["groups"], clustering["fit_text"], "kmeans", 12, 0, ORDER, names)["counts"]]
    for t in tables:
        for label_col in [c for c in ("category", "recorded_category", "predicted_category") if c in t.columns]:
            name_col = "category_name" if label_col == "category" else f"{label_col}_name"
            assert name_col in t.columns, (label_col, list(t.columns))
            assert (t[name_col] == t[label_col].map(names)).all()
    cm = A.confusion_table(results["metrics"], "route", "calibration", ORDER, names)
    assert list(cm.index)[0] == list(cm.columns)[0] == "Card delivery"
    gl = A.group_list(clustering["groups"], "kmeans", 12, names)
    assert set(gl["largest_recorded_category"]) <= set(names.values())
    opts = A.text_reader_options(A.misclassified_table(results, "route", "calibration", names), names)
    assert all(" — " in label and label.split(" — ")[1] in names.values() for _, label in opts)


def test_shuffled_zoom_view_shows_all_values_and_excludes_observed(clustering) -> None:
    import app_charts as Ch

    vals, obs = A.shuffled_mi(clustering["shuffled"], "kmeans", 12)
    q = clustering["quality"].query("method == 'kmeans' and k == 12").iloc[0]
    fig = Ch.shuffled_zoom(vals, obs, q["mi_shuffled_p2_5"], q["mi_shuffled_p97_5"], q["mi_shuffled_mean"])
    lo, hi = fig.layout.xaxis.range
    assert lo < vals.min() and vals.max() < hi < obs  # all 100 values visible; observed MI off this scale
    assert f"observed MI = {obs:.3f}" in fig.layout.title.text  # stated in the subtitle
    full = Ch.shuffled_histogram(vals, obs, q["mi_shuffled_p2_5"], q["mi_shuffled_p97_5"])
    assert full.layout.xaxis.range[1] > obs  # the full-scale view still marks the observed MI


def test_route_requires_explicit_button_and_ignores_url_text() -> None:
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=180)
    at.query_params["enquiry"] = KNOWN_TEXT  # enquiry text in the URL must not be used
    at.run()  # Route is the default page
    assert not at.exception and at.text_area(key="enquiry").value in ("", None)
    assert _decision(at) == "" and "No enquiry routed yet" in _md(at)
    at.text_area(key="enquiry").input(KNOWN_TEXT).run()  # typing alone does not route
    assert _decision(at) == "" and "No enquiry routed yet" in _md(at)
    at.button(key="example_2").click().run()  # an example only fills the box
    assert at.text_area(key="enquiry").value == "I want to change my card details." and _decision(at) == ""
    at.button(key="route_button").click().run()  # explicit Route action
    assert "Needs human review" in _decision(at)  # the ambiguous example is sent to review
    at.text_area(key="enquiry").input(KNOWN_TEXT).run()
    at.button(key="route_button").click().run()
    assert "Card delivery" in _decision(at) and "Automatic route" in _decision(at)


def test_pages_declare_url_paths_for_deep_links() -> None:
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    # Stage 6: the agent screen file is views/assistant.py (a views/agent.py would shadow the agent.py controller
    # module when Streamlit runs the page); its deep link stays /agent.
    for page, file in (("overview", "overview"), ("compare", "compare"), ("groups", "groups"), ("agent", "assistant")):
        assert f'st.Page("views/{file}.py"' in src and f'url_path="{page}"' in src
    assert 'default=True' in src.split('views/route.py')[1].split("\n")[0]  # Route is the default page, served at "/"


@needs_frozen
def test_full_text_reader_shows_complete_message(results, ctx) -> None:
    at = _app()
    _goto(at, "compare")
    mis = A.misclassified_table(results, "route", "test", ctx["names"])
    sid = mis["source_id"].iloc[3]
    at.selectbox(key="cmp_reader_route_test").set_value(sid).run()
    assert not at.exception
    import html as _h
    full = results["texts"][sid]
    assert _h.escape(full) in _md(at)
