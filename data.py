"""Dataset acquisition and preparation for Intelligent Enquiry Routing.

Stage 1A/1B scope (SPEC.md DATA-01..DATA-20, DEC-03, DEC-14, DEC-18, DEC-21, DEC-28, DEC-29):
reproducible BANKING77 download with integrity checks, loading with stable source
IDs, duplicate normalisation, conflicting-label detection over all 77 training
categories, and training-only exploration summaries.

Leakage rule: before G-FREEZE, functions that touch ``test.csv`` only verify its
structure and total row count. ``prepare_test`` (category filter only) is kept
separate from the development pipeline and is not run on real data before G-FREEZE. No test messages, labels or category
distributions are returned or printed.

CLI:
    python data.py download            # fetch raw files into data/raw/ + write manifest
    python data.py explore             # training-only summaries into results/stage1a/
    python data.py prepare --config config.json
                                       # Stage 1B: frozen 12 categories, conflict exclusion,
                                       # grouped stratified split -> data/processed/
"""

from __future__ import annotations

import argparse
import hashlib
import json
import ssl
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import certifi
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
RAW_DIR = REPO_ROOT / "data" / "raw"
MANIFEST_PATH = REPO_ROOT / "data" / "raw_manifest.json"
EXPLORE_DIR = REPO_ROOT / "results" / "stage1a"

# --- Source: PolyAI BANKING77 (pinned to the commit that added banking_data/) ---
SOURCE_REPO = "PolyAI-LDN/task-specific-datasets"
SOURCE_COMMIT = "9d081458ff52e53cf7e848f414e6e9344e4e6696"  # 2020-02-18 "initial commit"
SOURCE_LICENSE = "CC-BY-4.0"
SOURCE_ATTRIBUTION = (
    "BANKING77 dataset by PolyAI (Casanueva, Temčinas, Gerz, Henderson, Vulić, "
    "'Efficient Intent Detection with Dual Sentence Encoders', NLP4ConvAI 2020), "
    "https://github.com/PolyAI-LDN/task-specific-datasets, licensed CC BY 4.0."
)
RAW_URL_TEMPLATE = (
    "https://raw.githubusercontent.com/{repo}/{commit}/banking_data/{name}"
)


@dataclass(frozen=True)
class SourceFile:
    name: str
    git_blob_sha1: str  # as reported by GitHub for the pinned commit
    expected_rows: int | None  # data rows excluding header; None for non-CSV


SOURCE_FILES = (
    SourceFile("train.csv", "98e2543cf482d0dca7bfb175ebe35d98efad95be", 10_003),
    SourceFile("test.csv", "799687a8367359432985b8b13d85a2baf73f92dd", 3_080),
    SourceFile("categories.json", "cdd2a5c77a4079a455f8fb7e751d1ecee0e2a5a4", None),
)
EXPECTED_COLUMNS = ["text", "category"]
EXPECTED_N_CATEGORIES = 77


class DataIntegrityError(RuntimeError):
    """Raised when downloaded or loaded data does not match expectations."""


# ----------------------------------------------------------------------------
# Download
# ----------------------------------------------------------------------------
def git_blob_sha1(content: bytes) -> str:
    """SHA-1 of a git blob object (same value GitHub lists for a file)."""
    header = f"blob {len(content)}\0".encode()
    return hashlib.sha1(header + content).hexdigest()


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _fetch(url: str, timeout: float = 60.0) -> bytes:
    # TLS is verified against certifi's CA bundle: python.org macOS builds do not
    # use the system store by default, and this keeps behaviour identical on
    # macOS, Linux and Windows. Verification is never disabled.
    context = ssl.create_default_context(cafile=certifi.where())
    req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
    with urllib.request.urlopen(req, timeout=timeout, context=context) as resp:  # noqa: S310
        return resp.read()


