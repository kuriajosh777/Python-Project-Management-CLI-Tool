"""The Project model (owned by one user, contains many tasks)."""

from datetime import date

from utils.validators import parse_date, require_text


class Project:
    """A project with a title, description, due date and a list of tasks."""

    _next_id = 1  # class attribute: shared ID counter for every Project

    def __init__(self, title, description, due_date, project_id=None):
        """Create a project. `due_date` may be 'YYYY-MM-DD' or a date object."""
        self.title = title
        self.description = description
        self.due_date = due_date
        self.owner = None  # set by User.add_project
        self.tasks = []
        self.id = project_id if project_id is not None else Project._next_id
        Project._next_id = max(Project._next_id, self.id + 1)

    @classmethod
    def reset_counter(cls):
        """Restart ID numbering at 1 (used before loading data and in tests)."""
        cls._next_id = 1

    @property
    def title(self):
        """The project title."""
        return self._title

    @title.setter
    def title(self, value):
        """Set the title, rejecting empty strings."""
        self._title = require_text(value, "Project title")

    @property
    def description(self):
        """Free-text description (may be empty)."""
        return self._description

    @description.setter
    def description(self, value):
        """Set the description; None becomes an empty string."""
        self._description = (value or "").strip()

    @property
    def due_date(self):
        """The due date as a `date` object."""
        return self._due_date

    @due_date.setter
    def due_date(self, value):
        """Set the due date, converting and validating strings."""
        self._due_date = parse_date(value)

    def add_task(self, task):
        """Attach a task to this project."""
        task.project = self
        self.tasks.append(task)

    @property
    def progress(self):
        """A (completed, total) tuple of task counts."""
        done = sum(1 for task in self.tasks if task.is_complete)
        return done, len(self.tasks)

    @property
    def is_complete(self):
        """True when the project has tasks and every one of them is complete."""
        done, total = self.progress
        return total > 0 and done == total

    @property
    def is_overdue(self):
        """True when the due date has passed and the project is not finished."""
        return self.due_date < date.today() and not self.is_complete

    @property
    def contributors(self):
        """Unique users assigned to this project's tasks, sorted by name."""
        people = {task.assigned_to.id: task.assigned_to
                  for task in self.tasks if task.assigned_to}
        return sorted(people.values(), key=lambda user: user.name.lower())

    def matches(self, query):
        """Case-insensitive search across the title and description."""
        query = (query or "").strip().lower()
        return query in self.title.lower() or query in self.description.lower()

    def to_dict(self):
        """Return a JSON-friendly dictionary for saving (links are stored as IDs)."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date.isoformat(),
            "owner_id": self.owner.id if self.owner else None,
        }

    def __str__(self):
        """Readable form, e.g. '#1 Website Redesign (due 2026-12-31)'."""
        return f"#{self.id} {self.title} (due {self.due_date.isoformat()})"

    def __repr__(self):
        """Developer-friendly form for debugging."""
        return f"Project(id={self.id}, title={self.title!r}, due={self.due_date.isoformat()})"
