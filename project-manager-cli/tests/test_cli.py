"""Tests for the command-line interface using mock input and captured output."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

import main as cli
from models import Project, Task, User
from utils import storage


class TestCLI(unittest.TestCase):
    """Run real commands against a temporary data file."""

    def setUp(self):
        """Fresh ID counters and a temp data file for every test."""
        for model in (User, Project, Task):
            model.reset_counter()
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "data.json")

    def run_cli(self, *argv):
        """Run main() with --data-file and return (exit_code, printed_text)."""
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = cli.main(["--data-file", self.path, *argv])
        return code, buffer.getvalue()

    def seed(self):
        """Create one user, one project and one task through the CLI."""
        self.run_cli("add-user", "--name", "Ada", "--email", "ada@example.com")
        self.run_cli("add-project", "--user", "1", "--title", "Website",
                     "--description", "New site", "--due", "2030-01-01")
        self.run_cli("add-task", "--project", "1", "--title", "Design", "--assign", "1")

    def test_add_and_list_user(self):
        """add-user persists to disk and list-users shows it."""
        code, _ = self.run_cli("add-user", "--name", "Ada", "--email", "ada@example.com")
        self.assertEqual(code, 0)
        code, output = self.run_cli("list-users")
        self.assertEqual(code, 0)
        self.assertIn("Ada", output)
        self.assertIn("ada@example.com", output)

    def test_full_workflow(self):
        """User -> project -> task -> complete, then check saved state."""
        self.seed()
        code, _ = self.run_cli("complete-task", "--task", "1")
        self.assertEqual(code, 0)
        tracker = storage.load_tracker(self.path)
        self.assertTrue(tracker.get_task(1).is_complete)
        self.assertTrue(tracker.get_project(1).is_complete)

    def test_search_and_list_by_user(self):
        """search-projects and list-projects --user find the project."""
        self.seed()
        self.assertIn("Website", self.run_cli("search-projects", "--query", "site")[1])
        self.assertIn("Website", self.run_cli("list-projects", "--user", "1")[1])
        self.assertIn("No projects found", self.run_cli("search-projects", "--query", "zzz")[1])

    def test_show_project(self):
        """show-project prints the contributors."""
        self.seed()
        code, output = self.run_cli("show-project", "--project", "1")
        self.assertEqual(code, 0)
        self.assertIn("Contributors", output)
        self.assertIn("Ada", output)

    def test_errors_give_exit_code_1(self):
        """Bad IDs, emails and dates are reported, not crashed on."""
        cases = [
            ("add-user", "--name", "X", "--email", "bad"),
            ("add-project", "--user", "9", "--title", "T", "--due", "2030-01-01"),
            ("complete-task", "--task", "9"),
        ]
        for argv in cases:
            with self.subTest(argv=argv):
                code, output = self.run_cli(*argv)
                self.assertEqual(code, 1)
                self.assertIn("Error", output)
        self.seed()
        self.assertEqual(self.run_cli("add-project", "--user", "1", "--title", "T",
                                      "--due", "31-12-2030")[0], 1)

    def test_failed_command_does_not_save(self):
        """A failing command must not create or change the data file."""
        self.run_cli("complete-task", "--task", "1")
        self.assertFalse(os.path.exists(self.path))

    def test_corrupt_file_is_not_overwritten(self):
        """A damaged data file is reported and left as it was."""
        with open(self.path, "w") as handle:
            handle.write("oops")
        code, output = self.run_cli("add-user", "--name", "A", "--email", "a@b.com")
        self.assertEqual(code, 1)
        with open(self.path) as handle:
            self.assertEqual(handle.read(), "oops")

    def test_missing_required_argument_exits(self):
        """argparse exits with code 2 when a required option is missing."""
        with self.assertRaises(SystemExit) as ctx, redirect_stdout(io.StringIO()), \
                mock.patch("sys.stderr", io.StringIO()):
            cli.main(["--data-file", self.path, "add-user", "--name", "Ada"])
        self.assertEqual(ctx.exception.code, 2)

    def test_env_var_selects_data_file(self):
        """Without --data-file the PM_DATA_FILE variable is used."""
        with mock.patch.dict(os.environ, {storage.ENV_VAR: self.path}):
            with redirect_stdout(io.StringIO()):
                code = cli.main(["add-user", "--name", "Ada", "--email", "a@b.com"])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(self.path))

    def test_markup_in_text_is_not_interpreted(self):
        """Text like '[bold]' in a title prints literally."""
        self.run_cli("add-user", "--name", "[bold]Ada", "--email", "a@b.com")
        self.assertIn("[bold]Ada", self.run_cli("list-users")[1])


if __name__ == "__main__":
    unittest.main()