def download_banking77(
    raw_dir: Path = RAW_DIR,
    manifest_path: Path = MANIFEST_PATH,
    fetch=_fetch,
    force: bool = False,
) -> dict:
    """Download the pinned BANKING77 files byte-for-byte and write a manifest.

    Files already present are re-verified instead of re-downloaded unless
    ``force`` is set. Any checksum mismatch raises ``DataIntegrityError`` and
    nothing is written for that file.
    """
    raw_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for src in SOURCE_FILES:
        target = raw_dir / src.name
        url = RAW_URL_TEMPLATE.format(repo=SOURCE_REPO, commit=SOURCE_COMMIT, name=src.name)
        if target.exists() and not force:
            content = target.read_bytes()
        else:
            content = fetch(url)
        blob = git_blob_sha1(content)
        if blob != src.git_blob_sha1:
            raise DataIntegrityError(
                f"{src.name}: git blob SHA-1 {blob} != expected {src.git_blob_sha1}"
            )
        if not target.exists() or force:
            target.write_bytes(content)
        entries.append(
            {
                "name": src.name,
                "path": target.relative_to(REPO_ROOT).as_posix()
                if target.is_relative_to(REPO_ROOT)
                else target.name,
                "url": url,
                "bytes": len(content),
                "sha256": sha256(content),
                "git_blob_sha1": blob,
            }
        )
    manifest = {
        "dataset": "BANKING77",
        "source_repository": f"https://github.com/{SOURCE_REPO}",
        "source_commit": SOURCE_COMMIT,
        "license": SOURCE_LICENSE,
        "attribution": SOURCE_ATTRIBUTION,
        "retrieved_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": entries,
    }
    # Keep the manifest byte-stable when the verified files are unchanged, so a
    # re-download on a fresh clone does not modify the committed manifest.
    if manifest_path.exists():
        previous = json.loads(manifest_path.read_text(encoding="utf-8"))
        if {k: v for k, v in previous.items() if k != "retrieved_utc"} == {k: v for k, v in manifest.items() if k != "retrieved_utc"}:
            manifest["retrieved_utc"] = previous["retrieved_utc"]
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return manifest


def verify_raw_files(raw_dir: Path = RAW_DIR, manifest_path: Path = MANIFEST_PATH, names: set[str] | None = None) -> None:
    """Re-check raw files against the manifest (unchanged since download).

    ``names`` restricts the check to specific files; the development pipeline
    passes ``{"train.csv", "categories.json"}`` so it never opens test.csv.
    """
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        if names is not None and entry["name"] not in names:
            continue
        content = (raw_dir / entry["name"]).read_bytes()
        if sha256(content) != entry["sha256"]:
            raise DataIntegrityError(f"{entry['name']}: SHA-256 differs from manifest")


# ----------------------------------------------------------------------------
# Loading with stable source references (DATA-02, DATA-14)
# ----------------------------------------------------------------------------
def load_raw_csv(path: Path, split_name: str) -> pd.DataFrame:
    """Load a BANKING77 CSV keeping text exactly as stored.

    Adds ``source_id`` = ``f"{split_name}-{row:05d}"`` where ``row`` is the
    0-based data-row position in the original file, plus ``source_file`` and
    ``source_row``. These IDs depend only on the unchanged raw file.
    """
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
    if list(df.columns) != EXPECTED_COLUMNS:
        raise DataIntegrityError(f"{path.name}: columns {list(df.columns)} != {EXPECTED_COLUMNS}")
    df.insert(0, "source_row", range(len(df)))
    df.insert(0, "source_id", [f"{split_name}-{i:05d}" for i in range(len(df))])
    df["source_file"] = path.name
    return df


def load_categories(path: Path) -> list[str]:
    labels = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(labels, list) or not all(isinstance(x, str) for x in labels):
        raise DataIntegrityError("categories.json is not a list of strings")
    return labels


def verify_train_structure(train: pd.DataFrame, categories: list[str]) -> dict:
    """Structural checks on train.csv; returns the verified facts."""
    expected = SOURCE_FILES[0].expected_rows
    if len(train) != expected:
        raise DataIntegrityError(f"train.csv has {len(train)} rows, expected {expected}")
    labels = set(train["category"])
    if len(categories) != EXPECTED_N_CATEGORIES or len(set(categories)) != EXPECTED_N_CATEGORIES:
        raise DataIntegrityError("categories.json does not list 77 unique labels")
    if labels != set(categories):
        raise DataIntegrityError("train.csv labels differ from categories.json")
    if (train["text"].str.strip() == "").any():
        raise DataIntegrityError("train.csv contains empty messages")
    return {"rows": len(train), "n_categories": len(labels), "labels_match_categories_json": True}


