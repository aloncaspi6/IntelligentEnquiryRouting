"""Post-evaluation UI usability revision (2026-12-09, after Stage 7 closed).

* Confusion-matrix legend: permanently shown, explains blue diagonal / gold off-diagonal,
  the independent colour scales, rows = recorded / columns = predicted and zero cells;
  its totals agree with the saved confusion matrix.
* Misclassified messages: the unfiltered compact view is exactly the original ten-row list;
  "show every matching mistake" returns every saved mistake; recorded/predicted filters;
  total matching count; empty filter results; the three Q04 worked-request messages
  (Card delivery time → Card delivery, selection) are all retrievable, although the third
  ranks 11th and was not reachable in the earlier ten-row list.
* Screens (Streamlit AppTest): legend, filters, empty state and review-rule tiles render;
  the displayed tables are the tables the downloads export.
* Integrity: the revision touches no frozen artifact, no agent code (the evaluated code
  fingerprint is unchanged), no evaluation record; Data overview still offers no official
  test data and the agent tools still refuse the test split.
"""

from __future__ import annotations

import hashlib
import json

import pandas as pd
import pytest

import agent_evaluation as E
import app_data as A
import app_guide as G
import data as D
import tools as X
import train_evaluate as T

ROOT = D.REPO_ROOT
FROZEN = T.FREEZE_KEY in D.load_config(ROOT / "config.json")["determined"]
needs_frozen = pytest.mark.skipif(not (FROZEN and (ROOT / "data/processed/test.csv").exists()),
                                  reason="needs the frozen state and official test results")
Q04_PAIR = ("card_delivery_estimate", "card_arrival")
Q04_IDS = {"train-01024", "train-01115", "train-01107"}


@pytest.fixture(scope="module")
def ctx():
    return A.load_context()


@pytest.fixture(scope="module")
def results():
    return A.load_results()


# ===================================================================== confusion-matrix legend
@needs_frozen
@pytest.mark.parametrize("entry", A.ENTRY_ORDER)
@pytest.mark.parametrize("subset", ["fit", "selection", "calibration", "test"])
def test_confusion_legend_totals_agree_with_the_saved_matrix(results, ctx, entry, subset) -> None:
    cm = A.confusion_table(results["metrics"], entry, subset, ctx["order"], ctx["names"])
    s = G.confusion_legend(cm)
    preds = results["predictions"].query("model_entry == @entry and subset == @subset")
    assert s["n"] == len(preds) == A.score_summary(results["metrics"], entry, subset)["n"]
    assert s["mistakes"] == int((preds["recorded_category"] != preds["predicted_category"]).sum())
    assert s["correct"] + s["mistakes"] == s["n"]
    assert s["zero_cells"] == int((cm.to_numpy() == 0).sum())


@needs_frozen
def test_confusion_legend_explains_every_element(results, ctx) -> None:
    cm = A.confusion_table(results["metrics"], "route", "test", ctx["order"], ctx["names"])
    h = G.confusion_legend_html(cm)
    for phrase in ("<b>Rows</b> = recorded category", "<b>columns</b> = predicted category", "Blue diagonal = correct",
                   "Gold off-diagonal = mistakes", "<b>Dot = 0</b>", "scales are independent", "exact count"):
        assert phrase in h, phrase
    s = G.confusion_legend(cm)
    assert f"darkest = {s['correct_max']}" in h and f"darkest = {s['mistake_max']}" in h
    assert s == {"correct": 453, "mistakes": 27, "n": 480, "correct_max": 40, "mistake_max": 5, "zero_cells": 117}


def test_confusion_legend_on_a_synthetic_matrix() -> None:
    cm = pd.DataFrame([[5, 0, 1], [2, 7, 0], [0, 0, 3]], index=list("abc"), columns=list("abc"))
    assert G.confusion_legend(cm) == {"correct": 15, "mistakes": 3, "n": 18, "correct_max": 7, "mistake_max": 2, "zero_cells": 4}


# ===================================================================== misclassified messages
@needs_frozen
@pytest.mark.parametrize("entry", A.ENTRY_ORDER)
@pytest.mark.parametrize("subset", ["fit", "selection", "calibration", "test"])
def test_default_view_is_unchanged_and_show_all_returns_every_mistake(results, ctx, entry, subset) -> None:
    allmis = G.all_mistakes(results, entry, subset, ctx["names"])
    shown, total = G.filter_mistakes(allmis)
    pd.testing.assert_frame_equal(shown, A.misclassified_table(results, entry, subset, ctx["names"]).reset_index(drop=True))
    preds = results["predictions"].query("model_entry == @entry and subset == @subset")
    wrong = preds[preds["recorded_category"] != preds["predicted_category"]]
    assert total == len(allmis) == len(wrong)
    every, total_all = G.filter_mistakes(allmis, show_all=True)
    assert total_all == total and len(every) == total and set(every["source_id"]) == set(wrong["source_id"])
    assert every["confidence"].is_monotonic_decreasing and (every["text"] != "").all()
    assert list(every.columns) == list(A.misclassified_table(results, entry, subset, ctx["names"]).columns)


