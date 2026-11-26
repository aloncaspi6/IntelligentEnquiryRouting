"""Make repository-root modules (data.py, models.py, ...) importable from any cwd."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def nonfrozen_config_text(config_path: Path) -> str:
    """The canonical config.json as it would read without the G-FREEZE record: the same
    ``inputs`` text, ``determined`` without ``freeze`` and with the regenerated _note,
    rendered exactly like ``train_evaluate.write_determined``. Used ONLY to build isolated,
    explicitly non-frozen temporary configs for tests that rerun earlier stages or write
    ``determined`` (the production freeze protections are not relaxed)."""
    import json

    import train_evaluate as T

    text = Path(config_path).read_text(encoding="utf-8")
    marker = '\n  "determined":'
    prefix = text[: text.index(marker)]
    det = {k: v for k, v in json.loads(text)["determined"].items() if k != T.FREEZE_KEY}
    det["_note"] = T.determined_note(det)
    det = {"_note": det.pop("_note"), **det}
    body = json.dumps(det, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    return f"{prefix}{marker} {body}\n}}\n"