def verify_test_structure(test_path: Path, categories: list[str]) -> dict:
    """Structure and total-count check of test.csv ONLY.

    Returns no messages, per-category counts or distributions (leakage rule).
    """
    test = load_raw_csv(test_path, "test")
    expected = SOURCE_FILES[1].expected_rows
    if len(test) != expected:
        raise DataIntegrityError(f"test.csv has {len(test)} rows, expected {expected}")
    if not set(test["category"]) <= set(categories):
        raise DataIntegrityError("test.csv contains labels outside categories.json")
    if (test["text"].str.strip() == "").any():
        raise DataIntegrityError("test.csv contains empty messages")
    return {"rows": len(test), "columns": EXPECTED_COLUMNS, "labels_subset_of_77": True}


# ----------------------------------------------------------------------------
# Duplicates and conflicts (DATA-12, DATA-13, DEC-03, DEC-14)
# ----------------------------------------------------------------------------
def normalize_text(text: str) -> str:
    """Duplicate key: lower-case, trim, collapse whitespace runs; keep punctuation."""
    return " ".join(text.lower().split())


def annotate_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Add ``dup_key``, ``dup_group`` (stable id), ``dup_group_size``,
    ``dup_group_n_labels`` and ``conflict`` columns. Operates on all rows given
    (call it on the full 77-category training file, DEC-14)."""
    out = df.copy()
    out["dup_key"] = out["text"].map(normalize_text)
    # Stable group id: source_id of the first member in file order.
    first_id = out.groupby("dup_key", sort=False)["source_id"].transform("first")
    out["dup_group"] = "g-" + first_id
    out["dup_group_size"] = out.groupby("dup_key")["dup_key"].transform("size")
    out["dup_group_n_labels"] = out.groupby("dup_key")["category"].transform("nunique")
    out["conflict"] = out["dup_group_n_labels"] > 1
    return out


def conflict_groups(annotated: pd.DataFrame) -> pd.DataFrame:
    """One row per conflicting duplicate group with its members and labels."""
    c = annotated[annotated["conflict"]]
    if c.empty:
        return pd.DataFrame(
            columns=["dup_group", "dup_key", "size", "labels", "source_ids", "texts"]
        )
    return (
        c.groupby("dup_group", sort=True)
        .agg(
            dup_key=("dup_key", "first"),
            size=("source_id", "size"),
            labels=("category", lambda s: "|".join(sorted(set(s)))),
            source_ids=("source_id", lambda s: "|".join(s)),
            texts=("text", lambda s: " || ".join(s)),
        )
        .reset_index()
    )


def category_summary(annotated: pd.DataFrame) -> pd.DataFrame:
    """Per-category counts before/after conflict exclusion and text lengths.

    Columns: n_original, n_conflict_excluded, n_usable, n_dup_rows_usable
    (usable rows in a duplicate group of size > 1), n_dup_groups_usable,
    and character/word length statistics over original text.
    """
    a = annotated.assign(
        n_chars=annotated["text"].str.len(),
        n_words=annotated["text"].str.split().str.len(),
    )
    usable = a[~a["conflict"]]
    g = a.groupby("category")
    summary = pd.DataFrame(
        {
            "n_original": g.size(),
            "n_conflict_excluded": g["conflict"].sum().astype(int),
        }
    )
    summary["n_usable"] = summary["n_original"] - summary["n_conflict_excluded"]
    dup_usable = usable[usable["dup_group_size"] > 1]
    summary["n_dup_rows_usable"] = dup_usable.groupby("category").size()
    summary["n_dup_groups_usable"] = dup_usable.groupby("category")["dup_group"].nunique()
    summary["chars_mean"] = g["n_chars"].mean().round(1)
    summary["chars_median"] = g["n_chars"].median()
    summary["chars_min"] = g["n_chars"].min()
    summary["chars_max"] = g["n_chars"].max()
    summary["words_mean"] = g["n_words"].mean().round(1)
    summary["words_median"] = g["n_words"].median()
    summary = summary.fillna({"n_dup_rows_usable": 0, "n_dup_groups_usable": 0})
    for col in ("n_dup_rows_usable", "n_dup_groups_usable"):
        summary[col] = summary[col].astype(int)
    return summary.sort_values("n_original", ascending=False)


def length_summary(df: pd.DataFrame) -> dict:
    chars = df["text"].str.len()
    words = df["text"].str.split().str.len()
    q = lambda s, p: float(s.quantile(p))  # noqa: E731
    return {
        "n": int(len(df)),
        "chars": {"mean": round(float(chars.mean()), 2), "median": float(chars.median()),
                  "min": int(chars.min()), "p5": q(chars, 0.05), "p95": q(chars, 0.95),
                  "max": int(chars.max())},
        "words": {"mean": round(float(words.mean()), 2), "median": float(words.median()),
                  "min": int(words.min()), "p5": q(words, 0.05), "p95": q(words, 0.95),
                  "max": int(words.max())},
    }


def sample_examples(annotated: pd.DataFrame, category: str, n: int = 3, seed: int = 42) -> pd.DataFrame:
    """Reproducible random sample of usable (non-conflict) training messages."""
    pool = annotated[(annotated["category"] == category) & ~annotated["conflict"]]
    return pool.sample(n=min(n, len(pool)), random_state=seed)[["source_id", "text"]]


# ----------------------------------------------------------------------------
# Training-only exploration (Stage 1A)
# ----------------------------------------------------------------------------
def explore_training(raw_dir: Path = RAW_DIR, out_dir: Path = EXPLORE_DIR) -> dict:
    categories = load_categories(raw_dir / "categories.json")
    train = load_raw_csv(raw_dir / "train.csv", "train")
    structure = verify_train_structure(train, categories)
    annotated = annotate_duplicates(train)
    summary = category_summary(annotated)
    conflicts = conflict_groups(annotated)

    out_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_dir / "train_category_summary.csv", lineterminator="\n")
    conflicts.to_csv(out_dir / "train_conflict_groups.csv", index=False, lineterminator="\n")
    dups = annotated[annotated["dup_group_size"] > 1].sort_values(["dup_group", "source_row"])
    dups[["source_id", "dup_group", "dup_group_size", "conflict", "category", "text"]].to_csv(
        out_dir / "train_duplicate_rows.csv", index=False, lineterminator="\n"
    )
    overview = {
        "scope": "train.csv only (official test not examined)",
        "structure": structure,
        "length": length_summary(train),
        "duplicates": {
            "rows_in_duplicate_groups": int((annotated["dup_group_size"] > 1).sum()),
            "duplicate_groups": int(annotated.loc[annotated["dup_group_size"] > 1, "dup_group"].nunique()),
            "conflict_groups": int(len(conflicts)),
            "conflict_rows_excluded": int(annotated["conflict"].sum()),
        },
        "usable_rows": int((~annotated["conflict"]).sum()),
        "normalisation": "lower-case, trim, collapse whitespace; punctuation preserved (DEC-03)",
    }
    (out_dir / "train_overview.json").write_text(json.dumps(overview, indent=2) + "\n", encoding="utf-8", newline="\n")
    return overview


# ----------------------------------------------------------------------------
# Stage 1B: configuration, frozen categories, development preparation and split
# ----------------------------------------------------------------------------
SUBSETS = ("fit", "selection", "calibration")
DEV_COLUMNS = ["source_id", "source_file", "source_row", "category", "text", "dup_group", "dup_group_size", "subset"]


def load_config(path: Path) -> dict:
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    if "inputs" not in cfg or "determined" not in cfg:
        raise DataIntegrityError("config.json must have 'inputs' and 'determined' sections (DEC-21)")
    return cfg


def repo_path(relative: str, root: Path = REPO_ROOT) -> Path:
    """Resolve a repository-relative POSIX path from config (DEC-27)."""
    p = Path(relative)
    if p.is_absolute():
        raise DataIntegrityError(f"absolute path not allowed in config: {relative}")
    return root.joinpath(*p.parts)


def load_intents(path: Path) -> dict:
    intents = json.loads(Path(path).read_text(encoding="utf-8"))
    order = intents["category_order"]
    labels = [i["label"] for i in intents["intents"]]
    if intents.get("status") != "frozen":
        raise DataIntegrityError("intents.json is not frozen")
    if len(order) != 12 or len(set(order)) != 12:
        raise DataIntegrityError("intents.json must list exactly 12 unique categories")
    if labels != order or [i["index"] for i in intents["intents"]] != list(range(12)):
        raise DataIntegrityError("intents list does not match category_order/indices")
    if "card_arrival" not in order:
        raise DataIntegrityError("card_arrival is mandatory (DATA-04)")
    if next(i["name"] for i in intents["intents"] if i["label"] == "card_arrival") != "Card delivery":
        raise DataIntegrityError("card_arrival must be displayed as 'Card delivery'")
    return intents


def exclusion_impact(annotated_all: pd.DataFrame, selected: list[str]) -> pd.DataFrame:
    """DEC-14 per-category impact of conflict exclusion (computed on all 77 labels)."""
    sel = set(selected)
    group_labels = annotated_all.groupby("dup_group")["category"].agg(lambda s: set(s))
    cross = annotated_all["dup_group"].map(lambda g: not group_labels[g] <= sel)
    a = annotated_all.assign(_cross=annotated_all["conflict"] & cross,
                             _within=annotated_all["conflict"] & ~cross)
    a = a[a["category"].isin(sel)]
    out = pd.DataFrame(index=pd.Index(selected, name="category"))
    out["n_original"] = a.groupby("category").size()
    out["n_excluded_cross_category_conflict"] = a.groupby("category")["_cross"].sum()
    out["n_excluded_within_selection_conflict"] = a.groupby("category")["_within"].sum()
    out = out.fillna(0).astype(int)
    out["n_usable"] = out["n_original"] - out["n_excluded_cross_category_conflict"] - out["n_excluded_within_selection_conflict"]
    return out


def largest_remainder_targets(n: int, ratios: dict[str, float]) -> dict[str, int]:
    """Integer message targets per subset summing to n (Hamilton/largest-remainder).
    Ties in remainders are broken by the fixed subset order."""
    raw = {s: n * ratios[s] for s in SUBSETS}
    targets = {s: int(raw[s] // 1) for s in SUBSETS}
    leftover = n - sum(targets.values())
    order = sorted(SUBSETS, key=lambda s: (-(raw[s] - targets[s]), SUBSETS.index(s)))
    for s in order[:leftover]:
        targets[s] += 1
    return targets


def grouped_stratified_split(dev: pd.DataFrame, category_order: list[str], ratios: dict[str, float], seed: int) -> pd.Series:
    """Assign every duplicate group to exactly one subset (DEC-18).

    Per category, in the frozen order, using one shared ``numpy`` Generator
    seeded with ``seed``: duplicate groups (sorted by group id for a canonical
    starting order) are randomly permuted and laid end to end by message
    count. Integer message targets come from the largest-remainder method
    (70/15/15). A group goes to the subset whose message range contains the
    group's first message (fit: [0, t_fit), selection: [t_fit, t_fit + t_sel),
    calibration: the rest). A group's subset therefore depends only on its
    random position, not on its size. Targets are met by message count, with a
    deviation of less than the largest group size at each boundary.
    Returns a Series of subset names indexed like ``dev``.
    """
    if abs(sum(ratios[s] for s in SUBSETS) - 1.0) > 1e-9:
        raise DataIntegrityError("split ratios must sum to 1")
    labels_per_group = dev.groupby("dup_group")["category"].nunique()
    if (labels_per_group > 1).any():
        raise DataIntegrityError("a duplicate group with several labels reached the split (exclude conflicts first)")
    unknown = set(dev["category"]) - set(category_order)
    if unknown:
        raise DataIntegrityError(f"categories outside the frozen order: {sorted(unknown)}")
    rng = np.random.default_rng(seed)
    group_subset: dict[str, str] = {}
    for cat in category_order:
        sizes = dev.loc[dev["category"] == cat].groupby("dup_group").size().sort_index()
        if sizes.empty:
            raise DataIntegrityError(f"category {cat} has no development messages")
        perm = rng.permutation(len(sizes))
        gids = sizes.index.to_numpy()[perm]
        gsz = sizes.to_numpy()[perm]
        targets = largest_remainder_targets(int(gsz.sum()), ratios)
        b_fit, b_sel = targets["fit"], targets["fit"] + targets["selection"]
        starts = np.concatenate(([0], np.cumsum(gsz)[:-1]))
        counts = dict.fromkeys(SUBSETS, 0)
        for gid, start, size in zip(gids, starts, gsz):
            subset = "fit" if start < b_fit else ("selection" if start < b_sel else "calibration")
            group_subset[gid] = subset
            counts[subset] += int(size)
        missing = [s for s in SUBSETS if counts[s] == 0]
        if missing:
            raise DataIntegrityError(f"category {cat} is empty in {missing}")
    return dev["dup_group"].map(group_subset).rename("subset")


def prepare_development(train_annotated_all: pd.DataFrame, category_order: list[str], ratios: dict[str, float], seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filter to the frozen categories, drop conflict groups (detected on all 77
    labels beforehand), and split. Returns (dev with subset column, impact)."""
    impact = exclusion_impact(train_annotated_all, category_order)
    dev = train_annotated_all[train_annotated_all["category"].isin(category_order) & ~train_annotated_all["conflict"]].copy()
    dev["subset"] = grouped_stratified_split(dev, category_order, ratios, seed)
    dev = dev.sort_values("source_row", kind="stable")
    return dev[DEV_COLUMNS].reset_index(drop=True), impact


