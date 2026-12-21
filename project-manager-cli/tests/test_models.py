"""Unit tests for the model classes and the Tracker."""

import unittest
from datetime import date, timedelta

from models import NotFoundError, Person, Project, Task, Tracker, User


class ResetCountersMixin:
    """Start every test with fresh ID counters so IDs are predictable."""

    def setUp(self):
        """Reset the class-level ID counters."""
        User.reset_counter()
        Project.reset_counter()
        Task.reset_counter()


class TestPerson(ResetCountersMixin, unittest.TestCase):
    """Validation in the Person base class."""

    def test_valid_person(self):
        """Name is trimmed and email is lower-cased."""
        person = Person("  Ada  ", "ADA@Example.com")
        self.assertEqual(person.name, "Ada")
        self.assertEqual(person.email, "ada@example.com")

    def test_empty_name_rejected(self):
        """An empty name raises ValueError."""
        with self.assertRaises(ValueError):
            Person("   ", "a@b.com")

    def test_bad_email_rejected(self):
        """An email without @ or a domain raises ValueError."""
        for bad in ("nope", "a@b", "@b.com", ""):
            with self.subTest(email=bad), self.assertRaises(ValueError):
                Person("Ada", bad)

    def test_setter_validates(self):
        """Changing the email later is validated too."""
        person = Person("Ada", "a@b.com")
        with self.assertRaises(ValueError):
            person.email = "broken"


class TestUser(ResetCountersMixin, unittest.TestCase):
    """The User model (inherits from Person)."""

    def test_is_a_person(self):
        """User inherits from Person."""
        self.assertIsInstance(User("Ada", "a@b.com"), Person)

    def test_ids_increment(self):
        """IDs come from the class counter."""
        self.assertEqual(User("A", "a@b.com").id, 1)
        self.assertEqual(User("B", "b@b.com").id, 2)

    def test_explicit_id_moves_counter(self):
        """Loading a saved ID keeps later IDs from clashing."""
        User("A", "a@b.com", user_id=7)
        self.assertEqual(User("B", "b@b.com").id, 8)

    def test_add_project_links_both_ways(self):
        """add_project sets the owner and stores the project."""
        user = User("Ada", "a@b.com")
        project = Project("P", "", "2030-01-01")
        user.add_project(project)
        self.assertIs(project.owner, user)
        self.assertEqual(user.projects, [project])

    def test_str(self):
        """__str__ includes the ID, name and email."""
        self.assertEqual(str(User("Ada", "a@b.com")), "#1 Ada <a@b.com>")


class TestProject(ResetCountersMixin, unittest.TestCase):
    """The Project model."""

    def test_due_date_parsed(self):
        """A string due date becomes a date object."""
        self.assertEqual(Project("P", "", "2030-05-06").due_date, date(2030, 5, 6))

    def test_bad_due_date(self):
        """Wrong formats and impossible dates are rejected."""
        for bad in ("06/05/2030", "2030-13-01", "tomorrow"):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                Project("P", "", bad)

    def test_empty_title_rejected(self):
        """A blank title raises ValueError."""
        with self.assertRaises(ValueError):
            Project("  ", "", "2030-01-01")

    def test_progress_and_complete(self):
        """Progress counts completed tasks; project completes with its last task."""
        project = Project("P", "", "2030-01-01")
        self.assertFalse(project.is_complete)  # no tasks yet
        first, second = Task("one"), Task("two")
        project.add_task(first)
        project.add_task(second)
        first.complete()
        self.assertEqual(project.progress, (1, 2))
        second.complete()
        self.assertTrue(project.is_complete)

    def test_overdue(self):
        """Past due and unfinished means overdue; future means not."""
        yesterday = date.today() - timedelta(days=1)
        self.assertTrue(Project("P", "", yesterday).is_overdue)
        self.assertFalse(Project("P", "", date.today() + timedelta(days=1)).is_overdue)

    def test_contributors_are_unique_and_sorted(self):
        """Contributors are the distinct assignees of the project's tasks."""
        zed, amy = User("Zed", "z@b.com"), User("Amy", "a@b.com")
        project = Project("P", "", "2030-01-01")
        for assignee in (zed, amy, zed, None):
            project.add_task(Task("t", assigned_to=assignee))
        self.assertEqual([u.name for u in project.contributors], ["Amy", "Zed"])

    def test_matches_is_case_insensitive(self):
        """Search looks in title and description."""
        project = Project("Website", "Redesign the HOME page", "2030-01-01")
        self.assertTrue(project.matches("website"))
        self.assertTrue(project.matches("home"))
        self.assertFalse(project.matches("database"))


