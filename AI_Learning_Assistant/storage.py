"""JSON persistence for completed study records.

The prototype stores data in data/study_records.json. This is intentionally
simple for a classroom demonstration. A production study should use an
approved database and institutional data-management plan.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DATA_DIRECTORY = Path(__file__).parent / "data"
RECORDS_FILE = DATA_DIRECTORY / "study_records.json"


def ensure_storage() -> None:
    """Create the data directory and an empty records file when needed."""
    DATA_DIRECTORY.mkdir(parents=True, exist_ok=True)
    if not RECORDS_FILE.exists():
        RECORDS_FILE.write_text("[]", encoding="utf-8")


def load_records() -> list[dict[str, Any]]:
    """Return every completed record; recover safely from an invalid file."""
    ensure_storage()
    try:
        data = json.loads(RECORDS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_records(records: list[dict[str, Any]]) -> None:
    """Replace the stored dataset with the supplied records."""
    ensure_storage()
    RECORDS_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")


def append_record(record: dict[str, Any]) -> None:
    """Add one completed study session to the local dataset."""
    records = load_records()
    records.append(record)
    save_records(records)


def clear_records() -> None:
    """Delete the contents of the research dataset but keep the empty file."""
    save_records([])
