"""Stage 0 environment checks: interpreter version, imports and pinned versions."""

from __future__ import annotations

import importlib
import re
import sys
from importlib.metadata import version
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = REPO_ROOT / "requirements.txt"

# distribution name -> import name
IMPORT_NAMES = {
    "numpy": "numpy",
    "pandas": "pandas",
    "scipy": "scipy",
    "scikit-learn": "sklearn",
    "sentence-transformers": "sentence_transformers",
    "streamlit": "streamlit",
    "plotly": "plotly",
    "pytest": "pytest",
    "joblib": "joblib",
    "python-dotenv": "dotenv",
    "torch": "torch",
    "transformers": "transformers",
}


def _pinned_requirements() -> dict[str, str]:
    pins: dict[str, str] = {}
    for line in REQUIREMENTS.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        match = re.fullmatch(r"([A-Za-z0-9_.\-]+)==([A-Za-z0-9_.\-+]+)", line)
        assert match, f"requirements.txt line is not an exact pin: {line!r}"
        pins[match.group(1).lower()] = match.group(2)
    return pins


def _public_version(installed: str) -> str:
    """The version without its local build suffix (PEP 440), e.g. ``2.15.0+cpu`` -> ``2.15.0``."""
    return installed.split("+", 1)[0]


def test_python_version_is_311() -> None:
    assert sys.version_info[:2] == (3, 11), sys.version


def test_running_inside_a_virtual_environment() -> None:
    """Any virtual environment is accepted (the recommended one is <repo>/.venv,
    which .vscode/settings.json points to, but this is not required)."""
    assert sys.prefix != sys.base_prefix, f"not in a virtual environment: {sys.prefix}"


def test_every_preferred_library_is_pinned() -> None:
    pins = _pinned_requirements()
    missing = [name for name in IMPORT_NAMES if name not in pins]
    assert not missing, f"not pinned in requirements.txt: {missing}"


@pytest.mark.parametrize("dist_name", sorted(IMPORT_NAMES))
def test_library_imports_and_matches_pin(dist_name: str) -> None:
    importlib.import_module(IMPORT_NAMES[dist_name])
    assert _public_version(version(dist_name)) == _pinned_requirements()[dist_name]


def test_only_the_local_version_suffix_is_ignored() -> None:
    assert _public_version("2.15.0+cpu") == _public_version("2.15.0") == "2.15.0"
    assert _public_version("2.15.1+cpu") != "2.15.0" and _public_version("2.15.0rc1") != "2.15.0"