class TestTask(ResetCountersMixin, unittest.TestCase):
    """The Task model."""

    def test_default_status(self):
        """New tasks start as pending."""
        self.assertEqual(Task("x").status, "pending")

    def test_invalid_status(self):
        """Unknown statuses raise ValueError."""
        with self.assertRaises(ValueError):
            Task("x", status="done-ish")

    def test_complete(self):
        """complete() sets the status and is_complete."""
        task = Task("x")
        task.complete()
        self.assertEqual(task.status, "complete")
        self.assertTrue(task.is_complete)


class TestTracker(ResetCountersMixin, unittest.TestCase):
    """The Tracker: relationships, lookups and round-tripping."""

    def setUp(self):
        """Build a small tracker: 2 users, 1 project, 2 tasks."""
        super().setUp()
        self.tracker = Tracker()
        self.ada = self.tracker.add_user("Ada", "ada@example.com")
        self.bob = self.tracker.add_user("Bob", "bob@example.com")
        self.project = self.tracker.add_project(self.ada.id, "Website", "New site", "2030-01-01")
        self.tracker.add_task(self.project.id, "Design", self.ada.id)
        self.tracker.add_task(self.project.id, "Build", self.bob.id)

    def test_duplicate_email_rejected(self):
        """Two users cannot share an email, and IDs are not wasted."""
        with self.assertRaises(ValueError):
            self.tracker.add_user("Other", "ADA@example.com")
        self.assertEqual(self.tracker.add_user("Cy", "cy@example.com").id, 3)

    def test_unknown_ids(self):
        """Looking up missing IDs raises NotFoundError."""
        with self.assertRaises(NotFoundError):
            self.tracker.get_user(99)
        with self.assertRaises(NotFoundError):
            self.tracker.add_project(99, "x", "", "2030-01-01")
        with self.assertRaises(NotFoundError):
            self.tracker.complete_task(99)

    def test_list_and_search_projects(self):
        """Projects can be listed and searched per user."""
        self.assertEqual(len(self.tracker.list_projects(self.ada.id)), 1)
        self.assertEqual(self.tracker.list_projects(self.bob.id), [])
        self.assertEqual(len(self.tracker.search_projects("site")), 1)
        self.assertEqual(self.tracker.search_projects("site", self.bob.id), [])

    def test_task_filters(self):
        """list_tasks filters by status and assignee."""
        self.tracker.complete_task(1)
        self.assertEqual(len(self.tracker.list_tasks(status="complete")), 1)
        self.assertEqual(len(self.tracker.list_tasks(user_id=self.bob.id)), 1)

    def test_assign_task_adds_contributor(self):
        """Assigning a task to a new user makes them a contributor (many-to-many)."""
        cy = self.tracker.add_user("Cy", "cy@example.com")
        task = self.tracker.add_task(self.project.id, "Test")
        self.tracker.assign_task(task.id, cy.id)
        self.assertIn(cy, self.project.contributors)

    def test_update_project(self):
        """update_project changes fields and refuses empty updates."""
        self.tracker.update_project(self.project.id, title="Site v2", due_date="2031-02-03")
        self.assertEqual(self.project.title, "Site v2")
        self.assertEqual(self.project.due_date, date(2031, 2, 3))
        with self.assertRaises(ValueError):
            self.tracker.update_project(self.project.id)

    def test_round_trip(self):
        """to_dict -> from_dict rebuilds identical data and links."""
        self.tracker.complete_task(2)
        data = self.tracker.to_dict()
        clone = Tracker.from_dict(data)
        self.assertEqual(clone.to_dict(), data)
        self.assertIs(clone.get_task(1).assigned_to, clone.get_user(1))
        self.assertEqual(User("New", "new@example.com").id, 3)  # counters resynced

    def test_from_dict_rejects_bad_data(self):
        """Broken references or wrong types raise ValueError."""
        for bad in ([], {"projects": [{"id": 1}]},
                    {"users": [], "projects": [{"id": 1, "title": "t", "due_date": "2030-01-01",
                                                "owner_id": 5}]}):
            with self.subTest(data=bad), self.assertRaises(ValueError):
                Tracker.from_dict(bad)


if __name__ == "__main__":
    unittest.main()