def split_counts(dev: pd.DataFrame, category_order: list[str]) -> pd.DataFrame:
    t = pd.crosstab(dev["category"], dev["subset"]).reindex(index=category_order, columns=list(SUBSETS), fill_value=0)
    t["total"] = t.sum(axis=1)
    for s in SUBSETS:
        t[f"{s}_share"] = (t[s] / t["total"]).round(4)
    return t


def _write_csv(df: pd.DataFrame, path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8", lineterminator="\n")
    return sha256(path.read_bytes())


def read_processed_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False, encoding="utf-8")
    for col in ("source_row", "dup_group_size"):
        if col in df:
            df[col] = df[col].astype(int)
    return df


def run_prepare(config_path: Path, root: Path = REPO_ROOT) -> dict:
    """Stage 1B pipeline. Reads train.csv and categories.json only (never test.csv)."""
    cfg = load_config(config_path)["inputs"]
    paths = {k: repo_path(v, root) for k, v in cfg["paths"].items()}
    intents = load_intents(paths["intents"])
    order = cfg["category_order"]
    if order != intents["category_order"]:
        raise DataIntegrityError("config.json category_order differs from intents.json")
    verify_raw_files(paths["raw_dir"], paths["raw_manifest"], names={"train.csv", "categories.json"})
    categories = load_categories(paths["raw_dir"] / "categories.json")
    if not set(order) <= set(categories):
        raise DataIntegrityError("selected categories are not all BANKING77 labels")
    train = load_raw_csv(paths["raw_dir"] / "train.csv", "train")
    verify_train_structure(train, categories)
    annotated = annotate_duplicates(train)  # all 77 labels: conflicts detected before filtering (DEC-14)
    split_cfg = cfg["split"]
    dev, impact = prepare_development(annotated, order, split_cfg["ratios"], split_cfg["seed"])

    out = paths["processed_dir"]
    hashes = {}
    for s in SUBSETS:
        hashes[f"{s}.csv"] = _write_csv(dev[dev["subset"] == s], out / f"{s}.csv")
    excluded = annotated[annotated["category"].isin(order) & annotated["conflict"]]
    hashes["excluded_conflicts.csv"] = _write_csv(
        excluded[["source_id", "category", "text", "dup_group", "dup_group_n_labels"]], out / "excluded_conflicts.csv")
    hashes["exclusion_impact.csv"] = _write_csv(impact.reset_index(), out / "exclusion_impact.csv")
    counts = split_counts(dev, order)
    hashes["split_counts.csv"] = _write_csv(counts.reset_index(), out / "split_counts.csv")

    totals = {s: int((dev["subset"] == s).sum()) for s in SUBSETS}
    multi = dev[dev["dup_group_size"] > 1]
    manifest = {
        "stage": "1B",
        "description": "Grouped, stratified development split of BANKING77 train.csv (12 frozen categories). Official test data not used.",
        "inputs": {
            "train_csv_sha256": sha256((paths["raw_dir"] / "train.csv").read_bytes()),
            "intents_json_sha256": sha256(paths["intents"].read_bytes()),
            "category_order": order,
            "seed": split_cfg["seed"],
            "ratios": split_cfg["ratios"],
            "normalisation": cfg["duplicates"]["normalisation"],
            "conflict_scope": cfg["duplicates"]["conflict_scope"],
        },
        "algorithm": "Per category in frozen order with one numpy default_rng(seed): randomly permute duplicate groups (canonical start: sorted group ids), lay them end to end by message count, and assign each group to the subset whose largest-remainder message-target range (70/15/15) contains the group's first message.",
        "library_versions": {"numpy": np.__version__, "pandas": pd.__version__},
        "counts": {
            "train_rows_all_77": int(len(train)),
            "selected_rows_before_exclusion": int(impact["n_original"].sum()),
            "conflict_rows_excluded": int(len(excluded)),
            "development_rows": int(len(dev)),
            "per_subset": totals,
            "duplicate_groups_size_gt1": int(multi["dup_group"].nunique()),
            "rows_in_duplicate_groups_size_gt1": int(len(multi)),
        },
        "duplicate_groups": [
            {"dup_group": g, "category": d["category"].iloc[0], "subset": d["subset"].iloc[0], "source_ids": d["source_id"].tolist()}
            for g, d in multi.groupby("dup_group", sort=True)
        ],
        "assignment_sha256": sha256("\n".join(f"{r.source_id},{r.subset}" for r in dev.itertuples()).encode()),
        "files": {f"{paths['processed_dir'].relative_to(root).as_posix()}/{k}": v for k, v in hashes.items()},
    }
    (out / "split_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def prepare_test(test_path: Path, category_order: list[str], categories: list[str]) -> pd.DataFrame:
    """Official test preparation, kept separate from the development pipeline.

    Applies only the permitted 12-category filter (DATA-06) and preserves text,
    labels and source IDs unchanged. Not run on the real test file before
    G-FREEZE (DEC-19); covered by synthetic tests until then.
    """
    test = load_raw_csv(test_path, "test")
    if not set(test["category"]) <= set(categories):
        raise DataIntegrityError("test file contains unknown labels")
    return test[test["category"].isin(category_order)][["source_id", "source_file", "source_row", "category", "text"]].reset_index(drop=True)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["download", "verify", "explore", "prepare"])
    parser.add_argument("--force", action="store_true", help="re-download even if files exist")
    parser.add_argument("--config", default="config.json", help="repository-relative config path (prepare)")
    args = parser.parse_args(argv)
    if args.command == "prepare":
        manifest = run_prepare(repo_path(args.config) if not Path(args.config).is_absolute() else Path(args.config))
        print(json.dumps({"counts": manifest["counts"], "assignment_sha256": manifest["assignment_sha256"]}, indent=2))
        return
    if args.command == "download":
        manifest = download_banking77(force=args.force)
        categories = load_categories(RAW_DIR / "categories.json")
        print(json.dumps({"files": [(f["name"], f["bytes"], f["sha256"]) for f in manifest["files"]],
                          "train": verify_train_structure(load_raw_csv(RAW_DIR / "train.csv", "train"), categories),
                          "test": verify_test_structure(RAW_DIR / "test.csv", categories)}, indent=2))
    elif args.command == "verify":
        verify_raw_files()
        print("raw files match manifest")
    else:
        print(json.dumps(explore_training(), indent=2))


if __name__ == "__main__":
    main()
