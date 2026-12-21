"""Save and load the tracker as a JSON file."""

import json
import logging
import os

from models import Tracker

logger = logging.getLogger(__name__)

ENV_VAR = "PM_DATA_FILE"


class StorageError(Exception):
    """Raised when the data file cannot be read or written."""


def default_data_path():
    """Return the data file path: $PM_DATA_FILE if set, else data/data.json."""
    if os.environ.get(ENV_VAR):
        return os.environ[ENV_VAR]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "data", "data.json")


def load_tracker(path):
    """Load a Tracker from `path`; a missing or empty file gives an empty tracker.

    Damaged files raise StorageError instead of being overwritten, so the
    user never silently loses data.
    """
    if not os.path.exists(path):
        logger.debug("No data file at %s - starting empty", path)
        return Tracker()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
        if not text.strip():
            return Tracker()
        return Tracker.from_dict(json.loads(text))
    except json.JSONDecodeError as exc:
        raise StorageError(f"{path} is not valid JSON ({exc}). Fix or delete it.") from exc
    except ValueError as exc:
        raise StorageError(f"Could not read {path}: {exc}") from exc
    except OSError as exc:
        raise StorageError(f"Could not open {path}: {exc}") from exc


def save_tracker(tracker, path):
    """Write the tracker to `path` (via a temp file so a crash cannot corrupt it)."""
    folder = os.path.dirname(os.path.abspath(path))
    temp_path = path + ".tmp"
    try:
        os.makedirs(folder, exist_ok=True)
        with open(temp_path, "w", encoding="utf-8") as handle:
            json.dump(tracker.to_dict(), handle, indent=2)
        os.replace(temp_path, path)
        logger.debug("Saved data to %s", path)
    except OSError as exc:
        raise StorageError(f"Could not save to {path}: {exc}") from exc
