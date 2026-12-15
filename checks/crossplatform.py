"""Cross-platform comparison helpers for checks (DEC-47, proposed; extends DEC-33). Test-only.

The frozen results were produced on the reference environment recorded in the clustering
registry (platform ``Darwin arm64`` and the pinned library versions). There, reruns are
byte-identical and the checks keep their strict comparisons. On any other environment,
continuous values (embeddings, PCA projections, probabilities, losses, information measures)
may differ by floating-point noise, so they are compared within the documented tolerances
below. Discrete values (cluster assignments, predicted categories, review statuses, ranks,
counts, identifiers, text) and artifact integrity hashes are compared exactly everywhere.

Every helper takes ``reference`` explicitly, so the checks exercise both paths on any machine.
"""

from __future__ import annotations

import io
import json
import platform
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "models" / "clustering" / "clustering_registry.json"

# Tolerances used ONLY outside the reference environment (absolute; rtol = 0).
TOLERANCE = {
    "embedding": 1e-5,     # DEC-33: embeddings / PCA projections (observed batch effects <= 1.5e-7)
    "probability": 1e-5,   # DEC-33: probabilities and confidences (observed <= 5.3e-7)
    "log_loss": 1e-6,      # DEC-33: log-loss values, and the bootstrap loss differences built from them
    "information": 1e-12,  # entropy, mutual information and ARI recomputed from identical saved integers
}


def current_environment() -> dict:
    import train_evaluate as T
    return {"platform": f"{platform.system()} {platform.machine()}", "library_versions": T.library_versions()}


def reference_environment_record() -> dict:
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    return {"platform": reg["platform"], "library_versions": reg["library_versions"]}


def is_reference_environment() -> bool:
    """True on the platform and pinned library versions the frozen results were produced with."""
    return current_environment() == reference_environment_record()


def assert_arrays(actual, expected, *, reference: bool, atol: float, what: str) -> None:
    """Exact on the reference environment; within ``atol`` (rtol 0) elsewhere."""
    if reference:
        np.testing.assert_array_equal(actual, expected, err_msg=what)
    else:
        np.testing.assert_allclose(actual, expected, rtol=0, atol=atol, err_msg=what)


def _loss_like(column: str) -> bool:
    c = column.lower()
    return any(s in c for s in ("loss", "delta", "interval_", "mean_difference"))


def default_atol(column: str) -> float:
    """Tolerance for a floating-point column of the official test outputs (non-reference only)."""
    return TOLERANCE["log_loss"] if _loss_like(column) else TOLERANCE["probability"]


def assert_csv(actual: bytes, expected: bytes, *, reference: bool, what: str,
               atol: Callable[[str], float] = default_atol) -> None:
    """Reference: byte-identical. Elsewhere: same columns and rows; every non-float column
    (identifiers, categories, statuses, ranks, counts, text) exactly equal; float columns
    within ``atol(column)``, with missing values in the same places."""
    if reference:
        assert actual == expected, f"{what}: not byte-identical"
        return
    a = pd.read_csv(io.BytesIO(actual), keep_default_na=True)
    b = pd.read_csv(io.BytesIO(expected), keep_default_na=True)
    assert list(a.columns) == list(b.columns), f"{what}: columns differ"
    assert len(a) == len(b), f"{what}: row count differs ({len(a)} vs {len(b)})"
    for col in b.columns:
        x, y = a[col], b[col]
        if pd.api.types.is_float_dtype(x) or pd.api.types.is_float_dtype(y):
            assert pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y), f"{what}.{col}: type differs"
            xa, ya = x.to_numpy(dtype=float), y.to_numpy(dtype=float)
            assert np.array_equal(np.isnan(xa), np.isnan(ya)), f"{what}.{col}: missing values differ"
            ok = ~np.isnan(ya)
            np.testing.assert_allclose(xa[ok], ya[ok], rtol=0, atol=atol(col), err_msg=f"{what}.{col}")
        else:
            assert x.equals(y), f"{what}.{col}: discrete values differ"


def assert_csv_rows(actual_tail: bytes, expected_tail: bytes, header: bytes, *, reference: bool, what: str) -> None:
    """Rows appended after a frozen prefix (no header of their own)."""
    if reference:
        assert actual_tail == expected_tail, f"{what}: appended rows not byte-identical"
        return
    assert_csv(header + actual_tail, header + expected_tail, reference=False, what=what)
