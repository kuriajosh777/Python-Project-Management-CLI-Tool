"""Tests for JSON saving and loading (uses a temporary folder as mock storage)."""

import json
import os
import tempfile
import unittest

from models import Tracker
from utils import storage


class TestStorage(unittest.TestCase):
    """File I/O behaviour, including bad files."""

    def setUp(self):
        """Create a temp folder and a path inside it."""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "nested", "data.json")

    def test_missing_file_gives_empty_tracker(self):
        """No file yet is fine: start empty."""
        tracker = storage.load_tracker(self.path)
        self.assertEqual(tracker.users, [])

    def test_save_creates_folder_and_round_trips(self):
        """Saving creates missing folders and loading returns the same data."""
        tracker = Tracker()
        user = tracker.add_user("Ada", "ada@example.com")
        tracker.add_project(user.id, "P", "desc", "2030-01-01")
        storage.save_tracker(tracker, self.path)
        self.assertTrue(os.path.exists(self.path))
        self.assertEqual(storage.load_tracker(self.path).to_dict(), tracker.to_dict())

    def test_empty_file(self):
        """A zero-byte file counts as empty data."""
        os.makedirs(os.path.dirname(self.path))
        open(self.path, "w").close()
        self.assertEqual(storage.load_tracker(self.path).projects, [])

    def test_malformed_json(self):
        """Invalid JSON raises StorageError and is left untouched."""
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as handle:
            handle.write("{not json")
        with self.assertRaises(storage.StorageError):
            storage.load_tracker(self.path)
        with open(self.path) as handle:
            self.assertEqual(handle.read(), "{not json")

    def test_valid_json_wrong_shape(self):
        """Valid JSON with broken contents raises StorageError."""
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as handle:
            json.dump({"users": [{"id": 1}]}, handle)
        with self.assertRaises(storage.StorageError):
            storage.load_tracker(self.path)

    def test_default_path_uses_env_var(self):
        """PM_DATA_FILE overrides the default location."""
        old = os.environ.get(storage.ENV_VAR)
        os.environ[storage.ENV_VAR] = "/tmp/custom.json"
        try:
            self.assertEqual(storage.default_data_path(), "/tmp/custom.json")
        finally:
            if old is None:
                del os.environ[storage.ENV_VAR]
            else:
                os.environ[storage.ENV_VAR] = old


if __name__ == "__main__":
    unittest.main()
