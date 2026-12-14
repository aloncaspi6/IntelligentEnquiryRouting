"""Stage 1A checks: download integrity, loading, normalisation, duplicates, conflicts.

Synthetic tests always run. Real-data tests run only when ``data/raw/`` has been
populated with ``python data.py download`` and are skipped otherwise.
The test file is only checked for structure and total row count (leakage rule).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

import data as D

RAW_PRESENT = all((D.RAW_DIR / f.name).exists() for f in D.SOURCE_FILES) and D.MANIFEST_PATH.exists()
needs_raw = pytest.mark.skipif(not RAW_PRESENT, reason="run `python data.py download` first")


# ---------------------------------------------------------------- hashing / download
def test_git_blob_sha1_matches_git_for_known_values() -> None:
    assert D.git_blob_sha1(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"  # git's empty blob
    assert D.git_blob_sha1(b"hello\n") == "ce013625030ba8dba906f756967f9e9ca394464a"


def _fake_source(tmp_path, monkeypatch, payloads: dict[str, bytes]):
    files = tuple(D.SourceFile(n, D.git_blob_sha1(b), None) for n, b in payloads.items())
    monkeypatch.setattr(D, "SOURCE_FILES", files)
    calls: list[str] = []

    def fetch(url: str) -> bytes:
        calls.append(url)
        return payloads[url.rsplit("/", 1)[-1]]

    return fetch, calls


def test_download_writes_bytes_unchanged_and_manifest(tmp_path, monkeypatch) -> None:
    payloads = {"train.csv": b"text,category\n  Hi \r\n,x\n"}
    fetch, calls = _fake_source(tmp_path, monkeypatch, payloads)
    manifest = D.download_banking77(tmp_path / "raw", tmp_path / "m.json", fetch=fetch)
    assert (tmp_path / "raw" / "train.csv").read_bytes() == payloads["train.csv"]
    entry = manifest["files"][0]
    assert entry["sha256"] == hashlib.sha256(payloads["train.csv"]).hexdigest()
    assert D.SOURCE_COMMIT in entry["url"]
    assert not Path(entry["path"]).is_absolute()
    assert json.loads((tmp_path / "m.json").read_text(encoding="utf-8"))["license"] == "CC-BY-4.0"
    # second call re-verifies existing file without fetching again and leaves the
    # manifest byte-identical (no timestamp churn in the committed file)
    before = (tmp_path / "m.json").read_bytes()
    D.download_banking77(tmp_path / "raw", tmp_path / "m.json", fetch=fetch)
    assert len(calls) == 1
    assert (tmp_path / "m.json").read_bytes() == before


def test_download_rejects_checksum_mismatch_and_writes_nothing(tmp_path, monkeypatch) -> None:
    fetch, _ = _fake_source(tmp_path, monkeypatch, {"train.csv": b"original"})
    with pytest.raises(D.DataIntegrityError):
        D.download_banking77(tmp_path / "raw", tmp_path / "m.json", fetch=lambda url: b"tampered")
    assert not (tmp_path / "raw" / "train.csv").exists()


def test_verify_raw_files_detects_modification(tmp_path, monkeypatch) -> None:
    fetch, _ = _fake_source(tmp_path, monkeypatch, {"train.csv": b"text,category\na,b\n"})
    D.download_banking77(tmp_path / "raw", tmp_path / "m.json", fetch=fetch)
    D.verify_raw_files(tmp_path / "raw", tmp_path / "m.json")
    (tmp_path / "raw" / "train.csv").write_bytes(b"text,category\na,c\n")
    with pytest.raises(D.DataIntegrityError):
        D.verify_raw_files(tmp_path / "raw", tmp_path / "m.json")


# ---------------------------------------------------------------- loading
def test_load_raw_csv_preserves_text_exactly_and_assigns_stable_ids(tmp_path) -> None:
    p = tmp_path / "train.csv"
    p.write_text('text,category\nNA,a\n"  spaced\n text ",b\nnull,a\n', encoding="utf-8", newline="\n")
    df = D.load_raw_csv(p, "train")
    assert df["text"].tolist() == ["NA", "  spaced\n text ", "null"]  # no NaN coercion, no stripping
    assert df["source_id"].tolist() == ["train-00000", "train-00001", "train-00002"]
    assert df["source_row"].tolist() == [0, 1, 2]
    assert (df["source_file"] == "train.csv").all()


def test_load_raw_csv_rejects_wrong_columns(tmp_path) -> None:
    p = tmp_path / "bad.csv"
    p.write_text("message,label\nhi,a\n")
    with pytest.raises(D.DataIntegrityError):
        D.load_raw_csv(p, "train")


# ---------------------------------------------------------------- normalisation (DEC-03)
@pytest.mark.parametrize(
    "a, b",
    [
        ("My card is lost", " MY CARD IS LOST "),  # PDF p.4 example
        ("I can't use my card", "\nI can't  use my card\n\n"),
        ("pin\tblocked", "PIN blocked"),
    ],
)
def test_normalize_text_merges_case_and_spacing_variants(a: str, b: str) -> None:
    assert D.normalize_text(a) == D.normalize_text(b)


def test_normalize_text_preserves_punctuation() -> None:
    assert D.normalize_text("card lost.") != D.normalize_text("card lost")
    assert D.normalize_text("Card, lost?") == "card, lost?"


# ---------------------------------------------------------------- duplicates / conflicts (DEC-14)
def _toy() -> pd.DataFrame:
    rows = [
        ("My card is lost", "lost_card"),
        (" MY CARD IS LOST ", "lost_card"),  # duplicate, same label
        ("Top up failed", "top_up_failed"),
        ("top up  failed", "pending_top_up"),  # conflict across categories
        ("Unique message", "lost_card"),
        ("Where is my card?", "card_arrival"),
    ]
    df = pd.DataFrame(rows, columns=["text", "category"])
    df.insert(0, "source_id", [f"train-{i:05d}" for i in range(len(df))])
    return df


def test_annotate_duplicates_groups_and_flags_conflicts() -> None:
    a = D.annotate_duplicates(_toy())
    assert a.loc[0, "dup_group"] == a.loc[1, "dup_group"] == "g-train-00000"
    assert a.loc[2, "dup_group"] == a.loc[3, "dup_group"] == "g-train-00002"
    assert a["conflict"].tolist() == [False, False, True, True, False, False]
    assert a["dup_group_size"].tolist() == [2, 2, 2, 2, 1, 1]
    assert a["text"].tolist() == _toy()["text"].tolist()  # original text untouched


def test_conflict_check_spans_categories_outside_any_selection() -> None:
    """A group conflicting with a non-selected label is excluded even if only one
    of its labels would be selected (DEC-14)."""
    a = D.annotate_duplicates(_toy())
    selected = a[a["category"].isin({"top_up_failed", "lost_card"})]
    assert selected.loc[selected["category"] == "top_up_failed", "conflict"].all()


def test_conflict_groups_table() -> None:
    cg = D.conflict_groups(D.annotate_duplicates(_toy()))
    assert len(cg) == 1
    assert cg.iloc[0]["labels"] == "pending_top_up|top_up_failed"
    assert cg.iloc[0]["source_ids"] == "train-00002|train-00003"


def test_category_summary_counts() -> None:
    s = D.category_summary(D.annotate_duplicates(_toy()))
    assert s.loc["lost_card", "n_original"] == 3
    assert s.loc["lost_card", "n_usable"] == 3
    assert s.loc["lost_card", "n_dup_rows_usable"] == 2
    assert s.loc["lost_card", "n_dup_groups_usable"] == 1
    assert s.loc["top_up_failed", "n_conflict_excluded"] == 1
    assert s.loc["top_up_failed", "n_usable"] == 0
    assert (s["n_usable"] == s["n_original"] - s["n_conflict_excluded"]).all()
    assert s["n_original"].sum() == len(_toy())


def test_sample_examples_is_reproducible_and_excludes_conflicts() -> None:
    a = D.annotate_duplicates(_toy())
    first = D.sample_examples(a, "lost_card", 2, seed=42)
    assert first.equals(D.sample_examples(a, "lost_card", 2, seed=42))
    assert D.sample_examples(a, "top_up_failed", 3).empty


def test_source_has_no_hardcoded_absolute_paths() -> None:
    src = Path(D.__file__).read_text(encoding="utf-8")
    assert "/Users/" not in src and "C:\\" not in src


# ---------------------------------------------------------------- real data
@needs_raw
def test_raw_files_match_manifest_and_pinned_commit() -> None:
    D.verify_raw_files()
    manifest = json.loads(D.MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["source_commit"] == D.SOURCE_COMMIT
    assert manifest["license"] == "CC-BY-4.0"
    for entry, src in zip(manifest["files"], D.SOURCE_FILES):
        assert entry["git_blob_sha1"] == src.git_blob_sha1
        assert not Path(entry["path"]).is_absolute()


@needs_raw
def test_train_structure_counts_and_77_labels() -> None:
    cats = D.load_categories(D.RAW_DIR / "categories.json")
    train = D.load_raw_csv(D.RAW_DIR / "train.csv", "train")
    facts = D.verify_train_structure(train, cats)
    assert facts == {"rows": 10_003, "n_categories": 77, "labels_match_categories_json": True}
    assert train["source_id"].is_unique
    assert "card_arrival" in set(train["category"])


@needs_raw
def test_test_file_structure_and_total_count_only() -> None:
    cats = D.load_categories(D.RAW_DIR / "categories.json")
    facts = D.verify_test_structure(D.RAW_DIR / "test.csv", cats)
    assert facts == {"rows": 3_080, "columns": ["text", "category"], "labels_subset_of_77": True}


@needs_raw
def test_exploration_outputs_are_consistent(tmp_path) -> None:
    overview = D.explore_training(out_dir=tmp_path)
    s = pd.read_csv(tmp_path / "train_category_summary.csv", index_col=0)
    assert len(s) == 77
    assert s["n_original"].sum() == 10_003
    assert overview["usable_rows"] == s["n_usable"].sum()
    assert overview["scope"].startswith("train.csv only")
    dups = pd.read_csv(tmp_path / "train_duplicate_rows.csv", keep_default_na=False)
    assert set(dups["source_id"].str.split("-").str[0]) <= {"train"}


@needs_raw
def test_training_exploration_never_opens_test_file(tmp_path, monkeypatch) -> None:
    """Leakage guard: category exploration reads train.csv/categories.json only."""
    opened: list[str] = []
    real_read_csv, real_read_text = pd.read_csv, Path.read_text

    def spy_read_csv(path, *args, **kwargs):
        opened.append(Path(path).name)
        return real_read_csv(path, *args, **kwargs)

    def spy_read_text(self, *args, **kwargs):
        opened.append(self.name)
        return real_read_text(self, *args, **kwargs)

    monkeypatch.setattr(D.pd, "read_csv", spy_read_csv)
    monkeypatch.setattr(Path, "read_text", spy_read_text)
    D.explore_training(out_dir=tmp_path)
    assert "test.csv" not in opened
    assert "train.csv" in opened