@needs_frozen
@pytest.mark.parametrize("entry", ["encoder", "route"])
def test_all_three_q04_worked_request_messages_are_retrievable(results, ctx, entry) -> None:
    allmis = G.all_mistakes(results, entry, "selection", ctx["names"])
    rows, total = G.filter_mistakes(allmis, *Q04_PAIR, show_all=True)
    assert total == 3 and set(rows["source_id"]) == Q04_IDS
    assert (rows["recorded_category_name"] == "Card delivery time").all() and (rows["predicted_category_name"] == "Card delivery").all()
    compact, total_c = G.filter_mistakes(allmis, *Q04_PAIR)  # three fit within ten, so the compact filtered view has them too
    assert total_c == 3 and set(compact["source_id"]) == Q04_IDS
    # Why the revision was needed: the earlier ten-row list exposed only two of the three.
    old = A.misclassified_table(results, entry, "selection", ctx["names"])
    assert len(set(old["source_id"]) & Q04_IDS) == 2
    pairs = G.mistake_pairs(allmis, ctx["names"])
    top = pairs[pairs["mistakes"] == pairs["mistakes"].max()]
    assert (Q04_PAIR + (3,)) in set(zip(top["recorded_category"], top["predicted_category"], top["mistakes"]))
    assert pairs["mistakes"].sum() == len(allmis)


@needs_frozen
def test_single_side_filters_and_empty_results(results, ctx) -> None:
    allmis = G.all_mistakes(results, "route", "test", ctx["names"])
    for cat in ctx["order"]:
        r, n = G.filter_mistakes(allmis, recorded=cat, show_all=True)
        assert n == int((allmis["recorded_category"] == cat).sum()) and (r["recorded_category"] == cat).all()
        p, m = G.filter_mistakes(allmis, predicted=cat, show_all=True)
        assert m == int((allmis["predicted_category"] == cat).sum()) and (p["predicted_category"] == cat).all()
    empty, n = G.filter_mistakes(allmis, "card_arrival", "card_arrival", show_all=True)  # a diagonal cell holds no mistake
    assert n == 0 and empty.empty and list(empty.columns) == list(allmis.columns)
    none, n0 = G.filter_mistakes(allmis.iloc[0:0])
    assert n0 == 0 and none.empty
    assert G.mistake_pairs(allmis.iloc[0:0], ctx["names"]).empty


def test_filter_logic_on_synthetic_rows() -> None:
    m = pd.DataFrame({"source_id": [f"s{i}" for i in range(14)], "recorded_category": ["a"] * 12 + ["b"] * 2,
                      "predicted_category": ["b"] * 12 + ["a"] * 2, "confidence": [1 - i / 20 for i in range(14)]})
    rows, total = G.filter_mistakes(m, "a", "b")
    assert total == 12 and len(rows) == 10 and rows["source_id"].tolist() == [f"s{i}" for i in range(10)]
    rows, total = G.filter_mistakes(m, "a", "b", show_all=True)
    assert total == 12 and len(rows) == 12
    rows, total = G.filter_mistakes(m, predicted="a")
    assert total == 2 and rows["source_id"].tolist() == ["s12", "s13"]


# ===================================================================== review tiles, duplicates, headings
@needs_frozen
@pytest.mark.parametrize("subset", ["fit", "selection", "calibration", "test"])
def test_review_tiles_separate_the_four_outcomes(results, subset) -> None:
    out = A.saved_rule_outcome(results["calibration"], subset)
    tiles = G.review_tiles(out)
    assert [t[0] for t in tiles] == ["Routed automatically", "Sent to human review", "Wrong automatic routes", "Error among automatic routes"]
    assert out["accepted"] + out["review_required"] == out["n"]
    assert tiles[0][1] == f"{out['accepted']:,} / {out['n']:,}" and tiles[2][1] == f"{out['wrong_accepted']:,}"
    assert tiles[3][1] == f"{100 * out['wrong_accepted'] / out['accepted']:.2f}%"


def test_review_tiles_keep_undefined_error_undefined() -> None:
    tiles = G.review_tiles({"n": 5, "accepted": 0, "review_required": 5, "wrong_accepted": 0, "coverage": 0.0, "error": float("nan")})
    assert tiles[3][1] == A.UNDEFINED  # DEC-25: never 0 %


def test_duplicate_terms_keep_the_full_file_apart_from_the_12_categories() -> None:
    d = A.duplicate_summary()
    dt = G.duplicate_terms(d)
    full = dict(zip(dt["measure"], dt["full_original_training_file"]))
    sel = dict(zip(dt["measure"], dt["selected_12_categories"]))
    assert full["Rows"] == f"{d['counts']['train_rows_all_77']:,}" == "10,003" and sel["Rows"] == "1,530"
    assert full["Duplicate groups"] == "4" and full["Messages in duplicate groups"] == "8"
    assert sel["Duplicate groups"] == "3" and sel["Messages in duplicate groups"] == "6"
    assert full["Groups with conflicting labels"] == sel["Groups with conflicting labels"] == "0"
    assert full["Rows excluded (conflicting labels)"] == sel["Rows excluded (conflicting labels)"] == "0"
    assert sel["Rows used for development"] == "1,530" and full["Rows used for development"] == "not applicable"
    assert set(dt.columns) == set(G.DUPLICATE_HEADINGS)


