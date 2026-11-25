"""Stage 1B checks: frozen categories, conflict exclusion, grouped stratified split,
reproducibility, text preservation and development/test separation.

Synthetic tests always run. Real-data tests need ``python data.py download`` and
``python data.py prepare`` and are skipped otherwise.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

import data as D

FROZEN = [
    "card_arrival", "card_delivery_estimate", "activate_my_card", "card_linking",
    "card_not_working", "declined_card_payment", "card_payment_not_recognised",
    "compromised_card", "lost_or_stolen_card", "pin_blocked", "change_pin",
    "card_about_to_expire",
]
RATIOS = {"fit": 0.70, "selection": 0.15, "calibration": 0.15}
PROCESSED = D.REPO_ROOT / "data" / "processed"
CONFIG = D.REPO_ROOT / "config.json"
RAW_PRESENT = (D.RAW_DIR / "train.csv").exists() and D.MANIFEST_PATH.exists()
PROCESSED_PRESENT = (PROCESSED / "split_manifest.json").exists()
needs_raw = pytest.mark.skipif(not RAW_PRESENT, reason="run `python data.py download` first")
needs_processed = pytest.mark.skipif(not PROCESSED_PRESENT, reason="run `python data.py prepare` first")


# ------------------------------------------------------------------ synthetic data
def synthetic_train() -> pd.DataFrame:
    """Three selected categories + one non-selected, with uneven duplicate groups
    (sizes 1, 2, 3, 5, 8), a within-selection conflict and a cross-category conflict."""
    rows: list[tuple[str, str]] = []
    for cat, n_single in (("a", 60), ("b", 45), ("c", 30)):
        rows += [(f"{cat} unique message {i}", cat) for i in range(n_single)]
    for size, cat in ((2, "a"), (3, "a"), (5, "b"), (8, "a"), (2, "c"), (3, "b")):
        rows += [((" " * (j % 2)) + f"DUP {cat} size {size}".upper() if j % 2 else f"dup {cat} size {size}", cat) for j in range(size)]
    rows += [("conflict within", "a"), ("Conflict  within", "b")]          # both selected
    rows += [("conflict cross", "c"), ("conflict cross ", "other")]        # one not selected
    rows += [(f"other {i}", "other") for i in range(10)]
    df = pd.DataFrame(rows, columns=["text", "category"])
    df.insert(0, "source_row", range(len(df)))
    df.insert(0, "source_id", [f"train-{i:05d}" for i in range(len(df))])
    df["source_file"] = "train.csv"
    return df


def _prepare_synthetic(seed: int = 42):
    return D.prepare_development(D.annotate_duplicates(synthetic_train()), ["a", "b", "c"], RATIOS, seed)


def test_synthetic_conflicts_excluded_before_filtering() -> None:
    dev, impact = _prepare_synthetic()
    assert not dev["text"].str.lower().str.contains("conflict").any()
    assert impact.loc["a", "n_excluded_within_selection_conflict"] == 1
    assert impact.loc["b", "n_excluded_within_selection_conflict"] == 1
    assert impact.loc["c", "n_excluded_cross_category_conflict"] == 1  # partner label is not selected
    assert (impact["n_usable"] == dev["category"].value_counts().reindex(impact.index)).all()
    assert "other" not in set(dev["category"])


def test_synthetic_duplicate_groups_never_span_subsets() -> None:
    dev, _ = _prepare_synthetic()
    assert (dev.groupby("dup_group")["subset"].nunique() == 1).all()
    big = dev[dev["dup_group_size"] == 8]
    assert len(big) == 8 and big["subset"].nunique() == 1


def test_synthetic_coverage_and_per_category_representation() -> None:
    dev, impact = _prepare_synthetic()
    assert dev["source_id"].is_unique
    assert set(dev["subset"]) == set(D.SUBSETS)
    assert len(dev) == impact["n_usable"].sum()
    counts = pd.crosstab(dev["category"], dev["subset"])
    assert (counts[list(D.SUBSETS)] > 0).all().all()


def test_synthetic_stratification_within_group_size_tolerance() -> None:
    dev, _ = _prepare_synthetic()
    max_group = dev["dup_group_size"].max()
    for cat, d in dev.groupby("category"):
        targets = D.largest_remainder_targets(len(d), RATIOS)
        for s in D.SUBSETS:
            assert abs((d["subset"] == s).sum() - targets[s]) < 2 * max_group, (cat, s)


def test_synthetic_seed_reproducibility_and_seed_sensitivity() -> None:
    a, _ = _prepare_synthetic(42)
    b, _ = _prepare_synthetic(42)
    c, _ = _prepare_synthetic(7)
    assert a.equals(b)
    assert not a["subset"].equals(c["subset"])


def test_synthetic_original_text_preserved() -> None:
    raw = synthetic_train().set_index("source_id")["text"]
    dev, _ = _prepare_synthetic()
    assert (dev.set_index("source_id")["text"] == raw.loc[dev["source_id"]]).all()


def test_split_rejects_unexcluded_conflict_group() -> None:
    df = synthetic_train()
    ann = D.annotate_duplicates(df)
    dev = ann[ann["category"].isin(["a", "b", "c"])]  # conflicts NOT removed
    with pytest.raises(D.DataIntegrityError):
        D.grouped_stratified_split(dev, ["a", "b", "c"], RATIOS, 42)


def test_split_rejects_bad_ratios_and_empty_category() -> None:
    ann = D.annotate_duplicates(synthetic_train())
    dev = ann[ann["category"].isin(["a"]) & ~ann["conflict"]]
    with pytest.raises(D.DataIntegrityError):
        D.grouped_stratified_split(dev, ["a"], {"fit": 0.7, "selection": 0.2, "calibration": 0.2}, 42)
    with pytest.raises(D.DataIntegrityError):
        D.grouped_stratified_split(dev, ["a", "b"], RATIOS, 42)


@pytest.mark.parametrize("n", [1, 2, 3, 82, 86, 112, 129, 153])
def test_largest_remainder_targets_sum_and_closeness(n: int) -> None:
    t = D.largest_remainder_targets(n, RATIOS)
    assert sum(t.values()) == n
    for s in D.SUBSETS:
        assert abs(t[s] - n * RATIOS[s]) < 1


def test_prepare_test_only_filters_categories(tmp_path) -> None:
    p = tmp_path / "test.csv"
    p.write_text('text,category\n" Keep  me ",a\ndrop,other\nkeep2,b\n', encoding="utf-8")
    out = D.prepare_test(p, ["a", "b"], ["a", "b", "other"])
    assert out["source_id"].tolist() == ["test-00000", "test-00002"]
    assert out["text"].tolist() == [" Keep  me ", "keep2"]


# ------------------------------------------------------------------ frozen categories / config
def test_intents_exact_membership_and_order() -> None:
    intents = D.load_intents(D.REPO_ROOT / "data" / "intents.json")
    assert intents["category_order"] == FROZEN
    assert [i["label"] for i in intents["intents"]] == FROZEN
    assert [i["index"] for i in intents["intents"]] == list(range(12))
    names = {i["label"]: i["name"] for i in intents["intents"]}
    assert names["card_arrival"] == "Card delivery"
    assert all(i["definition"].strip() for i in intents["intents"])
    assert len(set(names.values())) == 12


def test_config_structure_and_fixed_inputs() -> None:
    """Stage-agnostic: fixed approved inputs are present and unchanged; `determined`
    is a JSON object that later stages may populate (DEC-21)."""
    cfg = D.load_config(CONFIG)
    assert set(cfg) >= {"inputs", "determined"}
    inputs = cfg["inputs"]
    assert inputs["category_order"] == FROZEN
    assert inputs["split"] == {
        "seed": 42, "ratios": RATIOS, "stratify_by": "category",
        "target_unit": "messages", "group_by": "normalised_duplicate_group",
    }
    assert inputs["seeds"] == {"split": 42, "bootstrap": 42, "mi_shuffle": 42, "clustering": [0, 1, 2]}
    assert inputs["duplicates"] == {
        "normalisation": "lowercase_trim_collapse_whitespace_keep_punctuation",
        "conflict_scope": "all_77_training_categories_before_filtering",
    }
    assert inputs["dataset"]["source_commit"] == D.SOURCE_COMMIT
    assert inputs["classifiers"]["c_grid"] == [0.1, 1, 10]
    assert inputs["classifiers"]["tfidf_ngram_range"] == [1, 2]
    assert inputs["review_rule"] == {"thresholds": [0.5, 0.6, 0.7, 0.8, 0.9], "min_accepted": 20, "max_error": 0.05}
    assert inputs["clustering"]["k_values"] == [6, 12, 18]
    for rel in inputs["paths"].values():
        assert not Path(rel).is_absolute()
    # `determined`: a container for learned decisions, empty or populated
    assert isinstance(cfg["determined"], dict)
    json.dumps(cfg["determined"])  # must stay JSON-serialisable


def test_load_intents_rejects_wrong_order_or_display_name(tmp_path) -> None:
    good = json.loads((D.REPO_ROOT / "data" / "intents.json").read_text(encoding="utf-8"))
    bad = json.loads(json.dumps(good))
    bad["category_order"] = list(reversed(bad["category_order"]))
    (tmp_path / "i.json").write_text(json.dumps(bad))
    with pytest.raises(D.DataIntegrityError):
        D.load_intents(tmp_path / "i.json")
    bad = json.loads(json.dumps(good))
    bad["intents"][0]["name"] = "Card arrival"
    (tmp_path / "i.json").write_text(json.dumps(bad))
    with pytest.raises(D.DataIntegrityError):
        D.load_intents(tmp_path / "i.json")


# ------------------------------------------------------------------ real data
def _dev() -> pd.DataFrame:
    return pd.concat([D.read_processed_csv(PROCESSED / f"{s}.csv") for s in D.SUBSETS], ignore_index=True)


@needs_processed
def test_real_total_and_subset_files_consistent() -> None:
    dev = _dev()
    assert len(dev) == 1530
    assert dev["source_id"].is_unique
    for s in D.SUBSETS:
        assert (D.read_processed_csv(PROCESSED / f"{s}.csv")["subset"] == s).all()
    assert list(D.read_processed_csv(PROCESSED / "fit.csv").columns) == D.DEV_COLUMNS
    assert set(dev["category"]) == set(FROZEN)


@needs_processed
def test_real_every_category_in_every_subset_and_near_target() -> None:
    counts = pd.crosstab(_dev()["category"], _dev()["subset"]).reindex(FROZEN)
    assert (counts[list(D.SUBSETS)] > 0).all().all()
    for cat, row in counts.iterrows():
        targets = D.largest_remainder_targets(int(row.sum()), RATIOS)
        for s in D.SUBSETS:
            assert abs(row[s] - targets[s]) <= 1, (cat, s)  # largest group size is 2


@needs_processed
def test_real_duplicate_groups_isolated() -> None:
    dev = _dev()
    assert (dev.groupby("dup_group")["subset"].nunique() == 1).all()
    manifest = json.loads((PROCESSED / "split_manifest.json").read_text(encoding="utf-8"))
    for g in manifest["duplicate_groups"]:
        assert dev.loc[dev["source_id"].isin(g["source_ids"]), "subset"].eq(g["subset"]).all()


@needs_processed
@needs_raw
def test_real_text_labels_and_ids_trace_to_raw_file() -> None:
    raw = D.load_raw_csv(D.RAW_DIR / "train.csv", "train").set_index("source_id")
    dev = _dev().set_index("source_id")
    assert (dev["text"] == raw.loc[dev.index, "text"]).all()          # byte-identical text
    assert (dev["category"] == raw.loc[dev.index, "category"]).all()
    assert (dev["source_row"] == raw.loc[dev.index, "source_row"]).all()
    selected_raw = raw[raw["category"].isin(FROZEN)]
    assert set(dev.index) == set(selected_raw.index)  # 0 conflicts -> all selected rows retained


@needs_processed
def test_real_development_contains_no_test_rows() -> None:
    """Development subsets hold training rows only. Official test artifacts may
    legitimately exist after G-FREEZE; if any exist, they must be disjoint from
    development. (That the Stage 1 pipeline never reads test.csv is checked by
    test_prepare_is_reproducible_and_never_opens_test.)"""
    dev = _dev()
    assert dev["source_id"].str.startswith("train-").all()
    assert (dev["source_file"] == "train.csv").all()
    assert not dev["source_id"].str.startswith("test-").any()
    manifest = json.loads((PROCESSED / "split_manifest.json").read_text(encoding="utf-8"))
    assert not any("test" in Path(rel).stem for rel in manifest["files"])  # dev pipeline wrote no test artifact
    for test_artifact in PROCESSED.glob("test*.csv"):
        t = D.read_processed_csv(test_artifact)
        assert t["source_id"].str.startswith("test-").all()
        assert not set(t["source_id"]) & set(dev["source_id"])


@needs_processed
@needs_raw
def test_real_manifest_hashes_match_files() -> None:
    manifest = json.loads((PROCESSED / "split_manifest.json").read_text(encoding="utf-8"))
    for rel, digest in manifest["files"].items():
        assert D.sha256((D.REPO_ROOT / rel).read_bytes()) == digest, rel
    assert manifest["inputs"]["train_csv_sha256"] == D.sha256((D.RAW_DIR / "train.csv").read_bytes())
    assert manifest["counts"]["development_rows"] == 1530


@needs_raw
def test_prepare_is_reproducible_and_never_opens_test(tmp_path, monkeypatch) -> None:
    """Run the full pipeline into a temporary processed dir twice: identical bytes,
    and test.csv is never read."""
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    root = tmp_path / "root"  # isolated repository root; real outputs untouched
    (root / "data" / "raw").mkdir(parents=True)
    for name in ("raw_manifest.json", "intents.json"):
        (root / "data" / name).write_bytes((D.REPO_ROOT / "data" / name).read_bytes())
    for name in ("train.csv", "categories.json"):  # test.csv deliberately not copied
        (root / "data" / "raw" / name).write_bytes((D.RAW_DIR / name).read_bytes())
    (root / "config.json").write_text(json.dumps(cfg), encoding="utf-8")

    opened: list[str] = []
    real_read_bytes, real_read_csv = Path.read_bytes, pd.read_csv
    monkeypatch.setattr(Path, "read_bytes", lambda self: (opened.append(self.name), real_read_bytes(self))[1])
    monkeypatch.setattr(D.pd, "read_csv", lambda p, *a, **k: (opened.append(Path(p).name), real_read_csv(p, *a, **k))[1])

    m1 = D.run_prepare(root / "config.json", root=root)
    first = {p.name: real_read_bytes(p) for p in (root / "data" / "processed").iterdir()}
    m2 = D.run_prepare(root / "config.json", root=root)
    second = {p.name: real_read_bytes(p) for p in (root / "data" / "processed").iterdir()}
    assert first == second
    assert m1["assignment_sha256"] == m2["assignment_sha256"]
    assert "test.csv" not in opened
    if PROCESSED_PRESENT:  # committed outputs equal a fresh run
        committed = json.loads((PROCESSED / "split_manifest.json").read_text(encoding="utf-8"))
        assert committed["assignment_sha256"] == m1["assignment_sha256"]