def test_data_roles_name_all_four_subsets_and_headings_are_plain_words() -> None:
    assert [r[0] for r in G.DATA_ROLES] == ["fit", "selection", "calibration", "test"]
    assert "Compare models" in G.DATA_ROLES[3][2]
    for col in ("source_id", "recorded_category_name", "predicted_category_name", "confidence", "error", "text"):
        assert "_" not in G.heading(col)
    assert G.heading("not_a_known_column") == "not_a_known_column"
    for key in ("accuracy", "precision", "recall", "macro_f1", "log_loss", "confidence", "temperature", "calibration",
                "coverage", "threshold", "error_auto", "method", "k", "group_id", "ari", "entropy", "mi", "shuffled"):
        assert G.HELP[key].strip()


# ===================================================================== integrity of the revision
def test_revision_changes_no_evaluated_agent_code() -> None:
    """``app_data.py``, the agent, its tools and prompt keep the exact bytes the Stage 7 campaign ran with."""
    tests = json.loads((ROOT / "results" / "agent_evaluation" / "agent_tests.json").read_text(encoding="utf-8"))
    for f in E.CODE_FILES:
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == tests["configuration"]["code_sha256"][f], f
    assert "app_guide.py" not in E.CODE_FILES


def test_guide_module_opens_no_file_and_trains_nothing() -> None:
    src = (ROOT / "app_guide.py").read_text(encoding="utf-8")
    for banned in ("open(", "read_csv", "read_text", "test.csv", ".fit(", "to_csv", "write_", "import streamlit", "joblib"):
        assert banned not in src, banned


@needs_frozen
def test_agent_tools_still_refuse_the_official_test_split() -> None:
    r = X.execute_call("get_data_summary", {"split": "test"}, X.AgentDataAccess())
    assert r["ok"] is False and r["error"]["code"] == X.INVALID_SPLIT


# ===================================================================== screens (Streamlit AppTest)
def _compare():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=180)
    at.run()
    at.switch_page("views/compare.py")
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    return at


def _md(at) -> str:
    return "\n".join(m.value for m in at.markdown) + "\n".join(c.value for c in at.caption)


@needs_frozen
def test_compare_screen_q04_filter_shows_all_three_messages(results, ctx) -> None:
    at = _compare()
    md = _md(at)
    assert 'data-legend="confusion"' in md and "Blue diagonal = correct" in md  # permanently visible, no click needed
    for label in ("Routed automatically", "Sent to human review", "Wrong automatic routes", "Error among automatic routes"):
        assert label in md, label
    at.selectbox(key="cmp_model").set_value("encoder").run()
    at.selectbox(key="cmp_subset").set_value("selection").run()
    at.selectbox(key="cmp_mis_recorded").set_value(Q04_PAIR[0]).run()
    at.selectbox(key="cmp_mis_predicted").set_value(Q04_PAIR[1]).run()
    assert not at.exception, [e.message for e in at.exception]
    frames = [d.value for d in at.dataframe if "source_id" in d.value.columns and "predicted_category" in d.value.columns]
    assert len(frames) == 1 and set(frames[0]["source_id"]) == Q04_IDS
    exp = G.filter_mistakes(G.all_mistakes(results, "encoder", "selection", ctx["names"]), *Q04_PAIR)[0]
    pd.testing.assert_frame_equal(frames[0].reset_index(drop=True), A.display_frame(exp, A.FORMATS["mistakes"]), check_dtype=False)
    assert "3 matching mistakes" in _md(at)


@needs_frozen
def test_compare_screen_show_all_and_empty_state(results, ctx) -> None:
    at = _compare()
    at.selectbox(key="cmp_model").set_value("route").run()
    at.selectbox(key="cmp_subset").set_value("test").run()
    at.toggle(key="cmp_mis_all").set_value(True).run()
    frames = [d.value for d in at.dataframe if "source_id" in d.value.columns and "predicted_category" in d.value.columns]
    assert len(frames) == 1 and len(frames[0]) == 27  # every saved test mistake, not only ten
    at.selectbox(key="cmp_mis_recorded").set_value("card_arrival").run()
    pred_options = at.selectbox(key="cmp_mis_predicted").options
    allmis = G.all_mistakes(results, "route", "test", ctx["names"])
    missing = [c for c in ctx["order"] if c in set(allmis["predicted_category"])
               and not ((allmis["recorded_category"] == "card_arrival") & (allmis["predicted_category"] == c)).any()]
    assert missing, "needs a predicted category without card_arrival mistakes"
    at.selectbox(key="cmp_mis_predicted").set_value(missing[0]).run()
    assert not at.exception
    assert "No message recorded as" in _md(at) and "0 matching mistakes" in _md(at)
    assert not [d for d in at.dataframe if "predicted_category" in d.value.columns and "source_id" in d.value.columns]
    assert len(pred_options) >= 2
